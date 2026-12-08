#!/usr/bin/env python3
"""Deterministic synthetic & source-metadata verification for MXB2-READ-1208.

Guardrails:
- Pure SYNTHETIC frames/logs and committed repo metadata ONLY.
- Zero actual mixer B2 mixing/clustering/contact data opened or computed.
- Zero server connections, zero Slurm jobs, zero b2_report.tar.gz / verdict_results.json reads.
- Byte-identical stdout across repeated runs (no timestamps, PIDs, or host paths).
"""
import copy
import gzip
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

from scipy import stats

REPO = Path(__file__).resolve().parents[3]
BLOCK_DIR = REPO / "docs" / "reviews" / "mixer_b2_multiseed_20261202" / "readout_block"
sys.path.insert(0, str(BLOCK_DIR))
sys.path.insert(0, str(REPO / "scripts"))

import mixer_b2_readout as mbr
import mixer_precal_observe as obs
import mixer_precal_prepare as prep
import make_mixer_resume as mmr


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_tar_gz(path: Path, members) -> None:
    with gzip.GzipFile(str(path), "wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tar:
            for name, kind, payload in members:
                ti = tarfile.TarInfo(name)
                if kind == "dir":
                    ti.type = tarfile.DIRTYPE
                    ti.size = 0
                    tar.addfile(ti)
                elif kind == "sym":
                    ti.type = tarfile.SYMTYPE
                    ti.linkname = payload
                    ti.size = 0
                    tar.addfile(ti)
                else:
                    b = payload if isinstance(payload, bytes) else payload.encode("utf-8")
                    ti.size = len(b)
                    tar.addfile(ti, io.BytesIO(b))


def v1_observer_and_qualifier():
    print("[V1] Observer identity, make_qualifier isolation, and MXB2-READ-P2-01")
    mmr_974 = subprocess.check_output(
        ["git", "-C", str(REPO), "show", "974181de3:scripts/make_mixer_resume.py"]
    )
    e0_rec = json.loads(
        (REPO / "docs/data/mixer_e0_pilot_20261116_return/receipt.json").read_bytes()
    )
    approved = e0_rec["observer_modules_sha256"]
    assert mbr.EMBEDDED["observer"] == approved, "EMBEDDED observer != E0 approved B set"
    for name, want in sorted(approved.items()):
        got = (
            sha_bytes(mmr_974)
            if name == "make_mixer_resume"
            else sha_bytes((REPO / "scripts" / (name + ".py")).read_bytes())
        )
        assert got == want, f"observer mismatch: {name}"

    def _extract_transform(src: str) -> str:
        return src[src.index("def transform(") : src.index("def deck_params(")]

    t_same = _extract_transform(mmr_974.decode("utf-8")) == _extract_transform(
        (REPO / "scripts/make_mixer_resume.py").read_text(encoding="utf-8")
    )
    assert t_same
    print("  observer_modules_9of9_match=True transform_974_eq_head=True")

    ref_u = prep.prepare_case("PRECAL_R1_B2_U")
    ref_c = prep.prepare_case("PRECAL_R1_B2_C")
    fake_prof = copy.deepcopy(mbr.EMBEDDED)
    fake_u_deck = ref_u["deck"]
    fake_u_meta = dict(
        ref_u["meta"],
        seed=15485863,
        deck_sha256=sha_bytes(fake_u_deck),
        deck_bytes=len(fake_u_deck),
    )
    fake_prof["waves"]["1"]["files"]["assets/B2S2C/in.mixer"] = sha_bytes(fake_u_deck)
    ref_c_binding = mbr.reference_binding(obs, fake_prof, "C")
    qual_c = mbr.make_qualifier(fake_prof, "B2S2C", ref_c_binding)
    bound = qual_c("MIXER_B2_B2S2C", fake_u_deck, fake_u_meta)
    diff_keys = sorted(k for k in set(ref_c_binding) | set(bound) if ref_c_binding.get(k) != bound.get(k))
    fp_diff = sorted(
        k
        for k in set(ref_c_binding["frame_pm"]) | set(bound["frame_pm"])
        if ref_c_binding["frame_pm"].get(k) != bound["frame_pm"].get(k)
    )
    assert diff_keys == ["case_id", "frame_pm", "seed"] and fp_diff == ["seed"]
    d_act = obs.preparation.rb.read_deck(fake_u_deck.decode("utf-8"))
    d_ref = obs.preparation.rb.read_deck(ref_c["deck"].decode("utf-8"))
    assert d_act["ced_tok"] != d_ref["ced_tok"]
    print(f"  make_qualifier_mutated_keys={diff_keys} frame_pm_mutated={fp_diff}")
    print(
        f"  P2-01_repro: qualifier_accepted_U_deck_as_B2S2C=True "
        f"rb_read_deck_ced_match={d_act['ced_tok'] == d_ref['ced_tok']}"
    )


def v2_stage_archive_isolation():
    print("[V2] Resumed-arm frame isolation and stage_archive guards")
    ladder_src = (REPO / "docs/reviews/mixer_ladder_pair_20261124/ladder.py").read_text(encoding="utf-8")
    assert 'need(p.is_file() and p.resolve()==p,"nonregular return file")' in ladder_src
    assert 'tar.add(p,p.relative_to(root).as_posix(),recursive=False)' in ladder_src
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        p = copy.deepcopy(mbr.EMBEDDED)
        p["n_frames"] = 4
        p["dump_every"] = 10
        p["t0_ordinal"] = 1
        p["window"] = [2, 3]
        e = copy.deepcopy(p["arms"]["B2S3U"])
        base = [(f"MIXER_B2_B2S3U/post/mix_{k * 10}.liggghts", "file", f"FRAME_{k}\n") for k in range(1, 5)]
        base.append(("MIXER_B2_B2S3U/in.mixer", "file", "deck\n"))
        cases = [
            ("pre_resume_ignored", base + [("MIXER_B2_B2S3U/post_pre_resume_20/mix_30.liggghts", "file", "CORRUPT\n")]),
            ("dir_entry", [("MIXER_B2_B2S3U/", "dir", None)] + base),
            ("post_extra_file", base + [("MIXER_B2_B2S3U/post/extra.txt", "file", "x\n")]),
            ("post_subdir_frame", base + [("MIXER_B2_B2S3U/post/sub/mix_10.liggghts", "file", "x\n")]),
            ("symlink_member", base + [("MIXER_B2_B2S3U/evil", "sym", "/tmp/target")]),
            ("path_traversal", base + [("MIXER_B2_B2S3U/../escape.txt", "file", "x\n")]),
        ]
        for label, mems in cases:
            tgz = td / f"{label}.tar.gz"
            make_tar_gz(tgz, mems)
            rd = td / f"run_{label}"
            rd.mkdir()
            try:
                _, _, oth = mbr.stage_archive(tgz, rd, "B2S3U", e, p, mbr.sha_file(tgz))
                staged = sorted(x.relative_to(rd).as_posix() for x in rd.rglob("*") if x.is_file())
                assert label == "pre_resume_ignored" and oth["pre_resume_dumps"] == 1
                print(f"  {label}: OK pre_resume_dumps={oth['pre_resume_dumps']} staged_count={len(staged)}")
            except mbr.Refuse as exc:
                assert label != "pre_resume_ignored"
                print(f"  {label}: REFUSED code={exc.code}")


def v3_rlc1_realistic_and_p2_02():
    print("[V3] RLC-1 realistic LIGGGHTS 3.8 log + MXB2-READ-P2-02 counterexamples")
    ref_u = prep.prepare_case("PRECAL_R1_B2_U")
    real_deck = ref_u["deck"]
    real_deck_txt = real_deck.decode("utf-8")
    real_facts = obs._deck_log_facts(real_deck)
    real_in_res_txt, _ = mmr.transform(real_deck_txt, "restart/a.bin", 7000000)
    real_in_res = real_in_res_txt.encode("utf-8")
    runs = [1, 560606, 560606, 6595382]
    rs_rec = {"checkpoint_step": 7000000, "checkpoint_file": "restart/a.bin"}

    def make_orig(partial_tail="", cut_last=6830000):
        lines = [
            "LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, compiled 2026-03-26-14:37:06 by builder, "
            "git commit 3d5c00f20519e6bb6eb6756f51f1ad36564e649d)",
        ]
        lines += [ln for ln in real_deck_txt.splitlines() if ln.lstrip().startswith("#")]
        lines += [
            "Setting up run at Wed Dec  3 20:15:55 2026",
            "    Step    Atoms         KinEng            rke         Volume ",
            "       0        0              0              0   2.423966e-05 ",
            "INFO: Particle insertion insA: inserted 842 particle templates (mass 2.419352e-03) at step 1",
            " - a total of 842 particle templates (mass 2.419352e-03) inserted so far.",
            "       1      842   4.838704e-05              0   2.423966e-05 ",
            "Loop time of 0.0512 on 20 procs for 1 steps with 842 atoms, finish time Wed Dec  3 20:15:56 2026",
            "    Step    Atoms         KinEng            rke         Volume ",
            "       1      842   4.838704e-05              0   2.423966e-05 ",
            "  560607      842   1.100000e-09   1.000000e-10   2.423966e-05 ",
            "Loop time of 120.5 on 20 procs for 560606 steps with 842 atoms, finish time Wed Dec  3 20:17:56 2026",
            "    Step    Atoms         KinEng            rke         Volume ",
            "  560607      842   1.100000e-09   1.000000e-10   2.423966e-05 ",
            "INFO: Particle insertion insB: inserted 99158 particle templates (mass 2.952910e-04) at step 560608",
            " - a total of 99158 particle templates (mass 2.952910e-04) inserted so far.",
            "  565000   100000   5.000000e-06   1.000000e-07   2.423966e-05 ",
            " 1121213   100000   1.000000e-08   1.000000e-09   2.423966e-05 ",
            "Loop time of 2500.1 on 20 procs for 560606 steps with 100000 atoms, finish time Wed Dec  3 20:59:36 2026",
            "    Step    Atoms         KinEng            rke         Volume ",
            " 1121213   100000   1.000000e-08   1.000000e-09   2.423966e-05 ",
        ]
        if cut_last > 1121213:
            lines.append(f" {cut_last:>7d}   100000   2.000000e-06   3.000000e-07   2.423966e-05 ")
        return ("\n".join(lines) + "\n" + partial_tail).encode("utf-8")

    def make_res(in_table_extra=None, procs=20, post_loop_extra=None, skip_mid=False):
        lines = [
            "LIGGGHTS (Version LIGGGHTS-PUBLIC 3.8.0, compiled 2026-03-26-14:37:06 by builder, "
            "git commit 3d5c00f20519e6bb6eb6756f51f1ad36564e649d)",
        ]
        lines += [ln for ln in real_in_res_txt.splitlines() if ln.lstrip().startswith("#")]
        lines += [
            "read_restart    restart/a.bin",
            "  orthogonal box = (-0.0144707 -0.0144707 -0.0144707) to (0.0144707 0.0144707 0.0144707)",
            "  2 by 5 by 2 MPI processor grid",
            "  100000 atoms",
            "variable        resume_step equal step",
            'print           "RESUME_STEP ${resume_step}"',
            "RESUME_STEP 7000000",
            "INFO: mesh file (Drum.stl) is required, but data will be taken from restart file (../fix_mesh.cpp:429)",
            "WARNING: Mesh for fix mesh/surface has been scaled, moved, or rotated.",
            "Resetting global state of Fix mvD Style move/mesh from restart file info",
            "Setting up run at Tue Dec  8 16:24:06 2026",
            "    Step    Atoms         KinEng            rke         Volume ",
            " 7000000   100000   2.000000e-06   3.100000e-07   2.423966e-05 ",
        ]
        if not skip_mid:
            lines.append(" 7005000   100000   2.100000e-06   3.100000e-07   2.423966e-05 ")
        if in_table_extra:
            lines.extend(in_table_extra)
        lines += [
            " 7716595   100000   2.200000e-06   3.200000e-07   2.423966e-05 ",
            f"Loop time of 17320.1 on {procs} procs for 716595 steps with 100000 atoms, finish time Tue Dec  8 21:12:54 2026",
            "Total wall time: 4:48:48",
        ]
        if post_loop_extra:
            lines.extend(post_loop_extra)
        return ("\n".join(lines) + "\n").encode("utf-8")

    zero_ced_ir = re.sub(
        r"(fix\s+\S+\s+all\s+property/global\s+cohesionEnergyDensity\s+peratomtypepair\s+4\s+)([^\n]+)",
        r"\g<1>" + " ".join(["0"] * 16),
        real_in_res_txt,
    ).encode("utf-8")

    cases = [
        ("realistic_3.8_partial_thermo", make_orig(partial_tail=" 6835000   100000   1.2e-"), make_res(), real_in_res),
        ("P2-02_partial_ERROR_no_nl", make_orig(partial_tail="ERROR: Lost atoms: original 100000 current 99990"), make_res(), real_in_res),
        ("P2-02_partial_Loop_no_nl", make_orig(partial_tail="Loop time of 1.0 on 20 procs for 6595382 steps with 100000 atoms, finish time Tue Dec  8 12:00:00 2026"), make_res(), real_in_res),
        ("P2-02_partial_10KB_garbage", make_orig(partial_tail="GARBAGE_" * 1250), make_res(), real_in_res),
        ("partial_truncated_utf8", make_orig() + b"\xe2\x80", make_res(), real_in_res),
        ("P2-02_cut_only_setup_row", make_orig(cut_last=1121213), make_res(), real_in_res),
        ("warning_inside_resume_table", make_orig(), make_res(in_table_extra=["WARNING: Dangerous build (../neighbor.cpp:100)"]), real_in_res),
        ("P2-02_resume_procs_1", make_orig(), make_res(procs=1), real_in_res),
        ("P2-02_resume_skips_mid_rows", make_orig(), make_res(skip_mid=True), real_in_res),
        ("post_loop_ERROR_with_nl", make_orig(), make_res(post_loop_extra=["ERROR: cleanup failed"]), real_in_res),
        ("P2-02_standalone_zero_CED_ir", make_orig(), make_res(), zero_ced_ir),
    ]
    for name, o, rl, ir in cases:
        try:
            out = mbr.rlc1_contract(obs, o, runs, real_facts, rl, ir, rs_rec)
            print(f"  {name:30s}: ACCEPTED partial={out['original_partial_last_line_chars']} cut_last={out['original_cut_last_step']} r_procs={out['resume_loop_procs']} r_rows={out['resume_rows']}")
        except Exception as exc:
            print(f"  {name:30s}: REFUSED  {type(exc).__name__}({getattr(exc, 'code', '-')})")


def v4_pairing_and_screen_and_queue():
    print("[V4] Pairing single-field diffs, screen blinding, queue_facts, and MXB2-READ-P3-02")
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        arm = "B2S3U"
        e = mbr.EMBEDDED["arms"][arm]
        ctx = td / arm
        p = ctx / e["pointer"]
        p.parent.mkdir(parents=True)
        full_rec = dict(e["record"], directory=e["directory"], archive_hashes=dict(e["archives"]))
        refused_all = True
        for field, fn in [
            ("ratio", lambda r: r.__setitem__("ratio", 1.0)),
            ("seed", lambda r: r.__setitem__("seed", 15485863)),
            ("job_end_unix", lambda r: r.__setitem__("job_end_unix", r["job_end_unix"] + 0.001)),
            ("resume.checkpoint_step", lambda r: r["resume"].__setitem__("checkpoint_step", 6800000)),
            ("archive_hashes.full", lambda r: r["archive_hashes"].__setitem__("b2_full_result.tar.gz", "0" * 64)),
        ]:
            r2 = copy.deepcopy(full_rec)
            fn(r2)
            p.write_text(json.dumps(r2), encoding="utf-8")
            try:
                mbr.verify_pointer(mbr.EMBEDDED, arm, ctx)
                refused_all = False
            except mbr.Stop as exc:
                assert exc.code == "record"
        assert refused_all
        print("  single_field_pointer_diffs_refused=5/5")

        run = td / "run_blind"
        (run / "out" / "arms").mkdir(parents=True)
        arm_jsons = {}
        for a in mbr.ORDER:
            ea = mbr.EMBEDDED["arms"][a]
            arm_jsons[a] = dict(
                schema="mixer_b2_readout_arm/1",
                label="DEVELOPMENT_DATA_ONLY",
                arm=a,
                case="MIXER_B2_" + a,
                role=ea["role"],
                seed=ea["seed"],
                ratio=ea["ratio"],
                kind=ea["kind"],
                status="TECH",
                code="process",
                reasons=["RuntimeError: leaked 0.4321 se_frac_in_clusters se_attached_any_frac"],
            )
        ro = mbr.aggregate(mbr.EMBEDDED, arm_jsons, {"b2s3c": "na", "resumed_log": "rlc1", "count_rule": "observer"})
        (run / "out" / "readout.json").write_text(mbr.dumps(ro), encoding="utf-8")
        (run / "out" / "SHA256SUMS").write_text("0" * 64 + "  readout.json\n", encoding="ascii")
        screen_text = "\n".join(mbr.screen_lines(run))
        assert not re.search(r"\b\d+\.\d+\b", screen_text)
        assert not any(k in screen_text for k in ("se_frac_in_clusters", "se_attached_any_frac", "0.4321", "RuntimeError"))
        src = (BLOCK_DIR / "mixer_b2_readout.py").read_text(encoding="utf-8")
        say_calls = [ln.strip() for ln in src.splitlines() if re.search(r"\bsay\s*\(", ln) and not ln.strip().startswith("def ")]
        print(f"  screen_blinding_clean=True say_call_sites={len(say_calls)}")

        rows = [
            {"id": "1", "name": "other", "state": "RUNNING", "cpus": 20, "qos": "cpu-60", "partition": "cpu"},
            {"id": "2", "name": "gpu1", "state": "RUNNING", "cpus": 16, "qos": "gpu", "partition": "gpu"},
            {"id": "3", "name": "blank", "state": "PENDING", "cpus": 4, "qos": "", "partition": "cpu"},
            {"id": "4", "name": "done", "state": "COMPLETED", "cpus": 20, "qos": "cpu-60", "partition": "cpu"},
            {"id": "5", "name": "rev", "state": "REVOKED", "cpus": 10, "qos": "cpu-60", "partition": "cpu"},
        ]
        same, used = mbr.queue_facts(rows)
        assert len(same) == 0 and used == 34
        print(f"  queue_facts_same={len(same)} used={used}")

        d1 = td / "20261209-010000_1"
        d1.mkdir()
        hit_fe = False
        try:
            d1.mkdir()
        except FileExistsError:
            hit_fe = True
        assert hit_fe
        print(f"  P3-02_same_second_mkdir_FileExistsError={hit_fe}")


def v5_b2s3c_and_counts():
    print("[V5] B2S3C eligibility matrix and --count-rule Binomial analysis")
    for arm, rule, prm, disp, want_ok, want_why in [
        ("B2S3C", "ga", True, "TECH_MISSING", False, "w9_recovery_only_rule_ga"),
        ("B2S3C", "na", True, "TECH_MISSING", True, "yes"),
        ("B2S3C", "na", False, "TECH_MISSING", False, "post_runtime_not_matched"),
        ("B2S2U", "na", True, "TECH_MISSING", False, "w9_recovery_only"),
    ]:
        pr = copy.deepcopy(mbr.EMBEDDED)
        rec = pr["arms"][arm]["record"]
        rec["w9"] = "RECOVERY_ONLY"
        rec["post_runtime_matches"] = prm
        rec["disposition"] = disp
        rec["return_ready"] = False
        ok, why = mbr.eligibility(
            pr,
            arm,
            {"status": "OK", "counts": {"equal_registered": True}},
            {"b2s3c": rule, "resumed_log": "rlc1", "count_rule": "observer"},
        )
        assert ok == want_ok and why == want_why
        print(f"  arm={arm} rule={rule} prm={prm} -> ok={ok} why={why}")

    p_amp = (0.70 / (2.25 ** 3)) / (0.70 / (2.25 ** 3) + 0.30)
    n_am = 842
    p134 = float(stats.binom.pmf(134, n_am, p_amp))
    p143 = float(stats.binom.pmf(143, n_am, p_amp))
    print(
        f"  p_num_AM_P={p_amp:.6f} E_AM_P={n_am * p_amp:.2f} SD={math.sqrt(n_am * p_amp * (1 - p_amp)):.2f} "
        f"P_eq_134={p134:.5f} P_3seeds_eq_134={p134 ** 3:.3e} P_eq_143={p143:.5f}"
    )


def v6_arithmetic_and_p3_01():
    print("[V6] Arithmetic, exhaustive count_of, exact t, prereg line 40, and MXB2-READ-P3-01")
    fails = 0
    tested = 0
    for n in range(99148, 99159):
        for c in range(0, n + 1):
            val = float(c) / n
            rec = int(round(val * n))
            tested += 1
            if rec != c or (rec / n) != val:
                fails += 1
    assert fails == 0
    print(f"  count_of_exhaustive_pairs={tested} fails={fails}")

    t_closed = math.sqrt(722 / 39)
    t_scipy = float(stats.t.ppf(0.975, df=2))
    print(
        f"  t_closed={t_closed:.17g} t_scipy={t_scipy:.17g} "
        f"t_exact_err={abs(mbr.T_EXACT - t_closed):.3e} t_reg_err={abs(mbr.T_REGISTERED - t_closed):.3e}"
    )

    def mk_arm(arm, n_se, clu_c, att_c):
        e = mbr.EMBEDDED["arms"][arm]
        rows = [
            [32976 * k, clu_c, att_c, max(0, clu_c - 1), min(n_se, clu_c + 1), max(0, att_c - 1), min(n_se, att_c + 1)]
            for k in range(134, 234)
        ]
        return dict(
            status="OK",
            code=None,
            arm=arm,
            role=e["role"],
            seed=e["seed"],
            kind=e["kind"],
            counts={"observed": {"AM_P": 134, "AM_S": 708, "SE": n_se}, "equal_registered": n_se == 99158},
            id_type_radius_sha256="a" * 64,
            frame_counts={"denominator_se": n_se, "rows": rows},
            observer={"module_sha256": dict(mbr.EMBEDDED["observer"])},
        )

    ajs = {}
    for fam in mbr.FAMILIES:
        ajs[fam + "U"] = mk_arm(fam + "U", 99158, 50000, 10000)
        ajs[fam + "C"] = mk_arm(fam + "C", 99157, 40000, 20000)
    agg0 = mbr.aggregate(mbr.EMBEDDED, ajs, {"b2s3c": "na", "resumed_log": "rlc1", "count_rule": "observer"})
    want_clu = Fraction(40000, 99157) - Fraction(50000, 99158)
    assert agg0["pairs"]["B2S2"]["metrics"]["se_frac_in_clusters"]["exact_fraction_delta"] == str(want_clu)
    assert agg0["aggregate"]["metrics"]["se_frac_in_clusters"]["seed_sd_pp"] == 0.0
    assert agg0["aggregate"]["both_practical_directions"] is True
    print(f"  sd0_and_nu_ne_nc_exact_delta={want_clu} both_practical=True")

    assert mbr.category("se_frac_in_clusters", -3.0, -2.0) == "practical"
    assert mbr.category("se_frac_in_clusters", -3.0, -1.999999) == "direction_only"
    assert mbr.category("se_frac_in_clusters", -2.0, 0.0) == "includes_zero"
    assert mbr.category("se_frac_in_clusters", 0.000001, 2.0) == "opposite"
    assert mbr.category("se_attached_any_frac", 2.0, 3.0) == "practical"
    assert mbr.category("se_attached_any_frac", 1.999999, 3.0) == "direction_only"
    assert mbr.category("se_attached_any_frac", 0.0, 2.0) == "includes_zero"
    assert mbr.category("se_attached_any_frac", -2.0, -0.000001) == "opposite"
    print("  category_boundaries_8of8=PASS")

    ajs_p3 = {}
    for fam in mbr.FAMILIES:
        ajs_p3[fam + "U"] = mk_arm(fam + "U", 100000, 50000, 10000)
        ajs_p3[fam + "C"] = mk_arm(fam + "C", 100000, 52000, 10000)
    agg_p3 = mbr.aggregate(mbr.EMBEDDED, ajs_p3, {"b2s3c": "na", "resumed_log": "rlc1", "count_rule": "observer"})
    clu_m = agg_p3["aggregate"]["metrics"]["se_frac_in_clusters"]
    att_m = agg_p3["aggregate"]["metrics"]["se_attached_any_frac"]
    assert clu_m["category"] == "opposite" and clu_m["boundary_within_1e9"] is True
    assert att_m["category"] == "includes_zero" and att_m["ci95_pp"] == [0.0, 0.0] and att_m["boundary_within_1e9"] is False
    print(
        f"  P3-01_repro: clu_opposite_ci={clu_m['ci95_pp']} boundary_flag={clu_m['boundary_within_1e9']} | "
        f"att_zero_ci={att_m['ci95_pp']} boundary_flag={att_m['boundary_within_1e9']}"
    )

    pr_raw = (REPO / "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md").read_bytes()
    pr_sha = sha_bytes(pr_raw)
    r_chk = subprocess.run(
        [sys.executable, str(REPO / "docs/reviews/mixer_b2_multiseed_20261202/redecode_prereg.py"), "--check"],
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"  prereg_sha256={pr_sha} redecode_check={r_chk.stdout.strip()}")


def v7_hygiene_p2_03_and_block():
    print("[V7] Hygiene gate MXB2-READ-P2-03, block.txt invariants, and committed receipts")
    synth_user = "synth_acct_demo"
    synth_home = "/opt/synth_root/" + synth_user
    old_homes = list(mbr.HOMES)
    try:
        mbr.HOMES[:] = [synth_home]
        msg_user_only = f"squeue failed for user {synth_user} under /scratch/{synth_user}/job"
        scrubbed = mbr.scrub(msg_user_only, ["/tmp/stage_demo"])
        assert synth_user in scrubbed
        with tempfile.TemporaryDirectory() as td_s:
            td = Path(td_s)
            p1 = td / "user_only.json"
            mbr.put_x(p1, {"reasons": [msg_user_only]})
            wrote_user = synth_user in p1.read_text(encoding="utf-8")
            p2 = td / "home_path.json"
            blocked_home = False
            try:
                mbr.put_x(p2, {"reasons": [synth_home + "/work"]})
            except mbr.Stop as exc:
                blocked_home = exc.code == "hygiene"
            assert wrote_user and blocked_home
            print(f"  P2-03_repro: put_x_wrote_standalone_USER={wrote_user} put_x_blocked_HOME={blocked_home}")
    finally:
        mbr.HOMES[:] = old_homes

    b_raw = (BLOCK_DIR / "block.txt").read_bytes()
    b_txt = b_raw.decode("utf-8")
    assert b_txt.split("\n", 1)[0] == "set +H"
    assert b_raw.count(b"\r") == 0 and b_txt.count("!") == 0 and b_txt.count("\t") == 0
    b_md5 = hashlib.md5(b_raw).hexdigest()
    r_mb = subprocess.run(
        [sys.executable, str(BLOCK_DIR / "make_block.py"), "--check"],
        capture_output=True,
        text=True,
        check=True,
    )
    print(
        f"  block_lines={len(b_txt.splitlines())} block_bytes={len(b_raw)} "
        f"block_md5={b_md5} make_block_check={r_mb.stdout.strip().split()[2]}"
    )

    for arm in ("B2S3U", "B2S4U", "B2S4C"):
        ret = json.loads((REPO / "docs/data/mixer_b2_resume_return_20261208" / arm / "return.json").read_bytes())
        emb = mbr.EMBEDDED["arms"][arm]
        assert emb["directory"] == ret["directory"]
        assert emb["archives"] == ret["archive_hashes"]
        assert emb["record"] == {k: v for k, v in ret.items() if k not in ("directory", "archive_hashes")}
    print("  embedded_vs_committed_resume_receipts=3/3_MATCH")


def main():
    v1_observer_and_qualifier()
    v2_stage_archive_isolation()
    v3_rlc1_realistic_and_p2_02()
    v4_pairing_and_screen_and_queue()
    v5_b2s3c_and_counts()
    v6_arithmetic_and_p3_01()
    v7_hygiene_p2_03_and_block()
    print("VERIFY_MXB2_READOUT_ALL_PASS")


if __name__ == "__main__":
    main()
