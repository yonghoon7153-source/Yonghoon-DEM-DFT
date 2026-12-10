#!/usr/bin/env python3
"""Independent deterministic verification & counterexample script for COAT3A1-SUPP-3B-1210.

Covers Part A (Q1-Q3: locked solver pin, pure-arithmetic 3-arm specs, evaluate_stage3a1_supp
adversarial counterexamples, hit2 block/bundle E2E) and Part B (Q4-Q5: Stage 3B/3A-2 prereg
geometry/phase/definition/partial-exit counterexamples and 7-disk step-count/cost audit).
Deterministic output (no wall-clock timings, no host paths, no fluctuating system metrics).
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

LOCKED_STAGE3A_SHA = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
SEAL_3A1 = REPO / "docs/data/coating_stage3a1_20261210"
SUPP_DIR = REPO / "docs/reviews/coating_stage3a1_supp_hit2_20261210"
PREREG_3B = REPO / "docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md"
S2C_SCRIPT = REPO / "scripts/coating_mpm_cluster_stage2c.py"
S2C_OA = REPO / "docs/reviews/agy_master_handoff_20261206/results_summaries/stage2c_offline_analysis.json"
S2B_REC_DIR = REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    for var in (
        "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
    ):
        os.environ[var] = "1"

    print("=== COAT3A1-SUPP-3B-1210 INDEPENDENT VERIFICATION & COUNTEREXAMPLES ===")

    # ---------------- Q1: Part A Locked Solver & Pure-Arithmetic 3-Arm Specs ----------------
    print("\n[Q1] LOCKED SOLVER & PURE-ARITHMETIC 3-ARM SPECS")
    got_s3a_sha = sha256_file(REPO / "scripts/coating_mpm_stage3a.py")
    assert got_s3a_sha == LOCKED_STAGE3A_SHA
    print(f"locked_coating_mpm_stage3a_sha256_match=True ({got_s3a_sha})")

    # Pure-arithmetic physical constants (from suyoung_u6_first_dev.py & Stage 3A-1 prereg v2)
    e_mod, nu, rho = 1.0, 0.45, 1.0
    lam = e_mod * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    mu_l = e_mod / (2.0 * (1.0 + nu))
    c_p = math.sqrt((lam + 2.0 * mu_l) / rho)
    c_s = math.sqrt(mu_l / rho)
    v_b = 0.03 * c_s
    dt36 = 0.35 / (600.0 * c_p)
    r_se, d_se, sigma_y, alpha_b = 0.03, 0.06, 0.04, 0.2
    n_p_36, n_b_36 = 4060, 200
    m_p = math.pi * (r_se ** 2) / n_p_36
    a_p = 2.0 * math.pi * r_se / n_b_36

    import coating_stage3a1_supp_runner as sr

    specs = {sp["arm_id"]: sp for sp in sr.build_stage3a1_supp_specs()}
    assert len(specs) == 3
    for aid, ws, dt_base in (
        ("S3A1_C36_MU50_W5e4_SC05", 5e-4, dt36),
        ("S3A1_C36_MU50_W7e4_SC05", 7e-4, dt36),
        ("S3A1_C36_MU50_W3e3_SC05_DT2", 3e-3, 0.5 * dt36),
    ):
        w_ad = ws * sigma_y * d_se
        sc = 0.5 * sigma_y
        delta_c = 2.0 * w_ad / sc
        delta_0 = alpha_b * delta_c
        k_coh = a_p * sc / delta_0
        t_coh = 2.0 * math.pi * math.sqrt(m_p / k_coh)
        n_sub = max(1, math.ceil(20.0 * dt_base / t_coh))
        dt_eff = dt_base / n_sub
        tr = t_coh / dt_eff
        sp = specs[aid]
        dt_err = abs(dt_eff - sp["dt_eff"])
        tr_err = abs(tr - sp["T_coh_over_dt_eff"])
        assert n_sub == sp["n_sub"] and dt_err == 0.0 and tr_err == 0.0 and tr >= 20.0
        print(
            f"  {aid:28s}: n_sub={n_sub} dt_eff={dt_eff:.12e} (err={dt_err:.1e}) "
            f"T_coh/dt_eff={tr:.6f} (err={tr_err:.1e}) delta_c/h={delta_c/(1.0/600.0):.4f}"
        )

    # ---------------- Q2: Part A evaluate_stage3a1_supp Fail-Closed & Counterexamples ----------------
    print("\n[Q2] evaluate_stage3a1_supp FAIL-CLOSED & ADVERSARIAL COUNTEREXAMPLES")
    base = {
        p.parent.name: json.loads(p.read_text("utf-8"))
        for p in sorted(SEAL_3A1.glob("S3A1_*/arm_receipt.json"))
    }

    def make_valid_supp() -> dict[str, dict]:
        out: dict[str, dict] = {}
        for aid, ref, cat, th in (
            ("S3A1_C36_MU50_W5e4_SC05", "S3A1_C36_MU50_W3e4_SC05", "SEPARATED", 0.0),
            ("S3A1_C36_MU50_W7e4_SC05", "S3A1_C36_MU50_W1e3_SC05", "ATTACHED", 11.5),
            ("S3A1_C36_MU50_W3e3_SC05_DT2", "S3A1_C36_MU50_W3e3_SC05", "ATTACHED", 17.25),
        ):
            r = copy.deepcopy(base[ref])
            sp = specs[aid]
            r["arm_id"] = aid
            r["w_ad"] = sp["w_ad"]
            r["dt_nominal"] = sp["dt_nominal"]
            r["dt_eff"] = sp["dt_eff"]
            r["adhesion"]["w_ad"] = sp["w_ad"]
            r["adhesion"]["w_star"] = sp["w_star"]
            r["adhesion"]["n_sub"] = sp["n_sub"]
            r["adhesion"]["dt_eff"] = sp["dt_eff"]
            r["adhesion"]["T_coh_over_dt_eff"] = sp["T_coh_over_dt_eff"]
            r["separation"]["outcome_category"] = cat
            r["theta_react_hold_free_end_deg"] = {"eps_half": th, "eps": th, "eps_double": th}
            r["theta_react_hold_free_end_comp_only_deg"] = {"eps_half": th, "eps": th, "eps_double": th}
            out[aid] = r
        return out

    ev_ok = sr.evaluate_stage3a1_supp(make_valid_supp(), base)
    assert ev_ok["verdict"] == "3A1_SUPP_PASS"
    print(f"valid_synthetic: verdict={ev_ok['verdict']} crit_w={ev_ok['details']['G1-BRACKET']['critical_w_star_bracket']}")

    # Expected fail-closed catches
    s_th_nan = make_valid_supp()
    s_th_nan["S3A1_C36_MU50_W3e3_SC05_DT2"]["theta_react_hold_free_end_deg"]["eps"] = float("nan")
    ev_th_nan = sr.evaluate_stage3a1_supp(s_th_nan, base)
    assert ev_th_nan["verdict"] == "3A1_SUPP_HOLD" and ev_th_nan["gates"]["G1-DT36"] is False
    print(f"caught_NaN_theta_react_DT2: verdict={ev_th_nan['verdict']} G1-DT36={ev_th_nan['gates']['G1-DT36']}")

    # SUPP3B-A-P2-01 counterexamples: NaN in spec fields bypasses G1-SUPP-LEDGER; None crashes
    for fld in ("dt_eff", "mu", "sigma_c", "w_ad"):
        s_nan = make_valid_supp()
        s_nan["S3A1_C36_MU50_W5e4_SC05"][fld] = float("nan")
        ev_n = sr.evaluate_stage3a1_supp(s_nan, base)
        try:
            json.dumps(ev_n, allow_nan=False)
            js_ok = "JSON_OK"
        except ValueError:
            js_ok = "JSON_ERR"
        print(f"CE_A_P2_01_NaN_{fld:7s}: verdict={ev_n['verdict']} G1-SUPP-LEDGER={ev_n['gates']['G1-SUPP-LEDGER']} {js_ok}")

    for label, mut in (
        ("min_j_bn_None", lambda d: d["S3A1_C36_MU50_W5e4_SC05"].__setitem__("min_j_bn", None)),
        ("separation_None", lambda d: d["S3A1_C36_MU50_W5e4_SC05"].__setitem__("separation", None)),
    ):
        s_m = make_valid_supp()
        mut(s_m)
        try:
            sr.evaluate_stage3a1_supp(s_m, base)
            print(f"CE_A_P2_01_{label}: NO_CRASH")
        except Exception as exc:
            print(f"CE_A_P2_01_{label}: CRASHED_{type(exc).__name__}")

    # SUPP3B-A-P2-02 counterexample: invalid/None outcome_category before ATTACHED passes G1-BRACKET
    s_cat = make_valid_supp()
    s_cat["S3A1_C36_MU50_W5e4_SC05"]["separation"]["outcome_category"] = None
    ev_cat = sr.evaluate_stage3a1_supp(s_cat, base)
    print(
        f"CE_A_P2_02_cat_None: verdict={ev_cat['verdict']} "
        f"G1-BRACKET={ev_cat['gates']['G1-BRACKET']} crit_w={ev_cat['details']['G1-BRACKET']['critical_w_star_bracket']}"
    )

    # CLI --evaluate-only standalone (PENDING_BASE_EVAL) and against sealed base_dir (3A1_SUPP_PASS)
    with tempfile.TemporaryDirectory(prefix="supp_cli_v_") as td:
        td_p = Path(td)
        supp_d = td_p / "out"
        supp_d.mkdir()
        for aid, rec in make_valid_supp().items():
            (supp_d / aid).mkdir()
            (supp_d / aid / "arm_receipt.json").write_text(json.dumps(rec) + "\n", encoding="utf-8")
        subprocess.run(
            [sys.executable, str(REPO / "scripts/coating_stage3a1_supp_runner.py"),
             "--out", str(supp_d), "--base-dir", str(td_p / "absent"), "--evaluate-only", "--allow-no-git"],
            capture_output=True, text=True, check=True,
        )
        j_pend = json.loads((supp_d / "stage3a1_supp_summary.json").read_text("utf-8"))
        print(f"CLI_no_base (A-P3-01): verdict={j_pend['verdict']} has_gates={'gates' in j_pend} arms={len(j_pend['arm_statuses'])}")
        subprocess.run(
            [sys.executable, str(REPO / "scripts/coating_stage3a1_supp_runner.py"),
             "--out", str(supp_d), "--base-dir", str(SEAL_3A1), "--evaluate-only", "--allow-no-git"],
            capture_output=True, text=True, check=True,
        )
        j_eval = json.loads((supp_d / "stage3a1_supp_summary.json").read_text("utf-8"))
        assert j_eval["verdict"] == "3A1_SUPP_PASS" and j_eval["gates"] == {
            "G1-SUPP-LEDGER": True, "G1-DT36": True, "G1-BRACKET": True,
        }
        print(f"CLI_with_sealed_base: verdict={j_eval['verdict']} gates={j_eval['gates']}")

    # ---------------- Q3: Part A hit2 Block & P3-02/P3-03 Closure ----------------
    print("\n[Q3] hit2 BLOCK CHECK, HYGIENE, AND BUNDLE E2E (P3-02 / P3-03)")
    p_chk = subprocess.run(
        [sys.executable, str(REPO / "scripts/make_coating_stage3a1_supp_hit2_block.py"), "--check"],
        cwd=str(REPO), capture_output=True, text=True, check=True,
    )
    print(f"maker_check: {p_chk.stdout.strip()}")

    p_syn = subprocess.run(["bash", "-n", str(SUPP_DIR / "s3a1_supp_hit2.sh")], capture_output=True, text=True, check=True)
    assert p_syn.returncode == 0
    priv_re = re.compile(
        r"(?:[A-Za-z]:\\Users|/home/[a-zA-Z0-9_.-]+|/mnt/[a-z]/Users"
        r"|@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}|\b\d{1,3}(?:\.\d{1,3}){3}\b|ssh\s+-p)",
        re.IGNORECASE,
    )
    for p in sorted(SUPP_DIR.glob("*")):
        raw = p.read_bytes()
        txt = raw.decode("utf-8")
        bang = txt.split("\n", 1)[1].count("!") if p.name == "s3a1_supp_hit2.sh" else txt.count("!")
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf") and b"\t" not in raw and bang == 0
        assert not priv_re.search(txt)
    print("supp_hit2_dir_hygiene: CR=0 BOM=0 TAB=0 bang=0 priv=0 bash_n=OK")

    with tempfile.TemporaryDirectory(prefix="supp_e2e_v_") as td:
        td_p = Path(td)
        run_d = td_p / "run"
        code_d = run_d / "code"
        out_d = run_d / "out"
        code_d.mkdir(parents=True)
        code_tgz = td_p / "stage3a1_supp_code.tgz"
        subprocess.run(
            [sys.executable, str(REPO / "scripts/make_coating_stage3a1_supp_hit2_block.py"),
             "--make-code-tgz", str(code_tgz)],
            cwd=str(REPO), capture_output=True, text=True, check=True,
        )
        with tarfile.open(code_tgz, "r:gz") as tf:
            code_members = [m.name for m in tf.getmembers() if m.isfile()]
            tf.extractall(code_d, filter="data")
        assert len(code_members) == 20
        sh_copy = run_d / "s3a1_supp_hit2.sh"
        sh_copy.write_bytes((SUPP_DIR / "s3a1_supp_hit2.sh").read_bytes())
        sh_copy.chmod(0o755)
        env = os.environ.copy()
        env["RUN_DIR"] = str(run_d)
        env["CODE_ROOT"] = str(code_d)
        env["OUT_DIR"] = str(out_d)
        env["PY_VENV"] = sys.executable
        env["MIN_FREE_GB"] = "1"

        r_chk = subprocess.run(["bash", str(sh_copy), "check"], env=env, capture_output=True, text=True)
        assert r_chk.returncode == 0 and "CHECK_OK arms=3" in r_chk.stdout
        refusals = [
            subprocess.run(["bash", str(sh_copy), "start"] + flg, env=env, capture_output=True, text=True).returncode
            for flg in ([], ["--confirm-first-author-go"], ["--confirm-dft-notified"], ["--bad-flag"])
        ]
        assert refusals == [2, 2, 2, 2]
        r_st = subprocess.run(["bash", str(sh_copy), "status"], env=env, capture_output=True, text=True)
        assert r_st.returncode == 0 and "state=NOT_STARTED" in r_st.stdout and "arms_done=0/3" in r_st.stdout

        # Synthetic 3-arm bundle test
        out_d.mkdir(parents=True)
        for aid in sorted(specs):
            (out_d / aid).mkdir()
            (out_d / aid / "arm_receipt.json").write_text(json.dumps({"arm_id": aid}) + "\n", encoding="utf-8")
        (out_d / "stage3a1_supp_summary.json").write_text(json.dumps({"verdict": "PENDING_BASE_EVAL"}) + "\n", encoding="utf-8")
        r_bnd = subprocess.run(["bash", str(sh_copy), "bundle"], env=env, capture_output=True, text=True)
        assert r_bnd.returncode == 0 and "BUNDLED file=stage3a1_supp_receipt.tgz arms=3" in r_bnd.stdout
        unpack = td_p / "unpack"
        unpack.mkdir()
        with tarfile.open(run_d / "stage3a1_supp_receipt.tgz", "r:gz") as tf:
            tf.extractall(unpack, filter="data")
        sums_txt = (unpack / "SHA256SUMS.txt").read_text("utf-8")
        sums_n = len([l for l in sums_txt.splitlines() if l.strip()])
        assert "SHA256SUMS.txt" not in sums_txt and sums_n == 5
        r_c = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS.txt"], cwd=str(unpack), capture_output=True, text=True)
        assert r_c.returncode == 0
        env_j = json.loads((unpack / "env_hit2.json").read_text("utf-8"))
        assert "nproc_count" in env_j and "os_cpu_count" in env_j and int(env_j["os_cpu_count"]) >= 1
        print(
            f"fake_hit2_E2E: code_files={len(code_members)} check_rc=0 start_refusals={refusals} "
            f"status=NOT_STARTED_0_3 bundle_sums={sums_n}/5_sha256sum_c_OK self_hash_excluded=True "
            f"env_keys_ok=True (P3-02_CLOSED, P3-03_CLOSED)"
        )

    # ---------------- Q4: Part B Stage 3B / 3A-2 Geometry, Phase, Definition, Exit Counterexamples ----------------
    print("\n[Q4] PART B STAGE 3B / 3A-2 PREREG COUNTEREXAMPLES")
    import coating_mpm_cluster_stage2b as c2b

    prereg_txt = PREREG_3B.read_text("utf-8")
    # Check protocol flags & C3-11 forbidden phrases
    req_tok = ["DEVELOPMENT_DATA_ONLY", "physics_result: false", "stage3_go: false",
               "three_dimensional_go: false", "3A0_HOLD", "NOT_MET", "[미확인]", "COAT3A1-RES-P2-01"]
    bad_tok = ["DFT 앵커", "DFT anchor", "물리 검증 완료", "Stage 3 GO", "3D GO"]
    assert all(t in prereg_txt for t in req_tok)
    assert all(b.lower() not in prereg_txt.lower() for b in bad_tok)
    print("partB_protocol_flags_and_C3_11: OK (missing=0, forbidden=0)")

    # SUPP3B-B-P1-01: AM (0.50, 0.220) vs x_shift_phys = -0.15 clash
    am_50 = np.array([0.50, 0.22], dtype=float)
    am_35 = np.array([0.35, 0.22], dtype=float)
    c_202_35 = c2b.build_7disk_se_cluster_seeded(am_35, 0.18, 0.03, 200, seed=202)
    c_202_50 = c2b.build_7disk_se_cluster_seeded(am_50, 0.18, 0.03, 200, seed=202)
    c_101_35 = c2b.build_7disk_se_cluster_seeded(am_35, 0.18, 0.03, 200, seed=101)
    gap_aligned = float(np.min(np.linalg.norm(c_202_35 - am_35[None, :], axis=1)) - 0.21)
    gap_mismatched = float(np.min(np.linalg.norm(c_202_35 - am_50[None, :], axis=1)) - 0.21)
    xspan_35 = (float(np.min(c_202_35[:, 0]) - 0.03), float(np.max(c_202_35[:, 0]) + 0.03))
    xspan_50 = (float(np.min(c_202_50[:, 0]) - 0.03), float(np.max(c_202_50[:, 0]) + 0.03))
    print(
        f"CE_B_P1_01_AM_vs_xshift: aligned_min_am_gap={gap_aligned:.6f} "
        f"mismatched_AM50_SE35_min_am_gap={gap_mismatched:.6f} (ratio={gap_mismatched/gap_aligned:.2f}x) | "
        f"x_span(shift=-0.15)=[{xspan_35[0]:.4f},{xspan_35[1]:.4f}] vs x_span(shift=0)=[{xspan_50[0]:.4f},{xspan_50[1]:.4f}]"
    )

    # SUPP3B-B-P1-02: Unlocked blade schedule & Stage 2C pinch_frac off-node phases
    for name, centers in (("s202", c_202_35), ("s101", c_101_35)):
        y_top0 = float(np.max(centers[:, 1])) + 0.03
        h_clust0 = y_top0 - 0.40
        y_b0 = y_top0 + 0.5 * 0.005
        u_p40 = 0.40 * h_clust0 + 0.8 * 0.005
        y_end40 = y_b0 - u_p40
        ph40 = {g: round((y_end40 * g) % 1.0, 4) for g in (300, 400, 600)}
        print(
            f"CE_B_P1_02_{name}: y_top0={y_top0:.6f} h_clust0={h_clust0:.6f} y_b0={y_b0:.6f} "
            f"stage2c_pf40_y_end={y_end40:.6f} grid_phases(300/400/600)={ph40}"
        )
    has_numeric_ybend = bool(re.search(r"y_b,end\s*=\s*[0-9]", prereg_txt))
    has_numeric_tdwell = bool(re.search(r"T_dwell\s*=\s*[0-9]", prereg_txt))
    has_numeric_thf = bool(re.search(r"T_hold_free\s*=\s*[0-9]", prereg_txt))
    print(f"CE_B_P1_02_prereg_locks: numeric_y_b_end={has_numeric_ybend} numeric_T_dwell={has_numeric_tdwell} numeric_T_hold_free={has_numeric_thf}")

    # SUPP3B-B-P1-03: theta_react_total undefined & G3B1-MONO tolerance omitted
    n_trt = prereg_txt.count("θ_react_total")
    has_trt_def = bool(re.search(r"θ_react_total\s*=", prereg_txt))
    mono_line = [l for l in prereg_txt.splitlines() if "G3B1-MONO" in l][0]
    has_mono_tol = bool(re.search(r"[0-9.]+\s*°", mono_line))
    print(f"CE_B_P1_03_theta_react_total: occurrences={n_trt} has_formula_def={has_trt_def} G3B1_MONO_has_deg_tol={has_mono_tol}")

    # SUPP3B-B-P1-04: Stage 2C immediate whole-run abort on DOMAIN_EXIT & 16/18 F exits
    s2c_txt = S2C_SCRIPT.read_text("utf-8")
    abort_on_exit = ('arm_status = f"DOMAIN_EXIT_{phase}"' in s2c_txt) and ("stopped_early = True" in s2c_txt)
    oa = json.loads(S2C_OA.read_text("utf-8"))
    f_exits = [a for a in oa["qc"]["domain_exit_arms"] if "_F_" in a]
    has_partial_exit_rule = ("부분 이탈" in prereg_txt) or ("개별 원판 격리" in prereg_txt) or ("E_exit" in prereg_txt)
    print(f"CE_B_P1_04_partial_exit: stage2c_aborts_whole_run={abort_on_exit} stage2c_F_exits={len(f_exits)}/18 prereg_has_partial_exit_rule={has_partial_exit_rule}")

    # SUPP3B-B-P2-02: 18c/24c particles already inside AM 1.5h cutoff at t=0
    for name, centers in (("s202", c_202_35), ("s101", c_101_35)):
        halo_stats = []
        for cells in (18, 24, 36):
            grid = (50 * cells) // 3
            h = 1.0 / grid
            pts = np.array([
                ((2 * j + 1) * h / 4.0, (2 * l + 1) * h / 4.0)
                for j in range(-cells, cells)
                for l in range(-cells, cells)
                if (2 * j + 1) ** 2 + (2 * l + 1) ** 2 < 4 * cells * cells
            ])
            min_p_am = min(float(np.min(np.linalg.norm((c[None, :] + pts) - am_35[None, :], axis=1)) - 0.18) for c in centers)
            n_halo = sum(int(np.sum(np.linalg.norm((c[None, :] + pts) - am_35[None, :], axis=1) - 0.18 <= 1.5 * h)) for c in centers)
            halo_stats.append(f"{cells}c:{n_halo}pts({min_p_am/h:.3f}h)")
        print(f"CE_B_P2_02_initial_AM_halo_{name}: " + ", ".join(halo_stats))

    # ---------------- Q5: Part A & Part B Cost / Step-Count Audit ----------------
    print("\n[Q5] PART A & PART B RUNTIME / COST ARITHMETIC")
    t_w3e4 = base["S3A1_C36_MU50_W3e4_SC05"]["elapsed_s"]
    t_w1e3 = base["S3A1_C36_MU50_W1e3_SC05"]["elapsed_s"]
    t_w3e3 = base["S3A1_C36_MU50_W3e3_SC05"]["elapsed_s"]
    print(
        f"PartA_hit2_basis: 36c_1x(21k)={t_w1e3:.1f}s/{t_w3e3:.1f}s (26.6-27.2m) "
        f"36c_2x(42k)={t_w3e4:.1f}s (51.1m) -> WORKERS=3_wall_est~51-55m (consistent)"
    )

    # Stage 2B F vs S ms/step on ibb
    s_ms, f_ms = [], []
    for p in sorted(S2B_REC_DIR.glob("*.json")):
        d = json.loads(p.read_text("utf-8"))
        st = d.get("steps_done") or d.get("n_steps")
        el = d.get("elapsed_s") or d.get("wall_s")
        if not (st and el):
            continue
        ms = 1000.0 * float(el) / float(st)
        if "_F_" in p.name:
            f_ms.append(ms)
        elif "_S_" in p.name:
            s_ms.append(ms)
    s_med = sorted(s_ms)[len(s_ms) // 2]
    f_med = sorted(f_ms)[len(f_ms) // 2]
    print(f"Stage2B_ibb_12c_ms_per_step: S_med={s_med:.2f} F_med={f_med:.2f} F/S={f_med/s_med:.3f}x")

    # Part B 7-disk s202 vertical step count vs prereg §5 21,000-step assumption
    y_top0_202 = float(np.max(c_202_35[:, 1])) + 0.03
    h_clust0_202 = y_top0_202 - 0.40
    y_b0_202 = y_top0_202 + 0.5 * 0.005
    y_rel_202 = y_top0_202 + 0.15 * h_clust0_202
    base_ms_1disk = 1000.0 * t_w1e3 / 21000.0  # 75.99 ms/step
    for y_end in (0.5000, 0.5300):
        u_p = y_b0_202 - y_end
        u_r = y_rel_202 - y_end
        comp_pct = 100.0 * (y_top0_202 - y_end) / h_clust0_202
        t_tot = (u_p / v_b) + 1.0 + (u_r / v_b) + 2.0
        st_1x = math.ceil(t_tot / dt36)
        st_2x = 2 * st_1x
        st_3x = 3 * st_1x
        # Using prereg's own 8x-10x per-step multiplier on base_ms_1disk
        h1_lo, h1_hi = st_1x * (8.0 * base_ms_1disk / 1000.0) / 3600.0, st_1x * (10.0 * base_ms_1disk / 1000.0) / 3600.0
        h2_lo, h2_hi = 2 * h1_lo, 2 * h1_hi
        h3_lo, h3_hi = 3 * h1_lo, 3 * h1_hi
        print(
            f"CE_B_P2_01_y_end={y_end:.4f} (comp={comp_pct:.1f}%): T_tot={t_tot:.3f} steps_1x={st_1x} "
            f"({st_1x/21000.0:.2f}x of 21k) | 1x={h1_lo:.1f}-{h1_hi:.1f}h "
            f"DT2({st_2x})={h2_lo:.1f}-{h2_hi:.1f}h nsub3({st_3x})={h3_lo:.1f}-{h3_hi:.1f}h"
        )

    print("\nALL_VERIFICATION_CHECKS_COMPLETED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
