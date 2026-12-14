#!/usr/bin/env python3
"""Independent read-only arithmetic and code/card audit for REQ04P-PREREG-1214.

No simulations, no LAMMPS execution, no access to Track B 12-07 54-run per-arm values,
no access to Rint sigma or other-reviewer verdicts. Pure Python arithmetic and read-only
inspection of repository text/JSON/litdb-card files only.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_line(lines: list[str], substr: str) -> int | None:
    for idx, ln in enumerate(lines, 1):
        if substr in ln:
            return idx
    return None


def main() -> int:
    out: list[str] = []
    emit = out.append

    emit("REQ04P-PREREG-1214 INDEPENDENT AUDIT (NO SIMULATION · PURE ARITHMETIC & CODE/CARD CHECK)")
    emit("")

    # ------------------------------------------------------------------
    # [S1] Input fingerprints & read-only scope
    # ------------------------------------------------------------------
    emit("[S1] INPUT FINGERPRINTS (REPO-RELATIVE)")
    tracked = [
        "docs/reviews/rebuttal_req04_pellet_prereg_request_20261214.md",
        "docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md",
        "docs/reviews/w_ad_req04_definition_20261208.md",
        "docs/reviews/w_ad_req04_area_ratio_method_20261208.md",
        "scripts/req04_area_ratio.py",
        "scripts/req03_trackb_bpm_mapping.py",
        "scripts/req03_trackb_pellet_runner.py",
        "docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json",
    ]
    texts: dict[str, list[str]] = {}
    for rel in tracked:
        p = REPO_ROOT / rel
        if not p.is_file():
            emit(f"  MISSING: {rel}")
            return 2
        raw = p.read_bytes()
        lines = raw.decode("utf-8").splitlines()
        texts[rel] = lines
        emit(f"  {rel}: bytes={len(raw)} lines={len(lines)} sha256={hashlib.sha256(raw).hexdigest()}")

    draft_lines = texts["docs/reviews/w_ad_req04_pellet_prereg_draft_20261208.md"]
    draft_text = "\n".join(draft_lines)
    runner_lines = texts["scripts/req03_trackb_pellet_runner.py"]
    area_lines = texts["scripts/req04_area_ratio.py"]
    excerpt = json.loads(
        (REPO_ROOT / "docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json")
        .read_text(encoding="utf-8")
    )

    # Elastic constants & BPM core formulas
    E_GPa = 22.06
    nu = 0.356
    rho_g_cm3 = 1.64
    R_um = 0.5
    E_star_GPa = E_GPa / (2.0 * (1.0 - nu * nu))
    G_GPa = E_GPa / (2.0 * (1.0 + nu))
    kappa_GPa = E_GPa / (3.0 * (1.0 - 2.0 * nu))
    ks_over_kr = 2.0 * (1.0 - nu) / (2.0 - nu)
    kr_over_ks = 1.0 / ks_over_kr
    m_p_kg = (rho_g_cm3 * 1e3) * (4.0 / 3.0) * math.pi * (R_um * 1e-6) ** 3
    m_red_kg = 0.5 * m_p_kg

    def bpm_params(a_um: float, W_Jm2: float) -> dict[str, float]:
        Ab_um2 = math.pi * a_um * a_um
        Kn_MPa_nm = 2.0 * E_star_GPa / (math.pi * a_um)  # GPa/um == MPa/nm
        T_MPa = math.sqrt(2.0 * Kn_MPa_nm * (W_Jm2 * 1e3))
        df_nm = T_MPa / Kn_MPa_nm
        Frc_uN = T_MPa * Ab_um2  # MPa * um^2 == uN
        kr_Nm = 2.0 * (E_star_GPa * 1e9) * (a_um * 1e-6)
        ks_Nm = kr_Nm * ks_over_kr
        Tb_ns = 2.0 * math.pi * math.sqrt(m_red_kg / kr_Nm) * 1e9
        # In units micro: k_r in uN/um = N/m = 1e3 nN/um; energy in fJ = 1e-15 J
        # Check: 1 N/m * (1 um)^2 = 1e-12 J = 1e3 fJ -> k_r_micro (nN/um) = kr_Nm * 1e3
        kr_micro = kr_Nm * 1e3  # nN/um = pg/us^2
        ks_micro = ks_Nm * 1e3
        return {
            "a_um": a_um,
            "Ab_um2": Ab_um2,
            "Kn_MPa_nm": Kn_MPa_nm,
            "T_MPa": T_MPa,
            "df_nm": df_nm,
            "Frc_uN": Frc_uN,
            "kr_Nm": kr_Nm,
            "ks_Nm": ks_Nm,
            "kr_micro": kr_micro,
            "ks_micro": ks_micro,
            "Tb_ns": Tb_ns,
            "WAb_fJ": W_Jm2 * Ab_um2 * 1e3,
        }

    # ------------------------------------------------------------------
    # [S2] P1-01: LAMMPS 098ffdefa525 BPM single() PBC bug, store/local, svector, G_out
    # ------------------------------------------------------------------
    emit("")
    emit("[S2] P1-01 AUDIT: LAMMPS 098ffdefa525 store/local, svector, PBC engpot explosion, G_out damping")
    by_path = {f["path"]: f for f in excerpt["files"]}
    bpm_cpp_code = "\n".join(ln for sn in by_path["src/BPM/bond_bpm.cpp"]["snippets"] for ln in sn["code"])
    rot_cpp_code = "\n".join(ln for sn in by_path["src/BPM/bond_bpm_rotational.cpp"]["snippets"] for ln in sn["code"])

    store_local_tokens = re.findall(r'strcmp\(arg\[iarg\], "([^"]+)"\) == 0', bpm_cpp_code)
    store_local_fields = [t for t in store_local_tokens if t not in ("store/local", "overlay/pair", "break")]
    svector_lines = [ln.strip() for ln in rot_cpp_code.splitlines() if "svector[" in ln and "else" not in ln]
    has_breaking_fabs = "fabs(Fr_elastic_mag) / Fcr[type]" in rot_cpp_code
    has_store_engpot = "engpot" in store_local_fields
    has_store_force = any(t in store_local_fields for t in ("force", "dist", "B", "breaking"))
    has_pbc_bug_guard = find_line(runner_lines, "upstream_single_pbc_bug")
    has_pbc_corrupt_line = find_line(runner_lines, 'e_status = "pbc_corrupt"')
    has_aux_zeta0_line = find_line(runner_lines, "def build_aux_specs")
    has_damped_meaning_line = find_line(runner_lines, "damped runs: residual = damping loss")

    emit(f"  source_commit_sha = {excerpt['source_commit_sha']}")
    emit(f"  store/local supported fields ({len(store_local_fields)}) = {store_local_fields}")
    emit(f"  store/local supports engpot={has_store_engpot}, dist/force/B={has_store_force}")
    emit(f"  average_frame_forces uses fabs(Fr_elastic_mag)/Fcr = {has_breaking_fabs}")
    emit(f"  single() svector assignments count = {len(svector_lines)} (outputs ri_norm, ri[0..2], force1on2[0..2]; no B/Fs/Tb/Tt)")
    emit(f"  runner PBC guard lines: e_status=pbc_corrupt @ L{has_pbc_corrupt_line}, upstream_single_pbc_bug @ L{has_pbc_bug_guard}")
    emit(f"  runner damping ledger lines: damped_meaning @ L{has_damped_meaning_line}, build_aux_specs(zeta=0) @ L{has_aux_zeta0_line}")

    # Analytical zero-strain periodic-bond engpot explosion counterexample (bond_bpm_rotational.cpp L487-490)
    bp025_028 = bpm_params(0.25, 0.28)
    Lx_um = 10.0
    r0_um = 2.0 * math.sqrt(R_um * R_um - 0.25 * 0.25)
    rf_unwrapped = Lx_um - r0_um
    ebond_pbc_fJ = 0.5 * (
        bp025_028["kr_micro"] * (rf_unwrapped - r0_um) ** 2
        + bp025_028["ks_micro"] * (rf_unwrapped ** 2) * (math.pi ** 2)
    )
    ratio_pbc_over_WAb = ebond_pbc_fJ / bp025_028["WAb_fJ"]
    emit(f"  PBC zero-strain counterexample (Lx={Lx_um:.1f} um, r0={r0_um:.6f} um, a=0.25 um, W=0.28):")
    emit(f"    true step-0 engpot = 0.0 fJ; W*A_b = {bp025_028['WAb_fJ']:.6f} fJ")
    emit(f"    unwrapped |rf| = {rf_unwrapped:.6f} um, gamma = pi -> single() ebond = {ebond_pbc_fJ:.6e} fJ ({ratio_pbc_over_WAb:.3e} x W*A_b)")

    # ------------------------------------------------------------------
    # [S3] P1-02: S4 compression k_SC sign/singularity, D1 10 MPa compression break, D2 pair zero/overlay contradiction
    # ------------------------------------------------------------------
    emit("")
    emit("[S3] P1-02 AUDIT: S4 k_SC SIGN/SINGULARITY, D1 10 MPa COMPRESSION BREAK, D2 SPRINGBACK CONTRADICTION")
    P_op = 3.0  # MPa
    A_gb_med = 0.322  # um^2 (area_ratio_method §7-2 s101 L12 median)
    bp025_011 = bpm_params(0.25, 0.11)
    m_025 = A_gb_med / bp025_011["Ab_um2"]
    for nu_eff in (0.045, 0.25):
        K0 = nu_eff / (1.0 - nu_eff)
        szz = -P_op
        sxx = -K0 * P_op
        ksc_vert = (-1.0) / (szz * A_gb_med)
        sstar_vert = bp025_011["T_MPa"] / (ksc_vert * m_025)
        ksc_horz = (+0.1) / (sxx * A_gb_med)
        sstar_horz = bp025_011["T_MPa"] / (ksc_horz * m_025)
        emit(
            f"  S4 counterexample (P_op=3.0 MPa, nu_eff={nu_eff:.3f}, K0={K0:.4f}, sxx={sxx:.4f} MPa, A_GB={A_gb_med:.3f} um2, m={m_025:.4f}):"
        )
        emit(f"    vertical compressed bond (Fn=-1.0 uN, tf={szz:+.3f} MPa): k_SC={ksc_vert:+.4f}, sigma*_f={sstar_vert:+.2f} MPa [FALSE POSITIVE]")
        emit(f"    transverse tensile bond  (Fn=+0.1 uN, tf={sxx:+.4f} MPa): k_SC={ksc_horz:+.4f}, sigma*_f={sstar_horz:+.2f} MPa [NEGATIVE STRENGTH]")

    # D1 10 MPa compression break risk in S4
    mean_face_force_uN = P_op * A_gb_med
    emit(f"  S4 mean axial face load at P_op=3.0 MPa (A_GB={A_gb_med:.3f} um2): F_face = {mean_face_force_uN:.4f} uN")
    for a_val in (0.25, 0.06, 0.05, 0.02):
        bp = bpm_params(a_val, 0.28)
        m_loc = A_gb_med / bp["Ab_um2"]
        B_mean = mean_face_force_uN / bp["Frc_uN"]
        emit(
            f"    D1 W=0.28 a={a_val:.2f} um: Ab={bp['Ab_um2']:.5f} um2, m={m_loc:6.2f}, T={bp['T_MPa']:6.2f} MPa, "
            f"F_rc={bp['Frc_uN']:6.3f} uN -> B(F_face)={B_mean:.4f}, B(3*F_face)={3.0*B_mean:.4f}"
        )

    # D2 pair_granular / bond_bpm overlay/pair no check
    pair_gran_code = "\n".join(ln for sn in by_path["src/GRANULAR/pair_granular.cpp"]["snippets"] for ln in sn["code"])
    has_special_zero_req = "special_lj[1] != 0.0" in bpm_cpp_code
    has_factor_lj_skip = "if (factor_lj == 0) continue;" in pair_gran_code
    emit(
        f"  D2 springback check: overlay/pair no enforces special_lj[1]==0 ({has_special_zero_req}) "
        f"and pair_granular skips factor_lj==0 ({has_factor_lj_skip}) -> both pair zero and MDR+overlay/pair no zero S1 contact force on 100%-bonded pairs"
    )

    # ------------------------------------------------------------------
    # [S4] P1-03: F0 / MDR unclosed parameters, radius-growth mass inflation, monodisperse req04_area_ratio.py
    # ------------------------------------------------------------------
    emit("")
    emit("[S4] P1-03 AUDIT: F0/MDR UNCLOSED LOCKS, RADIUS GROWTH MASS INFLATION, MONODISPERSE AREA SCRIPT")
    unclosed_checks = [
        ("F0-1 pair/model unknown", "어느 pair 명령의 어느 모형으로 들어갔는지 [미확인]" in draft_text),
        ("F0-3 overlap limit deferred", "겹침이 모형 적용 범위 안 (값 = F0 에서 문서 대조 [미확인])" in draft_text),
        ("S1 hold duration deferred", "길이 = F0 에서 정함" in draft_text),
        ("MDR Y given as range", "Y ≈ 0.18–0.22 GPa" in draft_text),
        ("MDR other params unknown", "다른 매개변수 기본값 [미확인]" in draft_text),
        ("MDR a_c output unknown", "MDR 출력 방식 [미확인]" in draft_text),
        ("G-O fallback target porosities unspecified", "기공률 대리' 표지" in draft_text and "폴백 표적 기공률" not in draft_text),
    ]
    for label, flag in unclosed_checks:
        emit(f"  check[{label}] = {flag}")

    # Monodisperse check on scripts/req04_area_ratio.py
    ar_rdef = find_line(area_lines, "R_DEFAULT = 0.5")
    ar_vor = find_line(area_lines, "vor = Voronoi(P2)")
    ar_zchk = find_line(area_lines, "abs(z.min() - R_DEFAULT)")
    ar_has_laguerre_impl = any("power" in ln.lower() and "def " in ln.lower() for ln in area_lines)
    emit(
        f"  scripts/req04_area_ratio.py: R_DEFAULT=0.5 @ L{ar_rdef}, Voronoi(P2) @ L{ar_vor}, "
        f"z-range monodisperse check @ L{ar_zchk}, polydisperse_laguerre_impl={ar_has_laguerre_impl}"
    )

    # Apparent radius growth mass inflation if passed to bpm/sphere with fixed rho=1.64
    for dr_pct in (5.0, 10.0, 15.0):
        f = 1.0 + dr_pct / 100.0
        dm_pct = (f ** 3 - 1.0) * 100.0
        dtb_pct = (f ** 1.5 - 1.0) * 100.0
        emit(f"  MDR R_i growth +{dr_pct:4.1f}% at fixed rho=1.64 -> bpm/sphere mass +{dm_pct:5.2f}%, T_b +{dtb_pct:5.2f}%")

    # ------------------------------------------------------------------
    # [S5] P1-04: Area bases pre-CFS undefinedness + 48 MPa arithmetic + 10 MPa fixed-a_b bias
    # ------------------------------------------------------------------
    emit("")
    emit("[S5] P1-04 AUDIT: PRE-CFS AREA DENOMINATOR, 48 MPa ARITHMETIC, 10 MPa A_b/A_c BIAS")
    F_sample_uN = 1000.0  # 10 MPa * 100 um^2
    A_proj_sample = 100.0
    sig_nom_sample = F_sample_uN / A_proj_sample
    sig_1bond_sample = F_sample_uN / bp025_011["Ab_um2"]
    emit(
        f"  Pre-CFS 1-bond counterexample (F={F_sample_uN:.1f} uN, A_proj={A_proj_sample:.1f} um2, sigma_nom={sig_nom_sample:.1f} MPa): "
        f"F/A_bond(1 bond, a=0.25, |nz|=1) = {sig_1bond_sample:.2f} MPa ({sig_1bond_sample/sig_nom_sample:.1f}x nominal)"
    )
    emit(
        f"  48 MPa arithmetic: T(W=0.11, a=0.25)={bp025_011['T_MPa']:.4f} MPa; "
        f"x0.56={bp025_011['T_MPa']*0.56:.2f}, x0.575={bp025_011['T_MPa']*0.575:.2f}, x0.58={bp025_011['T_MPa']*0.58:.2f} MPa"
    )
    emit(
        f"  W=0.11 vs W=0.28 scaling: sqrt(0.11/0.28)={math.sqrt(0.11/0.28):.6f}, "
        f"rho_ratio=sqrt(0.28/0.11)={math.sqrt(0.28/0.11):.6f}"
    )
    H_GPa = 0.6
    for P_fab, Z, phi in ((10.0, 6.0, 0.65), (10.0, 7.0, 0.70), (100.0, 8.0, 0.78), (400.0, 10.0, 0.88)):
        p_mean = (2.0 / 3.0) * P_fab  # K0=0.5
        F_lw = p_mean * math.pi * (1.0 ** 2) / (Z * phi)
        A_c = F_lw / (H_GPa * 1e3)
        a_c = math.sqrt(A_c / math.pi)
        de_nm = (F_lw / (2.0 * E_star_GPa * 1e3 * a_c)) * 1e3
        emit(
            f"  E1/E3 Love-Weber (P={P_fab:5.1f} MPa, Z={Z:4.1f}, phi={phi:.2f}): "
            f"F={F_lw:6.2f} uN, a_c={a_c:.4f} um, A_b(0.25)/A_c={bp025_011['Ab_um2']/A_c:5.2f}x, delta_e={de_nm:5.2f} nm"
        )
    for a_est in (0.05, 0.06, 0.07):
        emit(f"  E1 range check a_c={a_est:.2f} um -> A_b(0.25)/A_c = {(0.25/a_est)**2:.2f}x")

    # ------------------------------------------------------------------
    # [S6] P1-05: Missing numeric locks, lateral-QC 8.33 GPa cliff, H_free vs H_bed volume mismatch
    # ------------------------------------------------------------------
    emit("")
    emit("[S6] P1-05 AUDIT: MISSING NUMERIC LOCKS, LATERAL-QC 8.33 GPa CLIFF, H_free vs H_bed SHIFT")
    lock_checks = [
        ("sig_floor numeric value missing", "값은 결과 전 등록" in draft_text and "sig_floor" not in draft_text),
        ("eps_cap numeric value missing", "eps_cap" not in draft_text and "3e-4" not in draft_text and "3 × 10⁻⁴" not in draft_text and "0.0003" not in draft_text),
        ("gauge height H_eff/H_free unspecified", "H_eff" not in draft_text and "H_free" not in draft_text),
        ("N given as range 2000-3000", "2,000–3,000" in draft_text),
        ("KE threshold numeric value missing", "운동 에너지 문턱" in draft_text),
        ("S6 max strain numeric value missing", "변형 끝" in draft_text and "eps_max" not in draft_text),
        ("zeta_damp numeric value missing", "zeta" not in draft_text.lower() and "0.08" not in draft_text),
        ("L4 says between-grip volume", "그립 면 사이 L_x L_y H" in draft_text),
    ]
    for label, flag in lock_checks:
        emit(f"  check[{label}] = {flag}")

    # Lateral-QC cliff arithmetic (same as REQ03B-RR-P2-04)
    eps_tick9 = 9.0 / 37500.0  # step 180 of 75000 at eps_max=0.10
    E_cliff_GPa = 2.0 / eps_tick9 * 1e-3  # MPa / strain -> GPa
    emit(f"  Track B REG_DEFS cliff (sig_floor=2.0 MPa, eps_cap=3e-4, min_lat_steps=3): eps_9={eps_tick9:.6e} -> E_min={E_cliff_GPa:.4f} GPa")
    for E_test in (1.5, 3.0, 5.0, 8.3334, 12.0):
        n_chk = sum(1 for k in range(12) if E_test * 1e3 * (k / 37500.0) >= 2.0)
        emit(f"    E_eff={E_test:6.4f} GPa -> checked_steps={n_chk} ({'PASS_ELIGIBLE' if n_chk >= 3 else 'N/A_CLIFF'})")

    # H_bed vs H_free lateral volume ratio (runner L692 uses H_bed = Lz_bed + dz)
    for Lz in (10.0, 10.4, 12.0):
        H_free = Lz - 2.0
        ratio_hb_hf = Lz / H_free
        emit(f"  L4 volume mismatch at Lz={Lz:.1f} um: H_bed={Lz:.1f} vs H_free(between grips)={H_free:.1f} -> ratio={ratio_hb_hf:.4f} (+{(ratio_hb_hf-1)*100:.1f}%)")

    # ------------------------------------------------------------------
    # [S7] P2-03 & P3-01/P3-02: Exact elastic/BPM/MDR dt, platen travel, inertial number I, line-number drift
    # ------------------------------------------------------------------
    emit("")
    emit("[S7] P2-03 & P3 AUDIT: BPM/MDR dt, PLATEN TRAVEL, INERTIAL NUMBER I, MIXED-MODE, RUNNER LINE DRIFT")
    x_star = kr_over_ks / (1.0 + kr_over_ks)
    e_min_frac = x_star * x_star + kr_over_ks * (1.0 - x_star) ** 2
    dt_mdr_kappa_ps = 0.08 * math.sqrt(m_p_kg / (kappa_GPa * 1e9 * R_um * 1e-6)) * 1e12
    dt_mdr_B0_ps = 0.08 * math.sqrt(m_p_kg / (26.23e9 * R_um * 1e-6)) * 1e12
    emit(f"  E*={E_star_GPa:.6f} GPa, G={G_GPa:.6f} GPa, kappa={kappa_GPa:.6f} GPa")
    emit(f"  ks/kr={ks_over_kr:.6f}, kr/ks={kr_over_ks:.6f} (draft L70: 1.277; exact rounds to 1.276)")
    emit(f"  mixed-mode minimum (r_s=1): E_min={e_min_frac:.6f} W*Ab at tensile_frac x*={x_star:.6f}")
    emit(f"  MDR dt=0.08*sqrt(m/(kappa*R)): kappa=25.53 GPa -> {dt_mdr_kappa_ps:.3f} ps; B0=26.23 GPa -> {dt_mdr_B0_ps:.3f} ps")
    for a_val in (0.10, 0.25, 0.30, 0.40, 0.45):
        bp = bpm_params(a_val, 0.28)
        emit(
            f"  BPM a={a_val:.2f} um: Kn={bp['Kn_MPa_nm']:6.2f} MPa/nm, Tb={bp['Tb_ns']:.4f} ns, "
            f"/100={bp['Tb_ns']*10:5.2f} ps, /200={bp['Tb_ns']*5:5.2f} ps, /400={bp['Tb_ns']*2.5:5.2f} ps"
        )
    # Cross-check independent arithmetic against scripts/req03_trackb_bpm_mapping.py
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from req03_trackb_bpm_mapping import map_bpm_bond
    max_rel_err = 0.0
    for W_chk in (0.11, 0.28, 0.56):
        ours = bpm_params(0.25, W_chk)
        repo_bp = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=0.25, W_Jm2=W_chk, rho_g_cm3=1.64, r_s=1.0, smooth=False)
        for a, b in (
            (ours["Kn_MPa_nm"], repo_bp.K_n_MPa_per_nm),
            (ours["T_MPa"], repo_bp.T_n_max_MPa),
            (ours["df_nm"], repo_bp.delta_c_nm),
            (ours["kr_micro"], repo_bp.k_r_micro),
            (ours["Tb_ns"], repo_bp.T_b_ns),
        ):
            max_rel_err = max(max_rel_err, abs(a - b) / max(abs(b), 1e-30))
    emit(f"  cross_check vs req03_trackb_bpm_mapping.map_bpm_bond (a=0.25, W=0.11/0.28/0.56): max_rel_err = {max_rel_err:.3e}")
    H0_um = 12.0
    v_plate = 1.0
    for P_MPa in (0.1, 1.0, 10.0, 100.0, 400.0):
        I_num = (v_plate / (H0_um * 1e-6)) * (1e-6) * math.sqrt(1640.0 / (P_MPa * 1e6))
        emit(f"  S1 inertial number (v=1 m/s, H=12 um, P={P_MPa:5.1f} MPa): I = {I_num:.5e}")
    need_55_90 = H0_um * (1.0 - 0.55 / 0.90)
    need_50_92 = H0_um * (1.0 - 0.50 / 0.92)
    emit(f"  S1 travel needed (H0=12 um): phi 0.55->0.90 = {need_55_90:.3f} um; phi 0.50->0.92 = {need_50_92:.3f} um")
    for label, dt_ps in (("draft_15ps", 15.0), ("a025_div100", 16.383), ("a025_div200", 8.191), ("mdr_20p75ps", dt_mdr_kappa_ps)):
        dz = 3e5 * (dt_ps * 1e-12) * v_plate * 1e6
        emit(f"    3e5 steps @ {label} ({dt_ps:6.3f} ps), v=1 m/s -> travel = {dz:.3f} um")

    # Runner line-number drift check (draft cites d94c55861 lines vs c97008b49 current lines)
    line_drifts = [
        ("L3 input-echo G_GB (draft L811)", "e_gb_fJ = w_p * ab_p * 1e3"),
        ("L4 box-volume V_lmp (draft L723)", "V_lmp = lxs * lys * (Lz_bed + 6.0)"),
        ("L5 bl_every=400 (draft L590)", "bl_every = 400"),
        ("L7 ledger_res tautology (draft L842-845)", "ledger_res = abs(W_ext_sep"),
        ("L8 TemporaryDirectory (draft L592)", 'TemporaryDirectory(prefix=f"req03_{run_id}_'),
        ("§3-3 bond_style (draft L632)", "bond_style bpm/rotational overlay/pair no smooth no break yes frame average"),
        ("§3-3 bond_coeff (draft L442-446)", 'f"bond_coeff {bt} {bp.k_r_micro:.12e}'),
    ]
    emit("  Runner line-number drift (draft citations vs current c97008b49 scripts/req03_trackb_pellet_runner.py):")
    for lbl, pat in line_drifts:
        if "bond_style" in lbl:
            hits = [i for i, ln in enumerate(runner_lines, 1) if pat in ln]
            emit(f"    {lbl} -> current lines {hits}")
        else:
            emit(f"    {lbl} -> current L{find_line(runner_lines, pat)}")

    # ------------------------------------------------------------------
    # [S8] Canonical litdb card cross-check (if ref present)
    # ------------------------------------------------------------------
    emit("")
    emit("[S8] CANONICAL LITDB CARD CROSS-CHECK")
    lit_ref = None
    for cand in ("origin/claude/friendly-meitner-lldvar", "claude/friendly-meitner-lldvar"):
        r = subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "--verify", cand], capture_output=True, text=True)
        if r.returncode == 0:
            lit_ref = cand
            break
    if lit_ref is None:
        emit("  litdb_ref = NOT_PRESENT (skipped)")
    else:
        emit(f"  litdb_ref = {lit_ref}")
        slugs = [
            "xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes",
            "zunker2025_dem_large_deformation_compaction",
            "var2026_sulfide_se_mechanical_properties_local_indentation_pellet",
            "perera2024_fracture_toughening_solid_electrolytes_thesis",
            "clemmer2024_bpm_elastic_grain_compaction_beyond_jamming",
            "miss2026_insitu_conductivity_porosity_pressure_compaction",
            "faka2026_particle_size_consolidation_strain_lpscl",
            "song2025_porous_argyrodite_modulus_fracture_toughness",
        ]
        ls = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "ls-tree", "--name-only", f"{lit_ref}:litdb/papers"],
            capture_output=True, text=True, check=True,
        ).stdout.splitlines()
        card_set = set(ls)
        for s in slugs:
            emit(f"  slug[{s}] exists = {f'{s}.md' in card_set}")

        def card_text(slug: str) -> str:
            return subprocess.run(
                ["git", "-C", str(REPO_ROOT), "show", f"{lit_ref}:litdb/papers/{slug}.md"],
                capture_output=True, text=True, check=True,
            ).stdout

        zt = card_text("zunker2025_dem_large_deformation_compaction")
        vt = card_text("var2026_sulfide_se_mechanical_properties_local_indentation_pellet")
        mt = card_text("miss2026_insitu_conductivity_porosity_pressure_compaction")
        ft = card_text("faka2026_particle_size_consolidation_strain_lpscl")
        st = card_text("song2025_porous_argyrodite_modulus_fracture_toughness")
        pt = card_text("perera2024_fracture_toughening_solid_electrolytes_thesis")
        ct = card_text("clemmer2024_bpm_elastic_grain_compaction_beyond_jamming")

        card_facts = [
            ("zunker2025_overlap_cap_0p95", "0.95R" in zt and "0.95" in zt),
            ("zunker2025_psi_b_0p125_tuned", "ψb = 0.125" in zt and "튜닝" in zt),
            ("zunker2025_RD_0p8_axial_underpredict", "0.8 뒤 축 과소" in zt or "0.8 뒤 축응력 과소" in zt),
            ("zunker2025_A22_exponent_diff_4x", "−1.1 δY/R" in zt),
            ("zunker2025_3pass_triplet_overhead", "3-패스 구조" in zt and "O(N·⟨Z⟩²)" in zt),
            ("var2026_RD_0p68_0p73_0p78", "0.68" in vt and "0.73" in vt and "0.78" in vt),
            ("var2026_H_545_665_Ip12", "545" in vt and "665" in vt and "I_p ≈ 12" in vt),
            ("miss2026_10MPa_0p30_400MPa_0p04_1p62pct", "0.30" in mt and "0.04" in mt and "1.62 %" in mt),
            ("faka2026_300MPa_26p3_12p9", "26.3" in ft and "12.9" in ft),
            ("song2025_13pm2_360MPa_60C_2h", "13 ± 2 %" in st and "360 MPa" in st and "60 °C 2 h" in st),
            ("perera2024_cold_H_571", "571 MPa" in pt),
            ("clemmer2024_phi_sphere_gt_1", "φ_sphere > 1" in ct),
        ]
        for k, ok in card_facts:
            emit(f"  card_fact[{k}] = {ok}")

        # Verify var2026 1.87 -> 1.64 conversion arithmetic
        for p_mpa, rd187, draft_rd164 in ((100, 0.68, 0.775), (220, 0.73, 0.832), (400, 0.78, 0.889)):
            calc = rd187 * 1.87 / 1.64
            emit(f"  var2026 {p_mpa} MPa: {rd187:.2f}*1.87/1.64={calc:.4f} vs draft={draft_rd164:.3f} (diff={calc-draft_rd164:+.4f})")

    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
