#!/usr/bin/env python3
"""Independent cross-verification script for W1E-S0-1209.

Recomputes every stage-0 share, identity, route rule, C0 reproduction,
derived table (tau2_by_rule, pairs, C1, seeds, mu00, 3-level), and
evaluator comparison directly from the committed Wave 1E receipts and
stage-0 receipts, WITHOUT importing suyoung_3d_wave1e_stage0.py.
"""

import copy
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import numpy as np


REPO = Path(__file__).resolve().parents[3]
STAGE0_DIR = REPO / "docs/data/suyoung_3d_wave1e_stage0_20261209"
LAB_PATH = STAGE0_DIR / "labpc/stage0_labpc_receipt.json"
IBB_PATH = STAGE0_DIR / "ibb/stage0_ibb_receipt.json"
REP_PATH = STAGE0_DIR / "stage0_report.json"
EVID_REP_PATH = Path(__file__).resolve().parent / "stage0_report.json"
W1E_OUT = REPO / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out"
EVAL_PATH = REPO / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/eval_all_399839.json"
TOOL_PATH = REPO / "scripts/suyoung_3d_wave1e_stage0.py"
BM_PATH = REPO / "scripts/suyoung_3d_am_benchmark.py"
S3D_PATH = REPO / "scripts/suyoung_3d_stage4_dev.py"
REG_DOC = REPO / "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md"

EXPECTED_SHA = {
    "labpc_receipt": "294b6350d2f32ac71daf71721a2da3537132de1047a5c58af0f36ceece8aa114",
    "ibb_receipt": "bc335b87f5c6764e5b847e094072fece40fc8362ca14e4d9bd65d26c9107dfeb",
    "stage0_report": "a0a7a84a0dc57891adfc6d8bb303ba85a2ff7b11f9a071b82758ca8120e4d16e",
    "tool": "9fecfb2efcfcd1b4d91f362e285b402861cd53c56fd5b57397d58435da930924",
    "bm": "3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107",
    "s3d": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "registry": "95551af220120dea2613294a4439d6a83f4208f2df3f5a4febb7e4f343a5c058",
    "case_plan": "6ae39b91d3f78989218195d9a1dcfa486b4c913ffdf6086024bee487732da0ef",
}

A1 = "w1e_m3_mu25_v0025_8c_s101"
A2 = "w1e_m3_mu25_v00125_8c_s101"
A3 = "w1e_m3_mu25_v0025_10c_s101"
A4 = "w1e_m3_mu25_v0025_8c_sh05"
A5 = "w1e_m3_mu25_v0025_8c_s202"
A6 = "w1e_m3_mu25_v0025_8c_s303"
A7 = "w1e_m3_mu25_v0025_6c_s101"
A8 = "w1e_m3_mu00_v0025_8c_s101"

ARM_SPEC = [
    ("①", "labpc", A1, 160, 8, 4, [0.0, 0.0, 0.0]),
    ("②", "labpc", A2, 160, 8, 4, [0.0, 0.0, 0.0]),
    ("③", "labpc", A3, 200, 10, 5, [0.0, 0.0, 0.0]),
    ("④", "labpc", A4, 160, 8, 4, [0.5, 0.5, 0.5]),
    ("⑤", "ibb", A5, 160, 8, 4, [0.0, 0.0, 0.0]),
    ("⑥", "ibb", A6, 160, 8, 4, [0.0, 0.0, 0.0]),
    ("⑦", "ibb", A7, 120, 6, 3, [0.0, 0.0, 0.0]),
    ("⑧", "ibb", A8, 160, 8, 4, [0.0, 0.0, 0.0]),
]

C0_EXACT_KEYS = (
    "vox_grid", "tau_grid", "phi_se_voxel", "phi_am_voxel", "eps_voxel",
    "eps_z_10bins", "se_percolating", "fv_converged", "se_grain_ids_valid",
    "n_se_vox_gid_bspline_filled", "downsample_used", "r_gb", "dx_um",
)
ANZ_EXTRA_KEYS = ("state_loaded", "grid_origin_shift_dx", "pack_sha256", "am_model")
OFFSETS = ("0", "0.25", "0.5", "0.75")

