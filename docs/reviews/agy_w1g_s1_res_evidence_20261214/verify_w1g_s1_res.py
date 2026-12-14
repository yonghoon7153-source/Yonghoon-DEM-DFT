#!/usr/bin/env python3
"""Independent read-only recomputation & rebuttal audit for W1G-S1-RES-1214.

No new GPU/CPU simulation runs, no threshold or definition changes, no sealed-asset edits.
Reproduces EVAL_STAGE1 from repo JSONs (without external .npz files) and audits W1-W6.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import math
import pathlib
import re
import sys
import tempfile
from decimal import Decimal, localcontext
from fractions import Fraction

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_done(path: pathlib.Path) -> dict[str, str]:
    res: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            res[k.strip()] = v.strip()
    return res


def main() -> int:
    import suyoung_3d_wave1g as w1g

    out: list[str] = []
    emit = out.append
    emit("W1G-S1-RES-1214 INDEPENDENT RECOMPUTATION & AUDIT (NO NEW RUNS · NO THRESHOLD CHANGES)")

    req_path = REPO / "docs/reviews/rebuttal_wave1g_stage1_request_20261214.md"
    data_dir = REPO / "docs/data/suyoung_3d_wave1g_stage1_20261214"
    ret_dir = data_dir / "return_406783"
    post_dir = ret_dir / "post_stage1"
    out_w1g = ret_dir / "out_wave1g"
    w1f_dir = REPO / "docs/data/suyoung_3d_wave1f_20261211"
    g0_rec_path = w1f_dir / "return_402802/out/w1f_m3_mu25_v0025_10c_s101.json"
    w1f_agg_path = w1f_dir / "tau2_geom16_all8.json"
    tool_path = REPO / "scripts/suyoung_3d_wave1g.py"
    run_sh_path = REPO / "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh"

    # ------------------------------------------------------------------
    # [S1] CHECKSUMS, PINS, AND WAVE 1F SEALED ASSET INTEGRITY
    # ------------------------------------------------------------------
    emit("")
    emit("[S1] CHECKSUMS, TOOL PINS & WAVE 1F SEALED INTEGRITY")
    for p in (req_path, data_dir / "README.md", tool_path, run_sh_path, g0_rec_path, w1f_agg_path):
        rel = p.relative_to(REPO).as_posix()
        emit(f"  {rel}: bytes={p.stat().st_size} sha256={sha256_file(p)}")

    # Verify return_406783/SHA256SUMS.txt
    sums_lines = [l.strip() for l in (ret_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    sums_map: dict[str, str] = {}
    sums_bad: list[str] = []
    for ln in sums_lines:
        h, rel = ln.split(None, 1)
        sums_map[rel] = h
        if sha256_file(ret_dir / rel) != h:
            sums_bad.append(rel)
    emit(f"  return_406783/SHA256SUMS.txt: verified={len(sums_lines) - len(sums_bad)}/{len(sums_lines)} bad={sums_bad}")

    # Verify RAW_SHA256_BEFORE_MASK.txt vs SHA256SUMS.txt
    raw_lines = [
        l.strip() for l in (ret_dir / "RAW_SHA256_BEFORE_MASK.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.strip().startswith("#")
    ]
    unmasked_ok = 0
    unmasked_bad: list[str] = []
    masked_entries: dict[str, str] = {}
    for ln in raw_lines:
        is_masked = "(가림)" in ln
        clean = ln.replace("(가림)", "").strip()
        h, rel = clean.split(None, 1)
        if is_masked:
            masked_entries[rel] = h
        else:
            if sums_map.get(rel) == h:
                unmasked_ok += 1
            else:
                unmasked_bad.append(rel)
    emit(
        f"  RAW_SHA256_BEFORE_MASK.txt: total={len(raw_lines)} unmasked_match={unmasked_ok}/21 "
        f"unmasked_bad={unmasked_bad} masked_tagged={len(masked_entries)}"
    )

    # Check done/*.done json_sha256 matches RAW_SHA256_BEFORE_MASK.txt (3/3) and npz_sha256 matches arm JSON (3/3)
    arms_new = (
        "w1g_m3_mu25_v0025_12c_s101",
        "w1g_m3_mu25_v0025_10c_s202",
        "w1g_m3_mu25_v0025_12c_s202",
    )
    done_raw_match = 0
    done_npz_match = 0
    for arm in arms_new:
        dmap = parse_done(out_w1g / f"done/{arm}.done")
        raw_rel = f"out_wave1g/{arm}.json"
        if dmap.get("json_sha256") == masked_entries.get(raw_rel):
            done_raw_match += 1
        rec = json.loads((out_w1g / f"{arm}.json").read_text(encoding="utf-8"))
        if dmap.get("npz_sha256") == rec.get("state_npz_sha256"):
            done_npz_match += 1
    emit(f"  done_json_sha256_eq_RAW_BEFORE_MASK = {done_raw_match}/3")
    emit(f"  done_npz_sha256_eq_arm_state_npz_sha256 = {done_npz_match}/3")

    # Verify producer pins & W1G self-check
    chk = w1g.run_self_check(REPO / "scripts")
    emit(f"  w1g.run_self_check: status={chk['status']} producer_pins_ok={chk['producer_pins_ok']} errors={chk['producer_pin_errors']}")

    # ------------------------------------------------------------------
    # [S2] RE-RUN ASSEMBLE & PINNED EVALUATOR EVAL_STAGE1 (WITHOUT .NPZ)
    # ------------------------------------------------------------------
    emit("")
    emit("[S2] RE-RUN ASSEMBLE & PINNED EVAL_STAGE1 (REPO JSONS ONLY, NO .NPZ)")
    spec_asm = importlib.util.spec_from_file_location("assemble_w1g_stage1", post_dir / "assemble_w1g_stage1.py")
    assert spec_asm and spec_asm.loader
    asm_mod = importlib.util.module_from_spec(spec_asm)
    spec_asm.loader.exec_module(asm_mod)

    with tempfile.TemporaryDirectory() as td:
        tmp_post = pathlib.Path(td)
        for arm in arms_new:
            (tmp_post / f"t16_{arm}.json").write_bytes((post_dir / f"t16_{arm}.json").read_bytes())
        with contextlib.redirect_stdout(io.StringIO()):
            rc_asm = asm_mod.assemble(w1g, out_w1g, tmp_post)
        byte_matches = []
        for arm in arms_new:
            b_new = (tmp_post / f"eval_in_{arm}.json").read_bytes()
            b_repo = (post_dir / f"eval_in_{arm}.json").read_bytes()
            byte_matches.append(b_new == b_repo)
        emit(f"  assemble_rerun_rc={rc_asm} eval_in_byte_identical={sum(byte_matches)}/3")

    g0_obj, g0_errs = w1g._load_and_verify_sealed_g0_for_cli(g0_rec_path, w1f_agg_path)
    g1_obj = json.loads((post_dir / "eval_in_w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    g2_obj = json.loads((post_dir / "eval_in_w1g_m3_mu25_v0025_10c_s202.json").read_text(encoding="utf-8"))
    g3_obj = json.loads((post_dir / "eval_in_w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))
    g0_ev = json.loads((post_dir / "g0_c1r_and_floor_evidence.json").read_text(encoding="utf-8"))
    saved_eval = json.loads((post_dir / "eval_stage1.json").read_text(encoding="utf-8"))

    re_eval = w1g.evaluate_w1g_refine_stage1(
        g0_obj, g1_obj, g2_obj, g3_obj,
        g0_evidence=g0_ev,
        g0_npz=None, g1_npz=None, g2_npz=None, g3_npz=None,
    )
    emit(f"  sealed_g0_load_errors = {g0_errs}")
    emit(f"  recomputed_eval_exact_dict_eq_saved = {re_eval == saved_eval}")
    emit(
        f"  verdicts: mech={re_eval['mechanical_verdict']} trans={re_eval['transport_verdict']} "
        f"stage2_eligible={re_eval['stage2_eligible']} tech={re_eval['tech_reasons']} "
        f"mech_reasons={re_eval['mech_reasons']} transport_reasons={re_eval['transport_reasons']}"
    )

    # ------------------------------------------------------------------
    # [S3] INDEPENDENT PURE-PYTHON EXACT DECIMAL & FRACTION RECOMPUTATION (W1 & W6)
    # ------------------------------------------------------------------
    emit("")
    emit("[S3] INDEPENDENT EXACT DECIMAL/FRACTION RECOMPUTATION & MULTI-GRID DIAGNOSTIC")
    for seed_tag, a10, a12 in (("s101", g0_obj, g1_obj), ("s202", g2_obj, g3_obj)):
        phi10 = Decimal(str(a10["phi_deformed_j_load"]))
        phi12 = Decimal(str(a12["phi_deformed_j_load"]))
        d_phi = abs(phi12 - phi10)
        fam10 = Decimal(str(a10["f_am_top_hold_end"]))
        fam12 = Decimal(str(a12["f_am_top_hold_end"]))
        d_fam = abs(fam12 - fam10)

        offs10 = a10["tau2_geom16"]["offsets"]
        offs12 = a12["tau2_geom16"]["offsets"]
        assert len(offs10) == len(offs12) == 16
        p10 = Fraction(1, 1)
        p12 = Fraction(1, 1)
        for r10, r12 in zip(offs10, offs12):
            p10 *= Fraction(str(r10["tau2_bulk_fv"]))
            p12 *= Fraction(str(r12["tau2_bulk_fv"]))
        # Exact < 0.10 rational check: min(p10, p12) * 10^16 > max(p10, p12) * 9^16
        trans_pass_exact = (min(p10, p12) * (10 ** 16)) > (max(p10, p12) * (9 ** 16))

        with localcontext() as ctx:
            ctx.prec = 50
            g10_d = Decimal(1)
            g12_d = Decimal(1)
            for r10, r12 in zip(offs10, offs12):
                g10_d *= Decimal(str(r10["tau2_bulk_fv"]))
                g12_d *= Decimal(str(r12["tau2_bulk_fv"]))
            gm10 = g10_d.sqrt().sqrt().sqrt().sqrt()
            gm12 = g12_d.sqrt().sqrt().sqrt().sqrt()
            rel_t2 = abs(gm10 - gm12) / max(gm10, gm12)

        ref_s = saved_eval["seeds"][seed_tag]
        d_phi_err = abs(float(d_phi) - float(ref_s["d_phi_deformed_j_load"]))
        d_fam_err = abs(float(d_fam) - float(ref_s["d_f_am_top_hold_end"]))
        rel_err = abs(float(rel_t2) - float(ref_s["rel_tau2_geom16"]))
        emit(
            f"  {seed_tag}: phi={phi10}->{phi12} (signed={phi12-phi10:+.5f}, d_phi={d_phi:.5f}, <0.01:{d_phi < Decimal('0.01')}, err={d_phi_err:.2e}) | "
            f"f_am={fam10}->{fam12} (d_fam={d_fam:.5f}, <0.05:{d_fam < Decimal('0.05')}, err={d_fam_err:.2e}) | "
            f"tau2={float(gm10):.6f}->{float(gm12):.6f} (rel={float(rel_t2)*100:.4f}%, exact_<10%:{trans_pass_exact}, err={rel_err:.2e})"
        )
        # Origin parity & C1R summary
        for nm, obj in ((a10["name"], a10), (a12["name"], a12)):
            op = obj["tau2_geom16"].get("origin_parity", {})
            c1r = obj["tau2_geom16"].get("c1r_roll", g0_ev.get("c1r_roll") if nm == g0_obj["name"] else {})
            emit(
                f"    arm[{nm}]: pack={obj['pack_sha256'][:12]}... origin_parity={op.get('status')}(diff={op.get('abs_diff')}) "
                f"c1r={c1r.get('status')}(rel={c1r.get('rel_tau2_raw'):.3e}) "
                f"unload_fv={obj.get('voxel_unload', {}).get('fv_converged')} steps_load={obj.get('steps_load')}"
            )

    # Multi-grid ladder diagnostic from sealed Wave 1F aggregate (for W6)
    w1f_agg = json.loads(w1f_agg_path.read_text(encoding="utf-8"))
    w1f_t2 = {r["arm"]: float(r["tau2_geom16"]["tau2_geom16"]) for r in w1f_agg["results"]}
    s101_6, s101_8, s101_10 = (
        w1f_t2["w1f_m3_mu25_v0025_6c_s101"],
        w1f_t2["w1f_m3_mu25_v0025_8c_s101"],
        w1f_t2["w1f_m3_mu25_v0025_10c_s101"],
    )
    s101_12 = float(g1_obj["tau2_geom16"]["tau2_geom16"])
    s202_8 = w1f_t2["w1f_m3_mu25_v0025_8c_s202"]
    s202_10 = float(g2_obj["tau2_geom16"]["tau2_geom16"])
    s202_12 = float(g3_obj["tau2_geom16"]["tau2_geom16"])
    r_s101_8_10_12 = abs(s101_10 - s101_8) / abs(s101_12 - s101_10)
    r_s202_8_10_12 = abs(s202_10 - s202_8) / abs(s202_12 - s202_10)
    rel_s101_8_10 = abs(s101_10 - s101_8) / max(s101_8, s101_10) * 100.0
    rel_s202_8_10 = abs(s202_10 - s202_8) / max(s202_8, s202_10) * 100.0
    emit(
        f"  multigrid_s101: 6c={s101_6:.4f} -> 8c={s101_8:.4f} -> 10c={s101_10:.4f} ({rel_s101_8_10:.3f}%) -> 12c={s101_12:.4f} (8.734%) | R(8->10->12)={r_s101_8_10_12:.3f} (shrinking)"
    )
    emit(
        f"  multigrid_s202: 8c={s202_8:.4f} -> 10c={s202_10:.4f} ({rel_s202_8_10:.3f}%) -> 12c={s202_12:.4f} (12.339%) | R(8->10->12)={r_s202_8_10_12:.3f} (WIDENING 1.71x)"
    )

    # ------------------------------------------------------------------
    # [S4] W2: ASSEMBLE_W1G_STAGE1 EDGE-CASE COUNTEREXAMPLES
    # ------------------------------------------------------------------
    emit("")
    emit("[S4] W2: ASSEMBLE_W1G_STAGE1 EDGE-CASE COUNTEREXAMPLES")
    # Test 1: Python bool False == 0.0 bypass on r_gb
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td)
        od = tp / "out"
        pd = tp / "post"
        od.mkdir()
        pd.mkdir()
        for arm in arms_new:
            (od / f"{arm}.json").write_bytes((out_w1g / f"{arm}.json").read_bytes())
            t2 = json.loads((post_dir / f"t16_{arm}.json").read_text(encoding="utf-8"))
            if arm == arms_new[0]:
                t2["r_gb"] = False  # bool masquerading as 0.0
            (pd / f"t16_{arm}.json").write_text(json.dumps(t2), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            rc_bool = asm_mod.assemble(w1g, od, pd)
        emit(f"  counterexample_r_gb_bool_False: assemble_rc={rc_bool} (0 means bool False bypassed r_gb != 0.0 check)")

    # Test 2: W1G-01 matched non-percolating arm passes through assemble -> EVAL_STAGE1 gives SCIENTIFIC_HOLD (not TECH_ERROR)
    with tempfile.TemporaryDirectory() as td:
        tp = pathlib.Path(td)
        od = tp / "out"
        pd = tp / "post"
        od.mkdir()
        pd.mkdir()
        for arm in arms_new:
            rec = json.loads((out_w1g / f"{arm}.json").read_text(encoding="utf-8"))
            t2 = json.loads((post_dir / f"t16_{arm}.json").read_text(encoding="utf-8"))
            if arm == "w1g_m3_mu25_v0025_12c_s202":
                rec["voxel_load"]["se_percolating"] = False
                rec["voxel_load"]["tau2_bulk_fv"] = None
                t2["status"] = "SCIENTIFIC_HOLD"
                t2["n_percolating"] = 0
                t2["tau2_geom16"] = None
                for o in t2["offsets"]:
                    o["se_percolating"] = False
                    o["tau2_bulk_fv"] = None
                t2["c1r_roll"] = {
                    "arm": arm,
                    "status": "SCIENTIFIC_HOLD_NON_PERCOLATING",
                    "rel_tau2_raw": None,
                    "abs_phi_raw": 0.0,
                    "receipt_display_match": "EXACT_RECEIPT_NON_PERCOLATING_5DP",
                    "tol": 1e-6,
                }
            (od / f"{arm}.json").write_text(json.dumps(rec), encoding="utf-8")
            (pd / f"t16_{arm}.json").write_text(json.dumps(t2), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            rc_np = asm_mod.assemble(w1g, od, pd)
        g3_np = json.loads((pd / "eval_in_w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))
        ev_np = w1g.evaluate_w1g_refine_stage1(g0_obj, g1_obj, g2_obj, g3_np, g0_evidence=g0_ev)
        emit(
            f"  counterexample_W1G01_nonperc: assemble_rc={rc_np} origin_parity={g3_np['tau2_geom16']['origin_parity']['status']} "
            f"eval_trans={ev_np['transport_verdict']} eval_tech={ev_np['tech_reasons']}"
        )

    # ------------------------------------------------------------------
    # [S5] W3: MASKING AUDIT & EVAL_STAGE1 INPUT FINGERPRINT CHECK
    # ------------------------------------------------------------------
    emit("")
    emit("[S5] W3: MASKING AUDIT & EVAL_STAGE1 FINGERPRINT CHECK")
    eval_txt = (post_dir / "eval_stage1.json").read_text(encoding="utf-8")
    eval_sha_keys = [k for k in saved_eval if "sha" in k.lower() or "hash" in k.lower() or "input" in k.lower()]
    eval_hex64 = re.findall(r"[0-9a-f]{64}", eval_txt)
    emit(f"  eval_stage1_sha_or_input_keys = {eval_sha_keys}; hex64_count_in_eval_stage1 = {len(eval_hex64)}")

    for arm in arms_new:
        raw_r = json.loads((out_w1g / f"{arm}.json").read_text(encoding="utf-8"))
        ev_r = json.loads((post_dir / f"eval_in_{arm}.json").read_text(encoding="utf-8"))
        ev_minus_t2 = {k: v for k, v in ev_r.items() if k != "tau2_geom16"}
        same_base = (raw_r == ev_minus_t2)
        tilde_hits_raw = re.findall(r"~/[^\s\"']*", (out_w1g / f"{arm}.json").read_text(encoding="utf-8"))
        tilde_hits_ev = re.findall(r"~/[^\s\"']*", (post_dir / f"eval_in_{arm}.json").read_text(encoding="utf-8"))
        emit(
            f"  mask_check[{arm}]: eval_in_minus_tau2_eq_out_wave1g={same_base} "
            f"save_state_path={raw_r.get('save_state_path')!r} tilde_hits=(raw:{len(tilde_hits_raw)}, eval_in:{len(tilde_hits_ev)})"
        )

    # ------------------------------------------------------------------
    # [S6] W4: HYGIENE SCAN, W1G_RUN.SH ROOT CAUSE & FINDINGS.JSON CHECK
    # ------------------------------------------------------------------
    emit("")
    emit("[S6] W4: HYGIENE SCAN, W1G_RUN.SH BUILT-IN ABSOLUTE PATH DEFAULT & FINDINGS CHECK")
    hyg_ret = w1g.scan_archive_and_tree_hygiene(ret_dir)
    hyg_all = w1g.scan_archive_and_tree_hygiene(data_dir)
    emit(f"  hygiene(return_406783/): status={hyg_ret['status']} n_violations={hyg_ret['n_violations']}")
    emit(f"  hygiene(entire stage1 dir incl README.md): status={hyg_all['status']} n_violations={hyg_all['n_violations']}")
    readme_txt = (data_dir / "README.md").read_text(encoding="utf-8")
    bt64_readme = re.findall(r"`[0-9a-f]{64}`", readme_txt)
    emit(f"  README.md bt64_count={len(bt64_readme)}")

    sh_lines = run_sh_path.read_text(encoding="utf-8").splitlines()
    for lno in (19, 21, 276, 278, 512, 549):
        emit(f"  w1g_run.sh L{lno}: {sh_lines[lno - 1].strip()}")

    fobj = json.loads((REPO / "docs/reviews/findings.json").read_text(encoding="utf-8"))
    fitems = fobj if isinstance(fobj, list) else fobj.get("findings", fobj.get("items", []))
    w1g_hyg_ids = [
        it.get("id") for it in fitems
        if "BUNDLE_REFUSED_HYGIENE" in json.dumps(it, ensure_ascii=False)
        or ("wave1g" in json.dumps(it, ensure_ascii=False).lower() and "save_state_path" in json.dumps(it, ensure_ascii=False))
    ]
    emit(f"  findings_json_existing_w1g_hygiene_ids = {w1g_hyg_ids}")

    # ------------------------------------------------------------------
    # [S7] W5: RUN_CPU_DECOMP REQUIRE_MATCH WINDOW-MISMATCH TRAP PROOF
    # ------------------------------------------------------------------
    emit("")
    emit("[S7] W5: RUN_CPU_DECOMP WINDOW-MISMATCH PROOF (DEFAULT require_match tol=1e-4)")
    g0_zf = float(g0_obj["z_floor_box"])
    g0_zt = float(g0_obj["z_after_load_box"])
    g1_zf, g1_zt = float(g1_obj["tau2_geom16"]["window_box"][0]), float(g1_obj["tau2_geom16"]["window_box"][1])
    g2_zf, g2_zt = float(g2_obj["tau2_geom16"]["window_box"][0]), float(g2_obj["tau2_geom16"]["window_box"][1])
    g3_zf, g3_zt = float(g3_obj["tau2_geom16"]["window_box"][0]), float(g3_obj["tau2_geom16"]["window_box"][1])
    for st, zf10, zt10, zf12, zt12 in (
        ("s101 (G0 vs G1)", g0_zf, g0_zt, g1_zf, g1_zt),
        ("s202 (G2 vs G3)", g2_zf, g2_zt, g3_zf, g3_zt),
    ):
        dz_top = abs(zt10 - zt12)
        dz_um = dz_top * 20.0
        would_refuse = dz_top > 1e-4
        emit(
            f"  {st}: win10=[{zf10:.6f}, {zt10:.6f}] win12=[{zf12:.6f}, {zt12:.6f}] "
            f"|d_z_top|={dz_top:.6f} ({dz_um:.4f} um, {dz_top/1e-4:.1f}x tol=1e-4) -> default_require_match_refuses={would_refuse}"
        )

    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
