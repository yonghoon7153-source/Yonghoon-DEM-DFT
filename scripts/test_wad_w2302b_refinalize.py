#!/usr/bin/env python3
"""W23-02b chunk-boundary near-equal duplicate rule + refinalize-preserved (no rerun) regression tests.

배경 (ibb job 395821 · 등록 문서 docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md):
  LAMMPS 는 run 을 20,000 step 조각으로 잇는다.  조각 끝 step 은 두 번 찍히고 (조각 끝 + 다음 조각
  시작), 두 번째 줄은 힘을 다시 계산해 끝자리가 다르다.  옛 규칙 W23-02 (Decimal 완전 같음만 허용) 이
  그 줄을 상충으로 보고 7C 12 + 6C 8 = 20 팔을 게시 거부했다.

시험 목록
  test_a  실제 꼴 두 줄 (§1 의 step 20000) — 옛 규칙 거부 · 새 규칙 통과 · 첫 줄 유지 · 기록 칸
  test_b  같은 꼴 + 런이 쓴 CSV (s5 가 첫 줄로 만든 것) — 자기 재계산 경로 (395821 이 실패한 곳)
  test_c  반례 — 변위 상대 2e-12 · 힘 2e-2 · 세 줄 · 경계 아닌 중복 · 순서 바꿈 · 열 최대 0 · 비유한
  test_d  재확정 끝-끝 — 가짜 LAMMPS 로 395821 같은 실패 재현 → refinalize-preserved → 원 폴더 바이트
          그대로 · 8B1 셋 sha256 같음 · 새 규칙 run-all 대조군과 평가 같음 · LAMMPS 호출 0
  test_e  재확정 가드 — 원 폴더 안 · 같은 폴더 · 비지 않은 폴더 · 원 팩 sha 불일치 · 범위 밖 실패
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

# 이 리포에는 s6 · s7 원본이 없다 — 원본이 import 경로에 없을 때만 시험 전용 대역을 넣는다.
import wad_followup_test_standins as _wad_standins  # noqa: E402

_wad_standins.install_if_missing()

import carbon_peel_followup_23run_pack as pack  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage5_p1_closure_run as s5  # noqa: E402
import test_wad_followup_23run_pack as base  # noqa: E402  (production-schema generators + mock LAMMPS runner)

_wad_standins.patch_pack_code_hashes(pack)

MOCK_SHA_A = base.MOCK_SHA_A
HDR = "step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke"

# §1 (1저자가 붙여 준 서버 출력 · S7C_plam30_B_s101_p95 pull_trace 103 · 104 행).
# 화면이 F_bot 뒤에서 잘려 F_bot 의 나머지 자리와 ke 는 시험용으로 채웠다 (실측 아님).
REAL_LINE_103 = "20000 0.1 0.00275911932841022 0.00999999999999979 1492.34103130793 1531.23835612 0.000213"
REAL_LINE_104 = "20000 0.1 0.00275911932840978 0.0100000000000007 1492.34500049195 1531.19195234 0.000213"


def _g(v: float) -> str:
    return "%.15g" % v


def _dec_perturb(tok: str, rel: str) -> str:
    """Return tok * (1 + rel) as a plain decimal string (17 significant digits)."""
    d = Decimal(tok) * (Decimal(1) + Decimal(rel))
    return format(d.normalize(), "f") if d != 0 else "0"


def _make_real_shape_trace(n_chunks: int = 26, real_lines_at_20000: bool = True) -> str:
    """Production-cadence trace with a near-equal duplicate at EVERY chunk boundary (step 0 identical, last too)."""
    lines = [HDR]
    last = n_chunks * pack.PEEL_CHUNK_STEPS
    peak_step = max(pack.PEEL_CHUNK_STEPS, (n_chunks // 3) * pack.PEEL_CHUNK_STEPS)
    drop_step = (n_chunks - 1) * pack.PEEL_CHUNK_STEPS
    peak_f = 1520.56
    for st in range(0, last + 1, pack.PEEL_PRINT_EVERY):
        t_us = st * pack.PEEL_DT_US
        dg = 0.10 * t_us
        db = 0.27591193284 * dg
        if st == 0:
            f_top = 0.0
        elif st <= peak_step:
            f_top = peak_f * (st / peak_step)
        elif st < drop_step:
            frac = (st - peak_step) / max(1, drop_step - peak_step)
            f_top = peak_f * (1.0 - frac) + 100.0 * frac
        else:
            f_top = 2.44
        f_bot = f_top * 1.026
        ke = 0.000213
        row = f"{st} {_g(t_us)} {_g(db)} {_g(dg)} {_g(f_top)} {_g(f_bot)} {_g(ke)}"
        if st == pack.PEEL_CHUNK_STEPS and real_lines_at_20000:
            lines += [REAL_LINE_103, REAL_LINE_104]
            continue
        lines.append(row)
        if st % pack.PEEL_CHUNK_STEPS == 0:
            if st == 0:
                lines.append(row)
            else:
                p = row.split()
                p[2] = _dec_perturb(p[2], "-4e-14")
                p[3] = _dec_perturb(p[3], "6e-14")
                p[4] = _g(float(p[4]) + 2.5e-4 * peak_f)
                p[5] = _g(float(p[5]) - 1.1e-4 * peak_f)
                lines.append(" ".join(p))
    return "\n".join(lines) + "\n"


def _line_no_of(text: str, prefix: str, occurrence: int) -> int:
    hits = [i for i, ln in enumerate(text.splitlines(), start=1) if ln.startswith(prefix)]
    return hits[occurrence]


def _sha_tree(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for fp in sorted(root.rglob("*"), key=lambda x: x.relative_to(root).as_posix()):
        if fp.is_file():
            out[fp.relative_to(root).as_posix()] = hashlib.sha256(fp.read_bytes()).hexdigest()
    return out


def _near_equal_dup_rewriter(trace_txt: str) -> str:
    """Rewrite a mock pull_trace so EVERY chunk boundary carries a near-equal second line (395821 shape)."""
    src = trace_txt.splitlines()
    hdr = src[0]
    seen: set[int] = set()
    uniq: list[str] = []
    for ln in src[1:]:
        if not ln.strip():
            continue
        st = int(ln.split()[0])
        if st in seen:
            continue
        seen.add(st)
        uniq.append(ln)
    f_max = max(abs(float(ln.split()[4])) for ln in uniq) or 1.0
    out = [hdr]
    for ln in uniq:
        out.append(ln)
        p = ln.split()
        st = int(p[0])
        if st % pack.PEEL_CHUNK_STEPS != 0:
            continue
        if st == 0:
            out.append(ln)
            continue
        q = list(p)
        q[2] = _dec_perturb(p[2], "3e-14")
        q[3] = _dec_perturb(p[3], "-4e-14")
        q[4] = repr(float(p[4]) + 1.0e-4 * f_max)
        q[5] = repr(float(p[5]) - 2.0e-4 * f_max)
        q[6] = repr(float(p[6]) * (1.0 + 1.0e-3))
        out.append(" ".join(q))
    return "\n".join(out) + "\n"


def _near_equal_mock_runner(calls: list[str]):
    base_runner = base._build_mock_lammps_runner(calls)

    def _run(lmp_bin: str, deck_filename: str, cwd: Path, deadline_monotonic: float | None):
        rc, out, err, wall, to = base_runner(lmp_bin, deck_filename, cwd, deadline_monotonic)
        tp = cwd / "pull_trace.txt"
        if deck_filename == "in.peel" and tp.is_file():
            tp.write_text(_near_equal_dup_rewriter(tp.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        return rc, out, err, wall, to

    return _run


def _write_synthetic_arm(arm_dir: Path, cid: str, trace_txt: str, expected_counts: dict[str, int]) -> None:
    """Raw files as _execute_one_arm stages them (CSV written by s5.postprocess_stage5 = first line kept)."""
    arm_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="w2302b_tdir_") as td:
        tdir = Path(td)
        (tdir / "pull_trace.txt").write_text(trace_txt, encoding="utf-8", newline="\n")
        last_st = int(trace_txt.strip().splitlines()[-1].split()[0])
        p0 = base._make_pairs_dump_text(0, 28, 0.192)
        p1 = base._make_pairs_dump_text(last_st, 20, 0.193)
        (tdir / "pairs.dump").write_text(p0 + p1, encoding="utf-8", newline="\n")
        (tdir / "atoms_key.dump").write_text(
            base._make_atoms_key_dump_text(0.26, last_st, expected_counts, 0.72, 1.0), encoding="utf-8", newline="\n"
        )
        spec = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}[cid]
        ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=float(spec["E_CNF_GPa"]))
        s5.postprocess_stage5(spec, {"A_app_um2": 4.0, "n_total": expected_counts["n_total"]}, ptbl, {}, tdir, arm_dir, 0.0)
        shutil.copy2(tdir / "pull_trace.txt", arm_dir / f"pull_trace_{cid}.txt")
        shutil.copy2(tdir / "atoms_key.dump", arm_dir / f"atoms_key_endpoints_{cid}.dump")
        cdir = arm_dir / "contacts_raw"
        cdir.mkdir(parents=True, exist_ok=True)
        (cdir / f"pairs_step0_{cid}.dump").write_text(p0, encoding="utf-8", newline="\n")
        (cdir / f"pairs_end_{cid}.dump").write_text(p1, encoding="utf-8", newline="\n")


class TestW2302bRule(unittest.TestCase):
    def test_a_real_shape_boundary_dup_old_rejects_new_accepts_first_kept(self) -> None:
        sp = {s["case_id"]: s for s in pack.build_followup_23run_specs()}["S7C_plam30_B_s101_p95"]
        params = pack.get_peel_stop_params(sp, A_app_um2=4.0)
        txt = _make_real_shape_trace(26)
        line_104 = _line_no_of(txt, "20000 ", 1)
        self.assertEqual(line_104, 104)  # same physical line number as the 395821 failure message
        with tempfile.TemporaryDirectory(prefix="w2302b_a_") as td:
            fp = Path(td) / "pull_trace.txt"
            fp.write_text(txt, encoding="utf-8")

            # Default rule (W23-02b) accepts, keeps the FIRST line, and records the comparison.
            # (고치기 전 코드 = W23-02 는 여기서 395821 과 같은 사유 'conflicting_duplicate_step:20000:disp_band_um:line_104' 로 거부한다.)
            rows, stats, ok, rsn = pack.parse_pull_trace_strict(fp, peel_stop_params=params)
            self.assertTrue(ok, rsn)
            assert rows is not None and stats is not None
            r20000 = next(r for r in rows if int(r["step"]) == 20000)
            self.assertEqual(r20000["F_top_nN_dec"], Decimal("1492.34103130793"))
            self.assertEqual(r20000["disp_band_um"], float("0.00275911932841022"))
            self.assertEqual(stats["boundary_dup_rule"], "W23-02b")
            self.assertEqual(stats["boundary_dup_kept_line"], "first")
            n_chunks = 26
            self.assertEqual(stats["raw_trace_exact_dup_steps"], 1)  # step 0 only
            self.assertEqual(stats["raw_trace_tolerant_dup_steps"], n_chunks)
            self.assertEqual(stats["raw_trace_conflicting_dup_steps"], 0)
            bd = stats["boundary_dup_stats"]
            self.assertEqual(bd["n_boundary_dups"], n_chunks + 1)
            self.assertEqual(bd["kinematic_rel_tol"], "1e-12")
            self.assertEqual(bd["other_rel_to_curve_max_tol"], "1e-2")
            self.assertEqual(bd["dup_line_pairs"][1], [20000, 103, 104])
            kin = bd["kinematic_max_rel_diff"]
            self.assertEqual(set(kin.keys()), {"time_us", "disp_band_um", "disp_grip_um"})
            self.assertEqual(kin["time_us"]["max"], 0.0)
            self.assertGreater(kin["disp_band_um"]["max"], 1e-14)
            self.assertLess(kin["disp_grip_um"]["max"], 1e-12)
            oth = bd["other_max_diff_over_curve_max"]
            self.assertEqual(set(oth.keys()), {"F_top_nN", "F_bot_nN", "ke"})
            self.assertLess(oth["F_top_nN"]["max"], 1e-2)
            self.assertGreater(oth["F_top_nN"]["max"], 0.0)
            self.assertEqual(stats["peel_completion_mode"], "EARLY_STOP_PREDICATE_MET")

            # Legacy W23-02 (rule of the v7 run, kept only to reproduce 395821) still gives the exact 395821 reason
            _, _, ok_old, rsn_old = pack.parse_pull_trace_strict(fp, peel_stop_params=params, dup_rule="W23-02")
            self.assertFalse(ok_old)
            self.assertEqual(rsn_old, "conflicting_duplicate_step:20000:disp_band_um:line_104")

            # keep_boundary_dup="last" is the sensitivity variant only (report path) — it must keep line 104
            rows_l, _, ok_l, rsn_l = pack.parse_pull_trace_strict(fp, keep_boundary_dup="last")
            self.assertTrue(ok_l, rsn_l)
            assert rows_l is not None
            r20000_l = next(r for r in rows_l if int(r["step"]) == 20000)
            self.assertEqual(r20000_l["F_top_nN_dec"], Decimal("1492.34500049195"))

    def test_b_self_recomp_path_with_run_written_csv(self) -> None:
        cid = "S7C_plam30_B_s101_p95"
        sp = {s["case_id"]: s for s in pack.build_followup_23run_specs()}[cid]
        params = pack.get_peel_stop_params(sp, A_app_um2=4.0)
        ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)
        txt = _make_real_shape_trace(26)
        with tempfile.TemporaryDirectory(prefix="w2302b_b_") as td:
            arm = Path(td) / "arm"
            _write_synthetic_arm(arm, cid, txt, pack.EXPECTED_ATOM_COUNTS_7C)
            # The CSV the run wrote keeps the FIRST line of each duplicated step (s5.parse_trace_dedup)
            with (arm / f"peel_curve_{cid}.csv").open("r", encoding="utf-8", newline="") as f:
                rdr = list(csv.DictReader(f))
            row20000 = next(r for r in rdr if r["step"] == "20000")
            self.assertEqual(row20000["Fn_N"], "1.492341031e-06")
            self.assertEqual(row20000["disp_band_um"], "0.0027591")

            def _recomp(rule: str | None):
                with mock.patch.object(pack, "PULL_TRACE_DUP_RULE", rule or pack.PULL_TRACE_DUP_RULE):
                    return pack.recompute_peel_metrics_from_raw(
                        arm / f"pull_trace_{cid}.txt",
                        arm / f"peel_curve_{cid}.csv",
                        arm / f"atoms_key_endpoints_{cid}.dump",
                        arm / f"contacts_raw/pairs_step0_{cid}.dump",
                        arm / f"contacts_raw/pairs_end_{cid}.dump",
                        4.0,
                        ptbl,
                        expected_atom_counts=pack.EXPECTED_ATOM_COUNTS_7C,
                        peel_stop_params=params,
                    )

            # Default path (what _execute_one_arm runs as 'self-recomp'): must pass under W23-02b.
            # (고치기 전 코드는 여기서 395821 의 'self-recomp failed' 사유와 같은 문자열을 낸다.)
            res, ok, rsn = pack.recompute_peel_metrics_from_raw(
                arm / f"pull_trace_{cid}.txt",
                arm / f"peel_curve_{cid}.csv",
                arm / f"atoms_key_endpoints_{cid}.dump",
                arm / f"contacts_raw/pairs_step0_{cid}.dump",
                arm / f"contacts_raw/pairs_end_{cid}.dump",
                4.0,
                ptbl,
                expected_atom_counts=pack.EXPECTED_ATOM_COUNTS_7C,
                peel_stop_params=params,
            )
            self.assertTrue(ok, rsn)
            assert res is not None
            self.assertEqual(res["trace_boundary_dup_rule"], "W23-02b")
            self.assertEqual(res["trace_boundary_dup_kept_line"], "first")
            self.assertEqual(res["raw_trace_tolerant_dup_steps"], 26)
            self.assertEqual(res["raw_trace_exact_dup_steps"], 1)
            self.assertEqual(res["trace_rows_dedup"], 26 * 100 + 1)
            self.assertEqual(res["raw_trace_rows"], 26 * 100 + 1 + 27)
            self.assertEqual(res["peel_completion_mode"], "EARLY_STOP_PREDICATE_MET")
            self.assertEqual(res["F_top_max_nN_raw_str"], "1520.56")
            res_old, ok_old, rsn_old = _recomp("W23-02")
            self.assertFalse(ok_old)
            self.assertIsNone(res_old)
            self.assertEqual(rsn_old, "conflicting_duplicate_step:20000:disp_band_um:line_104")

    def test_c_counterexamples_tolerance_edges_three_lines_nonboundary_order_zero_max(self) -> None:
        sp = {s["case_id"]: s for s in pack.build_followup_23run_specs()}["S6C_fcr2x_all_mold20_s202"]
        params = pack.get_peel_stop_params(sp, A_app_um2=4.0)
        base_txt, _ = base._make_pull_trace_text(0.56, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        lines = base_txt.splitlines()
        i_a, i_b = [i for i, ln in enumerate(lines) if ln.startswith("20000 ")]
        row = lines[i_a].split()
        f_max = max(abs(float(ln.split()[4])) for ln in lines[1:])
        self.assertAlmostEqual(f_max, 2240.0, places=6)

        def _parse_with(first: list[str], second: list[str], extra_hdr: str | None = None, mod_lines: list[str] | None = None):
            mod = list(mod_lines if mod_lines is not None else lines)
            mod[i_a] = " ".join(first)
            mod[i_b] = " ".join(second)
            with tempfile.TemporaryDirectory(prefix="w2302b_c_") as td:
                fp = Path(td) / "t.txt"
                fp.write_text("\n".join(mod) + "\n", encoding="utf-8")
                return pack.parse_pull_trace_strict(fp, peel_stop_params=params if extra_hdr is None else None)

        def _both_orders(a: list[str], b: list[str]) -> list[tuple[bool, str]]:
            out = []
            for x, y in ((a, b), (b, a)):
                _, _, ok, rsn = _parse_with(x, y)
                out.append((ok, rsn))
            return out

        # (1) kinematic column: relative 2e-12 -> REJECT (both orders); 0.9e-12 -> ACCEPT (both orders)
        dg_a = Decimal(row[3])
        for rel, expect_ok in (("2e-12", False), ("0.9e-12", True)):
            b = list(row)
            b[3] = format(dg_a * (Decimal(1) + Decimal(rel)), "f")
            res = _both_orders(list(row), b)
            for ok, rsn in res:
                self.assertEqual(ok, expect_ok, (rel, rsn))
                if not expect_ok:
                    self.assertTrue(rsn.startswith("conflicting_duplicate_step:20000:disp_grip_um:line_"), rsn)
                    self.assertIn("W23-02b_kinematic_rel_diff=", rsn)

        # (2) other column: |dF| = 2e-2 * curve max -> REJECT (both orders); 0.5e-2 -> ACCEPT
        for frac, expect_ok in ((0.02, False), (0.005, True)):
            b = list(row)
            b[4] = f"{float(row[4]) + frac * f_max:.6f}"
            for ok, rsn in _both_orders(list(row), b):
                self.assertEqual(ok, expect_ok, (frac, rsn))
                if not expect_ok:
                    self.assertTrue(rsn.startswith("conflicting_duplicate_step:20000:F_top_nN:line_"), rsn)
                    self.assertIn("W23-02b_rel_to_curve_max=", rsn)

        # (3) three lines of the same boundary step -> REJECT even if all identical
        mod3 = list(lines)
        mod3.insert(i_b + 1, lines[i_b])
        with tempfile.TemporaryDirectory(prefix="w2302b_c3_") as td:
            fp = Path(td) / "t3.txt"
            fp.write_text("\n".join(mod3) + "\n", encoding="utf-8")
            _, _, ok3, rsn3 = pack.parse_pull_trace_strict(fp, peel_stop_params=params)
        self.assertFalse(ok3)
        self.assertIn("excessive_duplicate_step:20000", rsn3)

        # (4) non-boundary duplicate (step 1200) -> REJECT even when near-equal
        mod4 = list(lines)
        i_1200 = next(i for i, ln in enumerate(mod4) if ln.startswith("1200 "))
        p1200 = mod4[i_1200].split()
        p1200[4] = f"{float(p1200[4]) + 1e-9:.9f}"
        mod4.insert(i_1200 + 1, " ".join(p1200))
        with tempfile.TemporaryDirectory(prefix="w2302b_c4_") as td:
            fp = Path(td) / "t4.txt"
            fp.write_text("\n".join(mod4) + "\n", encoding="utf-8")
            _, _, ok4, rsn4 = pack.parse_pull_trace_strict(fp, peel_stop_params=params)
        self.assertFalse(ok4)
        self.assertIn("non_chunk_boundary_duplicate_step:1200", rsn4)

        # (5) order swap keeps the verdict AND keeps the first line in file order
        b5 = list(row)
        b5[4] = f"{float(row[4]) + 0.001 * f_max:.6f}"
        kept = []
        for x, y in ((list(row), b5), (b5, list(row))):
            rows5, st5, ok5, rsn5 = _parse_with(x, y)
            self.assertTrue(ok5, rsn5)
            assert rows5 is not None
            kept.append(next(r for r in rows5 if int(r["step"]) == 20000)["F_top_nN_dec"])
        self.assertEqual(kept, [Decimal(row[4]), Decimal(b5[4])])

        # (6) column whose curve |max| is 0: identical zeros accepted, any nonzero difference rejected
        hdr_z = lines[0] + " zero_col"
        lz = [hdr_z] + [ln + " 0" for ln in lines[1:]]
        az = lz[i_a].split()
        bz = lz[i_b].split()
        _, _, okz, rsnz = _parse_with(az, bz, extra_hdr="zero_col", mod_lines=lz)
        self.assertTrue(okz, rsnz)
        bz2 = list(bz)
        bz2[-1] = "1e-30"
        _, _, okz2, rsnz2 = _parse_with(az, bz2, extra_hdr="zero_col", mod_lines=lz)
        self.assertFalse(okz2)
        self.assertIn("conflicting_duplicate_step:20000:zero_col:line_", rsnz2)

        # (7) non-finite value in the duplicate line -> REJECT
        b7 = list(row)
        b7[5] = "nan"
        _, _, ok7, rsn7 = _parse_with(list(row), b7)
        self.assertFalse(ok7)
        self.assertIn("nonfinite_value:F_bot_nN", rsn7)


class TestRefinalizePreserved(unittest.TestCase):
    def _run_395821_like(self, tp: Path) -> tuple[Path, Path]:
        """Mock full 23-run run-all under the LEGACY rule -> 20 arms quarantined like ibb job 395821."""
        nw_dir = tp / "nw"
        base._write_fake_nw_caches(nw_dir, lmp_bin_sha=MOCK_SHA_A)
        orig = tp / "out_wad_followup_23run"
        calls: list[str] = []
        # create=True: 고치기 전 코드에는 이 이름이 없다 (그 코드의 규칙이 곧 W23-02).
        with mock.patch.object(pack, "PULL_TRACE_DUP_RULE", "W23-02", create=True), mock.patch.object(
            pack, "_run_lammps_with_deadline", side_effect=_near_equal_mock_runner(calls)
        ):
            rc = pack.main(
                ["--mode", "run-all", "--out-dir", str(orig), "--nw-cache-dir", str(nw_dir), "--workers", "4",
                 "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]
            )
        self.assertEqual(rc, 1)
        self.assertEqual(len(calls), 23)
        return orig, nw_dir

    def test_d_refinalize_end_to_end_reproduces_395821_and_matches_new_rule_control(self) -> None:
        with tempfile.TemporaryDirectory(prefix="w2302b_d_") as td:
            tp = Path(td)
            orig, nw_dir = self._run_395821_like(tp)
            summ = json.loads((orig / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            self.assertEqual(summ["status"], "FAILED_INCOMPLETE")
            self.assertEqual(summ["n_verified_arms"], 3)
            self.assertEqual(len(summ["error_arms"]), 20)
            for cid, msg in summ["error_arms"].items():
                self.assertTrue(cid.startswith(("S7C_", "S6C_")))
                self.assertIn("self-recomp failed (conflicting_duplicate_step:20000:", msg)
                self.assertIn(":line_104)", msg)
            pres = sorted(p.name for p in (orig / "_preserved_incomplete").iterdir())
            self.assertEqual(len(pres), 20)
            self.assertTrue(all(n.endswith("_exception") for n in pres))
            self.assertEqual(sorted(p.name for p in (orig / "arms").iterdir()), sorted(
                ["S8_mix45_mold20_s101_v0p05_p95_ext", "S8_mode2_freez_mold20_s202_v0p025_p95", "S8_mode2_freez_mold20_s303_v0p025_p95"]
            ))

            # Control: same mock data, new rule (W23-02b) run-all -> COMPLETE 23/23
            ctrl = tp / "out_control_w2302b"
            calls_c: list[str] = []
            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_near_equal_mock_runner(calls_c)):
                rc_c = pack.main(
                    ["--mode", "run-all", "--out-dir", str(ctrl), "--nw-cache-dir", str(nw_dir), "--workers", "4",
                     "--skip-lmp-qualify", "--mock-lmp-sha256", MOCK_SHA_A, "--confirm-design-go"]
                )
            self.assertEqual(rc_c, 0)
            ctrl_sum = json.loads((ctrl / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
            self.assertEqual(ctrl_sum["status"], "COMPLETE")

            before = _sha_tree(orig)
            amend = tp / "registration.md"
            amend.write_text("# W23-02b amendment (test copy)\n", encoding="utf-8")
            new = tp / "out_refinalized"
            pack_sha = pack._sha256_file(pack.SCRIPT_DIR / "carbon_peel_followup_23run_pack.py")
            lmp_calls: list[str] = []

            def _forbidden(*a: Any, **k: Any):
                lmp_calls.append("called")
                raise AssertionError("refinalize must not run LAMMPS")

            with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=_forbidden), mock.patch.object(
                pack, "qualify_lammps_binary", side_effect=_forbidden
            ):
                rc_r = pack.main(
                    ["--mode", "refinalize-preserved", "--from-out-dir", str(orig), "--out-dir", str(new),
                     "--amendment-doc", str(amend), "--source-job-id", "395821", "--source-pack-sha256", pack_sha]
                )
            self.assertEqual(rc_r, 0)
            self.assertEqual(lmp_calls, [])

            # Original output folder is byte-identical (no write · move · lock file)
            self.assertEqual(_sha_tree(orig), before)

            rsum = json.loads((new / pack.REFINALIZE_SUMMARY_NAME).read_text(encoding="utf-8"))
            self.assertEqual(rsum["status"], "REFINALIZED_W23_02B")
            self.assertEqual(rsum["mode"], "REFINALIZE_PRESERVED")
            self.assertEqual(rsum["lammps_runs"], 0)
            self.assertEqual(rsum["n_verified_arms"], 23)
            self.assertEqual(len(rsum["arms_refinalized"]), 20)
            self.assertEqual(len(rsum["arms_copied_verified"]), 3)
            self.assertEqual(rsum["source_run"]["job_id"], "395821")
            self.assertTrue(rsum["source_run"]["tree_unchanged"])
            self.assertEqual(rsum["amendment"]["rule"], "W23-02b")
            self.assertEqual(rsum["amendment"]["label"], "POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_7C_BRACKET_AND_6C_RATIO_METRICS_OPENED_6C_BOND_COUNTS_AND_S7C_PLAM30_ROWS_PREVIEWED")
            self.assertEqual(rsum["amendment"]["doc_sha256"], pack._sha256_file(amend))
            self.assertNotIn(str(tp), json.dumps(rsum))  # no absolute paths in published outputs
            # ... nor in ANY file of the new folder (written by refinalize or byte-copied from the source)
            for fp_w in sorted(p for p in new.rglob("*") if p.is_file()):
                self.assertNotIn(str(tp), fp_w.read_text(encoding="utf-8", errors="replace"), fp_w.relative_to(new).as_posix())

            # 8B1 arms copied byte-identically
            for cid in rsum["arms_copied_verified"]:
                self.assertEqual(_sha_tree(new / "arms" / cid), _sha_tree(orig / "arms" / cid))

            # Refinalized arms: raw files = preserved originals; receipt carries provenance + sensitivity
            for cid in rsum["arms_refinalized"]:
                arm = new / "arms" / cid
                rec = json.loads((arm / "receipt.json").read_text(encoding="utf-8"))
                pdir = next(p for p in (orig / "_preserved_incomplete").iterdir() if p.name.startswith(cid + "_"))
                src_tree = _sha_tree(pdir)
                arm_tree = {k: v for k, v in _sha_tree(arm).items() if k != "receipt.json"}
                self.assertEqual(arm_tree, src_tree)
                self.assertEqual(rec["artifact_sha256s"], src_tree)
                rf = rec["refinalization"]
                self.assertEqual(rf["rule"], "W23-02b")
                self.assertEqual(rf["source_job_id"], "395821")
                self.assertEqual(rf["source_files_sha256"], src_tree)
                self.assertEqual(rf["amendment_doc_sha256"], pack._sha256_file(amend))
                self.assertEqual(rf["amendment_label"], "POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_7C_BRACKET_AND_6C_RATIO_METRICS_OPENED_6C_BOND_COUNTS_AND_S7C_PLAM30_ROWS_PREVIEWED")
                self.assertEqual(rf["lammps_runs"], 0)
                self.assertTrue(rf["csv_trace_columns_match_first_kept_regeneration"])
                self.assertIsNone(rec["wall_s"])
                self.assertIn("wall_s", rf["unrecoverable_fields"])
                self.assertEqual(rec["trace_boundary_dup_rule"], "W23-02b")
                self.assertEqual(rec["trace_boundary_dup_kept_line"], "first")
                sens = rf["w23_02b_sensitivity"]
                self.assertEqual(sens["kind"], "REPORT_ONLY_NOT_A_VERDICT")
                self.assertIn("max_rel_diff", sens)
                self.assertGreater(sens["n_boundary_dups_with_difference"], 0)
                self.assertIn("sigma_max_MPa_exact", sens["metrics_first"])
                self.assertIn("sigma_max_MPa_exact", sens["metrics_last"])

            # Same evaluation as a fresh run-all under the new rule on the same raw data
            self.assertEqual(rsum["evaluation"], ctrl_sum["evaluation"])
            self.assertIn("evaluation_last_variant_diff", rsum["w23_02b_sensitivity"])

            rrec = json.loads((new / pack.REFINALIZE_RECEIPT_NAME).read_text(encoding="utf-8"))
            self.assertEqual(rrec["summary_sha256"], pack._sha256_file(new / pack.REFINALIZE_SUMMARY_NAME))
            self.assertTrue((new / pack.REFINALIZE_REPORT_NAME).is_file())
            self.assertFalse((orig / pack.REFINALIZE_SUMMARY_NAME).exists())

    def test_e_refinalize_guards_fail_closed_without_touching_source(self) -> None:
        with tempfile.TemporaryDirectory(prefix="w2302b_e_") as td:
            tp = Path(td)
            orig, _ = self._run_395821_like(tp)
            amend = tp / "registration.md"
            amend.write_text("# W23-02b amendment (test copy)\n", encoding="utf-8")
            pack_sha = pack._sha256_file(pack.SCRIPT_DIR / "carbon_peel_followup_23run_pack.py")
            before = _sha_tree(orig)

            def _ref(out_dir: Path, *extra: str) -> int:
                return pack.main(
                    ["--mode", "refinalize-preserved", "--from-out-dir", str(orig), "--out-dir", str(out_dir),
                     "--amendment-doc", str(amend), "--source-job-id", "395821", "--source-pack-sha256", pack_sha, *extra]
                )

            self.assertEqual(_ref(orig), 1)  # same folder
            self.assertEqual(_ref(orig / "arms" / "nested_new"), 1)  # inside the source
            nonempty = tp / "nonempty"
            nonempty.mkdir()
            (nonempty / "x.txt").write_text("x", encoding="utf-8")
            self.assertEqual(_ref(nonempty), 1)
            # wrong source pack sha -> code identity check fails -> nothing published
            bad_out = tp / "bad_sha_out"
            rc_bad = pack.main(
                ["--mode", "refinalize-preserved", "--from-out-dir", str(orig), "--out-dir", str(bad_out),
                 "--amendment-doc", str(amend), "--source-job-id", "395821", "--source-pack-sha256", "f" * 64]
            )
            self.assertEqual(rc_bad, 1)
            self.assertFalse((bad_out / pack.REFINALIZE_SUMMARY_NAME).exists())
            self.assertFalse((bad_out / "arms").exists())
            # missing amendment doc / bad job id / malformed source pack sha -> refused before any write (new folder not created)
            self.assertEqual(
                pack.main(["--mode", "refinalize-preserved", "--from-out-dir", str(orig), "--out-dir", str(tp / "o2"),
                           "--amendment-doc", str(tp / "missing.md"), "--source-job-id", "395821", "--source-pack-sha256", pack_sha]),
                1,
            )
            self.assertFalse((tp / "o2").exists())
            for job_id, psha in (("39582x", pack_sha), ("", pack_sha), ("395821", "abc123")):
                self.assertEqual(
                    pack.main(["--mode", "refinalize-preserved", "--from-out-dir", str(orig), "--out-dir", str(tp / "o3"),
                               "--amendment-doc", str(amend), "--source-job-id", job_id, "--source-pack-sha256", psha]),
                    1,
                    (job_id, psha),
                )
                self.assertFalse((tp / "o3").exists())
            self.assertFalse(bad_out.exists())  # code-identity refusal happens before the write phase
            self.assertEqual(_sha_tree(orig), before)

            # Tampered preserved raw (not this amendment's scope): one arm's pull_trace gets a real conflict
            src2 = tp / "src_tampered"
            shutil.copytree(orig, src2)
            pdir = next(p for p in (src2 / "_preserved_incomplete").iterdir() if p.name.startswith("S7C_plam25_B_s202_p95_"))
            pt = pdir / "pull_trace_S7C_plam25_B_s202_p95.txt"
            t_lines = pt.read_text(encoding="utf-8").splitlines()
            i2 = [i for i, ln in enumerate(t_lines) if ln.startswith("40000 ")][1]
            q = t_lines[i2].split()
            q[4] = repr(float(q[4]) + 500.0)
            t_lines[i2] = " ".join(q)
            pt.write_text("\n".join(t_lines) + "\n", encoding="utf-8")
            before2 = _sha_tree(src2)
            out2 = tp / "out_tampered"
            rc2 = pack.main(
                ["--mode", "refinalize-preserved", "--from-out-dir", str(src2), "--out-dir", str(out2),
                 "--amendment-doc", str(amend), "--source-job-id", "395821", "--source-pack-sha256", pack_sha]
            )
            self.assertEqual(rc2, 1)
            s2sum = json.loads((out2 / pack.REFINALIZE_SUMMARY_NAME).read_text(encoding="utf-8"))
            self.assertEqual(s2sum["status"], "REFINALIZED_W23_02B_INCOMPLETE")
            self.assertEqual(s2sum["n_verified_arms"], 22)
            self.assertIn("S7C_plam25_B_s202_p95", s2sum["unverified_diagnostics"])
            self.assertTrue(
                any("conflicting_duplicate_step:40000:F_top_nN" in r for r in s2sum["unverified_diagnostics"]["S7C_plam25_B_s202_p95"]["reasons"]),
                s2sum["unverified_diagnostics"]["S7C_plam25_B_s202_p95"],
            )
            self.assertIsNone(s2sum["evaluation"]["track_7c_bridge"]["per_seed"]["s202"]["bracket_nominal_MPa"])
            self.assertFalse((out2 / "arms" / "S7C_plam25_B_s202_p95").exists())
            self.assertEqual(_sha_tree(src2), before2)


if __name__ == "__main__":
    unittest.main()
