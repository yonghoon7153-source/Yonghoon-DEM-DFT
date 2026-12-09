#!/usr/bin/env python3
"""Independent deterministic verification script for COAT3A1-R2-1209 narrow recheck.

Covers R1-R5 of docs/reviews/agy_coat3a1_r2_request_20261209.md:
  [0] Target file sizes & SHA-256 hashes
  [1] R1: CLI --run-contact-cal quarantine (rc=2), --evaluate-posthoc --adopt-gs1-1b-fallback,
          permanent r3 3A0_HOLD preservation, and 12c active-contact 600-step bit-exact invariance
          vs base pin afd05b631
  [2] R2: COAT3A1-P2-01 (GC-1 15% 1st-jump cap & sat_only diag), COAT3A1-P2-02 (E0-1 E0 max_Pi,
          id_res, E0t decay >= 2.5), COAT3A1-P2-04 (MU00 FAIL -> HOLD_POSTHOC, evaluate_contact_cal_6arms
          all_complete on TIME_LIMIT & DOMAIN_EXIT)
  [3] R3: COAT3A1-P1-02 closure — integer 4-neighbor dOmega_0 N_dOmega0=100/132/200 & A_p=2pi*R_SE/N_dOmega0,
          n_sub=max(1, ceil(20*dt_CFL/T_coh)), T_coh/dt_eff >= 20, and exact 1-DOF coupled symplectic-Euler
          comparison of left-endpoint work vs exact KE-work/trapezoidal work at dt_eff vs dt/50
          (exposing COAT3A1-R2-P2-01 misquote of dt/50 ref numbers in draft v2 L70-71)
  [4] R4: COAT3A1-P2-03 & P3-03 — A_p 33.33% stretch verification, T_AD1..T_AD7 presence check,
          zero unresolved <<sha:...>> placeholders, and public-repo hygiene sweep

Zero production runs, zero network access, zero timings or host paths.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as s3a  # noqa: E402

BASE_PIN = "afd05b6315a028ad68cbb7a9ecd34b26ff18227c"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section_0() -> None:
    print("[0] TARGET FILE SHA-256")
    for rel in (
        "scripts/coating_mpm_stage3a.py",
        "scripts/test_coating_stage3a0_amendment_and_contact.py",
        "scripts/test_coating_mpm_stage3a.py",
        "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
        "docs/reviews/agy_coat3a1_r2_request_20261209.md",
    ):
        p = REPO / rel
        print(f"  {rel}: bytes={len(p.read_bytes())} sha256={sha256_file(p)}")


def section_1() -> dict[str, dict]:
    print("\n[1] R1: QUARANTINE, GS-1(1b) FALLBACK & LEGACY_NODE ACTIVE-CONTACT INVARIANCE")
    pr_cc = subprocess.run(
        [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--run-contact-cal", "--out", "/tmp/unused_coat_r2"],
        capture_output=True,
        text=True,
    )
    print(
        f"  cli_run_contact_cal: rc={pr_cc.returncode} "
        f"has_refusal_tag={'REFUSED_QUARANTINED_PARTICLE_AM_COAT3A1_P1_01' in pr_cc.stderr}"
    )

    data_dir = REPO / "docs/data/coating_stage3a0_20261207"
    pr_fb = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "coating_mpm_stage3a.py"),
            "--evaluate-posthoc",
            "--adopt-gs1-1b-fallback",
            "--out",
            str(data_dir),
        ],
        capture_output=True,
        text=True,
    )
    ev_fb = json.loads(pr_fb.stdout)
    pr_def = subprocess.run(
        [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--evaluate-posthoc", "--out", str(data_dir)],
        capture_output=True,
        text=True,
    )
    ev_def = json.loads(pr_def.stdout)
    suite = json.loads((data_dir / "stage3a0_summary.json").read_text(encoding="utf-8"))
    print(
        f"  cli_posthoc_fallback: rc={pr_fb.returncode} "
        f"r3_preserved={ev_fb['r3_official_verdict'] == suite['verdict']} "
        f"r3_gates_preserved={ev_fb['r3_official_gates'] == suite['gates']} "
        f"overall={ev_fb['overall_posthoc_status']} "
        f"contact_mode={ev_fb['contact_mode_selected']} "
        f"part_am={ev_fb['particle_am_status']} mu00_excluded={ev_fb['mu00_excluded']}"
    )
    print(
        f"  cli_posthoc_default : rc={pr_def.returncode} "
        f"r3_preserved={ev_def['r3_official_verdict'] == suite['verdict']} "
        f"overall={ev_def['overall_posthoc_status']}"
    )

    eng = s3a.load_engine(REPO)
    old_src = subprocess.check_output(["git", "-C", str(REPO), "show", f"{BASE_PIN}:scripts/coating_mpm_stage3a.py"])
    with tempfile.TemporaryDirectory() as td:
        p_old = Path(td) / "s3a_base.py"
        p_old.write_bytes(old_src)
        spec = importlib.util.spec_from_file_location("s3a_base", p_old)
        s3a_base = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(s3a_base)
        for mu_val, mtag in ((0.0, "MU00"), (0.5, "MU50")):
            ro = s3a_base.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=mu_val, n_steps_override=600)
            rn = s3a.run_single_disk_steps(eng, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(12), mu=mu_val, n_steps_override=600)
            print(
                f"  active_600st {mtag}: W_b={rn['ledger_summary']['max_w_b']:.4e} "
                f"I_pinch={rn['I_pinch']:.5f} bit_exact_sha={ro['final_state_sha256'] == rn['final_state_sha256']} "
                f"dI={abs(ro['I_pinch'] - rn['I_pinch']):.3e}"
            )

    receipts = {
        p.parent.name: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(data_dir.glob("*/arm_receipt.json"))
    }
    return receipts


def section_2(receipts: dict[str, dict]) -> None:
    print("\n[2] R2: COAT3A1-P2-01 / P2-02 / P2-04 CLOSURE & EDGE CASES")
    data_dir = REPO / "docs/data/coating_stage3a0_20261207"
    # P2-01: GC-1
    gc_cases = (
        ("C3-13 CE1", (0.175815, 0.237056, 0.232132), "grid"),
        ("C3-13 CE2", (0.356499, 0.395057, 0.379437), "grid"),
        ("95.5% 1st jump", (0.000, 0.955, 1.000), "grid"),
        ("15.1% 1st jump", (0.809, 0.960, 1.000), "grid"),
        ("14.9% 1st jump", (0.811, 0.960, 1.000), "grid"),
        ("dt MU00 I_pinch", (0.725032, 0.736032, 0.749363), "dt"),
        ("grid MU50 I_pinch", (0.776143, 0.757406, 0.755465), "grid"),
    )
    for lbl, seq, lad in gc_cases:
        r = s3a.evaluate_gc_ladder_posthoc(*seq, sat=0.020, ladder=lad)
        print(
            f"  GC-1 {lbl:18s}: pass={str(r['pass']):5s} d1={r['d1_rel']*100:5.2f}% "
            f"d2={r['d2_rel']*100:5.2f}% ord={str(r['ord_ok']):5s} "
            f"sat_only={str(r['sat_only_no_order_proof']):5s} r<1={str(r['r_below_one_diag']):5s}"
        )

    # P2-02: E0-1
    r_real = s3a.evaluate_ge0_posthoc_e01(receipts)
    # Independent recomputation of E0t decay ratio
    pi10 = receipts["E0t_C24_DT10"]["ledger_summary"]["max_Pi"] / receipts["E0t_C24_DT10"]["ledger_summary"]["e0_init"]
    pi025 = receipts["E0t_C24_DT025"]["ledger_summary"]["max_Pi"] / receipts["E0t_C24_DT025"]["ledger_summary"]["e0_init"]
    indep_ratio = pi10 / pi025
    print(
        f"  E0-1 real: pass={r_real['pass']} e0_max_pi_ok={r_real['e0_max_pi_ok']} "
        f"id_res_ok={r_real['id_res_all_ok']} decay_ok={r_real['e0t_decay_ratio_ok']} "
        f"mod_ratio={r_real['e0t_decay_ratio']:.6f} indep_ratio={indep_ratio:.6f} "
        f"diff={abs(r_real['e0t_decay_ratio'] - indep_ratio):.3e}"
    )
    b1 = copy.deepcopy(receipts)
    b1["E0_C36_DT36"]["ledger_summary"]["max_Pi"] = 0.031 * b1["E0_C36_DT36"]["ledger_summary"]["e0_init"]
    b2 = copy.deepcopy(receipts)
    b2["E0_C36_DT36"]["ledger_summary"]["max_identity_rel_residual"] = 1e-2
    b3 = copy.deepcopy(receipts)
    for aid, frac in (("E0t_C24_DT10", 0.0102), ("E0t_C24_DT05", 0.0101), ("E0t_C24_DT025", 0.0099)):
        b3[aid]["ledger_summary"]["max_Pi"] = frac * b3[aid]["ledger_summary"]["e0_init"]
    print(
        f"  E0-1 neg: C36_3.1%_pass={s3a.evaluate_ge0_posthoc_e01(b1)['pass']} "
        f"C36_id1e-2_pass={s3a.evaluate_ge0_posthoc_e01(b2)['pass']} "
        f"stagnant_E0t_pass={s3a.evaluate_ge0_posthoc_e01(b3)['pass']}"
    )

    # P2-04: Routing & contact_cal all_complete
    m_fail = copy.deepcopy(receipts)
    m_fail["A_C18_MU00_DT36"]["delta_eq"] = +0.0010
    ev_mf_def = s3a.evaluate_stage3a0_posthoc_amendment(m_fail, data_dir, adopt_gs1_1b_fallback=False)
    ev_mf_fb = s3a.evaluate_stage3a0_posthoc_amendment(m_fail, data_dir, adopt_gs1_1b_fallback=True)
    m50_fail = copy.deepcopy(receipts)
    m50_fail["A_C36_MU50_DT36"]["delta_eq"] = -0.3 * (1.0 / 600.0)
    ev_50f_fb = s3a.evaluate_stage3a0_posthoc_amendment(m50_fail, data_dir, adopt_gs1_1b_fallback=True)
    print(
        f"  routing: MU00_FAIL_def={ev_mf_def['overall_posthoc_status']} "
        f"MU00_FAIL_fb={ev_mf_fb['overall_posthoc_status']} "
        f"MU50_FAIL_fb={ev_50f_fb['overall_posthoc_status']}"
    )

    hs = (1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0)
    def mk_cc(bad_status: str | None) -> dict[str, dict]:
        out = {}
        for mtag in ("MU00", "MU50"):
            for idx, c in enumerate((18, 24, 36)):
                aid = f"CC_A_C{c}_{mtag}_DT36"
                out[aid] = {
                    "arm_id": aid,
                    "status": bad_status if (bad_status and aid == "CC_A_C36_MU00_DT36") else "COMPLETE",
                    "delta_eq": -0.02 * hs[idx],
                    "theta_react_dwell_end_deg": {"eps_half": 18.0, "eps": 18.0, "eps_double": 18.0},
                    "I_pinch": 0.75, "P_bar_W": 0.90, "P_dwell": 0.80, "L_c_jn": 0.050,
                    "gate_GL": {"pass": True}, "gate_GA": {"pass": True}, "gate_Gtheta": {"pass": True},
                }
        return out

    for st_name in (None, "TIME_LIMIT", "DOMAIN_EXIT_HOLD_FREE"):
        ev_cc = s3a.evaluate_contact_cal_6arms(mk_cc(st_name))
        print(f"  contact_cal status={str(st_name):21s}: all_complete={ev_cc['gates']['all_complete']} verdict={ev_cc['verdict']}")


def _boundary_4nbr(cells: int) -> tuple[float, int, float]:
    g = s3a.grid_of(cells)
    h = 1.0 / g
    x0, vol0 = s3a.seed_single_disk_r3(s3a.SE_CENTER, cells)
    m_p = s3a.RHO * vol0[0]
    s_step = 0.5 * h
    ij = set(
        zip(
            np.round((x0[:, 0] - s3a.SE_CENTER[0]) / s_step - 0.5).astype(int),
            np.round((x0[:, 1] - s3a.SE_CENTER[1]) / s_step - 0.5).astype(int),
        )
    )
    n4 = sum(1 for (i, j) in ij if any((i + di, j + dj) not in ij for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    return m_p, n4, (2.0 * math.pi * s3a.R_SE) / n4


def _sim_pull_1dof(sc: float, wad: float, dt_use: float, m_p: float, ap4: float) -> tuple[float, float, float]:
    dc = 2.0 * wad / sc
    d0 = 0.2 * dc
    k_se = (s3a.E_MOD / (1.0 - s3a.NU ** 2)) * ap4 / s3a.R_SE
    d = v = t = w_left = w_ke = w_trap = 0.0
    max_t = 2.0 * (dc + sc * s3a.R_SE / (s3a.E_MOD / (1.0 - s3a.NU ** 2))) / s3a.V_B + 0.05

    def tn_of(x: float) -> float:
        if x <= 0.0 or x >= dc:
            return 0.0
        return sc * (x / d0) if x <= d0 else sc * (dc - x) / (dc - d0)

    for _ in range(int(math.ceil(max_t / dt_use))):
        t += dt_use
        yp = s3a.V_B * t
        tn = tn_of(d)
        v_new = v + ((k_se * (yp - d) - ap4 * tn) / m_p) * dt_use
        d_new = d + v_new * dt_use
        if d_new < 0.0:
            d_new = v_new = 0.0
        tn_next = tn_of(d_new)
        w_left += tn * (d_new - d)
        w_ke += tn * 0.5 * (v + v_new) * dt_use
        w_trap += 0.5 * (tn + tn_next) * (d_new - d)
        d, v = d_new, v_new
        if d >= dc:
            break
    return (w_left / wad - 1.0) * 100.0, (w_ke / wad - 1.0) * 100.0, (w_trap / wad - 1.0) * 100.0


def section_3() -> None:
    print("\n[3] R3: COAT3A1-P1-02 CLOSURE & COAT3A1-R2-P2-01 QUADRATURE/MISQUOTE CHECK")
    circum = 2.0 * math.pi * s3a.R_SE
    for c in (18, 24, 36):
        m_p, n4, ap4 = _boundary_4nbr(c)
        print(f"  dOmega_0 c={c:2d}: N_4nbr={n4} A_p={ap4:.6e} sum_Ap_rel_err={abs(n4*ap4/circum - 1.0):.3e}")

    # 36c full sweep + sensitivity + worst-case test point
    m36, _, ap36 = _boundary_4nbr(36)
    dt36 = s3a.dt_cfl(36)
    rows_36 = (
        (0.5, 1e-4), (0.5, 3e-4), (0.5, 1e-3), (0.5, 3e-3), (0.5, 1e-2),
        (1.0, 1e-4), (1.0, 1e-3), (1.0, 3e-3),
    )
    for sr, ws in rows_36:
        sc = sr * s3a.SIGMA_Y
        wad = ws * s3a.SIGMA_Y * s3a.D_SE
        d0 = 0.4 * wad / sc
        om = math.sqrt(ap36 * (sc / d0) / m36)
        t_coh = 2.0 * math.pi / om
        n_sub = max(1, math.ceil(20.0 * dt36 / t_coh))
        dt_eff = dt36 / n_sub
        e1_l, e1_k, _ = _sim_pull_1dof(sc, wad, dt36, m36, ap36)
        es_l, es_k, es_t = _sim_pull_1dof(sc, wad, dt_eff, m36, ap36)
        e50_l, e50_k, _ = _sim_pull_1dof(sc, wad, dt36 / 50.0, m36, ap36)
        print(
            f"  36c sc/sy={sr:.1f} W*={ws:7.1e}: n_sub={n_sub} T/dt_eff={t_coh/dt_eff:5.2f} w*dt_eff={om*dt_eff:.3f} | "
            f"n1(left={e1_l:+6.2f}%,ke={e1_k:+6.2f}%) | "
            f"dt_eff(left={es_l:+6.2f}%,ke={es_k:+5.2f}%,trap={es_t:+5.2f}%) | "
            f"dt/50(left={e50_l:+5.2f}%,ke={e50_k:+5.2f}%)"
        )

    # 18c & 24c checks under both dt_CFL(c) and dt_CFL(36)
    for c in (18, 24):
        m_p, _, ap4 = _boundary_4nbr(c)
        dt_c = s3a.dt_cfl(c)
        for sr, ws in ((0.5, 3e-3), (0.5, 1e-4), (1.0, 1e-4)):
            sc = sr * s3a.SIGMA_Y
            wad = ws * s3a.SIGMA_Y * s3a.D_SE
            d0 = 0.4 * wad / sc
            t_coh = 2.0 * math.pi / math.sqrt(ap4 * (sc / d0) / m_p)
            for lbl, dt_b in ((f"dt_CFL({c})", dt_c), ("dt_CFL(36)", dt36)):
                ns = max(1, math.ceil(20.0 * dt_b / t_coh))
                el, ek, _ = _sim_pull_1dof(sc, wad, dt_b / ns, m_p, ap4)
                print(
                    f"  {c:2d}c {lbl:10s} sc/sy={sr:.1f} W*={ws:7.1e}: n_sub={ns} "
                    f"T/dt_eff={t_coh/(dt_b/ns):5.2f} left={el:+6.2f}% ke={ek:+5.2f}%"
                )


def section_4() -> None:
    print("\n[4] R4: DRAFT V2 COMPLETENESS, PLACEHOLDERS & HYGIENE")
    draft_p = REPO / "docs/reviews/coating_stage3a1_prereg_draft_20261209.md"
    txt = draft_p.read_bytes().decode("utf-8")
    checks = {
        "has_stretch_833_1238": ("+8.33%" in txt and "+12.38%" in txt),
        "has_T_AD1_to_T_AD7": all(f"`T_AD{i}`" in txt for i in range(1, 8)),
        "has_active_coh_assert": "active_coh_particles > 0" in txt,
        "has_contacted_p_false": "contacted_p == False" in txt,
        "has_n_sub_formula": "n_sub = max(1, ceil(20 * dt_CFL(c) / T_coh))" in txt,
        "has_N4_100_132_200": "100 / 132 / 200" in txt,
        "zero_sha_placeholder": len(re.findall(r"<<sha:[^>]+>>", txt)) == 0,
    }
    print(f"  draft_v2_checks: {checks}")

    pats = (
        ("CR", re.compile(r"\r")),
        ("home_path", re.compile(r"/" + "home" + r"/[A-Za-z0-9._-]+")),
        ("win_path", re.compile(r"[A-Za-z]:\\")),
        ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
        ("ip_port", re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b")),
        ("bt_sha64", re.compile(r"`[0-9a-f]{64}`")),
        ("sha_placeholder", re.compile(r"<<sha:[^>]+>>")),
    )
    for rel in (
        "scripts/coating_mpm_stage3a.py",
        "scripts/test_coating_stage3a0_amendment_and_contact.py",
        "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
        "docs/reviews/agy_coat3a1_r2_request_20261209.md",
    ):
        t = (REPO / rel).read_bytes().decode("utf-8")
        hits = {k: len(p.findall(t)) for k, p in pats if p.findall(t)}
        print(f"  hygiene {rel}: {hits}")


def main() -> int:
    section_0()
    receipts = section_1()
    section_2(receipts)
    section_3()
    section_4()
    print("\nALL_R2_CHECKS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
