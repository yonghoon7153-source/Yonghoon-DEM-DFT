#!/usr/bin/env python3
"""Wave 1E hold diagnosis — receipt arithmetic (개발 자료 · GPU 첫 실행 · report-only · 판정 아님).

Reads only stored files (no simulation, no server, no GPU):
  W1E  docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/w1e_*.json (8 receipts)
       + eval_all_399839.json (registered evaluator output) + out/wave1e_run_status.json + sacct_399839.txt
  W1D  docs/data/suyoung_3d_wave1d_ibb_20261207/w1d_*.json (10 receipts) — three are same-input re-runs of
       W1E arms (Wave 1E registration §6-6) → used here as report-only replicate pairs, never to re-judge Wave 1D
  W1C  docs/data/suyoung_3d_wave1c_ibb_20261207/w1c_*.json (9) + anz_*_rgb0.json (5) — old density generation;
       used only for the sign of the speed effect and for the ANALYZE_STATE reproduction check

Sections: S0 inputs · S1 gate numbers recomputed vs the evaluator output · S2 margins · S3 same-input replicate
pairs · S4 voxel composition per gate pair · S5 speed comparisons (sign) + hold relaxation · S6 trigger timing,
force balance and top->bottom lag · S7 elastic-wave yardsticks · S8 cost from receipts · S9 ANALYZE_STATE
reproduction (W1C) · S10 registration §6 predictions vs results.

Exit code 0 when every recomputed gate number equals the evaluator output (S1), else 1.
Usage (repo root):  python3 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208.py
"""
from __future__ import annotations

from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
W1E_DIR = ROOT / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839"
W1E_OUT = W1E_DIR / "out"
W1D_DIR = ROOT / "docs/data/suyoung_3d_wave1d_ibb_20261207"
W1C_DIR = ROOT / "docs/data/suyoung_3d_wave1c_ibb_20261207"

TARGET = Decimal("0.30")
THR = dict(qs_phi="0.01", qs_fam="0.05", qs_tau="0.05", grid_phi="0.01", grid_fam="0.05", grid_tau="0.10",
           shift_phi="0.005", shift_fam="0.03", shift_tau="0.05", pair_p="0.10")
ARM = dict(
    base="w1e_m3_mu25_v0025_8c_s101", vhalf="w1e_m3_mu25_v00125_8c_s101", c10="w1e_m3_mu25_v0025_10c_s101",
    sh05="w1e_m3_mu25_v0025_8c_sh05", s202="w1e_m3_mu25_v0025_8c_s202", s303="w1e_m3_mu25_v0025_8c_s303",
    c6="w1e_m3_mu25_v0025_6c_s101", mu00="w1e_m3_mu00_v0025_8c_s101",
)
SYM = {ARM["base"]: "①", ARM["vhalf"]: "②", ARM["c10"]: "③", ARM["sh05"]: "④", ARM["s202"]: "⑤",
       ARM["s303"]: "⑥", ARM["c6"]: "⑦", ARM["mu00"]: "⑧"}
REPLICATES = [  # (Wave 1D receipt stem, Wave 1E arm) — same input per registration §6-6
    ("w1d_m3_mu25_v0025_8c", ARM["base"]),
    ("w1d_m3_mu25_v0025_8c_sh05", ARM["sh05"]),
    ("w1d_m3_mu25_v0025_s101", ARM["c6"]),
]
IDENTITY_KEYS = ("seed", "mu_am_se", "mu_am_am", "mu_se_se", "platen_mach", "cells_per_d_se",
                 "grid_origin_shift_dx", "dt", "v_wall", "box_um", "n_points_total", "n_se", "n_am", "pack_sha256",
                 "e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "target_gpa", "damp_load_dev_zeta",
                 "damp_unload_zeta", "beta_pos", "steps_hold", "dens_gen", "rho_am_rel", "k_am", "k_se", "n_fields",
                 "z_floor_box", "h_bed_init_um", "am_model")
P_JUMP_GPA = 0.27          # 0.9 x target: 'hover' = time from the last load-trace row with p_top below this to target
XCORR_ROWS = 120           # last 120 load-trace rows (= 36,000 substeps at stride 300)
XCORR_MAX_LAG = 6

MISMATCHES: list[str] = []


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(p: Path) -> dict:
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def D(x) -> Decimal:
    return Decimal(str(x))


def r5(x) -> float:
    return round(float(x), 5)


def check(label: str, mine, theirs) -> str:
    ok = (mine is None and theirs is None) or (mine is not None and theirs is not None and r5(mine) == r5(theirs))
    if not ok:
        MISMATCHES.append(f"{label}: recomputed {mine} vs evaluator {theirs}")
    return "OK" if ok else "DIFF"


def tau2(a: dict):
    return (a.get("voxel_load") or {}).get("tau2_bulk_fv")


def rel(a, b, ref) -> Decimal:
    return abs(D(a) - D(b)) / D(ref)


def parity(a: dict, b: dict) -> dict:
    pa = (D(a["p_top_at_target_gpa"]), D(a["p_bot_at_target_gpa"]))
    pb = (D(b["p_top_at_target_gpa"]), D(b["p_bot_at_target_gpa"]))
    pma, pmb = (pa[0] + pa[1]) / 2, (pb[0] + pb[1]) / 2
    return dict(top=abs(pa[0] - pb[0]) / TARGET, bot=abs(pa[1] - pb[1]) / TARGET, mean=abs(pma - pmb) / TARGET)


def stats(vals):
    arr = np.asarray(vals, dtype=np.float64)
    m = float(np.mean(arr))
    s = float(np.std(arr, ddof=1))
    return m, s, 100.0 * s / max(abs(m), 1e-12)


