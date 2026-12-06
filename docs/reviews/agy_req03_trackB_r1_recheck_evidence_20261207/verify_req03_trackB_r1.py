#!/usr/bin/env python3
"""
Independent zero-simulation verification & counterexample suite for
REQ03B-R1-1207 (narrow recheck of `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` r1).

Pure Python 3 standard library only (no external packages, no network calls,
no subprocess calls, no file writes, 0 simulation steps). Reads only repository
files and offline JSON snapshots in this evidence folder and the r0 evidence folder.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
from pathlib import Path

EV_A2_TO_JM2 = 16.02176634


def det3(m: list[list[int]]) -> int:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def apply3(m: list[list[int]], v: tuple[int, int, int]) -> tuple[int, int, int]:
    return tuple(sum(m[i][j] * v[j] for j in range(3)) for i in range(3))  # type: ignore[return-value]


def build_groups() -> tuple[list[list[int]], list[list[int]], list[list[int]]]:
    o_group = []
    oh_group = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            m = [[0] * 3 for _ in range(3)]
            for i in range(3):
                m[i][perm[i]] = signs[i]
            oh_group.append(m)
            if det3(m) == 1:
                o_group.append(m)
    tet = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    td_group = [m for m in oh_group if set(apply3(m, v) for v in tet) == set(tet)]
    t_group = [m for m in o_group if set(apply3(m, v) for v in tet) == set(tet)]
    return o_group, t_group, td_group


O_GROUP, T_GROUP, TD_GROUP = build_groups()
TET = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]


def c2_mat(n: tuple[int, int, int]) -> list[list[float]]:
    nn = sum(x * x for x in n)
    return [[2.0 * n[i] * n[j] / nn - (1.0 if i == j else 0.0) for j in range(3)] for i in range(3)]


def mirror_mat(n: tuple[int, int, int]) -> list[list[float]]:
    nn = sum(x * x for x in n)
    return [[(1.0 if i == j else 0.0) - 2.0 * n[i] * n[j] / nn for j in range(3)] for i in range(3)]


def in_group(m: list[list[float]], grp: list[list[int]], tol: float = 1e-9) -> bool:
    return any(
        all(abs(m[i][j] - g[i][j]) < tol for i in range(3) for j in range(3)) for g in grp
    )


def rot_angle(m: list[list[float]]) -> float:
    tr = m[0][0] + m[1][1] + m[2][2]
    return math.degrees(math.acos(max(-1.0, min(1.0, (tr - 1.0) / 2.0))))


def disorientation_c2(n: tuple[int, int, int]) -> float:
    r = c2_mat(n)
    return min(rot_angle(matmul(s, r)) for s in O_GROUP)


def ps4_patterns(fam: tuple[int, int, int]) -> set[tuple[float, ...]]:
    out = set()
    for perm in itertools.permutations(fam):
        for s in itertools.product([1, -1], repeat=3):
            n = tuple(perm[i] * s[i] for i in range(3))
            nn = math.sqrt(sum(x * x for x in n))
            if nn == 0:
                continue
            p = tuple(
                sorted(
                    round(abs(sum(n[i] * b[i] for i in range(3))) / (nn * math.sqrt(3.0)), 9)
                    for b in TET
                )
            )
            out.add(p)
    return out


def get_fams(maxi: int) -> list[tuple[int, int, int]]:
    fams = []
    for h in range(0, maxi + 1):
        for k in range(0, h + 1):
            for l in range(0, k + 1):
                if (h, k, l) == (0, 0, 0):
                    continue
                if math.gcd(math.gcd(h, k), l) != 1:
                    continue
                fams.append((h, k, l))
    return fams


def fcc_dz_and_area(fam: tuple[int, int, int], a0: float = 10.16) -> tuple[float, float]:
    h, k, l = fam
    n2 = h * h + k * k + l * l
    if h % 2 == 1 and k % 2 == 1 and l % 2 == 1:
        return a0 / math.sqrt(n2), (a0**2) * math.sqrt(n2) / 4.0
    return a0 / (2.0 * math.sqrt(n2)), (a0**2) * math.sqrt(n2) / 2.0


def main() -> None:
    here = Path(__file__).resolve().parent
    repo = here.parents[2]

    draft_p = repo / "docs" / "reviews" / "w_ad_req03_trackB_prereg_draft_20261206.md"
    r1_chk_p = repo / "docs" / "reviews" / "w_ad_req03_trackB_r1_evidence_20261207" / "check_req03b_r1.py"
    r1_out_p = repo / "docs" / "reviews" / "w_ad_req03_trackB_r1_evidence_20261207" / "check_req03b_r1_output.txt"
    snap_p = repo / "docs" / "reviews" / "agy_req03_trackB_evidence_20261206" / "canepa_li6ps5cl_snapshot.json"
    b3_p = repo / "docs" / "reviews" / "dft_carbon_peel_front_20261130" / "stepB3_lammps_bpm_summary.json"
    bi_p = here / "canepa_bicrystal_vacuum_check.json"
    lmp_p = here / "lammps_098ffdefa525_bpm_excerpt.json"

    doc = draft_p.read_text(encoding="utf-8")
    snap = json.loads(snap_p.read_text(encoding="utf-8"))
    b3 = {x["case_id"]: x for x in json.loads(b3_p.read_text(encoding="utf-8"))}
    bi = json.loads(bi_p.read_text(encoding="utf-8"))
    lmp = json.loads(lmp_p.read_text(encoding="utf-8"))
    lmp_by_path = {f["path"]: f for f in lmp["files"]}

    print("==========================================================================")
    print("AGY INDEPENDENT RECHECK SUITE — REQ03B-R1-1207 (0 simulation steps)")
    print("==========================================================================")

    # -------------------------------------------------------------------------
    # SECTION 0: INPUT DIGESTS
    # -------------------------------------------------------------------------
    print("\n[SECTION 0] INPUT FILE DIGESTS")
    for p in (draft_p, r1_chk_p, r1_out_p, snap_p, b3_p, bi_p, lmp_p):
        raw = p.read_bytes()
        print(f"  {p.relative_to(repo).as_posix():78s} sha256={hashlib.sha256(raw).hexdigest()[:16]} bytes={len(raw)}")

    # -------------------------------------------------------------------------
    # SECTION 1: NEW P1 (REQ03B-R1-P1-01) — BPM_UPDATE_SPECIAL_BONDS AUTO-HERTZ
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] REQ03B-R1-P1-01 — LAMMPS 098ffdefa525 AUTO-HERTZ DETONATION IN G-O")
    bond_bpm_code = "\n".join(
        ln for sn in lmp_by_path["src/BPM/bond_bpm.cpp"]["snippets"] for ln in sn["code"]
    )
    fix_usb_code = "\n".join(
        ln for sn in lmp_by_path["src/BPM/fix_update_special_bonds.cpp"]["snippets"] for ln in sn["code"]
    )
    pair_gran_code = "\n".join(
        ln for sn in lmp_by_path["src/GRANULAR/pair_granular.cpp"]["snippets"] for ln in sn["code"]
    )
    assert "BPM_UPDATE_SPECIAL_BONDS" in bond_bpm_code
    assert "fix_update_special_bonds->add_broken_bond(i, j)" in bond_bpm_code
    assert "if (break_flag == 0 && overlay_flag == 0)" in bond_bpm_code
    assert "j &= SPECIALMASK;" in fix_usb_code
    assert "factor_lj = special_lj[sbmask(j)];" in pair_gran_code
    assert "fix update/special/bonds` 를 쓰지 않음" in doc
    assert "overlay/pair no" in doc
    assert "비결합 접촉 = `granular` Hertz" in doc
    print("  Source proof (lammps/lammps @ 098ffdefa525):")
    print("    1) src/BPM/bond_bpm.cpp:134-173  -> overlay/pair no + break yes auto-spawns BPM_UPDATE_SPECIAL_BONDS")
    print("    2) src/BPM/bond_bpm.cpp:229-276,333 -> NO keyword disables it when break yes + overlay/pair no")
    print("    3) src/BPM/bond_bpm.cpp:442-451  -> process_broken(i,j) calls fix_update_special_bonds->add_broken_bond(i,j)")
    print("    4) src/BPM/fix_update_special_bonds.cpp:166-218 -> pre_force clears 1-2 special bits BEFORE pair->compute()")
    print("    5) src/GRANULAR/pair_granular.cpp:214-217 -> factor_lj becomes special_lj[0]=1.0 -> Hertz activates immediately")

    E = 22.06e9
    nu = 0.356
    Estar = E / (2.0 * (1.0 - nu**2))
    R = 0.5e-6
    Rstar = 0.5 * R
    print("  Immediate Hertz repulsion on step_break+1 for broken G-O overlapped pair:")
    for a_um in (0.10, 0.25, 0.2764, 0.30, 0.40):
        a = a_um * 1e-6
        r0 = 2.0 * math.sqrt(R**2 - a**2)
        d0 = 2.0 * R - r0
        kr = 2.0 * Estar * a
        Ab = math.pi * a**2
        for W in (0.11, 0.43):
            frc = math.sqrt(2.0 * kr * W * Ab)
            uc = frc / kr
            d_rem = d0 - uc
            F_h = (4.0 / 3.0) * Estar * math.sqrt(Rstar) * (d_rem**1.5)
            U_h = (8.0 / 15.0) * Estar * math.sqrt(Rstar) * (d_rem**2.5)
            W_b = W * Ab
            print(
                f"    a={a_um:.4f} um (a/R={a_um/0.5:.3f}) W={W:.2f}: d_rem={d_rem*1e9:6.2f} nm | "
                f"F_H={F_h*1e6:7.2f} uN ({F_h/frc:5.1f}x f_rc), U_H={U_h*1e15:8.1f} fJ ({U_h/W_b:7.1f}x W*Ab)"
            )

    # -------------------------------------------------------------------------
    # SECTION 2: Q1 & Q2 — CUBIC PLANE MARGIN (maxi=5 vs 8) + Td SYMMETRY
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] Q1 & Q2 — CUBIC PLANE SEPARATION & Td DOUBLE-CANCELLATION")
    assert len(O_GROUP) == 24 and len(T_GROUP) == 12 and len(TD_GROUP) == 24
    c2_100_in_td = in_group(c2_mat((1, 0, 0)), TD_GROUP)
    c2_110_in_td = in_group(c2_mat((1, 1, 0)), TD_GROUP)
    m_100_in_td = in_group(mirror_mat((1, 0, 0)), TD_GROUP)
    m_110_in_td = in_group(mirror_mat((1, 1, 0)), TD_GROUP)
    assert c2_100_in_td and (not c2_110_in_td) and (not m_100_in_td) and m_110_in_td
    print(
        f"  Q2 Td checks: C2[100] in Td={c2_100_in_td}, C2[110] in Td={c2_110_in_td} | "
        f"Mirror(100) in Td={m_100_in_td}, Mirror(110) in Td={m_110_in_td}"
    )
    print("  -> Exact double-error cancellation in r0: (plane swap {100}<->{110}) x (op swap C2<->Mirror)")

    for maxi in (5, 8):
        fams = get_fams(maxi)
        fpat = {f: ps4_patterns(f) for f in fams}
        fth = {f: disorientation_c2(f) for f in fams}
        s3_ps4_miss, all_ps4_miss, all_th_miss = [], [], []
        min_s3_margin = (1e9, "", None, None)
        for e in snap["entries"]:
            meas = sorted(e["ps4_abs_cos_theta_z"])
            tg = e["gb_P_misorientation_deg"]
            agy_f = tuple(sorted(e["true_cubic_family"], reverse=True))

            def dist(f: tuple[int, int, int]) -> float:
                return min(math.sqrt(sum((a - b) ** 2 for a, b in zip(meas, p))) for p in fpat[f])

            all_s = sorted((dist(f), f) for f in fams)
            th_s = sorted((dist(f), f) for f in fams if abs(fth[f] - tg) <= 3.0)
            if all_s[0][1] != agy_f:
                all_ps4_miss.append((e["name"], agy_f, all_s[0][1]))
                if e["table_s3"] is not None:
                    s3_ps4_miss.append((e["name"], agy_f, all_s[0][1]))
            if th_s[0][1] != agy_f:
                all_th_miss.append((e["name"], agy_f, th_s[0][1]))
            if e["table_s3"] is not None and len(th_s) > 1:
                m = th_s[1][0] / th_s[0][0]
                if m < min_s3_margin[0]:
                    min_s3_margin = (m, e["name"], th_s[0][1], th_s[1][1])
        print(
            f"  Q1 maxi={maxi} ({len(fams):3d} fams): S3 ps4_only miss={len(s3_ps4_miss)}/11 {s3_ps4_miss} | "
            f"ALL24 ps4_only miss={len(all_ps4_miss)}/24 | ALL24 th+ps4 miss={len(all_th_miss)}/24 | "
            f"min S3 margin={min_s3_margin[0]:.2f} ({min_s3_margin[1]}: {min_s3_margin[2]} vs {min_s3_margin[3]})"
        )
    # Show dz_P & A/P_layer decisive separation for maxi=8 close runners-up
    for nm, true_f, rival_f in [("130_0.07", (2, 1, 0), (8, 4, 1)), ("230_0.05", (5, 1, 0), (6, 1, 0)), ("320_0.06", (5, 1, 0), (7, 1, 1))]:
        e = next(x for x in snap["entries"] if x["name"] == nm)
        dz_t, ap_t = fcc_dz_and_area(true_f)
        dz_r, ap_r = fcc_dz_and_area(rival_f)
        err_t = max(abs(dz_t - e["dz_P_A"]) / e["dz_P_A"], abs(ap_t - e["area_per_P_layer_A2"]) / e["area_per_P_layer_A2"]) * 100
        err_r = max(abs(dz_r - e["dz_P_A"]) / e["dz_P_A"], abs(ap_r - e["area_per_P_layer_A2"]) / e["area_per_P_layer_A2"]) * 100
        print(
            f"    {nm}: meas(dz={e['dz_P_A']:.3f}, A/P={e['area_per_P_layer_A2']:.1f}) vs "
            f"true {true_f}(dz={dz_t:.2f}, A/P={ap_t:.1f}, max_err={err_t:.1f}%) vs "
            f"rival {rival_f}(dz={dz_r:.2f}, A/P={ap_r:.1f}, max_err={err_r:.1f}%)"
        )

    # -------------------------------------------------------------------------
    # SECTION 3: Q4, Q5, Q6 — 54 RUNS, K_n=E/d k_s SENSITIVITY (P2-02), M/E (P2-03)
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Q4-Q6 — 54-RUN ARITHMETIC, K_n=E/d k_s AMBIGUITY, LATERAL BC")
    n_base = 3 * (1 + 1 + 3 + 4 + 2 + 1)  # C-mean(A1), C-bulk, A1(3), A2+-(4), A3(2), C-mean(A3)
    n_sens = 8 * 2 + 2  # 8 knobs x (A1+C-mean) + v/2 + unload
    assert n_base == 36 and n_sens == 18 and n_base + n_sens == 54
    print(f"  Q5 run count: base={n_base} (3x12) + sensitivity={n_sens} (8x2+2) = {n_base + n_sens} runs")

    ks_kr_mindlin = 2.0 * (1.0 - nu) / (2.0 - nu)
    ks_kr_beam = 1.0 / (2.0 * (1.0 + nu))
    lam = 1.20
    a_s = R * math.sqrt(1.0 - 1.0 / lam**2)
    d_s = 2.0 * R / lam
    n_p_exp = 0.64 / ((4.0 / 3.0) * math.pi * (R / lam) ** 3)
    kn_punch = 2.0 * Estar * a_s
    ks_mindlin = ks_kr_mindlin * kn_punch
    kn_bpm = E * (math.pi * a_s**2) / d_s
    for label, kn, ks in [
        ("flat_punch + Mindlin", kn_punch, ks_mindlin),
        ("BPM E/d + ks=0.783*kr_BPM", kn_bpm, ks_kr_mindlin * kn_bpm),
        ("BPM E/d + ks=Mindlin(fixed)", kn_bpm, ks_mindlin),
        ("BPM E/d + ks=G*Ab/d (beam)", kn_bpm, ks_kr_beam * kn_bpm),
    ]:
        e_vals = []
        for Z in (6, 8, 10):
            K_aff = n_p_exp * Z * d_s**2 * kn / 18.0
            G_aff = n_p_exp * Z * d_s**2 * (kn + 1.5 * ks) / 30.0
            E_aff = 9.0 * K_aff * G_aff / (3.0 * K_aff + G_aff)
            e_vals.append(round(E_aff / 1e9, 2))
        print(f"  P2-02 Voigt E_aff (lam=1.20, Z=6/8/10) [{label:27s}]: {e_vals} GPa")
    k_bpm_08 = math.pi * 0.8 * (1.0 - nu**2) / (2.0 * math.sqrt(1.0 - 0.8**2))
    print(f"  Q4/Q6 K_BPM/K_punch at a/R=0.80 (a=0.40 um): {k_bpm_08:.4f} (stiffer than flat_punch)")
    m_over_e_025 = (1.0 - 0.25) / ((1.0 + 0.25) * (1.0 - 0.50))
    m_over_e_0356 = (1.0 - nu) / ((1.0 + nu) * (1.0 - 2.0 * nu))
    print(f"  P2-03 Fixed L_x,L_y uniaxial-strain M/E: nu_eff=0.25 -> {m_over_e_025:.3f}x, nu=0.356 -> {m_over_e_0356:.3f}x")

    # -------------------------------------------------------------------------
    # SECTION 4: Q7 & P2-01, P2-04, P3-01 — LAMMPS SOURCE u_s, fabs(Fr), ebond, T5
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Q7 & LAMMPS SOURCE AUDIT (u_s, fabs(Fr), ebond, B3/T5 PRECISION)")
    rot_code = "\n".join(
        ln for sn in lmp_by_path["src/BPM/bond_bpm_rotational.cpp"]["snippets"] for ln in sn["code"]
    )
    rst_code = "\n".join(
        ln for sn in lmp_by_path["doc/src/bond_bpm_rotational.rst"]["snippets"] for ln in sn["code"]
    )
    assert "Fs_elastic_mag = Ks_type * rc_norm * gamma;" in rot_code
    assert "Fs_mag = Ks_type * r_mag * gamma;" in rot_code
    assert "fabs(Fr_elastic_mag) / Fcr[type]" in rot_code
    assert "breaking = Fr / Fcr[type]" in rot_code
    assert "if ((breaking >= 1.0) && break_flag)" in rot_code
    assert "return ebond;" in rot_code
    assert "returns 0.0 for the energy" in rst_code
    print("  Q7 CONFIRMED: bond_bpm_rotational.cpp:334,564 -> Fs = Ks * |r| * gamma (u_s = |r| alpha is EXACT)")
    print(f"  P2-01 COMPRESSION BREAKING: cpp:482 (default frame average) uses fabs(Fr)/Fcr vs rst:99 signed Fr/Fcr")
    print(f"    Transverse Poisson check in A3 (W=1.02 vs 0.11): nu*sqrt(1.02/0.11) = {nu*math.sqrt(1.02/0.11):.4f} (> 1.0!)")
    print("  P2-04 EBOND: cpp:487,918,1243 returns unsmoothed quadratic ebond (1.5x true W*Ab when smooth yes)")

    def sim(z0: float, kr: float, ks: float, frc: float, fsc: float, dx: float, dz: float, nmax: int) -> tuple[dict, dict | None]:
        last: dict = {}
        for n in range(nmax + 1):
            x, z = n * dx, z0 + n * dz
            rr = math.hypot(x, z)
            sa, ca = x / rr, z / rr
            al = math.atan2(x, z)
            fr = kr * (rr - z0)
            fs = ks * rr * al
            b = abs(fr) / frc + abs(fs) / fsc
            if b >= 1.0:
                return last, {"n": n, "b": b}
            frg = fr * ca - fs * sa
            fsg = fr * sa + fs * ca
            last = dict(
                n=n, fr_loc=fr / frc, fs_loc=fs / fsc, b_loc=b,
                fr_g=frg / frc, fs_g=fsg / fsc, b_g=frg / frc + abs(fsg) / fsc,
            )
        return last, None

    rb, kr_b, ks_b, frc_b, fsc_b, uc_b = 0.1, 1e5, 5e4, 100.0, 50.0, 1e-3
    st_b = 1.5 * uc_b / 1000.0
    l4, _ = sim(2 * rb, kr_b, ks_b, frc_b, fsc_b, st_b, st_b, 2000)
    l3, _ = sim(2 * rb, kr_b, ks_b, frc_b, fsc_b, st_b, 0.0, 2000)
    m4, m3 = b3["B3_4_combined_tension_shear"], b3["B3_3_shear_nosmooth"]
    err_b4 = abs(l4["b_g"] - m4["F_max_ratio"])
    err_fr4 = abs(l4["fr_g"] - 0.5 * m4["W_break_ratio"])
    err_fs3 = abs(l3["fs_g"] - m3["F_max_ratio"])
    xs3, fxs3 = [], []
    for n in range(l3["n"] + 1):
        x3, z3 = n * st_b, 2.0 * rb
        r3 = math.hypot(x3, z3)
        sa3, ca3 = x3 / r3, z3 / r3
        al3 = math.atan2(x3, z3)
        xs3.append(x3)
        fxs3.append(kr_b * (r3 - 2.0 * rb) * sa3 + ks_b * r3 * al3 * ca3)
    w3_g = sum(0.5 * (fxs3[i] + fxs3[i + 1]) * (xs3[i + 1] - xs3[i]) for i in range(len(xs3) - 1)) / (0.5 * fsc_b**2 / ks_b)
    err_w3 = abs(w3_g - m3["W_break_ratio"])
    assert err_b4 < 1e-11 and err_fr4 < 1e-11 and err_fs3 < 1e-11
    print(f"  B3 exact residuals: B3_4 |dB_g|={err_b4:.2e}, |dfr_g|={err_fr4:.2e}, B3_3 |dfs_g|={err_fs3:.2e} (< 1e-11), |dW_g|={err_w3:.2e}")

    # T5 exact vs literal 1.276
    a5, w5 = 0.25, 430.0
    z0_5 = 2.0 * math.sqrt(0.5**2 - a5**2)
    kr5 = 2.0 * (Estar / 1e3) * a5  # pg/us^2
    ab5 = math.pi * a5**2
    frc5 = math.sqrt(2.0 * (kr5 / ab5) * w5) * ab5
    uc5 = frc5 / kr5
    ks5 = ks_kr_mindlin * kr5
    usc5 = frc5 / ks5
    for lbl, rat in (("exact u_sc/u_c", usc5 / uc5), ("literal 1.276", 1.276)):
        l5, b5 = sim(z0_5, kr5, ks5, frc5, frc5, 1.5 * (uc5 * rat) / 2000, 1.5 * uc5 / 2000, 2000)
        assert 1.0 - 2e-3 <= l5["b_loc"] <= 1.0
        assert abs(l5["fr_loc"] - 0.5) <= 2e-3 and abs(l5["fs_loc"] - 0.5) <= 2e-3
        print(
            f"  T5 ({lbl:14s}): n={l5['n']} B_loc={l5['b_loc']:.6f} fr_loc={l5['fr_loc']:.6f} "
            f"fs_loc={l5['fs_loc']:.6f} | global |fr_g-0.5|={abs(l5['fr_g']-0.5):.2e} | break n={b5['n']}"
        )
    rixrc_step1 = z0_5 * (1.5 * usc5 / 2000.0)
    print(f"  T5 step-1 |r_i x r_c| = {rixrc_step1:.3e} um^2 (>> EPSILON=1e-10 by {rixrc_step1/1e-10:.1e}x)")

    # -------------------------------------------------------------------------
    # SECTION 5: Q8-Q9 — VELOCITY-VERLET dt, T8 store_data(), T4, A2, JENSEN
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] Q8-Q9 — VELOCITY-VERLET dt, T8 store_data() GUARD, A2 & JENSEN")
    assert "if (!fix_bond_history->stored_flag)" in bond_bpm_code
    print("  P3-03 T8 guard: bond_bpm.cpp:536-546 calls store_data() on first run -> run 0 required before displace_atoms")
    for lbl, wm, div in [
        ("T8 dimer /200", 1.0, 200),
        ("Agg Z=8  /100", math.sqrt(4.0), 100),
        ("Agg Z=10 /100", math.sqrt(5.0), 100),
        ("Agg Z=10 /200", math.sqrt(5.0), 200),
        ("Agg Z=10 /400", math.sqrt(5.0), 400),
    ]:
        wdt = wm * 2.0 * math.pi / div
        per_err = (wdt / (2.0 * math.asin(wdt / 2.0)) - 1.0) * 100.0
        de_rel = (wdt**2) / 4.0 / (1.0 - (wdt**2) / 4.0)
        print(f"  VV {lbl:13s}: w*dt={wdt:.4f} rad, period_err={per_err:+.4f}%, max_dE/E={de_rel:.3e}")

    # -------------------------------------------------------------------------
    # SECTION 6: Q10 — XIE CARD CROSS-CHECKS & BICRYSTAL 2-GB 0-VACUUM PROOF
    # -------------------------------------------------------------------------
    print("\n[SECTION 6] Q10 — XIE CARD CROSS-CHECKS & 24-CELL PERIODIC BICRYSTAL PROOF")
    assert bi["n_structures"] == 24
    gb_gaps = [r["gb"]["max_all_gap_A"] for r in bi["entries"]]
    gb_vat = [r["gb"]["vol_per_atom_A3"] for r in bi["entries"]]
    sl_gaps = [r["slab"]["max_all_gap_A"] for r in bi["entries"]]
    assert max(gb_gaps) < 2.0 and min(sl_gaps) > 15.0
    print(
        f"  Q10-3 PROOF (all 24 Li6PS5Cl JSONs @ {bi['source_commit_sha'][:12]}): "
        f"GB max_z_gap = [{min(gb_gaps):.3f}, {max(gb_gaps):.3f}] A (0 A vacuum!), "
        f"V/atom = [{min(gb_vat):.2f}, {max(gb_vat):.2f}] A^3/at -> periodic bicrystal with 2 GBs/cell (1/2S)"
    )
    print(
        f"  Q10-3 SLAB  (all 24 Li6PS5Cl JSONs): "
        f"Slab max_z_gap = [{min(sl_gaps):.2f}, {max(sl_gaps):.2f}] A (>= 15 A vacuum -> 2 free surfaces/cell)"
    )
    for mat, Wgb, Wf, Em, num, tab_gb, tab_b in [
        ("Li2S", 0.19, 0.66, 81.6e9, 0.19, 0.127, 0.236),
        ("Na2S", 0.17, 0.49, 46.2e9, 0.25, 0.090, 0.155),
        ("Li6PS5Cl", 0.11, 0.43, 22.1e9, 0.37, 0.038, 0.105),
    ]:
        kh = math.sqrt(0.5 * Em * Wgb / (1.0 - num**2)) / 1e6
        kf = math.sqrt(Em * Wgb / (1.0 - num**2)) / 1e6
        kb = math.sqrt(Em * Wf / (1.0 - num**2)) / 1e6
        print(f"  Q10-4 Table S4 {mat:8s}: K_gb(E/2)={kh:.4f}, K_gb(E)={kf:.4f} (tab {tab_gb}), K_bulk={kb:.4f} (tab {tab_b})")

    # -------------------------------------------------------------------------
    # SECTION 7: Q11 — QUANTIFIER, NUMBER & FIG(a)-vs-T1/T2 COVERAGE AUDIT
    # -------------------------------------------------------------------------
    print("\n[SECTION 7] Q11 — QUANTIFIER, NUMBER & FIG(a)/T2 COVERAGE AUDIT")
    s3 = [e for e in snap["entries"] if e["table_s3"] is not None]
    assert len(s3) == 11
    stoich = [e for e in s3 if e["table_s3"]["env"] == "stoich"]
    high_ang = [e for e in s3 if e["true_cubic_sigma_csl"] > 1]
    low_ang = [e for e in snap["entries"] if 0.0 < e["true_cubic_theta_deg"] < 15.0]
    assert len(stoich) == 3 and all(e["true_cubic_sigma_csl"] == 1 for e in stoich)
    assert len(high_ang) == 4 and all(e["table_s3"]["env"] != "stoich" for e in high_ang)
    assert len(low_ang) == 0
    print("  Q11 quantifiers verified: S3=11/11, stoich=3/3 Sigma1 (high-angle 0/3), high-angle=4/11 non-stoich, 0<theta<15 deg = 0/24")

    fig_a_Ws = {0.44, 0.11, 0.56, 0.317, 0.31, 0.50}
    t12_Ws = {0.43, 0.11, 0.28, 0.56, 1.02}
    missing_in_t12 = sorted(fig_a_Ws - t12_Ws)
    print(f"  P3-02 Fig.(a) curves {sorted(fig_a_Ws)} vs T1/T2 {sorted(t12_Ws)} -> not in T1/T2: {missing_in_t12}")

    stale_patterns = ["0.999667", "(11̄1)", "overlay/pair yes", "overlay yes", "mirror_twin_180_twist", "lowangle_limit"]
    for pat in stale_patterns:
        bad = [i for i, ln in enumerate(doc.splitlines(), 1) if pat in ln and "옛" not in ln]
        assert not bad, f"Stale pattern {pat} found on non-옛 lines {bad}"
    print(f"  Q11 stale-phrase check outside '옛' lines: 0/{len(stale_patterns)} hits (PASS)")
    print("\nALL REQ03B-R1-1207 INDEPENDENT VERIFICATION CHECKS COMPLETED (0 simulation steps).")


if __name__ == "__main__":
    main()