HYGIENE_RE = re.compile(
    "|".join([
        "/" + "lustre" + "/",
        "/" + "home" + "/",
        "/" + "Users" + "/",
        r"[A-Za-z]:\\",
        "~" + "/",
        "@",
        r"192\.168\.",
        r"10\.\d+\.\d+\.\d+",
    ]),
    re.IGNORECASE,
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canon_sha256(obj) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii"))


def dec(v) -> Decimal:
    return Decimal(str(v))


def rel_tau2(ta, tb, ref: str) -> float:
    r = dec(tb) if ref == "b" else dec(ta)
    return round(float(abs(dec(ta) - dec(tb)) / r), 6)


def f32_floor_k(nx: int, z_floor_box: float) -> int:
    dx32 = np.float32(1.0 / float(nx))
    zf32 = np.float32(float(z_floor_box))
    k = 0
    while np.float32(np.float32(k + 1) * dx32) <= zf32:
        k += 1
    return k


def main() -> int:
    print("W1E-S0-1209 INDEPENDENT VERIFICATION")
    print("=" * 72)

    lab = json.loads(LAB_PATH.read_text(encoding="utf-8"))
    ibb = json.loads(IBB_PATH.read_text(encoding="utf-8"))
    rep = json.loads(REP_PATH.read_text(encoding="utf-8"))
    ev = json.loads(EVAL_PATH.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # [V1] File hashes, hygiene, REPORT reproduction, CASES hashes
    # ------------------------------------------------------------------
    print("\n[V1] INTEGRITY, REPORT REPRODUCTION, CASES, HYGIENE")
    for name, path, want in (
        ("labpc_receipt", LAB_PATH, EXPECTED_SHA["labpc_receipt"]),
        ("ibb_receipt", IBB_PATH, EXPECTED_SHA["ibb_receipt"]),
        ("stage0_report", REP_PATH, EXPECTED_SHA["stage0_report"]),
        ("tool", TOOL_PATH, EXPECTED_SHA["tool"]),
        ("bm", BM_PATH, EXPECTED_SHA["bm"]),
        ("s3d", S3D_PATH, EXPECTED_SHA["s3d"]),
    ):
        got = sha256_file(path)
        print(f"  sha256 {name:14s}: match={got == want} ({got})")

    evid_rep_eq = EVID_REP_PATH.is_file() and EVID_REP_PATH.read_bytes() == REP_PATH.read_bytes()
    print(f"  evidence stage0_report.json byte_equal_committed={evid_rep_eq}")

    with tempfile.TemporaryDirectory() as td:
        tmp_rep = Path(td) / "stage0_report.json"
        r = subprocess.run(
            [sys.executable, "-B", str(TOOL_PATH), "REPORT", "--labpc", str(LAB_PATH), "--ibb", str(IBB_PATH), "--out", str(tmp_rep)],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        lf_eq = tmp_rep.read_bytes().replace(b"\r\n", b"\n") == REP_PATH.read_bytes()
        print(f"  REPORT cli rerun: rc={r.returncode} lf_norm_byte_equal={lf_eq}")

    tool_src = TOOL_PATH.read_text(encoding="utf-8")
    write_atomic_line = [ln.strip() for ln in tool_src.splitlines() if "tmp.write_text(" in ln][0]
    print(f"  _write_json_atomic newline_lf_explicit={'newline=' in write_atomic_line} ({write_atomic_line})")

    for site in ("labpc", "ibb"):
        r = subprocess.run(
            [sys.executable, "-B", str(TOOL_PATH), "CASES", "--site", site],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        cobj = json.loads(r.stdout)
        print(
            f"  CASES {site:5s}: n_cases={len(cobj['cases'])} n_anz={len(cobj['analyze_state'])} "
            f"case_plan_eq={cobj['case_plan_sha256'] == EXPECTED_SHA['case_plan']} "
            f"registry_eq={cobj['registry_sha256'] == EXPECTED_SHA['registry']}"
        )

    cr_total = 0
    hyg_total = 0
    stage0_files = sorted(p for p in STAGE0_DIR.rglob("*") if p.is_file())
    for p in stage0_files:
        raw = p.read_bytes()
        cr_total += raw.count(13)
        hyg_total += len(HYGIENE_RE.findall(raw.decode("utf-8")))
    print(f"  stage0_dir hygiene scan: files={len(stage0_files)} CR={cr_total} HYGIENE_HITS={hyg_total}")

    # ------------------------------------------------------------------
    # [V2] Independent ARMS reconstruction & C0 vs Wave 1E return_399839
    # ------------------------------------------------------------------
    print("\n[V2] INDEPENDENT ARMS RECONSTRUCTION & C0 REPRODUCTION (8/8)")
    all_res = {x["case_id"]: x for x in lab["results"] + ibb["results"]}
    recon_arms = {}
    c0_all_ok = True
    for sym, site, arm, nx, cells, z_base, shift in ARM_SPEC:
        orig = json.loads((W1E_OUT / f"{arm}.json").read_text(encoding="utf-8"))
        vl = orig["voxel_load"]
        vl_subset = {k: vl[k] for k in C0_EXACT_KEYS + ("tau2_bulk_fv", "sigma_se_rel_fv")}
        vl_sha = canon_sha256(vl)
        zf = orig["z_floor_box"]
        zlid = orig["z_after_load_box"]
        dx = 1.0 / float(nx)
        k_f32 = f32_floor_k(nx, zf)
        u = (zlid - zf) / dx
        nz_rec = max(4, int(round(u)))
        nz_floor = int(math.floor(u))
        nz_real = int(round((zlid - float(k_f32) * dx) / dx))
        recon_arms[arm] = dict(
            symbol=sym, site=site, file=f"{arm}.npz", npz_sha256=orig["state_npz_sha256"],
            nx=nx, ny=nx, cells_per_d_se=cells, box_um=[20.0, 20.0, 18.0], z_base_cells=z_base,
            grid_origin_shift_dx=list(shift), k_floor_f32=k_f32, nz_receipt=nz_rec,
            nz_top_floor=nz_floor, nz_real_floor=nz_real,
            receipt=dict(z_floor_box=zf, z_after_load_box=zlid, voxel_load=vl_subset, voxel_load_canon_sha256=vl_sha),
        )

        c0_m = all_res[f"C0__{arm}"]["metrics"]
        ex13 = all(c0_m.get(k) == vl.get(k) for k in C0_EXACT_KEYS)
        tau_d = abs(dec(c0_m["tau2_bulk_fv"]) - dec(vl["tau2_bulk_fv"]))
        sig_d = abs(dec(c0_m["sigma_se_rel_fv"]) - dec(vl["sigma_se_rel_fv"]))
        canon_eq = canon_sha256(c0_m) == vl_sha
        c0_all_ok = c0_all_ok and ex13 and tau_d == 0 and sig_d == 0 and canon_eq
        print(
            f"  {sym} {arm}: exact13={ex13} tau_d={tau_d} sig_d={sig_d} full_canon={canon_eq} "
            f"k_f32={k_f32} nz=(rec:{nz_rec},floor:{nz_floor},real:{nz_real})"
        )

    recon_reg_sha = canon_sha256(recon_arms)
    print(f"  reconstructed ARMS canon_sha256 == registered registry_sha256: {recon_reg_sha == EXPECTED_SHA['registry']} ({recon_reg_sha})")
    print(f"  C0 8/8 direct match against return_399839/out/*.json: {c0_all_ok}")

    # ------------------------------------------------------------------
    # [V3] Technical gates: C1R, C0<->C4 rgb0, inputs, cases, C4 12/12
    # ------------------------------------------------------------------
    print("\n[V3] TECHNICAL GATES (C1R, C0<->C4, INPUTS, CASES, C4 12/12)")
    roll = lab["checks"]["roll"]
    print(
        f"  C1R: arm={roll['arm']} shift={roll['shift_cells']} n_cells={roll['n_cells']} "
        f"n_mismatch={roll['n_mismatch']} tau_d={roll['tau2_abs_diff']} sig_d={roll['sigma_abs_diff']} status={roll['status']}"
    )
    for tag, d in (("labpc", lab), ("ibb", ibb)):
        inp_ok = all(
            i["sha256_ok"] and i["sha256"] == i["sha256_expected"] == i["sha256_after"]
            and i["n_name_matches"] == 1 and i["n_sha256_matches"] == 1
            for i in d["inputs"]
        )
        comp = [x for x in d["results"] if x["computed"]]
        same = [x for x in d["results"] if not x["computed"]]
        fv_ok = sum(1 for x in comp if x["ok"] and (x["metrics"] or {}).get("fv_converged"))
        errs = sum(1 for x in comp if x["error"] is not None)
        print(
            f"  {tag:5s}: status={d['status']} rc={d['rc']} stop={len(d['stop_codes'])} flags={len(d['checks']['technical_flags'])} "
            f"reg_overridden={d['registry_overridden']} prod_ok={d['producer_ok']} "
            f"inputs_4_4_ok={inp_ok} computed={len(comp)} same_as={len(same)} fv_conv={fv_ok}/{len(comp)} errs={errs} "
            f"time=[{d['started_utc']}..{d['finished_utc']}] sec={d['resources']['total_seconds']} "
            f"rss_mb=(self:{d['resources']['peak_rss_mb_self']},child:{d['resources']['peak_rss_mb_children']})"
        )

    c0_c4_ok = 0
    c4_conv_ok = 0
    c4_max_iters = 0
    c4_max_res = 0.0
    for a in lab["analyze_state"]:
        ana = a["analysis"]
        if a["rc"] == 0 and ana["fv_converged"] and ana["se_percolating"]:
            c4_conv_ok += 1
        c4_max_iters = max(c4_max_iters, int(ana["fv_iters"]))
        c4_max_res = max(c4_max_res, float(ana["fv_rel_res"]))
        if a["tag"] == "rgb0":
            c0m = all_res[f"C0__{a['arm']}"]["metrics"]
            stripped = {k: v for k, v in ana.items() if k not in ANZ_EXTRA_KEYS}
            eq = canon_sha256(stripped) == canon_sha256(c0m)
            if eq:
                c0_c4_ok += 1
        print(
            f"  C4 {a['case_id']}: rc={a['rc']} fv_conv={ana['fv_converged']} iters={ana['fv_iters']} "
            f"rel_res={ana['fv_rel_res']} flux_imb={ana['fv_flux_imbalance']} tau2={ana['tau2_bulk_fv']} r_gb={ana['r_gb']}"
        )
    print(f"  C4 summary: rc0_conv={c4_conv_ok}/12 c0_vs_rgb0_eq={c0_c4_ok}/4 max_iters={c4_max_iters}(<5000) max_rel_res={c4_max_res}")

    # ------------------------------------------------------------------
    # [V4] Independent shares, route rule, and order sensitivity (Q4-Q6)
    # ------------------------------------------------------------------
    print("\n[V4] INDEPENDENT SHARES, ROUTE RULE, ORDER SENSITIVITY")
    share_ids = {
        "T1": f"C0__{A1}",
        "T4": f"C0__{A4}",
        "T4w": f"C2__{A4}__window_of_{A1}",
        "T4wx": f"C2X__{A4}__window_of_{A1}__xy_-0.5_-0.5",
        "T1w": f"C2__{A1}__window_of_{A4}",
        "T1x": f"C1__{A1}__xy_0.5_0.5",
        "T4x": f"C1__{A4}__xy_0.5_0.5",
    }
    T = {}
    for k, cid in share_ids.items():
        r = all_res[cid]
        T[k] = dec(r["metrics"]["tau2_bulk_fv"])
        wb = r["window_box"]
        print(f"  {k:4s}: tau2={T[k]} z0={wb['z0_cells']} nz={wb['nz']} top={wb['top_cells']} shift={r['shift_xy_dx']}")

    dtot = T["T4"] - T["T1"]
    win_a = T["T4"] - T["T4w"]
    xy_a = T["T4w"] - T["T4wx"]
    dyn_a = T["T4wx"] - T["T1"]
    chk_w = T["T1w"] - T["T1"]
    chk_x = T["T1x"] - T["T1"]
    int_w = win_a - chk_w
    int_x = xy_a - chk_x
    ratio_a = round(float(abs(win_a) / abs(dtot)), 6)
    half_dtot = Decimal("0.5") * abs(dtot)
    margin_tau2 = abs(win_a) - half_dtot

    sh_rep = rep["shares"]
    shares_exact = (
        float(dtot) == sh_rep["delta_total"]
        and float(win_a) == sh_rep["window_share"]
        and float(xy_a) == sh_rep["xy_share"]
        and float(dyn_a) == sh_rep["dynamics_share"]
        and ratio_a == sh_rep["abs_window_over_abs_total"]
        and float(chk_w) == sh_rep["window_share_check"]
        and float(chk_x) == sh_rep["xy_share_check"]
        and float(int_w) == sh_rep["interaction_window"]
        and float(int_x) == sh_rep["interaction_xy"]
        and sh_rep == lab["derived"]["shares"]
    )
    route_a = (
        "ROUTE_II_LEAN" if abs(win_a) >= half_dtot
        else ("ROUTE_I" if abs(xy_a) > abs(dyn_a) else "ROUTE_I_OR_II_FIRST_AUTHOR")
    )
    print(
        f"  Order A (registered: win->xy on A4): dtot={dtot} win={win_a} ({ratio_a}) xy={xy_a} dyn={dyn_a} "
        f"sum_eq={win_a + xy_a + dyn_a == dtot} route={route_a} matches_report={shares_exact and route_a == sh_rep['route_label']}"
    )
    print(f"    checks: win_chk={chk_w} xy_chk={chk_x} int_win={int_w} int_xy={int_x}")
    print(f"    threshold margin: |win_A| - 0.5|dtot| = {margin_tau2} tau2 (0.5|dtot|={half_dtot})")

    # Reverse order B on A4 (requires 1-cell roll assumption on A4: T4x = C1(A4, (0.5, 0.5)))
    xy_b = T["T4"] - T["T4x"]
    win_b = T["T4x"] - T["T4wx"]
    dyn_b = T["T4wx"] - T["T1"]
    ratio_b = round(float(abs(win_b) / abs(dtot)), 6)
    route_b = (
        "ROUTE_II_LEAN" if abs(win_b) >= half_dtot
        else ("ROUTE_I" if abs(xy_b) > abs(dyn_b) else "ROUTE_I_OR_II_FIRST_AUTHOR")
    )
    win_shap = (win_a + win_b) / Decimal("2")
    xy_shap = (xy_a + xy_b) / Decimal("2")
    ratio_shap = round(float(abs(win_shap) / abs(dtot)), 6)
    route_shap = (
        "ROUTE_II_LEAN" if abs(win_shap) >= half_dtot
        else ("ROUTE_I" if abs(xy_shap) > abs(dyn_a) else "ROUTE_I_OR_II_FIRST_AUTHOR")
    )
    print(
        f"  Order B (reverse xy->win on A4; assumes 1-cell roll on A4): "
        f"win={win_b} ({ratio_b}) xy={xy_b} dyn={dyn_b} sum_eq={win_b + xy_b + dyn_b == dtot} route={route_b}"
    )
    print(f"  Pure A4 (window x xy) interaction: win_A - win_B = {win_a - win_b}, xy_A - xy_B = {xy_a - xy_b}")
    print(
        f"  Shapley on A4 (assumes 1-cell roll on A4): "
        f"win={win_shap} ({ratio_shap}) xy={xy_shap} dyn={dyn_a} sum_eq={win_shap + xy_shap + dyn_a == dtot} route={route_shap}"
    )

    # ------------------------------------------------------------------
    # [V5] Independent derived tables & evaluator direct comparison (Q7)
    # ------------------------------------------------------------------
    print("\n[V5] INDEPENDENT DERIVED TABLES & EVALUATOR DIRECT MATCH")

    def resolve_m(cid: str) -> dict:
        r = all_res[cid]
        if r.get("same_as"):
            r = all_res[r["same_as"]]
        return r["metrics"]

    ind_lab_tau = {
        "receipt": {a: resolve_m(f"C0__{a}")["tau2_bulk_fv"] for a in (A1, A4, A2, A3)},
        "top_floor": {a: resolve_m(f"C3__{a}__top_floor")["tau2_bulk_fv"] for a in (A1, A4, A2, A3)},
        "top_floor_plus1": {a: resolve_m(f"C3__{a}__top_floor_plus1")["tau2_bulk_fv"] for a in (A1, A4, A2, A3)},
        "real_floor": {
            A1: resolve_m(f"C0__{A1}")["tau2_bulk_fv"],
            A4: resolve_m(f"C2__{A4}__window_of_{A1}")["tau2_bulk_fv"],
            A2: resolve_m(f"C0__{A2}")["tau2_bulk_fv"],
            A3: resolve_m(f"C0__{A3}")["tau2_bulk_fv"],
        },
    }
    ind_ibb_tau = {
        "receipt": {a: resolve_m(f"C0__{a}")["tau2_bulk_fv"] for a in (A5, A6, A7, A8)},
        "top_floor": {a: resolve_m(f"C3__{a}__top_floor")["tau2_bulk_fv"] for a in (A5, A6, A7, A8)},
        "top_floor_plus1": {a: resolve_m(f"C3__{a}__top_floor_plus1")["tau2_bulk_fv"] for a in (A5, A6, A7, A8)},
        "real_floor": {
            A5: resolve_m(f"C0__{A5}")["tau2_bulk_fv"],
            A6: resolve_m(f"C0__{A6}")["tau2_bulk_fv"],
            A7: resolve_m(f"C2P__{A7}__real_floor")["tau2_bulk_fv"],
            A8: resolve_m(f"C0__{A8}")["tau2_bulk_fv"],
        },
    }
    print(f"  tau2_by_rule exact_eq: labpc={ind_lab_tau == lab['derived']['tau2_by_rule']} ibb={ind_ibb_tau == ibb['derived']['tau2_by_rule']}")

    for sym, a in (("⑤", A5), ("⑥", A6), ("⑦", A7), ("⑧", A8)):
        tr = dec(ind_ibb_tau["receipt"][a])
        tf = dec(ind_ibb_tau["top_floor"][a])
        rf = dec(ind_ibb_tau["real_floor"][a])
        print(
            f"  ibb_tbl {sym} {a}: rec={tr} top_floor={tf} ({(tf - tr) / tr * 100:+.2f}%) "
            f"real_floor={rf} ({(rf - tr) / tr * 100:+.2f}%)"
        )

    ind_pairs = {
        rule: {
            "qs": rel_tau2(ind_lab_tau[rule][A1], ind_lab_tau[rule][A2], "b"),
            "refine": rel_tau2(ind_lab_tau[rule][A1], ind_lab_tau[rule][A3], "b"),
            "shift": rel_tau2(ind_lab_tau[rule][A1], ind_lab_tau[rule][A4], "a"),
        }
        for rule in ("receipt", "top_floor", "top_floor_plus1", "real_floor")
    }
    print(f"  pairs exact_eq (labpc & report): {ind_pairs == lab['derived']['pairs'] == rep['labpc_pairs']}")

    ind_c1 = {}
    for a in (A1, A4, A2, A3):
        ms = [resolve_m(f"C1__{a}__xy_{x}_{y}") for x in OFFSETS for y in OFFSETS]
        arr = np.asarray([m["tau2_bulk_fv"] for m in ms], dtype=np.float64)
        phis = np.asarray([m["phi_se_voxel"] for m in ms], dtype=np.float64)
        sigs = np.asarray([m["sigma_se_rel_fv"] for m in ms], dtype=np.float64)
        mean = float(np.mean(arr))
        ind_c1[a] = dict(
            offsets=[[x, y] for x in OFFSETS for y in OFFSETS],
            tau2_by_offset=[m["tau2_bulk_fv"] for m in ms],
            status="OK", n=16,
            min=float(np.min(arr)), max=float(np.max(arr)),
            arith_mean=round(mean, 6),
            geom_mean=round(float(np.exp(np.mean(np.log(arr)))), 6),
            spread_rel=round(float((np.max(arr) - np.min(arr)) / mean), 6),
            cv_pct=round(float(100.0 * np.std(arr, ddof=1) / mean), 4),
            phi_mean_over_sigma_mean=round(float(np.mean(phis) / np.mean(sigs)), 6),
            half_half_minus_origin=float(dec(resolve_m(f"C1__{a}__xy_0.5_0.5")["tau2_bulk_fv"]) - dec(resolve_m(f"C0__{a}")["tau2_bulk_fv"])),
        )
        print(f"  C1 {a}: min={ind_c1[a]['min']} max={ind_c1[a]['max']} range={dec(ind_c1[a]['max']) - dec(ind_c1[a]['min'])} cv={ind_c1[a]['cv_pct']}%")
    print(f"  c1 exact_eq (labpc & report): {ind_c1 == lab['derived']['c1'] == rep['labpc_c1']}")

    seeds_all_eq = True
    mu00_all_eq = True
    for rule in ("receipt", "top_floor", "top_floor_plus1", "real_floor"):
        ts = [ind_lab_tau[rule][A1], ind_ibb_tau[rule][A5], ind_ibb_tau[rule][A6]]
        arr = np.asarray(ts, dtype=np.float64)
        mean = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        ln_t = np.log(arr)
        st = dict(mean=round(mean, 5), std=round(sd, 5), min=round(float(np.min(arr)), 5), max=round(float(np.max(arr)), 5), cv_pct=round(100.0 * sd / mean, 3))
        ls = dict(geom_mean=round(float(np.exp(np.mean(ln_t))), 4), ln_std=round(float(np.std(ln_t, ddof=1)), 4), max_over_min=round(float(max(ts) / min(ts)), 4))
        seeds_all_eq = seeds_all_eq and (st == rep["seeds"][rule]["stats"]) and (ls == rep["seeds"][rule]["log_stats"])
        rmu = rel_tau2(ind_ibb_tau[rule][A8], ind_lab_tau[rule][A1], "b")
        mu00_all_eq = mu00_all_eq and (rmu == rep["mu00_vs_mu25"][rule]["rel_tau2_vs_mu25"])
    print(f"  seeds 4-rules exact_eq={seeds_all_eq}  mu00 4-rules exact_eq={mu00_all_eq}")

    three_all_eq = True
    for rule in ("receipt", "real_floor"):
        t6, t8, t10 = ind_ibb_tau[rule][A7], ind_lab_tau[rule][A1], ind_lab_tau[rule][A3]
        d68, d810 = dec(t8) - dec(t6), dec(t10) - dec(t8)
        rr = round(float(abs(d68) / abs(d810)), 6)
        r68, r810 = rel_tau2(t6, t8, "b"), rel_tau2(t8, t10, "b")
        row = rep["three_level_tau2"][rule]
        ok = (float(d68) == row["d_6_8"] and float(d810) == row["d_8_10"] and rr == row["ratio_R"] and r68 == row["rel_tau2_6_8"] and r810 == row["rel_tau2_8_10"])
        three_all_eq = three_all_eq and ok
        print(f"  3level[{rule}]: d68={d68} d810={d810} R={rr} rel68={r68} rel810={r810} exact_eq={ok}")

    ev_checks = dict(
        qs=(round(ind_pairs["receipt"]["qs"], 5) == ev["quasistatic_verdict"]["rel_tau2"]),
        refine=(round(ind_pairs["receipt"]["refine"], 5) == ev["grid_shift_verdict"]["grid_rel_tau2"]),
        shift=(round(ind_pairs["receipt"]["shift"], 5) == ev["grid_shift_verdict"]["shift_rel_tau2"]),
        three_R=(rep["three_level_tau2"]["receipt"]["ratio_R"] == ev["grid_shift_verdict"]["report_only_three_level"]["increments"]["tau2_bulk_fv"]["ratio_R"]),
        three_68=(rep["three_level_tau2"]["receipt"]["rel_tau2_6_8"] == ev["grid_shift_verdict"]["report_only_three_level"]["rel_tau2_6_8"]),
        three_810=(rep["three_level_tau2"]["receipt"]["rel_tau2_8_10"] == ev["grid_shift_verdict"]["report_only_three_level"]["rel_tau2_8_10"]),
        seeds_stats=(rep["seeds"]["receipt"]["stats"] == ev["multiseed_summary"]["diagnostic_summary_if_hold"]["tau2_bulk_fv"]),
        seeds_log=(rep["seeds"]["receipt"]["log_stats"] == ev["multiseed_summary"]["diagnostic_summary_if_hold"]["tau2_bulk_fv_log_stats"]),
        mu00=(rep["mu00_vs_mu25"]["receipt"]["rel_tau2_vs_mu25"] == ev["report_only_mu00_vs_mu25"]["differences"]["rel_tau2_vs_mu25"]),
    )
    print(f"  direct match vs eval_all_399839.json: all_true={all(ev_checks.values())} {ev_checks}")

    # ------------------------------------------------------------------
    # [V6] Adversarial refusal tests on REPORT CLI (W1E-S0-P2-01)
    # ------------------------------------------------------------------
    print("\n[V6] ADVERSARIAL REFUSAL TESTS ON REPORT CLI")
    cases_adv = [
        ("TEST_ONLY_registry_overridden_same_sha", lambda l, i: l.update(label="TEST_ONLY_NOT_STAGE0", registry_overridden=True)),
        ("both_tool_sha_tampered_equally", lambda l, i: (l.update(tool_sha256="0" * 64), i.update(tool_sha256="0" * 64))),
        ("case_plan_sha256_tampered", lambda l, i: l.update(case_plan_sha256="f" * 64)),
        ("producer_sha256_tampered_ok_true", lambda l, i: l["producer_sha256"].update({"suyoung_3d_am_benchmark.py": "a" * 64})),
        ("inputs_sha256_after_tampered", lambda l, i: l["inputs"][0].update(sha256_after="b" * 64)),
        ("derived_shares_tampered_results_intact", lambda l, i: l["derived"]["shares"].update(route_label="ROUTE_II_LEAN", window_share=-0.9999)),
    ]
    for cname, mut in cases_adv:
        l2, i2 = copy.deepcopy(lab), copy.deepcopy(ibb)
        mut(l2, i2)
        with tempfile.TemporaryDirectory() as td:
            lp, ip, op = Path(td) / "l.json", Path(td) / "i.json", Path(td) / "r.json"
            lp.write_text(json.dumps(l2), encoding="utf-8")
            ip.write_text(json.dumps(i2), encoding="utf-8")
            r = subprocess.run([sys.executable, "-B", str(TOOL_PATH), "REPORT", "--labpc", str(lp), "--ibb", str(ip), "--out", str(op)], capture_output=True, text=True)
            ro = json.loads(op.read_text(encoding="utf-8"))
            print(f"  {cname:42s}: rc={r.returncode} status={ro['status']} refusal={ro['refusal']}")

    # ------------------------------------------------------------------
    # [V7] Pre-result timeline & registration diff (046fddd79..HEAD)
    # ------------------------------------------------------------------
    print("\n[V7] PRE-RESULT TIMELINE & DIFF CHECK")
    diff_tool = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--stat", "046fddd79", "d295f1465c0c2bf05cffea8fdf938c76c4943286", "--", "scripts/suyoung_3d_wave1e_stage0.py"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout.strip()
    diff_reg = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--numstat", "046fddd79", "d295f1465c0c2bf05cffea8fdf938c76c4943286", "--",
         "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout.strip()
    print(f"  tool diff 046fddd79..d295f1465: {'EMPTY' if not diff_tool else diff_tool}")
    print(f"  reg  diff 046fddd79..d295f1465 (numstat): {diff_reg}")
    for sha, lbl in (
        ("2429786d1", "tests_first"),
        ("046fddd79", "reg_tool_blocks"),
        ("8defa7c5c", "intake_record"),
        ("6e34606d0", "K1_K5_decision_start"),
        ("9a5a9a0bf", "ibb_receipt_intake"),
        ("082ed2d4e", "hit2_receipt_report"),
        ("66c2349de", "route_ii_decision"),
    ):
        r = subprocess.run(
            ["git", "-C", str(REPO), "show", "--no-patch", "--format=%aI|%cI", sha],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        ad, cd = r.stdout.strip().split("|")
        print(f"  commit {sha} ({lbl:20s}): author={ad} committer={cd}")
    print(f"  ibb  run_utc=[{ibb['started_utc']} .. {ibb['finished_utc']}]")
    print(f"  hit2 run_utc=[{lab['started_utc']} .. {lab['finished_utc']}]")

    print("\nALL_CHECKS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
