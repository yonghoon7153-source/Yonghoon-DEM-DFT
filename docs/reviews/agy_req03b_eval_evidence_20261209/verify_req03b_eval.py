#!/usr/bin/env python3
"""Deterministic independent verification for REQ03B-EVAL-1209 (E1-E6)."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DATA = REPO / "docs/data/req03_trackb_rerun_20261209"
OUT = DATA / "out"
REG = OUT / "registered"
RAW = OUT / "raw"
LEGACY_CSV = REPO / "docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv"

EXPECTED_RERUN_DONE_SHA = "71d31f80fb39dba57a2bdc37ce1231e5736ca358f766060be1554c7a080eb2a3"
EXPECTED_RUNNER_SHA = "e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4"
EXPECTED_LEGACY_CSV_SHA = "00ab25854b859acd03fe20667df0b185f9cd28028fbdf8643d2f58c359c93e1e"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def eval_lat_from_csv(csv_path: Path):
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    max_rb_err = 0.0
    chk_bad = 0
    for r in rows:
        szz = abs(float(r["sigma_zz_MPa"]))
        if szz > 0.0:
            rb_calc = max(abs(float(r["sigma_xx_bed_MPa"])), abs(float(r["sigma_yy_bed_MPa"]))) / szz
            max_rb_err = max(max_rb_err, abs(rb_calc - float(r["ratio_bed"])))
        expect_chk = (r["in_window"] == "1") and (szz >= 2.0)
        if (r["checked"] == "1") != expect_chk:
            chk_bad += 1
    in_win = [r for r in rows if r["in_window"] == "1"]
    chk = [r for r in in_win if abs(float(r["sigma_zz_MPa"])) >= 2.0]
    steps = sorted({int(r["step"]) for r in chk})
    if len(steps) < 3:
        prim = ("N/A", None, None, None, len(in_win), len(chk), len(steps), None, None)
    else:
        ratios = [(float(r["ratio_bed"]), int(r["step"]), r["phase"]) for r in chk]
        mx = max(ratios, key=lambda t: t[0])
        n_over = sum(1 for v, _, _ in ratios if v > 0.01)
        prim = ("ok", mx[0], mx[1], mx[2], len(in_win), len(chk), len(steps), n_over, mx[0] > 0.01)

    def mx_or_none(sub_rows, col: str, min_st: int):
        st = {int(r["step"]) for r in sub_rows}
        if len(st) < min_st or not sub_rows:
            return None
        return max(float(r[col]) for r in sub_rows)

    sens = {}
    for ms in (1, 3):
        sens[ms] = {
            "floor_1MPa": mx_or_none([r for r in in_win if abs(float(r["sigma_zz_MPa"])) >= 1.0], "ratio_bed", ms),
            "floor_3MPa": mx_or_none([r for r in in_win if abs(float(r["sigma_zz_MPa"])) >= 3.0], "ratio_bed", ms),
            "post_rows_only": mx_or_none([r for r in chk if r["phase"] == "post"], "ratio_bed", ms),
            "pre_rows_only": mx_or_none([r for r in chk if r["phase"] == "pre"], "ratio_bed", ms),
            "box_basis": mx_or_none(chk, "ratio_box", ms),
        }
    return prim, sens[1], sens[3], max_rb_err, chk_bad


def main() -> None:
    print("=== E1. INTEGRITY, SHA256SUMS, HYGIENE & TECHNICAL RECEIPTS ===")
    sums_lines = [ln.strip() for ln in (DATA / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok_sums = 0
    bad_sums = []
    listed = set()
    for ln in sums_lines:
        want, rel = re.split(r"\s+", ln, maxsplit=1)
        listed.add(rel)
        fp = DATA / rel
        got = sha256_file(fp) if fp.is_file() else None
        if got == want.lower():
            ok_sums += 1
        else:
            bad_sums.append((rel, want, got))
    actual = {p.relative_to(DATA).as_posix() for p in DATA.rglob("*") if p.is_file()} - {"SHA256SUMS.txt"}
    out_cnt = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"sha256sums={ok_sums}/{len(sums_lines)} bad={bad_sums} unlisted={sorted(actual - listed)} out_files={out_cnt}")

    # Hygiene scan across all DATA files
    priv_pats = [
        ("home", "/" + "ho" + "me/"),
        ("users", "/" + "Us" + "ers/"),
        ("win1", "C:\\" + "Us" + "ers"),
        ("win2", "C:/" + "Us" + "ers"),
        ("acct", "yong" + "hoon"),
        ("admin", "Admin" + "istrator"),
        ("srv_k", "kg" + "y"),
        ("srv_g", "ga" + "bia"),
        ("srv_h", "hi" + "t2"),
    ]
    cr_cnt = 0
    bom_cnt = 0
    priv_hits = []
    at_non_bibtex = []
    for p in sorted(DATA.rglob("*")):
        if not p.is_file():
            continue
        raw = p.read_bytes()
        rel = p.relative_to(DATA).as_posix()
        if b"\x0d" in raw:
            cr_cnt += 1
        if raw.startswith(b"\xef\xbb\xbf"):
            bom_cnt += 1
        txt = raw.decode("utf-8", errors="replace")
        for tag, pat in priv_pats:
            if pat.lower() in txt.lower():
                priv_hits.append((rel, tag))
        for m in re.finditer("\x40", txt):
            ctx = txt[m.start() : m.start() + 12]
            if not ctx.startswith("\x40Article{"):
                at_non_bibtex.append((rel, ctx))
    print(f"hygiene: cr={cr_cnt} bom={bom_cnt} priv_hits={priv_hits} at_non_bibtex={at_non_bibtex}")

    rd_sha = sha256_file(REG / "RERUN_DONE.json")
    rn_sha = sha256_file(REPO / "scripts/req03_trackb_pellet_runner.py")
    lg_sha = sha256_file(LEGACY_CSV)
    print(f"RERUN_DONE_sha_match={rd_sha == EXPECTED_RERUN_DONE_SHA} runner_sha_match={rn_sha == EXPECTED_RUNNER_SHA} legacy_csv_sha_match={lg_sha == EXPECTED_LEGACY_CSV_SHA}")
    print(f"JOB_FINISHED={ (OUT / 'JOB_FINISHED').read_text(encoding='utf-8').strip()!r }")
    fx1 = json.loads((OUT / "fixture/grammar_fixture_result.json").read_text(encoding="utf-8"))
    fx2 = json.loads((OUT / "fixture_no_engpot/grammar_fixture_result.json").read_text(encoding="utf-8"))
    print(f"fixture: status={fx1['status']} engpot={fx1['engpot_status']} step0_max={fx1['engpot_step0_max_fJ']:.6e} sum={fx1['engpot_step0_sum_fJ']:.6e} trace_pe0={fx1['trace_pe_step0_fJ']} more_rows={fx1['trace_steps_with_more_rows']}")
    print(f"fixture_no_engpot: status={fx2['status']} engpot={fx2['engpot_status']} eeff={fx2['eeff_window_status']} lat={fx2['lateral_reg_status']}")

    # Independent dt_pin_check fluct recomputation from echeck_*.txt
    dt_chk = json.loads((REG / "dt_pin_check.json").read_text(encoding="utf-8"))
    max_dt_err = 0.0
    for law in ("flat_punch", "bpm_E_over_d"):
        assert dt_chk[law]["ok"] and dt_chk[law]["fluct_bitwise_equal"] and dt_chk[law]["fluct_diff"] == 0.0
        for tr in dt_chk[law]["rerun"]["trials"]:
            etots = []
            for ln in (RAW / f"_dt_precheck_{law}" / f"echeck_{tr['div']}.txt").read_text(encoding="utf-8").splitlines():
                toks = ln.split()
                if not toks:
                    continue
                try:
                    etots.append(float(toks[-1]))
                except ValueError:
                    continue
            fluct_calc = max(abs(e - etots[0]) for e in etots) / abs(etots[0])
            max_dt_err = max(max_dt_err, abs(fluct_calc - tr["fluct"]))
    print(f"dt_pin_recomp_max_err={max_dt_err:.2e}")

    # Determinism & raw SHA256SUMS bindings (56 runs)
    raw_dirs = sorted([d for d in RAW.iterdir() if d.is_dir() and not d.name.startswith("_")])
    sha_bad = []
    for d in raw_dirs:
        rj = json.loads((REG / f"{d.name}.json").read_text(encoding="utf-8"))
        if sha256_file(d / "SHA256SUMS") != rj["raw_sha256sums_sha256"]:
            sha_bad.append(d.name + ":sums")
        if sha256_file(d / "lateral_rows.csv") != rj["raw_content_sha256"]["lateral_rows.csv"]:
            sha_bad.append(d.name + ":lat")
    det = json.loads((REG / "determinism_check.json").read_text(encoding="utf-8"))
    det_diffs = []
    for pair in det["pairs"]:
        ra = json.loads((REG / f"{pair['a']}.json").read_text(encoding="utf-8"))
        rb = json.loads((REG / f"{pair['b']}.json").read_text(encoding="utf-8"))
        for f in det["compared_files"]:
            if ra["raw_content_sha256"][f] != rb["raw_content_sha256"][f]:
                det_diffs.append((pair["a"], pair["b"], f))
    print(f"raw_dirs={len(raw_dirs)} sha_bind_bad={sha_bad} det_diffs={det_diffs}")

    print("\n=== E2. LEGACY COMPARE (--compare-legacy-csv & DIRECT 54x66 CSV) ===")
    # Run --compare-legacy-csv against a temp workspace so docs/data/.../out is never mutated
    with tempfile.TemporaryDirectory(prefix="req03b_cmp_") as td:
        tmp_out = Path(td) / "out"
        tmp_out.mkdir()
        (tmp_out / "registered").mkdir()
        for jf in OUT.glob("*.json"):
            os.symlink(jf, tmp_out / jf.name)
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO / "scripts/req03_trackb_pellet_runner.py"),
                "--out-dir",
                str(tmp_out),
                "--compare-legacy-csv",
                str(LEGACY_CSV),
                "--legacy-csv-sha256",
                lg_sha,
            ],
            capture_output=True,
            text=True,
        )
        gen_lcc = json.loads((tmp_out / "registered/legacy_compare_counts.json").read_text(encoding="utf-8"))
    print(f"runner_compare_rc={proc.returncode} stdout={proc.stdout.strip()!r}")
    assert proc.returncode == 0
    with open(LEGACY_CSV, encoding="utf-8") as f:
        leg_rows = {r["run_id"]: r for r in csv.DictReader(f)}
    with open(OUT / "req03_trackB_pellet.csv", encoding="utf-8") as f:
        new_rows = {r["run_id"]: r for r in csv.DictReader(f)}
    cols = [c for c in next(iter(leg_rows.values())).keys() if c != "elapsed_s"]
    csv_diffs = sum(1 for rid in sorted(leg_rows) for c in cols if leg_rows[rid][c] != new_rows[rid][c])
    lcc = json.loads((DATA / "legacy_compare_counts.json").read_text(encoding="utf-8"))
    print(f"direct_csv: runs={len(leg_rows)} cols={len(cols)} cells={len(leg_rows)*len(cols)} diffs={csv_diffs} json_all_same={lcc['all_same']} regen_lcc_equal={gen_lcc == lcc}")

    print("\n=== E3. LATERAL_REG & 5 SENSITIVITY AXES (INDEPENDENT FROM lateral_rows.csv) ===")
    meta_stems = {"RERUN_DONE", "determinism_check", "dt_pin_check", "node_env", "legacy_compare_counts"}
    all_reg = sorted([p.stem for p in REG.glob("*.json") if p.stem not in meta_stems])
    main_ids = [r for r in all_reg if not r.startswith("AUX_")]
    aux_ids = [r for r in all_reg if r.startswith("AUX_")]
    assert len(main_ids) == 54 and len(aux_ids) == 2

    reg_m = {r: json.loads((REG / f"{r}.json").read_text(encoding="utf-8")) for r in main_ids}
    reg_a = {r: json.loads((REG / f"{r}.json").read_text(encoding="utf-8")) for r in aux_ids}
    js_m = {r: json.loads((OUT / f"{r}.json").read_text(encoding="utf-8")) for r in main_ids}
    js_a = {r: json.loads((OUT / f"{r}.json").read_text(encoding="utf-8")) for r in aux_ids}

    lat_bad = 0
    sens1_bad = 0
    sens3_diff = []
    max_rb_err = 0.0
    chk_bad_tot = 0
    for rid in main_ids + aux_ids:
        rj = reg_m[rid] if rid in reg_m else reg_a[rid]
        prim, s1, s3, rb_err, chk_b = eval_lat_from_csv(RAW / rid / "lateral_rows.csv")
        max_rb_err = max(max_rb_err, rb_err)
        chk_bad_tot += chk_b
        lr = rj["lateral_reg"]
        if prim[0] != lr["status"] or prim[4] != lr["rows_in_window"] or prim[5] != lr["rows_checked"] or prim[6] != lr["steps_checked"]:
            lat_bad += 1
        elif prim[0] == "ok" and (
            abs(prim[1] - lr["max_ratio"]) > 1e-12
            or prim[2] != lr["max_at_step"]
            or prim[3] != lr["max_at_phase"]
            or prim[7] != lr["n_rows_over_tol"]
            or prim[8] != lr["lateral_control_unmet_reg"]
        ):
            lat_bad += 1
        ls = rj["lateral_sensitivity"]
        for k in s1:
            vj, v1, v3 = ls.get(k), s1[k], s3[k]
            ok1 = (vj is None and v1 is None) or (vj is not None and v1 is not None and abs(vj - v1) <= 1e-12)
            ok3 = (vj is None and v3 is None) or (vj is not None and v3 is not None and abs(vj - v3) <= 1e-12)
            if not ok1:
                sens1_bad += 1
            if ok1 != ok3:
                sens3_diff.append((rid, k))
    print(f"lateral_rows_recomp_56: lat_bad={lat_bad} sens1_bad={sens1_bad} max_rb_err={max_rb_err:.2e} chk_bad={chk_bad_tot} sens_min1_vs_min3_diffs={sens3_diff}")

    unmet_54 = [r for r in main_ids if reg_m[r]["lateral_reg"]["lateral_control_unmet_reg"] is True]
    met_54 = [r for r in main_ids if reg_m[r]["lateral_reg"]["lateral_control_unmet_reg"] is False]
    na_54 = [r for r in main_ids if reg_m[r]["lateral_reg"]["lateral_control_unmet_reg"] is None]
    u_vals = [reg_m[r]["lateral_reg"]["max_ratio"] for r in unmet_54]
    print(f"main54: unmet={len(unmet_54)} met={len(met_54)} ({met_54}) na={len(na_54)} ({na_54})")
    print(f"unmet50: min={min(u_vals):.6f} max={max(u_vals):.6f} med={statistics.median(u_vals):.6f} all_pre={all(reg_m[r]['lateral_reg']['max_at_phase']=='pre' for r in unmet_54)}")
    for r in aux_ids:
        lr = reg_a[r]["lateral_reg"]
        print(f"aux {r}: unmet={lr['lateral_control_unmet_reg']} max_ratio={lr['max_ratio']:.6f} step={lr['max_at_step']} phase={lr['max_at_phase']} steps={lr['steps_checked']}")
    for ax in ("floor_1MPa", "floor_3MPa", "post_rows_only", "pre_rows_only", "box_basis"):
        vs = [reg_m[r]["lateral_sensitivity"][ax] for r in main_ids]
        print(f"sens {ax:16s}: unmet={sum(1 for v in vs if v is not None and v>0.01)} met={sum(1 for v in vs if v is not None and v<=0.01)} na={sum(1 for v in vs if v is None)}")

    print("\n=== E4. E_eff, COMPRESSION, SEPARATION, AUX_zeta0 LEDGER & READOUTS ===")
    std36 = [r for r in main_ids if r.startswith(("S101_", "S202_", "S303_"))]
    max_h_err = max(
        max(
            abs(rj["E_eff_GPa_H_free"] - rj["E_eff_GPa_H_eff"] * rj["H_free_um"] / rj["H_eff_um"]),
            abs(rj["E_eff_GPa_H_c2c"] - rj["E_eff_GPa_H_eff"] * rj["H_c2c_um"] / rj["H_eff_um"]),
        )
        for rj in list(reg_m.values()) + list(reg_a.values())
    )
    print(f"E_eff_height_identity_max_err={max_h_err:.2e}")
    for key in ("E_eff_GPa_H_free", "E_eff_GPa_H_eff", "E_eff_GPa_H_c2c"):
        v36 = [reg_m[r][key] for r in std36]
        v54 = [reg_m[r][key] for r in main_ids]
        print(f"{key:18s}: std36=[{min(v36):.4f}, {max(v36):.4f}] med={statistics.median(v36):.4f} | all54=[{min(v54):.4f}, {max(v54):.4f}] med={statistics.median(v54):.4f}")
    s101_6 = ["S101_Cmean_A1", "S101_Cbulk", "S101_A1_a1", "S101_A2plus_a1", "S101_A2minus_a1", "S101_A3_a1"]
    v_inv = [reg_m[r]["E_eff_GPa_H_free"] for r in s101_6]
    spread = (max(v_inv) - min(v_inv)) / statistics.mean(v_inv)
    print(f"E_eff_invariance_seed101_rel_spread={spread:.6e}")

    fbc_54 = sum(1 for r in main_ids if reg_m[r]["compression_reg"]["first_break_compression"])
    fbc_aux = sum(1 for r in aux_ids if reg_a[r]["compression_reg"]["first_break_compression"])
    reapp = sum(reg_m[r]["compression_reg"]["reappearing_bonds"] for r in main_ids) + sum(reg_a[r]["compression_reg"]["reappearing_bonds"] for r in aux_ids)
    fc54 = [reg_m[r]["compression_reg"]["frac_broken_compression"] for r in main_ids]
    print(f"compression: fbc={fbc_54}/54 aux={fbc_aux}/2 reapp={reapp} frac54=[{min(fc54):.6f}, {max(fc54):.6f}] med={statistics.median(fc54):.6f} aux={[round(reg_a[r]['compression_reg']['frac_broken_compression'], 6) for r in aux_ids]}")

    sep_ok = [r for r in main_ids if reg_m[r]["separation_reg"]["status"] == "ok"]
    sep_na = [r for r in main_ids if reg_m[r]["separation_reg"]["status"] != "ok"]
    ggb_pbc = sum(1 for r in main_ids if reg_m[r]["G_GB_reg_Jm2"] is None and reg_m[r]["G_GB_reg_reason"] == "upstream_single_pbc_bug")
    grel32 = [reg_m[r]["ledger_reg"]["G_release_from_pe_Jm2"] for r in sep_ok]
    max_led_err = 0.0
    for rid in sep_ok + aux_ids:
        rj = reg_m[rid] if rid in reg_m else reg_a[rid]
        mj = js_m[rid] if rid in js_m else js_a[rid]
        ld = rj["ledger_reg"]
        wext = ld["W_z_fJ"] + ld["W_lat_fJ"]
        erel = wext - ld["dKE_fJ"] - ld["dPE_fJ"]
        grel = erel / mj["A_proj_um2"] * 1e-3
        max_led_err = max(max_led_err, abs(wext - ld["W_ext_fJ"]), abs(erel - ld["E_release_from_pe_fJ"]), abs(grel - ld["G_release_from_pe_Jm2"]))
        if rid in aux_ids:
            print(f"AUX {rid}: step={ld['at_step']} W_ext={wext:.2f} dKE={ld['dKE_fJ']:.2f} dPE={ld['dPE_fJ']:.2f} E_rel={erel:.2f} G_rel={grel:.4f} E_free={rj['E_eff_GPa_H_free']:.4f} sig_peak={mj['sigma_peak_MPa']:.4f}")
    print(f"separation: ok={len(sep_ok)} na={len(sep_na)} ggb_pbc={ggb_pbc}/54 G_rel32=[{min(grel32):.4f}, {max(grel32):.4f}] med={statistics.median(grel32):.4f} ledger_err_max={max_led_err:.2e}")
    print(f"nonsep_22_ledger_reasons={sorted({reg_m[r]['ledger_reg']['reason'] for r in sep_na})}")

    for stg in ("sigma_init", "sigma_peak", "separation", "unload_end"):
        cnt = {"none": 0, "qualified": 0, "pure_bond_network": 0, "N/A": 0}
        for r in main_ids:
            ro = reg_m[r]["readouts_reg"][stg]
            cnt["N/A" if ro["status"] != "ok" else ro["omitted_repulsion_class"]] += 1
        print(f"readouts {stg:12s}: {cnt}")

    print("\n=== E5. SIGMA_PEAK GROUPS & PROTOCOL COMPLIANCE ===")
    for gname, gids in (
        ("std36_all", std36),
        ("std36_A1_a1", [r for r in std36 if r.endswith("_A1_a1")]),
        ("std36_A1_all", [r for r in std36 if "_A1_" in r]),
        ("std36_Cmean_A1", [r for r in std36 if r.endswith("_Cmean_A1")]),
        ("std36_Cmean_A3", [r for r in std36 if r.endswith("_Cmean_A3")]),
        ("std36_Cbulk", [r for r in std36 if r.endswith("_Cbulk")]),
        ("std36_A3", [r for r in std36 if "_A3_" in r]),
        ("std36_A2minus", [r for r in std36 if "_A2minus_" in r]),
        ("std36_A2plus", [r for r in std36 if "_A2plus_" in r]),
        ("all54", main_ids),
    ):
        vs = [js_m[r]["sigma_peak_MPa"] for r in gids]
        print(f"{gname:16s} (n={len(gids):2d}): [{min(vs):.4f}, {max(vs):.4f}] med={statistics.median(vs):.4f}")
    for rid in ("SENS_KnEd_A1", "SENS_KnEd_Cmean", "SENS_unload_Cmean", "SENS_Box2x_A1"):
        print(f"special {rid:18s}: sigma_peak={js_m[rid]['sigma_peak_MPa']:.4f} E_free={reg_m[rid]['E_eff_GPa_H_free']:.4f}")
    readme_txt = (DATA / "README.md").read_text(encoding="utf-8")
    print(f"protocol_flags: dev_only={'DEVELOPMENT_DATA_ONLY' in readme_txt} ggb_na={'G_GB_reg = N/A' in readme_txt} requester_deferred={'요청자(DFT) 전달 문장은 1저자 검토' in readme_txt}")


if __name__ == "__main__":
    main()