def main() -> int:
    w1e_files = sorted(W1E_OUT.glob("w1e_*.json"))
    w1d_files = sorted(W1D_DIR.glob("w1d_*.json"))
    w1c_files = sorted(W1C_DIR.glob("w1c_*.json"))
    anz_files = sorted(W1C_DIR.glob("anz_*_rgb0.json"))
    ev_path = W1E_DIR / "eval_all_399839.json"
    st_path = W1E_OUT / "wave1e_run_status.json"
    sacct_path = W1E_DIR / "sacct_399839.txt"
    E = {p.stem: load(p) for p in w1e_files}
    W1D = {p.stem: load(p) for p in w1d_files}
    W1C = {p.stem: load(p) for p in w1c_files}
    ev = load(ev_path)
    st = load(st_path)

    print("=" * 100)
    print("Wave 1E hold diagnosis arithmetic — 개발 자료 · GPU 첫 실행 · receipts only · report-only (판정 아님)")
    print("=" * 100)

    # ------------------------------------------------------------------ S0
    print("\n[S0] inputs (repo-relative path · bytes · sha256)")
    for p in [ev_path, st_path, sacct_path] + w1e_files + w1d_files + w1c_files + anz_files:
        print(f"  {p.relative_to(ROOT)}  {p.stat().st_size}  {sha256(p)}")

    # ------------------------------------------------------------------ S1
    print("\n[S1] gate numbers recomputed from the receipts vs eval_all_399839.json (5-decimal rounding)")
    b, vh, c10, sh, s2, s3, c6, m0 = (E[ARM[k]] for k in ("base", "vhalf", "c10", "sh05", "s202", "s303", "c6", "mu00"))
    q = ev["quasistatic_verdict"]
    g = ev["grid_shift_verdict"]
    ms = ev["multiseed_summary"]
    mu = ev["report_only_mu00_vs_mu25"]["differences"]
    tl = g["report_only_three_level"]["increments"]

    qs_dphi = abs(D(b["phi_at_target"]) - D(vh["phi_at_target"]))
    qs_dfam = abs(D(b["f_am_top_at_target"]) - D(vh["f_am_top_at_target"]))
    qs_tau = rel(tau2(b), tau2(vh), tau2(vh))
    qs_par = parity(b, vh)
    ke_ratio = b["ke_am_over_wext_target"] / vh["ke_am_over_wext_target"]
    print("  QS (① v vs ② v/2):")
    print(f"    d_phi {r5(qs_dphi)} [{check('qs.d_phi', qs_dphi, q['d_phi_abs'])}] · d_fam {r5(qs_dfam)} "
          f"[{check('qs.d_fam', qs_dfam, q['d_fam_abs'])}] · rel_tau2 = |tau2_v - tau2_vhalf| / tau2_vhalf = "
          f"|{tau2(b)} - {tau2(vh)}| / {tau2(vh)} = {r5(qs_tau)} [{check('qs.rel_tau2', qs_tau, q['rel_tau2'])}]")
    print(f"    pair parity /0.30: top {r5(qs_par['top'])} [{check('qs.p_top', qs_par['top'], q['pressure_parity']['d_p_top_rel_target'])}]"
          f" · bot {r5(qs_par['bot'])} [{check('qs.p_bot', qs_par['bot'], q['pressure_parity']['d_p_bot_rel_target'])}]"
          f" · mean {r5(qs_par['mean'])} [{check('qs.p_mean', qs_par['mean'], q['pressure_parity']['d_p_mean_rel_target'])}]")
    print(f"    KE_AM/W {b['ke_am_over_wext_target']} -> {vh['ke_am_over_wext_target']} · ratio {round(ke_ratio, 4)} "
          f"[{check('qs.ke_ratio', round(ke_ratio, 4), q['ke_am_reduction_ratio'])}] · exponent log2 = {round(math.log2(ke_ratio), 3)}")

    gr_dphi = abs(D(b["phi_at_target"]) - D(c10["phi_at_target"]))
    gr_dfam = abs(D(b["f_am_top_at_target"]) - D(c10["f_am_top_at_target"]))
    gr_tau = rel(tau2(b), tau2(c10), tau2(c10))
    gr_par = parity(b, c10)
    sh_dphi = abs(D(b["phi_at_target"]) - D(sh["phi_at_target"]))
    sh_dfam = abs(D(b["f_am_top_at_target"]) - D(sh["f_am_top_at_target"]))
    sh_tau = rel(tau2(b), tau2(sh), tau2(b))
    sh_par = parity(b, sh)
    dx = D(b["d_se_um"]) / D(b["cells_per_d_se"])
    lx = D(b["box_um"][0])
    h_b = (D(b["z_after_load_box"]) - D(b["z_floor_box"])) * lx
    h_s = (D(sh["z_after_load_box"]) - D(sh["z_floor_box"])) * lx
    dh_over = (h_s - h_b) / dx
    print("  GRID (① 8c vs ③ 10c, ref = ③):")
    print(f"    d_phi {r5(gr_dphi)} [{check('grid.d_phi', gr_dphi, g['grid_d_phi_abs'])}] · d_fam {r5(gr_dfam)} "
          f"[{check('grid.d_fam', gr_dfam, g['grid_d_fam_abs'])}] · rel_tau2 |{tau2(b)} - {tau2(c10)}| / {tau2(c10)} = "
          f"{r5(gr_tau)} [{check('grid.rel_tau2', gr_tau, g['grid_rel_tau2'])}]")
    print(f"    pair parity /0.30: top {r5(gr_par['top'])} · bot {r5(gr_par['bot'])} "
          f"[{check('grid.p_bot', gr_par['bot'], g['pressure_parity_grid']['d_p_bot_rel_target'])}] · mean {r5(gr_par['mean'])}")
    print("  SHIFT (① vs ④ 0.5 dx, ref = ①):")
    print(f"    d_phi {r5(sh_dphi)} [{check('shift.d_phi', sh_dphi, g['shift_d_phi_abs'])}] · d_fam {r5(sh_dfam)} "
          f"[{check('shift.d_fam', sh_dfam, g['shift_d_fam_abs'])}] · rel_tau2 |{tau2(b)} - {tau2(sh)}| / {tau2(b)} = "
          f"{r5(sh_tau)} [{check('shift.rel_tau2', sh_tau, g['shift_rel_tau2'])}]")
    print(f"    dh/dx8 = {round(float(dh_over), 4)} [{check('shift.dh_over_dx8', round(float(dh_over), 4), round(g['shift_dh_over_dx8'], 4))}]"
          f" · pair parity /0.30: top {r5(sh_par['top'])} · bot {r5(sh_par['bot'])} · mean {r5(sh_par['mean'])}")
    print("  THREE-LEVEL (⑦ 6c · ① 8c · ③ 10c, report-only):")
    for key, qk in (("phi_at_target", "phi_at_target"), ("f_am_top_at_target", "f_am_top_at_target"),
                    ("tau2_bulk_fv", None)):
        v6 = c6[qk] if qk else tau2(c6)
        v8 = b[qk] if qk else tau2(b)
        v10 = c10[qk] if qk else tau2(c10)
        d68 = D(v8) - D(v6)
        d810 = D(v10) - D(v8)
        rr = abs(d68) / abs(d810)
        print(f"    {key}: {v6} -> {v8} -> {v10} · d68 {round(float(d68), 6)} · d810 {round(float(d810), 6)} · "
              f"R {round(float(rr), 6)} [{check('three.' + key, round(float(rr), 6), round(tl[key]['ratio_R'], 6))}]")
    for p in (1, 2, 3, 4, 5):
        rp = (6.0 ** -p - 8.0 ** -p) / (8.0 ** -p - 10.0 ** -p)
        print(f"    smooth h^p ratio for cells 6-8-10: p={p} -> R {round(rp, 3)}")

    print("  SEEDS (① s101 · ⑤ s202 · ⑥ s303; pair parity relative to target 0.30 GPa, threshold 0.10):")
    seeds = [(101, b), (202, s2), (303, s3)]
    for i in range(3):
        for j in range(i + 1, 3):
            pp = parity(seeds[i][1], seeds[j][1])
            print(f"    s{seeds[i][0]} vs s{seeds[j][0]}: p_top {r5(pp['top'])} · p_bot {r5(pp['bot'])} · p_mean {r5(pp['mean'])}"
                  f"  (p_bot {seeds[i][1]['p_bot_at_target_gpa']} vs {seeds[j][1]['p_bot_at_target_gpa']})")
    reasons = ms["mechanical_hold_reasons"]
    print(f"    evaluator mechanical_hold_reasons = {reasons}")
    for key in ("phi_at_target", "f_am_top_at_target"):
        m, s, cv = stats([a[key] for _, a in seeds])
        print(f"    {key}: mean {round(m, 5)} · sd {round(s, 5)} · cv% {round(cv, 3)} "
              f"[{check('seeds.' + key + '.cv', round(cv, 3), ms['diagnostic_summary_if_hold'][key]['cv_pct'])}]")
    m, s, cv = stats([tau2(a) for _, a in seeds])
    print(f"    tau2_bulk_fv: {[tau2(a) for _, a in seeds]} · mean {round(m, 5)} · sd {round(s, 5)} · cv% {round(cv, 3)} "
          f"[{check('seeds.tau2.cv', round(cv, 3), ms['diagnostic_summary_if_hold']['tau2_bulk_fv']['cv_pct'])}]")
    print("  MU00 (⑧ mu=0 minus ① mu=0.25, report-only):")
    d_phi_mu = D(m0["phi_at_target"]) - D(b["phi_at_target"])
    d_fam_mu = D(m0["f_am_top_at_target"]) - D(b["f_am_top_at_target"])
    rel_mu = rel(tau2(m0), tau2(b), tau2(b))
    print(f"    d_phi {r5(d_phi_mu)} [{check('mu.d_phi', d_phi_mu, mu['d_phi'])}] · d_fam {r5(d_fam_mu)} "
          f"[{check('mu.d_fam', d_fam_mu, mu['d_fam'])}] · tau2 {tau2(m0)} vs {tau2(b)} · rel {round(float(rel_mu), 6)} "
          f"[{check('mu.rel', round(float(rel_mu), 6), round(mu['rel_tau2_vs_mu25'], 6))}]")
    print(f"  S1 result: {'ALL OK' if not MISMATCHES else 'MISMATCHES: ' + '; '.join(MISMATCHES)}")

    # ------------------------------------------------------------------ S2
    print("\n[S2] margins = statistic / registered threshold (> 1 = fails · strict <)")
    rows = [
        ("QS d_phi", qs_dphi, THR["qs_phi"]), ("QS d_fam", qs_dfam, THR["qs_fam"]), ("QS rel_tau2", qs_tau, THR["qs_tau"]),
        ("QS p_bot parity", qs_par["bot"], THR["pair_p"]),
        ("GRID d_phi", gr_dphi, THR["grid_phi"]), ("GRID d_fam", gr_dfam, THR["grid_fam"]),
        ("GRID rel_tau2", gr_tau, THR["grid_tau"]), ("GRID p_bot parity", gr_par["bot"], THR["pair_p"]),
        ("SHIFT d_phi", sh_dphi, THR["shift_phi"]), ("SHIFT d_fam", sh_dfam, THR["shift_fam"]),
        ("SHIFT rel_tau2", sh_tau, THR["shift_tau"]), ("SHIFT p_bot parity", sh_par["bot"], THR["pair_p"]),
    ]
    for i in range(3):
        for j in range(i + 1, 3):
            pp = parity(seeds[i][1], seeds[j][1])
            rows.append((f"SEEDS p_bot s{seeds[i][0]}-s{seeds[j][0]}", pp["bot"], THR["pair_p"]))
    for name, val, thr in rows:
        print(f"  {name:28s} {r5(val):>9} / {thr:<6} = {round(float(D(val) / D(thr)), 3)}")

    # ------------------------------------------------------------------ S3
    print("\n[S3] same-input replicate pairs (Wave 1D receipt <-> Wave 1E receipt · registration §6-6 · report-only)")
    for w1d_stem, w1e_stem in REPLICATES:
        a, e = W1D[w1d_stem], E[w1e_stem]
        diff_keys = [k for k in IDENTITY_KEYS if a.get(k) != e.get(k)]
        dxu = e["dx_um"]
        print(f"  {w1d_stem} <-> {SYM[w1e_stem]} {w1e_stem}: identity keys differing = {diff_keys if diff_keys else 'none'}"
              f" (checked {len(IDENTITY_KEYS)} keys)")
        ta, te = tau2(a), tau2(e)
        print(f"    tau2 {ta} vs {te} · |diff|/W1D = {round(abs(te - ta) / ta, 5)} · phi {a['phi_at_target']} vs {e['phi_at_target']}"
              f" · f_AM {a['f_am_top_at_target']} vs {e['f_am_top_at_target']}")
        print(f"    trigger step {a['steps_load']} vs {e['steps_load']} · z_lid {a['z_lid_load_target_um']} vs "
              f"{e['z_lid_load_target_um']} um (diff {round((e['z_lid_load_target_um'] - a['z_lid_load_target_um']) / dxu, 4)} dx)"
              f" · p_top/p_bot {a['p_top_at_target_gpa']}/{a['p_bot_at_target_gpa']} vs {e['p_top_at_target_gpa']}/{e['p_bot_at_target_gpa']}")
        va, ve = a["voxel_load"], e["voxel_load"]
        print(f"    eps_voxel {va['eps_voxel']} vs {ve['eps_voxel']} · phi_se_voxel {va['phi_se_voxel']} vs {ve['phi_se_voxel']}"
              f" · sigma_se_rel_fv {va['sigma_se_rel_fv']} vs {ve['sigma_se_rel_fv']}")
        ua, ue = a.get("voxel_unload") or {}, e.get("voxel_unload") or {}
        print(f"    unload side (report-only): se_percolating {ua.get('se_percolating')} vs {ue.get('se_percolating')} · "
              f"tau2_ul {ua.get('tau2_bulk_fv')} vs {ue.get('tau2_bulk_fv')} · springback {a['springback_pct']} vs {e['springback_pct']}")
    w1d_shift = rel(tau2(W1D['w1d_m3_mu25_v0025_8c']), tau2(W1D['w1d_m3_mu25_v0025_8c_sh05']), tau2(W1D['w1d_m3_mu25_v0025_8c']))
    w1d_shift_phi = abs(D(W1D['w1d_m3_mu25_v0025_8c']['phi_at_target']) - D(W1D['w1d_m3_mu25_v0025_8c_sh05']['phi_at_target']))
    print(f"  shift statistic on identical inputs: Wave 1D pair rel_tau2 = {r5(w1d_shift)} (d_phi {r5(w1d_shift_phi)}) · "
          f"Wave 1E pair = {r5(sh_tau)} (d_phi {r5(sh_dphi)}) · registered threshold 0.05")
    w1d6 = W1D["w1d_m3_mu25_v0025_s101"]
    w1d6s = W1D["w1d_m3_mu25_v0025_6c_sh05"]
    print(f"  6c shift (Wave 1D, development data): rel_tau2 = {r5(rel(tau2(w1d6), tau2(w1d6s), tau2(w1d6)))} · "
          f"d_phi {r5(abs(D(w1d6['phi_at_target']) - D(w1d6s['phi_at_target'])))}")
    c6o, c6s = W1C["w1c_m3_mu25_v005_s101"], W1C["w1c_m3_mu25_v005_6c_sh05"]
    print(f"  6c shift (Wave 1C, old density generation, Mach 0.005): rel_tau2 = {r5(rel(tau2(c6o), tau2(c6s), tau2(c6o)))} · "
          f"d_phi {r5(abs(D(c6o['phi_at_target']) - D(c6s['phi_at_target'])))}")

    # ------------------------------------------------------------------ S4
    print("\n[S4] voxel composition of the gate pairs (voxel_load = hold-end state)")
    hdr = f"  {'arm':32s} {'eps_vox':>8} {'phi_SE_vox':>10} {'phi_AM_vox':>10} {'sigma_rel':>9} {'tau2':>8} {'phi_tgt':>8} {'z_lid um':>9}"
    print(hdr)
    for stem in (ARM["base"], ARM["vhalf"], ARM["sh05"], ARM["c10"], ARM["s202"], ARM["s303"], ARM["mu00"], ARM["c6"]):
        a = E[stem]
        v = a["voxel_load"]
        print(f"  {SYM[stem] + ' ' + stem:32s} {v['eps_voxel']:>8} {v['phi_se_voxel']:>10} {v['phi_am_voxel']:>10} "
              f"{v['sigma_se_rel_fv']:>9} {v['tau2_bulk_fv']:>8} {a['phi_at_target']:>8} {a['z_lid_load_target_um']:>9}")
        assert abs(v["phi_se_voxel"] / v["sigma_se_rel_fv"] - v["tau2_bulk_fv"]) < 5e-3, stem  # tau2 = phi_SE_vox / sigma_rel
    for name, x, y in (("QS ② vs ①", vh, b), ("SHIFT ④ vs ①", sh, b), ("GRID ③ vs ①", c10, b), ("MU0 ⑧ vs ①", m0, b),
                       ("SEED ⑤ vs ①", s2, b), ("SEED ⑥ vs ①", s3, b), ("SEED ⑥ vs ⑤", s3, s2)):
        vx, vy = x["voxel_load"], y["voxel_load"]
        d_se = vx["phi_se_voxel"] - vy["phi_se_voxel"]
        d_eps = vx["eps_voxel"] - vy["eps_voxel"]
        d_ls = math.log(vx["sigma_se_rel_fv"] / vy["sigma_se_rel_fv"])
        d_lt = math.log(vx["tau2_bulk_fv"] / vy["tau2_bulk_fv"])
        d_phi = x["phi_at_target"] - y["phi_at_target"]
        dz = (x["z_lid_load_target_um"] - y["z_lid_load_target_um"]) / y["dx_um"]
        print(f"  {name:14s} d_phi_tgt {d_phi:+.5f} · d_eps_vox {d_eps:+.5f} · d_phi_SE_vox {d_se:+.5f} · "
              f"dln(sigma_rel) {d_ls:+.4f} · dln(tau2) {d_lt:+.4f} · d z_lid {dz:+.3f} dx(ref)")

    # ------------------------------------------------------------------ S5
    print("\n[S5] speed comparisons in the record (slower arm second) · rel = |tau2_fast - tau2_slow| / tau2_slow")
    pairs = [
        ("W1E", E[ARM["base"]], E[ARM["vhalf"]]),
        ("W1D", W1D["w1d_m3_mu25_v0025_s101"], W1D["w1d_m3_mu25_v00125_s101"]),
        ("W1D", W1D["w1d_m3_mu00_v005_s101"], W1D["w1d_m3_mu00_v0025_s101"]),
        ("W1D", W1D["w1d_m3_mu00_v0025_s101"], W1D["w1d_m3_mu00_v00125_s101"]),
        ("W1C*", W1C["w1c_m3_mu25_v010_s101"], W1C["w1c_m3_mu25_v005_s101"]),
        ("W1C*", W1C["w1c_m3_mu25_v005_s101"], W1C["w1c_m3_mu25_v0025_s101"]),
        ("W1C*", W1C["w1c_m3_mu00_v005_s101"], W1C["w1c_m3_mu00_v0025_s101"]),
    ]
    n_same = 0
    for wave, f_, s_ in pairs:
        tf, ts = tau2(f_), tau2(s_)
        sign = "slower -> lower tau2" if ts < tf else "slower -> higher tau2"
        n_same += int(ts < tf)
        dz = (s_["z_lid_load_target_um"] - f_["z_lid_load_target_um"]) / f_["dx_um"]
        print(f"  {wave:4s} {f_['cells_per_d_se']}c mu{f_['mu_am_se']} Mach {f_['platen_mach']} -> {s_['platen_mach']}: "
              f"phi {f_['phi_at_target']} -> {s_['phi_at_target']} · tau2 {tf} -> {ts} · rel {round(abs(tf - ts) / ts, 4)} · "
              f"d z_lid {dz:+.3f} dx · {sign}")
    print(f"  same sign (slower -> lower tau2 and higher phi?): tau2 {n_same}/{len(pairs)} · "
          f"phi {sum(int(s_['phi_at_target'] > f_['phi_at_target']) for _, f_, s_ in pairs)}/{len(pairs)}"
          "   (* W1C = old density generation: sign only, magnitudes not comparable)")
    print("  hold relaxation (p_top_at_target - p_top_hold_end) / p_top_at_target, and p_bot/p_top at hold end:")
    groups: dict[float, list[float]] = {}
    for label, dset in (("W1E", E), ("W1D", W1D), ("W1C*", W1C)):
        for stem, a in sorted(dset.items()):
            relax = (a["p_top_at_target_gpa"] - a["p_top_hold_end_gpa"]) / a["p_top_at_target_gpa"]
            ratio = a["p_bot_hold_end_gpa"] / a["p_top_hold_end_gpa"] if a.get("p_bot_hold_end_gpa") else float("nan")
            groups.setdefault(a["platen_mach"], []).append(relax)
            print(f"    {label:4s} {stem:32s} Mach {a['platen_mach']:<7} {a['cells_per_d_se']}c relax {relax * 100:5.1f} % · "
                  f"p_bot/p_top(hold end) {ratio:.3f}")
    for mach in sorted(groups):
        vals = groups[mach]
        print(f"    Mach {mach}: n {len(vals)} · relax {min(vals) * 100:.1f} – {max(vals) * 100:.1f} %")

    # ------------------------------------------------------------------ S6
    print("\n[S6] trigger timing (load trace, stride 300 substeps): force balance at target, 'hover' time, top->bottom lag")
    print(f"  hover = time from the last load row with p_top < {P_JUMP_GPA} GPa to the load_target row (producer time units)")
    print(f"  lag   = best k in 0..{XCORR_MAX_LAG} of corr(diff p_top[t], diff p_bot[t+k]) over the last {XCORR_ROWS} load rows")
    table = []
    for label, dset in (("W1E", E), ("W1D", W1D)):
        for stem, a in sorted(dset.items()):
            tr = a["trace"]
            load_rows = [r for r in tr if r.get("phase") == "load"]
            tgt = [r for r in tr if r.get("phase") == "load_target"][0]
            pt = np.array([r["p_top_gpa"] for r in load_rows])
            pb = np.array([r["p_bot_gpa"] for r in load_rows])
            stp = np.array([r["step"] for r in load_rows])
            stride = int(np.median(np.diff(stp)))
            below = np.where(pt < P_JUMP_GPA)[0]
            hover_sub = int(tgt["step"] - stp[below[-1]]) if len(below) else None
            n = min(XCORR_ROWS, len(pt) - 1)
            da, db = np.diff(pt[-n:]), np.diff(pb[-n:])
            best = None
            for k in range(0, XCORR_MAX_LAG + 1):
                c = float(np.corrcoef(da, db)[0, 1]) if k == 0 else float(np.corrcoef(da[:-k], db[k:])[0, 1])
                if best is None or c > best[1]:
                    best = (k, c)
            dt = a["dt"]
            row = dict(label=label, stem=stem, mach=a["platen_mach"], cells=a["cells_per_d_se"], seed=a["seed"],
                       fb=a["force_balance_rel_at_target"], dp=tgt["p_bot_gpa"] - tgt["p_top_gpa"],
                       hover_sub=hover_sub, hover_t=hover_sub * dt if hover_sub is not None else None,
                       lag_rows=best[0], lag_corr=best[1], lag_t=best[0] * stride * dt, stride=stride)
            table.append(row)
            print(f"  {label} {stem:32s} Mach {row['mach']:<7} {row['cells']}c s{row['seed']} FB {row['fb'] * 100:5.2f} % · "
                  f"p_bot-p_top {row['dp']:+.5f} · hover {hover_sub} sub = {row['hover_t']:.3f} · lag {best[0]} rows "
                  f"(corr {best[1]:.3f}) = {row['lag_t']:.3f}")
    long_h = [r for r in table if r["hover_t"] is not None and r["hover_t"] >= 0.28]
    short_h = [r for r in table if r["hover_t"] is not None and r["hover_t"] <= 0.13]
    mid_h = [r for r in table if r["hover_t"] is not None and 0.13 < r["hover_t"] < 0.28]
    print(f"  hover >= 0.28: n {len(long_h)} · FB {min(r['fb'] for r in long_h) * 100:.2f} – {max(r['fb'] for r in long_h) * 100:.2f} %")
    print(f"  hover <= 0.13: n {len(short_h)} · FB {min(r['fb'] for r in short_h) * 100:.2f} – {max(r['fb'] for r in short_h) * 100:.2f} % · "
          f"FB < 0.04: {[r['stem'] for r in short_h if r['fb'] < 0.04]}")
    print(f"  0.13 < hover < 0.28: n {len(mid_h)}")
    lags = {}
    for r in table:
        lags.setdefault(r["cells"], set()).add((r["lag_rows"], round(r["lag_t"], 3)))
    print(f"  lag by grid (rows, time): {dict(sorted(lags.items()))}")
    lo_b, hi_b = 0.0, float("inf")
    for cells in sorted(lags):
        if len(lags[cells]) != 1:
            print(f"    {cells}c: more than one best lag {sorted(lags[cells])} — bound not computed")
            continue
        k_rows = next(iter(lags[cells]))[0]
        dt_c = next(r for r in table if r["cells"] == cells and r["lag_rows"] == k_rows)
        row_t = dt_c["stride"] * (E.get(dt_c["stem"]) or W1D.get(dt_c["stem"]))["dt"]
        lo_b, hi_b = max(lo_b, (k_rows - 0.5) * row_t), min(hi_b, (k_rows + 0.5) * row_t)
        print(f"    {cells}c: best {k_rows} rows · one row = {row_t:.6f} -> lag in [{(k_rows - 0.5) * row_t:.4f}, {(k_rows + 0.5) * row_t:.4f}]")
    print(f"  intersection over grids: lag in [{lo_b:.4f}, {hi_b:.4f}] producer time units "
          "(a lag fixed in substeps would give the same row count on every grid)")
    for mach in sorted({r["mach"] for r in table}):
        fbs = [r["fb"] for r in table if r["mach"] == mach]
        print(f"  Mach {mach}: n {len(fbs)} · FB {min(fbs) * 100:.2f} – {max(fbs) * 100:.2f} %")
    print("  robustness (same 18 arms): hover level and correlation window varied")
    traces = []
    for _label, dset in (("W1E", E), ("W1D", W1D)):
        for stem, a in sorted(dset.items()):
            tr = a["trace"]
            lr = [r for r in tr if r.get("phase") == "load"]
            tg = [r for r in tr if r.get("phase") == "load_target"][0]
            traces.append((stem, a, lr, tg))
    for level in (0.26, 0.27, 0.28):
        long_fb, short_fb, n_mid = [], [], 0
        for stem, a, lr, tg in traces:
            pt = np.array([r["p_top_gpa"] for r in lr])
            stp = np.array([r["step"] for r in lr])
            below = np.where(pt < level)[0]
            ht = (tg["step"] - stp[below[-1]]) * a["dt"] if len(below) else None
            if ht is None:
                continue
            if ht >= 0.28:
                long_fb.append(a["force_balance_rel_at_target"])
            elif ht <= 0.13:
                short_fb.append(a["force_balance_rel_at_target"])
            else:
                n_mid += 1
        print(f"    level {level} GPa: hover >= 0.28 n {len(long_fb)} FB max {max(long_fb) * 100:.2f} % · "
              f"hover <= 0.13 n {len(short_fb)} FB {min(short_fb) * 100:.2f} – {max(short_fb) * 100:.2f} % "
              f"(n with FB >= 0.04: {sum(f >= 0.04 for f in short_fb)}) · in between n {n_mid}")
    for window in (60, 120, 200):
        by_grid: dict[int, set] = {}
        for stem, a, lr, tg in traces:
            pt = np.array([r["p_top_gpa"] for r in lr])
            pb = np.array([r["p_bot_gpa"] for r in lr])
            n = min(window, len(pt) - 1)
            da, db = np.diff(pt[-n:]), np.diff(pb[-n:])
            cs = [float(np.corrcoef(da, db)[0, 1]) if k == 0 else float(np.corrcoef(da[:-k], db[k:])[0, 1])
                  for k in range(0, XCORR_MAX_LAG + 1)]
            k_best = int(np.argmax(cs))
            by_grid.setdefault(a["cells_per_d_se"], set()).add(k_best)
        print(f"    window {window} rows: best lag rows by grid {dict(sorted(by_grid.items()))}")
    print("  seed 101 / 202 / 303 p_bot at target by grid (the 'high p_bot' seed):")
    for cells, names in ((6, ("w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v0025_s202", "w1d_m3_mu25_v0025_s303")),
                         (8, (ARM["base"], ARM["s202"], ARM["s303"]))):
        vals = [(W1D.get(nm) or E.get(nm))["p_bot_at_target_gpa"] for nm in names]
        print(f"    {cells}c: {vals}")
    print("  last 6 load rows + target (p_top / p_bot GPa) for the three 8c seeds:")
    for stem in (ARM["base"], ARM["s202"], ARM["s303"]):
        tr = E[stem]["trace"]
        rows6 = [r for r in tr if r.get("phase") == "load"][-6:] + [r for r in tr if r.get("phase") == "load_target"]
        print(f"    {SYM[stem]} {stem}: " + " | ".join(f"{r['step']}: {r['p_top_gpa']}/{r['p_bot_gpa']}" for r in rows6))

    # ------------------------------------------------------------------ S7
    print("\n[S7] yardsticks from the receipts (producer time units; t_hold_phys is in the same unit)")
    for stem in (ARM["c6"], ARM["base"], ARM["c10"], ARM["vhalf"]):
        a = E[stem]
        c_p = a["v_wall"] / a["platen_mach"]
        h_box = a["z_bed_load_um"] / a["box_um"][0]
        transit = h_box / c_p
        trig = 3 * 20 * a["dt"]
        print(f"  {SYM[stem]} {a['cells_per_d_se']}c Mach {a['platen_mach']}: c_p = v_wall/Mach = {c_p:.4f} box/time · bed h = {h_box:.4f} box ·"
              f" one-way P-wave transit {transit:.4f} ({transit / a['dt']:.0f} substeps) · trigger window 3 frames x 20 = {trig:.4f} ·"
              f" hold t_hold_phys {a['t_hold_phys']} ({a['steps_hold']} substeps) · lid travel per transit "
              f"{a['v_wall'] * transit * a['box_um'][0] / a['dx_um']:.3f} dx")
    for stem in (ARM["base"], ARM["vhalf"]):
        a = E[stem]
        tr = [r for r in a["trace"] if r.get("phase") == "load"]
        idx = [i for i, r in enumerate(tr) if r["p_top_gpa"] >= 0.23]
        first = tr[idx[0]]["step"] if idx else None
        print(f"  {SYM[stem]} share of load substeps after p_top first reached 0.23 GPa: "
              f"{(a['steps_load'] - first) / a['steps_load'] * 100:.2f} % ({a['steps_load'] - first} of {a['steps_load']})")

    # ------------------------------------------------------------------ S8
    print("\n[S8] cost from the receipts (RTX 3090 · one computation per card)")
    tot = 0.0
    for stem, a in sorted(E.items()):
        ws = st["arms"][stem]["wall_s"]
        tot += a["total_s"]
        print(f"  {SYM[stem]} {stem:32s} total_s {a['total_s']:>9} ({a['total_s'] / 3600:.2f} h) · wall_s {ws} · "
              f"steps load/hold/unload {a['steps_load']}/{a['steps_hold']}/{a['steps_unload']} · steps/s {a['steps_per_sec']} · "
              f"vram_est {a['vram_est']['total_est_gb']} GB")
    sacct = sacct_path.read_text(encoding="utf-8").split("|")
    print(f"  sum of arm total_s = {tot:.1f} s = {tot / 3600:.2f} GPU-h · job 399839 elapsed {sacct[3]} on 3 cards")
    v8 = [E[s]["total_s"] for s in (ARM["base"], ARM["sh05"], ARM["s202"], ARM["s303"], ARM["mu00"])]
    vh_s = E[ARM["vhalf"]]["total_s"]
    c10_s = E[ARM["c10"]]["total_s"]
    r_ref = c10_s / E[ARM["base"]]["total_s"]
    p_ref = math.log(r_ref) / math.log(10 / 8)
    print(f"  8c Mach 0.0025 arms (5): {min(v8):.0f} – {max(v8):.0f} s ({min(v8) / 3600:.2f} – {max(v8) / 3600:.2f} h)")
    print(f"  8c Mach 0.00125 (②): {vh_s:.0f} s ({vh_s / 3600:.2f} h) · ratio to ① {vh_s / E[ARM['base']]['total_s']:.3f}")
    print(f"  10c Mach 0.0025 (③): {c10_s:.0f} s ({c10_s / 3600:.2f} h) · ratio to ① {r_ref:.3f} = 1.25^{p_ref:.2f}")
    est = dict(
        v4_8c=2 * vh_s, c10_vhalf=c10_s * vh_s / E[ARM["base"]]["total_s"], c12_v=c10_s * 1.2 ** p_ref,
    )
    print(f"  [추정] 8c Mach 0.000625 (v/4) ≈ 2 x ② = {est['v4_8c']:.0f} s ({est['v4_8c'] / 3600:.2f} h) · load steps ≈ 4 x ① "
          f"= {4 * E[ARM['base']]['steps_load']} > registered --max-load-steps 480000")
    print(f"  [추정] 10c Mach 0.00125 ≈ ③ x (②/①) = {est['c10_vhalf']:.0f} s ({est['c10_vhalf'] / 3600:.2f} h)")
    print(f"  [추정] 12c Mach 0.0025 ≈ ③ x 1.2^{p_ref:.2f} = {est['c12_v']:.0f} s ({est['c12_v'] / 3600:.2f} h) · vram ≈ "
          f"{E[ARM['c10']]['vram_est']['total_est_gb'] * 1.2 ** 3:.2f} GB")

    # ------------------------------------------------------------------ S9
    print("\n[S9] ANALYZE_STATE reproduction check (Wave 1C · r_gb = 0 · same npz as the receipt)")
    n_same = 0
    for p in anz_files:
        stem = p.name[len("anz_"):-len("_rgb0.json")]
        an = load(p)
        t_an = an["analysis"]["tau2_bulk_fv"]
        t_rc = tau2(W1C[stem])
        n_same += int(t_an == t_rc)
        print(f"  {stem}: ANALYZE_STATE tau2 {t_an} · receipt tau2 {t_rc} · equal {t_an == t_rc}")
    print(f"  equal {n_same}/{len(anz_files)}")

    # ------------------------------------------------------------------ S10
    print("\n[S10] registration §6 predictions vs Wave 1E results (report-only)")
    print(f"  §6-1 shift d_phi predicted 0.0042–0.0049 for |dh/dx| 0.50–0.58 -> observed {r5(sh_dphi)} at {round(float(dh_over), 4)}")
    print(f"  §6-2 8c->10c predicted |d_phi| 0.0060–0.0078 · |d_fam| 0.044–0.057 · rel_tau2 0.21–0.29 -> observed "
          f"{r5(gr_dphi)} · {r5(gr_dfam)} · {r5(gr_tau)}")
    print(f"  §6-3 most likely recontact = ② -> observed ② recontact {E[ARM['vhalf']]['recontact_after_detach']} · "
          f"⑦ recontact {E[ARM['c6']]['recontact_after_detach']}")
    print(f"  §6-4 ② KE_AM/W ≈ 0.0017 -> observed {E[ARM['vhalf']]['ke_am_over_wext_target']}")
    pp12 = parity(b, s2)
    print(f"  §6-5 seed pair p_bot parity 'may be better than 6c' (6c Wave 1D: 0.113 / 0.148) -> observed {r5(pp12['bot'])} "
          f"(both 8c development arms behind the prediction were seed 101)")
    # ------------------------------------------------------------------ S11
    print("\n[S11] plan arithmetic (plan_after_hold_20261208.md · 추정 = assumptions stated on each line)")
    h = 3600.0
    v_arms = [E[s]["total_s"] / h for s in (ARM["base"], ARM["sh05"], ARM["s202"], ARM["s303"], ARM["mu00"])]
    v_lo, v_hi = min(v_arms), max(v_arms)
    v_mid = 2.4
    vh_nom = E[ARM["vhalf"]]["total_s"] / h
    vh_worst = 25100.0 / h   # registration §3: unload runs to its cap (estimate in the registration, not measured)
    sps = [E[s]["steps_per_sec"] for s in (ARM["base"], ARM["vhalf"])]
    load4 = 4 * E[ARM["base"]]["steps_load"]
    hold8 = E[ARM["base"]]["steps_hold"]
    ul_vh = E[ARM["vhalf"]]["steps_unload"]
    ul_ratio = E[ARM["vhalf"]]["steps_unload"] / E[ARM["base"]]["steps_unload"]
    ul_cap4 = 2 * 211257     # registration §3 unload cap at Mach 0.00125, doubled for Mach 0.000625 [추정]
    v4_lo = (load4 + hold8 + 2 * ul_vh) / max(sps) / h
    v4_hi = (load4 + hold8 + ul_ratio * ul_vh) / min(sps) / h
    v4_worst = (load4 + hold8 + ul_cap4) / (sum(sps) / 2) / h
    v4_nom = 2 * vh_nom
    print(f"  8c Mach 0.0025 arm {v_lo:.2f}–{v_hi:.2f} h (used {v_mid}) · 8c Mach 0.00125 {vh_nom:.2f} h (worst {vh_worst:.2f} h · registration §3)")
    print(f"  8c Mach 0.000625: load ≈ 4 x {E[ARM['base']]['steps_load']} = {load4} · unload ≈ {2 * ul_vh}–{ul_ratio * ul_vh:.0f} "
          f"(x2 or x{ul_ratio:.2f} of ②) · steps/s {min(sps)}–{max(sps)} -> {v4_lo:.2f}–{v4_hi:.2f} h · nominal 2 x ② = {v4_nom:.2f} h · "
          f"worst (unload cap {ul_cap4}) ≈ {v4_worst:.2f} h")
    c10_h = E[ARM["c10"]]["total_s"] / h
    c10_vh = c10_h * vh_nom / (E[ARM["base"]]["total_s"] / h)
    opt = {
        "Q-1 (v/4 s101)": (v4_nom, v4_worst),
        "Q-2 (v: 0.25, 0.75 · v/2: 0.25, 0.5, 0.75)": (2 * v_mid + 3 * vh_nom, 2 * v_hi + 3 * vh_worst),
        "S-2 (v: 0.25, 0.75)": (2 * v_mid, 2 * v_hi),
        "S-3 (10c 0.5 dx)": (c10_h, None),
        "D-1 (v/2: s202, s303)": (2 * vh_nom, 2 * vh_worst),
        "(가) = D-1 + S-2": (2 * vh_nom + 2 * v_mid, 2 * vh_worst + 2 * v_hi),
        "(나) = Q-1 + D-1 + S-2 + v/2 0.5 dx": (v4_nom + 3 * vh_nom + 2 * v_mid, v4_worst + 3 * vh_worst + 2 * v_hi),
        "(다) = (나) + v/4 0.5 dx + 10c v/2": (2 * v4_nom + 3 * vh_nom + 2 * v_mid + c10_vh, None),
    }
    for name, (nom, worst) in opt.items():
        ws = f" · worst {worst:.1f}" if worst is not None else ""
        print(f"  {name}: {nom:.1f} GPU-h{ws}")
    lanes = {
        "card 0: v/4 s101": ([v4_nom], [v4_worst]),
        "card 1: v/2 s202 -> v 0.25 -> v 0.75": ([vh_nom, v_mid, v_mid], [vh_worst, v_hi, v_hi]),
        "card 2: v/2 s303 -> v/2 0.5 dx": ([vh_nom, vh_nom], [vh_worst, vh_worst]),
    }
    walls = []
    for name, (nom, worst) in lanes.items():
        walls.append((sum(nom), sum(worst)))
        print(f"  (나) {name}: {sum(nom):.2f} h (worst {sum(worst):.2f} h)")
    print(f"  (나) wall ≈ {max(w[0] for w in walls):.2f} h (v/4 upper estimate {v4_hi:.2f} h) · worst {max(w[1] for w in walls):.2f} h "
          f"-> --time = 2 x worst ≈ {2 * max(w[1] for w in walls):.1f} h")
    print(f"  (가) wall ≈ {max(vh_nom, vh_nom, 2 * v_mid):.2f} h (worst {max(vh_worst, 2 * v_hi):.2f} h)")
    print(f"  (다) 4-card wall ≈ {max(c10_vh, v4_nom + v_mid, v4_nom + v_mid, 3 * vh_nom):.2f} h")
    print(f"  10c Mach 0.00125 ≈ {c10_vh:.2f} h")
    print(f"  S-2 at Mach 0.00125 instead: 2 x {vh_nom:.2f} = {2 * vh_nom:.2f} GPU-h (+{2 * vh_nom - 2 * v_mid:.2f}) · "
          f"(나) card 1 would be {vh_nom + 2 * vh_nom:.2f} h")
    pred_qs = float(qs_tau) * (0.0631 / 0.0953)
    print(f"  Q-1 prediction: rel_tau2(v/2 vs v/4) ≈ {float(qs_tau):.5f} x (0.0631 / 0.0953 = {0.0631 / 0.0953:.4f}) = {pred_qs:.4f} "
          "(Wave 1D 6c mu=0 ladder ratio moved to 8c mu=0.25 · 추정)")
    approach = E[ARM["base"]]["steps_load"] - 139500   # first load row with p_top >= 0.23 GPa in ① (S7)
    print(f"  Q-4: final approach (p_top >= 0.23 GPa) = {approach} substeps of ①; at v/4 that segment needs x4 -> "
          f"+{3 * approach} substeps ≈ {3 * approach / E[ARM['base']]['steps_per_sec'] / 60:.1f} min")
    long_hold = 0.6 / E[ARM["base"]]["dt"]
    print(f"  D-3: hold 0.6 time units at 8c = {long_hold:.0f} substeps (now {hold8}) -> +{long_hold - hold8:.0f} substeps "
          f"≈ {(long_hold - hold8) / E[ARM['base']]['steps_per_sec'] / 60:.1f} min per arm")
    he = abs(D(b["p_bot_hold_end_gpa"]) - D(s2["p_bot_hold_end_gpa"])) / TARGET
    he3 = abs(D(b["p_bot_hold_end_gpa"]) - D(s3["p_bot_hold_end_gpa"])) / TARGET
    print(f"  hold-end p_bot parity (NOT a registered estimator · check only): s101-s202 {r5(he)} · s101-s303 {r5(he3)}")

    print("\nend · exit", 0 if not MISMATCHES else 1)
    return 0 if not MISMATCHES else 1


if __name__ == "__main__":
    sys.exit(main())
