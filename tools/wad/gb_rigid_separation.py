#!/usr/bin/env python3
"""gb_rigid_separation.py — LPSCl 쌍정 입계 (Xie 2024 공개 저장소 구조) 의 강체 분리 곡선: QE 입력 만들기 · 출력 판독 · UBER 맞춤.

카드 = db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json (결과 전 규칙 · 게이트 G0–G5 · k 탐침).

  prepare --src <Xie JSON> --name 010_0.25 --out <dir> [--ref_wad 0.2817]   → NN_<tag>.in · manifest.json · SHA256SUMS · PSEUDO_SHA256
  read    --dir <dir> [--json out.json] [--csv out.csv] [--summary_csv out.csv] [--d3]
                                                                               → 게이트 · W_sep^rigid · UBER (사용자가 판독을 부를 때만)
  --selftest                                                                   → 양성 + 음성 경로

판독 출력 (결과 전 개정 2 · 2026-12-08 · DEM 12-08 답 · D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs):
  · --csv (점마다): delta_A · dE_per_A_J_m2 · dE_uber_J_m2 · resid_J_m2 (= 원자료 − UBER) · in_fit (δ ≤ 6 Å 면 1) · T_num_GPa · T_uber_GPa
  · --summary_csv (한 줄 한 양): quantity · value · unit · definition · dem_input — dem_input 'yes' 는 W_sep_rigid 하나 (DEM 은 W 하나만 받는다)
  · --json: 게이트 · W_sep^rigid · UBER (W · l · R² · RMSE 맞춤 구간 / 전체 · T_n,max^int · K_n^int · δ_c 두 정의) · 구조 메타 · 계산 조건 · k · 정의표
  · G4 (R² ≥ 0.99) 를 못 넘으면 dE_uber · resid · T_uber 칸과 UBER 요약 줄을 비운다 — 원자료 표만 (in_fit 는 맞춤에 쓴 점 표시라 남긴다).
    D3 부 곡선의 UBER 도 같은 문턱으로 비운다 (개정 2 전에는 D3 맞춤을 문턱 없이 냈다).

정의 (카드 §2):
  · 셀 c → c + δ (데카르트 좌표 그대로) — 셀 경계 (z = 0 ≡ c) 의 입계 하나만 δ 만큼 벌어진다 · 셀 가운데 입계는 그대로.
  · ΔE(δ)/A = [E(δ) − E(0)] / A (J/m²) · A = |a × b|.
  · UBER: ΔE/A = W [1 − (1 + δ/l) e^(−δ/l)] → T(δ) = (W/l²) δ e^(−δ/l) · T_max = W/(e l) (δ = l) · K_n = W/l² · δ_c99 = 6.638 l (ΔE/A = 0.99 W).
  · 단위: (J/m²)/Å = 10 GPa · (J/m²)/Å² = 10 GPa/Å = 1e5 MPa/nm.

못 하는 것:
  · 구조를 이완하지 않는다 (강체 곡선만 · 이완 W_sep 은 카드 2 단계) · 전단 (접선) 곡선 없음.
  · 두 입계가 같은지 판정하지 않는다 (카드 §3 의 거울상 확인을 그대로 쓴다).
  · QE 숫자가 옳은지는 모른다 — 수렴 · 잔류 힘 · 고원 · 맞춤 품질 · 부호 게이트만 본다.
  · c 가 a·b 면에 수직이 아닌 셀은 거부한다 (δ 를 법선 방향으로 정의할 수 없다).
  · D3 는 simple-dftd3 (`dftd3`) 가 있을 때만 — 없으면 'D3 없음' 으로 적고 PBE 만.
    D3 = 2 체 (RationalDampingParam(method='pbe') — simple-dftd3 1.6.0 은 이름으로 부르면 ATM 을 끈다 · W_ad 헤드라인 E_D3 2 체와 같은 꼴) · ATM 열은 안 낸다.
  · δ_c 두 정의는 맞춘 l 에서 나온 값이다 — 원자료 곡선에서 0.99 W 지점을 따로 찾지 않는다.
  · RMSE 는 맞춤 품질이지 오차막대가 아니다 (DFT 설정 · 구조 선택에서 오는 차이를 담지 않는다).
  · 구조 메타는 manifest 를 옮겨 적는다 — 원본 구조의 sha256 을 다시 재지 않는다 (prepare 때 잰 값) · 없는 키는 'missing' 에 이름으로 남긴다.
  · dem_input 표시는 DEM 12-08 답 (W 하나만) 을 옮긴 것이다 — 도구가 무엇을 DEM 에 넣을지 판단하지 않는다.

2 단계 이완 (결과 전 개정 3 · D-2026-12-08-dem-req03-gb-sep-amend3-stage2 · θ 카드 V3 와 같은 길 · 강체 경로 · 출력은 그대로):
  prepare --relax --src <구조 JSON> --name 111_0.45 --out <dir> --source_repo <출처> --boundary <입계 꼴> [--ref_wad 0.11]
          [--reduce a2] [--control_ref <1 단계 원자료 폴더>] [--g2_borrow <1 단계 봉인 판독 JSON>] [--gb_type <글>]
          [--rigid_deltas 8 --rigid_dipfield open_rule|none] [--nstep N]
                → 01_gb_relax.in (입계 상태 · δ 0) · 02_open_relax.in (열린 상태 · δ 10 · dipfield) [· 03_rigid_d08p00.in …]
                  · manifest.json · R0.txt · SHA256SUMS (입력 · manifest · R0.txt) · PSEUDO_SHA256
  read --relax --dir <dir> [--json out.json] [--summary_csv out.csv] [--d3]
                → 게이트 R0–R5 · G1 · G2 · 설정 점검 · 대조 잡 · W_sep^relax · 강체 끝점 W_sep^rigid · RMSD · D3 사후 · 끝 구조
  · 입계 상태 = 구조 그대로 · 열린 상태 = 셀 경계 입계를 c → c + 10 Å (데카르트 좌표 그대로 · 1 단계 δ 10 과 같은 기하) · 둘 다 이온만 ·
    셀 고정 · relax (BFGS · forc_conv_thr 1.0d-3 · etot_conv_thr 1.0d-5 · tstress · tprnfor) · 나머지 줄은 1 단계 입력과 바이트까지 같다.
  · W_sep^relax = [E(열린 · 이완 끝) − E(입계 · 이완 끝)] / A · W_sep^rigid (끝점) = 두 이완의 첫 SCF 차 / A — 1 단계 판독과 같은 넓이 ·
    같은 식 ((E − E0) × Ry→eV / A × 16.0217663).
  · 쌍극자 보정 (열린 상태만 · edir 3 · eamp 0): QE 톱니는 분율 [emaxpos, emaxpos + eopreg] 에서 내려간다 (extfield.f90 saw) →
    그 구간을 진공 [z_top, c + z_bot] 가운데에 폭 1 Å 로 둔다 · emaxpos = lo / c · eopreg = 1 Å / c (소수 5 자리) ·
    양쪽 핵에서 ≥ 4 Å 가 아니면 멈춘다 (선례 db/inputs/wad_aprime_s3v2_2026_09_26 · build_aprime_interfaces.dip_region).
  · --reduce a2 = 면내 a/2 이동이 모든 원자를 같은 원소 원자로 보낼 때만 (0.05 Å 안 · 1:1 · 두 번이면 제자리 · 고정점 없음 ·
    짝이 여는 면 양쪽에 갈리지 않음) 셀을 반으로 — 기저 a/2 · b − round(b·a₁/|a₁|²) a₁ · 짝은 평균 (최소 제곱 대칭 사영) ·
    최악 거리 · 짝 목록을 manifest 에 적는다. 하나라도 어기면 ValueError.
  · R0 (장마다 메모리 · 힘 할당까지) 는 R0.txt 에 장 수마다 어림과 근거를 적는다 — 카드가 식을 준 장 수 (한 장 = 27.4 GB × (N/156)² ·
    두 장 = 398866 장마다 최대 × (N/156)²) 만 숫자고 나머지는 'none' (실행기가 시작하지 않는다 · 장 수와 식은 1저자가 정한다).

못 하는 것 (이완 길):
  · R1 의 '다시 돌리기 (그 스텝부터 β 0.1 로 한 번)' 입력을 만들지 않는다 · nstep 은 카드에 없어 주지 않으면 QE 기본 (relax 50).
  · 두 입계가 같은지 · 입계 꼴 (Σ · 법선 · 반전) 을 확인하지 않는다 — --gb_type 은 받은 글을 옮겨 적을 뿐이다 (점검은 θ 도구 몫).
  · R2 의 '최대 원자 힘' 은 원자마다 힘 벡터 크기 (1 단계 G1 과 같은 정의) 로 잰다 — QE 의 forc_conv_thr 는 성분 기준이라
    bfgs converged 뒤에도 크기는 √3 배까지 클 수 있다 (성분 최댓값도 같이 적는다).
  · R4 보정은 입계 상태의 마지막 σ_zz 하나로 낸다 (σ_zz² c / (2 B) · B = 21.7 GPa) — c 두 점을 더 돌리는 일은 하지 않는다.
  · D3 는 simple-dftd3 가 있을 때만 · 2 체 · 이완 끝 기하에 더할 뿐 D3 로 다시 이완하지 않는다.
  · V3b (UMA 최저 셋의 DFT 단일점) 입력은 만들지 않는다.
  · W 칸을 비우는 것은 R1 · R2 (+ 'Final energy' 무결성) 뿐이다 — R3 · R4 · 설정 점검 · 대조 잡 · G2 가 걸려도 값은 남기고 판정 줄에
    이름으로 적는다 (1 단계 판독과 같은 꼴 · 쓸지는 판정 줄을 보고 사람이 정한다) · 못 본 게이트 (pass None) 는 '못 본 게이트' 로 따로 적는다.
  · 끝 구조 (final_structures) 의 abc 는 접지 않는다 (z 분율이 0 아래 · 1 위일 수 있다) — load_structure 로 다시 읽으면 mod 1 로 접혀
    셀 경계 원자가 반대 알갱이로 간다 (주기라 같은 기하지만 다시 열 입력으로 쓰지 않는다).
  · 열린 상태의 σ 는 기록만 한다 — QE 응력에는 톱니 (dipfield) 항이 없다 (stress.f90) · R4 는 입계 상태 (dipfield 없음) σ_zz 만 쓴다.
  · R0 는 실행기 기록 (r0_gate.txt · 장 수 · 어림) 과 gpumem.csv 실측만 본다 — pw.x 견적 줄은 판단에 안 쓴다 (기록만).
"""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys

RY_EV = 13.605693122994
EV_A2_TO_J_M2 = 16.0217663
RYBOHR_TO_EVA = 25.71104309541616
DELTAS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
KPROBE_DELTAS = (0.0, 10.0)
KXL_MAIN, KXL_PROBE = 20.0, 30.0
SPECIES = {"Cl": (35.4530, "cl_pbe_v1.4.uspp.F.UPF"), "Li": (6.9410, "li_pbe_v1.4.uspp.F.UPF"),
           "P": (30.9740, "P.pbe-n-rrkjus_psl.1.0.0.UPF"), "S": (32.0650, "s_pbe_v1.4.uspp.F.UPF")}
PSEUDO_SHA256 = {"cl_pbe_v1.4.uspp.F.UPF": "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655",
                 "li_pbe_v1.4.uspp.F.UPF": "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5",
                 "P.pbe-n-rrkjus_psl.1.0.0.UPF": "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c",
                 "s_pbe_v1.4.uspp.F.UPF": "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df"}
SETTINGS = {"functional": "PBE (vdW 없음 · Xie 2024 와 같다)", "ecutwfc_Ry": 52, "ecutrho_Ry": 520,
            "occupations": "smearing gaussian 0.01 Ry", "conv_thr_Ry": 1e-8, "mixing": "local-TF · beta 0.2 · ndim 8",
            "electron_maxstep": 300, "k_rule": f"n_i = ceil({KXL_MAIN} Å / |a_i|) (주) · ceil({KXL_PROBE} Å / |a_i|) (탐침) · c 방향 1",
            "pseudo": "GBRV v1.4 USPP (Cl · Li · S) + pslibrary 1.0.0 (P)"}
GATES = {"G0_mem_GB": 23.0, "G1_force_flag_eVA": 0.10, "G1_force_stop_eVA": 0.30, "G2_plateau_abs_J_m2": 0.005,
         "G2_plateau_rel": 0.02, "G4_fit_dmax_A": 6.0, "G4_R2_min": 0.99, "G5_tol_J_m2": 0.05, "kprobe_tol_J_m2": 0.01}
UBER_C99 = 6.638

# ── 판독 출력 (결과 전 개정 2) — CSV · JSON 이 같은 정의표를 쓴다 ──────────────────────
READ_SCHEMA = "gb_rigid_separation.read v2 (결과 전 개정 2 · 2026-12-08)"
READ_DECISION = "D-2026-12-08-dem-req03-gb-sep-amend2-read-outputs"
BOUNDARY_KIND = "화학량론 쌍정 입계 (Xie 2024 공개 저장소 구조 · 이름 = 논문 셀 지수)"
STRUCT_KEYS = ("name", "source", "source_sha256", "source_repo", "nat", "composition", "area_A2", "c0_A", "open_interface")
POINT_CSV_COLS = ("delta_A", "dE_per_A_J_m2", "dE_uber_J_m2", "resid_J_m2", "in_fit", "T_num_GPa", "T_uber_GPa")
_FD = GATES["G4_fit_dmax_A"]
POINT_COLS_DEF = {  # CSV 는 ASCII 만 (Origin · 뷰어)
    "delta_A": "opening of the cell-boundary interface (c -> c + delta), A",
    "dE_per_A_J_m2": "[E(delta) - E(0)] / A, J/m^2",
    "dE_uber_J_m2": "UBER curve W [1 - (1 + delta/l) exp(-delta/l)] at delta; blank when gate G4 fails",
    "resid_J_m2": "dE_per_A_J_m2 - dE_uber_J_m2; blank when gate G4 fails",
    "in_fit": f"1 if delta <= {_FD:g} A (point used in the UBER fit), else 0",
    "T_num_GPa": "central difference of Delta E/A, 1 (J/m^2)/A = 10 GPa; blank at the two ends",
    "T_uber_GPa": "UBER traction (W/l^2) delta exp(-delta/l); blank when gate G4 fails",
}
SUMMARY_COLS = ("quantity", "value", "unit", "definition", "dem_input")


def _u(k):
    return lambda r: r.get("uber", {}).get(k)


SUMMARY_ROWS = (  # (양 · 단위 · 정의 (ASCII) · DEM 입력 · 값 꺼내기)
    ("W_sep_rigid", "J/m^2", "Delta E/A at delta = 10 A (plateau); a value only when gate G2 passes", "yes",
     lambda r: r.get("W_sep_rigid_J_m2")),
    ("W_sep_rigid_lower_bound", "J/m^2", "Delta E/A at delta = 10 A when gate G2 fails; a lower bound only", "no",
     lambda r: r.get("W_sep_rigid_lower_bound_J_m2")),
    ("UBER_W", "J/m^2", f"UBER amplitude W fitted to the points with delta <= {_FD:g} A; blank when gate G4 fails", "no",
     _u("W_J_m2")),
    ("UBER_l", "A", "UBER length scale l", "no", _u("l_A")),
    ("UBER_R2", "1", f"R^2 of the UBER fit (gate G4 needs >= {GATES['G4_R2_min']:g})", "no", _u("R2")),
    ("UBER_RMSE_fit", "J/m^2", f"RMSE of (Delta E/A - UBER) over the fitted points (delta <= {_FD:g} A)", "no",
     _u("RMSE_fit_J_m2")),
    ("UBER_RMSE_all", "J/m^2", "RMSE of (Delta E/A - UBER) over all main points, including those beyond the fit range", "no",
     _u("RMSE_all_J_m2")),
    ("T_n_max_int", "GPa", "UBER peak normal traction W/(e l); reference only, not a DEM input", "no", _u("T_max_GPa")),
    ("K_n_int", "GPa/A", "UBER initial normal stiffness W/l^2; reference only, not a DEM input", "no", _u("K_n_GPa_per_A")),
    ("K_n_int_MPa_per_nm", "MPa/nm", "K_n_int in MPa/nm (1 GPa/A = 1e4 MPa/nm); not a DEM input", "no",
     _u("K_n_MPa_per_nm")),
    ("delta_c99", "A", "card definition: delta at which the UBER curve reaches 0.99 W (= 6.638 l)", "no",
     _u("delta_c99_A")),
    ("delta_c_lin", "A", "DEM linear-brittle definition: T_n,max / K_n (= l/e); do not mix with delta_c99", "no",
     _u("delta_c_lin_A")),
    ("kprobe_dW", "J/m^2", f"W at delta = 10 A from the denser k probe minus the main-k W (pass if |dW| <= "
     f"{GATES['kprobe_tol_J_m2']:g})", "no", lambda r: r.get("gates", {}).get("kprobe", {}).get("dW_J_m2")),
)


def _vec(m):
    return [[float(x) for x in r] for r in m]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _norm(a):
    return math.sqrt(_dot(a, a))


def load_structure(path):
    """구조 JSON → (격자 · 자리) — 입력 계약 (1 단계 Xie 구조 · 2 단계 · θ V3 의 UMA 고른 상태가 같은 꼴로 쓴다 · 뒤로 호환):

      {"relaxed_structures": {"lattice": {"matrix": [[ax, ay, az], [bx, by, bz], [cx, cy, cz]]},     # Å · 행 = 격자 벡터
                              "sites": [{"species": [{"element": "Li", "occu": 1.0}], "abc": [fa, fb, fc]}, …]}}
      · 겉 키 "relaxed_structures" 가 없으면 최상위를 그 꼴로 읽는다 (pymatgen Structure.as_dict() 의 lattice · sites 와 같은 키).
      · abc = 분율 좌표 (mod 1 로 접는다) · 자리마다 원소 하나 · occu 1 (부분 점유 거부) · 원소 = Li · P · S · Cl 만 (그 밖 거부).
      · 셀 꼴 (geometry 가 본다): c ⟂ a·b · a · b 의 z 성분 0 · 셀 경계 (z = 0 ≡ c) 가 여는 입계다.
      · 다른 키 (에너지 · sigma · bandgap · xyz · label · properties …) 는 읽지 않는다.
    """
    d = json.load(open(path, encoding="utf-8"))
    st = d.get("relaxed_structures", d)
    m = _vec(st["lattice"]["matrix"])
    sites = []
    for s in st["sites"]:
        sp = s["species"]
        if len(sp) != 1 or abs(float(sp[0].get("occu", 1.0)) - 1.0) > 1e-9:
            raise ValueError("부분 점유 자리 — 거부")
        el = sp[0]["element"]
        if el not in SPECIES:
            raise ValueError(f"모르는 원소 {el}")
        sites.append((el, [float(x) % 1.0 for x in s["abc"]]))
    return m, sites


def geometry(m, sites):
    a, b, c = m
    n = _cross(a, b)
    area = _norm(n)
    cosang = abs(_dot(c, n)) / (_norm(c) * area)
    if abs(cosang - 1.0) > 1e-6:
        raise ValueError("c 가 a·b 면에 수직이 아니다 — 거부")
    if abs(a[2]) > 1e-6 or abs(b[2]) > 1e-6:
        raise ValueError("a · b 에 z 성분이 있다 — 거부 (c ∥ z 로 놓인 셀만)")
    cart = [(el, [f[0] * a[i] + f[1] * b[i] + f[2] * c[i] for i in range(3)]) for el, f in sites]
    return area, _norm(c), cart


def kmesh(m, kxl):
    return [max(1, math.ceil(kxl / _norm(m[0]))), max(1, math.ceil(kxl / _norm(m[1]))), 1]


def tag_of(i, delta, probe=False):
    return f"{i:02d}_{'kp_' if probe else ''}d{delta:05.2f}".replace(".", "p")


def write_input(tag, m, cart, delta, k):
    a, b, c = m
    cn = _norm(c)
    c2 = [x * (cn + delta) / cn for x in c]
    present = sorted({el for el, _ in cart})
    L = ["&CONTROL", "    calculation = 'scf'", f"    prefix      = '{tag}'", f"    outdir      = './tmp_{tag}'",
         "    tprnfor     = .true.", "    disk_io     = 'low'", "/", "&SYSTEM", "    ibrav       = 0",
         f"    nat         = {len(cart)}", f"    ntyp        = {len(present)}", "    ecutwfc     = 52",
         "    ecutrho     = 520", "    occupations = 'smearing'", "    smearing    = 'gaussian'", "    degauss     = 0.01",
         "/", "&ELECTRONS", "    conv_thr     = 1.0d-8", "    electron_maxstep = 300", "    mixing_mode  = 'local-TF'",
         "    mixing_beta  = 0.2", "    mixing_ndim  = 8", "/", "ATOMIC_SPECIES"]
    L += [f"  {el}  {SPECIES[el][0]:.4f}  {SPECIES[el][1]}" for el in present]
    L.append("CELL_PARAMETERS angstrom")
    L += ["  " + "  ".join(f"{x:.10f}" for x in v) for v in (a, b, c2)]
    L.append("ATOMIC_POSITIONS angstrom")
    L += [f"  {el}  {p[0]:.10f}  {p[1]:.10f}  {p[2]:.10f}" for el, p in cart]
    L += ["K_POINTS automatic", f"  {k[0]} {k[1]} {k[2]} 0 0 0", ""]
    return "\n".join(L)


def sha256_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def prepare(src, name, out, ref_wad=None, deltas=DELTAS, probe=KPROBE_DELTAS):
    m, sites = load_structure(src)
    area, c0, cart = geometry(m, sites)
    os.makedirs(out, exist_ok=True)
    km, kp = kmesh(m, KXL_MAIN), kmesh(m, KXL_PROBE)
    pts, sums = [], []
    i = 0
    for d in deltas:
        i += 1
        t = tag_of(i, d)
        txt = write_input(t, m, cart, d, km)
        open(os.path.join(out, t + ".in"), "w").write(txt)
        pts.append({"tag": t, "delta_A": d, "kind": "main", "k": km})
        sums.append(f"{sha256_text(txt)}  {t}.in")
    for d in probe:
        i += 1
        t = tag_of(i, d, probe=True)
        txt = write_input(t, m, cart, d, kp)
        open(os.path.join(out, t + ".in"), "w").write(txt)
        pts.append({"tag": t, "delta_A": d, "kind": "kprobe", "k": kp})
        sums.append(f"{sha256_text(txt)}  {t}.in")
    src_sha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    man = {"tool": "tools/wad/gb_rigid_separation.py", "card": "db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json",
           "decision": "D-2026-12-07-dem-req03-gb-rigid-separation", "name": name, "source": os.path.basename(src),
           "source_sha256": src_sha, "source_repo": "caneparesearch/project_grainboundary @ 1497dd208fdd (MIT)",
           "nat": len(cart), "area_A2": round(area, 6), "c0_A": round(c0, 6),
           "composition": {el: sum(1 for e, _ in cart if e == el) for el in sorted({e for e, _ in cart})},
           "open_interface": "셀 경계 (z = 0 ≡ c) 입계 · 데카르트 좌표 그대로 · c → c + δ", "settings": SETTINGS,
           "gates": GATES, "ref_wad_xie_J_m2": ref_wad, "points": pts}
    open(os.path.join(out, "manifest.json"), "w").write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    open(os.path.join(out, "SHA256SUMS"), "w").write("\n".join(sums) + "\n")
    open(os.path.join(out, "PSEUDO_SHA256"), "w").write("".join(f"{v}  {k}\n" for k, v in sorted(PSEUDO_SHA256.items())))
    return man


# ── 판독 ──────────────────────────────────────────────────────────────────────
_E = re.compile(r"^!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_F = re.compile(r"atom\s+\d+\s+type\s+\d+\s+force\s+=\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)")
_RAM = re.compile(r"Estimated max dynamical RAM per process\s*>\s*([\d.]+)\s*([GM]B)")


def parse_out(path):
    if not os.path.exists(path):
        return {"status": "없음"}
    t = open(path, errors="replace").read()
    r = {"status": "끝"}
    if "convergence NOT achieved" in t or "convergence has been achieved" not in t:
        r["status"] = "미수렴"
    if "JOB DONE" not in t:
        r["status"] = "미완" if r["status"] == "끝" else r["status"]
    es = _E.findall(t)
    if es:
        r["E_Ry"] = float(es[-1])
    fs = _F.findall(t)
    if fs:
        r["Fmax_eVA"] = max(math.sqrt(sum(float(x) ** 2 for x in f)) for f in fs) * RYBOHR_TO_EVA
    mm = _RAM.search(t)
    if mm:
        r["ram_GB"] = float(mm.group(1)) / (1024.0 if mm.group(2) == "MB" else 1.0)
    return r


def uber_curve(d, w, lv):
    return w * (1.0 - (1.0 + d / lv) * math.exp(-d / lv))


def rmse(ds, ys, w, lv):
    return math.sqrt(sum((y - uber_curve(d, w, lv)) ** 2 for d, y in zip(ds, ys)) / len(ds))


def uber_fit(ds, ys):
    best = None
    sst = sum((y - sum(ys) / len(ys)) ** 2 for y in ys) or 1e-30
    lv = 0.05
    while lv <= 5.0:
        f = [1.0 - (1.0 + d / lv) * math.exp(-d / lv) for d in ds]
        den = sum(x * x for x in f)
        if den > 0:
            w = sum(y * x for y, x in zip(ys, f)) / den
            ssr = sum((y - w * x) ** 2 for y, x in zip(ys, f))
            r2 = 1.0 - ssr / sst
            if best is None or r2 > best[2]:
                best = (w, lv, r2, ssr)
        lv = round(lv + 0.0005, 6)
    w, lv, r2, ssr = best
    # δ_c 두 정의 (DEM 12-08 답 4 · 섞지 않는다): 카드 δ_c99 = 6.638 l · DEM 선형-취성 δ_c = T_max / K_n = l/e
    return {"W_J_m2": w, "l_A": lv, "R2": r2, "RMSE_fit_J_m2": math.sqrt(ssr / len(ds)), "n_fit": len(ds),
            "T_max_GPa": w / (math.e * lv) * 10.0, "K_n_GPa_per_A": w / lv ** 2 * 10.0,
            "K_n_MPa_per_nm": w / lv ** 2 * 1e5, "delta_c99_A": UBER_C99 * lv, "delta_c_lin_A": lv / math.e}


def d3_energies(dirpath, pts):
    try:
        import numpy as np  # dftd3 는 numpy 배열을 요구한다 — 리스트를 넘기면 1.6.0 이 AttributeError (12-08 판독 전 시험)
        from dftd3.interface import DispersionModel, RationalDampingParam
    except Exception as e:  # noqa: BLE001
        return None, f"D3 없음 ({type(e).__name__})"
    num = {"Li": 3, "P": 15, "S": 16, "Cl": 17}
    out = {}
    for p in pts:
        txt = open(os.path.join(dirpath, p["tag"] + ".in")).read()
        cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
        body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
        els = [ln.split()[0] for ln in body]
        pos = [[float(x) / 0.529177210903 for x in ln.split()[1:4]] for ln in body]
        lat = [[x / 0.529177210903 for x in v] for v in cell]
        model = DispersionModel(np.asarray([num[e] for e in els], dtype=int), np.asarray(pos, dtype=float),
                                np.asarray(lat, dtype=float), periodic=np.array([True, True, True]))
        out[p["tag"]] = model.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0  # Ha → Ry
    return out, "D3(BJ) · simple-dftd3 · PBE 매개변수 · 같은 기하에 더함 (사후)"


def structure_meta(man):
    """manifest 의 구조 메타를 옮긴다 — 없는 키는 값 None 과 함께 'missing' 에 이름으로 남긴다 (못 찾음 ≠ 없음)."""
    meta = {k: man.get(k) for k in STRUCT_KEYS}
    meta["boundary"] = BOUNDARY_KIND
    miss = [k for k in STRUCT_KEYS if k not in man]
    if miss:
        meta["missing"] = miss
    return meta


def read(dirpath, want_d3=False):
    man = json.load(open(os.path.join(dirpath, "manifest.json"), encoding="utf-8"))
    A = man["area_A2"]
    pts = man["points"]
    res = {p["tag"]: parse_out(os.path.join(dirpath, p["tag"] + ".out")) for p in pts}
    main = [p for p in pts if p["kind"] == "main"]
    kp = [p for p in pts if p["kind"] == "kprobe"]
    rep = {"report_schema": READ_SCHEMA, "read_decision": READ_DECISION, "name": man["name"], "area_A2": A,
           "card": man.get("card"), "decision": man.get("decision"), "structure": structure_meta(man),
           "settings": man.get("settings"), "k": {"main": main[0]["k"] if main else None, "probe": kp[0]["k"] if kp else None},
           "dem_input": {"quantities": ["W_sep_rigid"],
                         "note": "DEM 12-08 답 2 — DEM 은 W 하나만 받는다 (W_sep^rigid) · T_n,max^int · K_n^int 는 DEM 입력이 "
                                 "아니다 (참고 값) · δ_c 는 두 정의를 따로 적는다 (답 4)"},
           "definitions": {q: {"unit": u, "definition": dfn, "dem_input": di} for q, u, dfn, di, _ in SUMMARY_ROWS},
           "definitions_points_csv": dict(POINT_COLS_DEF), "points": [], "gates": {}, "verdict": None}
    bad = [p["tag"] for p in main if res[p["tag"]]["status"] != "끝" or "E_Ry" not in res[p["tag"]]]
    rams = [r["ram_GB"] for r in res.values() if "ram_GB" in r]
    rep["gates"]["G0_mem"] = {"ram_est_max_GB": max(rams) if rams else None,
                              "pass": (max(rams) <= GATES["G0_mem_GB"]) if rams else None}
    if bad:
        rep["gates"]["G3_converged"] = {"pass": False, "bad": bad}
        rep["verdict"] = "불완전 — 수렴 · 완료 안 된 점이 있다 (G3) · 곡선을 내지 않는다"
        return rep
    rep["gates"]["G3_converged"] = {"pass": True}
    e0 = res[main[0]["tag"]]["E_Ry"]
    if main[0]["delta_A"] != 0.0:
        raise ValueError("첫 주 점이 δ = 0 이 아니다")
    ds, ys = [], []
    for p in main:
        y = (res[p["tag"]]["E_Ry"] - e0) * RY_EV / A * EV_A2_TO_J_M2
        ds.append(p["delta_A"])
        ys.append(y)
    tnum = [None] * len(ds)
    for i in range(1, len(ds) - 1):
        tnum[i] = (ys[i + 1] - ys[i - 1]) / (ds[i + 1] - ds[i - 1]) * 10.0
    f0 = res[main[0]["tag"]].get("Fmax_eVA")
    g1 = "통과" if f0 is not None and f0 <= GATES["G1_force_flag_eVA"] else (
        "표지" if f0 is not None and f0 <= GATES["G1_force_stop_eVA"] else "멈춤")
    rep["gates"]["G1_force_delta0"] = {"Fmax_eVA": f0, "state": g1}
    wr = ys[-1]
    dpl = abs(ys[-1] - ys[-2])
    g2 = dpl <= GATES["G2_plateau_abs_J_m2"] and dpl <= GATES["G2_plateau_rel"] * abs(wr)
    rep["gates"]["G2_plateau"] = {"diff_last_two_J_m2": dpl, "pass": g2}
    fd = GATES["G4_fit_dmax_A"]
    sel = [(d, y) for d, y in zip(ds, ys) if d <= fd]
    fit = uber_fit([d for d, _ in sel], [y for _, y in sel])
    g4 = fit["R2"] >= GATES["G4_R2_min"]
    rep["gates"]["G4_uber"] = {"R2": fit["R2"], "RMSE_fit_J_m2": fit["RMSE_fit_J_m2"], "n_fit": fit["n_fit"],
                               "fit_dmax_A": fd, "pass": g4}
    ref = man.get("ref_wad_xie_J_m2")
    g5 = wr > 0 and (ref is None or wr >= ref - GATES["G5_tol_J_m2"])
    rep["gates"]["G5_sanity"] = {"W_sep_rigid_positive": wr > 0, "ref_wad_xie_J_m2": ref, "pass": g5}
    if kp and all(res[p["tag"]]["status"] == "끝" and "E_Ry" in res[p["tag"]] for p in kp):
        wk = (res[kp[-1]["tag"]]["E_Ry"] - res[kp[0]["tag"]]["E_Ry"]) * RY_EV / A * EV_A2_TO_J_M2
        rep["gates"]["kprobe"] = {"dW_J_m2": wk - wr, "pass": abs(wk - wr) <= GATES["kprobe_tol_J_m2"], "k": kp[0]["k"]}
    else:
        rep["gates"]["kprobe"] = {"pass": None, "note": "탐침 점 없음 또는 미완"}
    wf, lf = fit["W_J_m2"], fit["l_A"]
    for d, y, t in zip(ds, ys, tnum):  # G4 를 못 넘으면 UBER 칸은 비운다 (카드 G4 '원자료 표만')
        yu = uber_curve(d, wf, lf) if g4 else None
        rep["points"].append({"delta_A": d, "dE_per_A_J_m2": y, "dE_uber_J_m2": yu,
                              "resid_J_m2": None if yu is None else y - yu, "in_fit": d <= fd, "T_num_GPa": t,
                              "T_uber_GPa": wf / lf ** 2 * d * math.exp(-d / lf) * 10.0 if g4 else None})
    rep["W_sep_rigid_J_m2"] = wr if g2 else None
    rep["W_sep_rigid_lower_bound_J_m2"] = None if g2 else wr
    if g4:
        fit["RMSE_all_J_m2"] = rmse(ds, ys, wf, lf)
        rep["uber"] = fit
    else:
        rep["uber"] = {"state": "맞춤 실패 (G4) — 원자료 표만"}
    if want_d3:
        d3, note = d3_energies(dirpath, main)
        rep["d3_note"] = note
        if d3:
            y3 = [y + (d3[p["tag"]] - d3[main[0]["tag"]]) * RY_EV / A * EV_A2_TO_J_M2 for y, p in zip(ys, main)]
            rep["d3_curve_J_m2"] = y3
            sel3 = [(d, y) for d, y in zip(ds, y3) if d <= fd]
            f3 = uber_fit([d for d, _ in sel3], [y for _, y in sel3])
            if f3["R2"] >= GATES["G4_R2_min"]:
                f3["RMSE_all_J_m2"] = rmse(ds, y3, f3["W_J_m2"], f3["l_A"])
                rep["uber_d3"] = f3
            else:
                rep["uber_d3"] = {"state": "맞춤 실패 (G4 문턱 · D3 부 곡선) — D3 원자료 곡선만", "R2": f3["R2"],
                                  "RMSE_fit_J_m2": f3["RMSE_fit_J_m2"]}
    stops = [k for k, v in rep["gates"].items() if v.get("pass") is False or v.get("state") == "멈춤"]
    rep["verdict"] = "게이트 통과" if not stops else "게이트 걸림: " + " · ".join(stops)
    return rep


def _cell(x, f):
    return "" if x is None else f % x


def write_points_csv(rep, path):
    """점마다 CSV (POINT_CSV_COLS 순서 · ASCII) — 곡선이 없으면 (G3) 쓰지 않고 False."""
    if not rep.get("points"):
        return False
    with open(path, "w", encoding="ascii", newline="") as fh:
        fh.write(",".join(POINT_CSV_COLS) + "\n")
        for p in rep["points"]:
            fh.write(",".join(["%s" % p["delta_A"], "%.6f" % p["dE_per_A_J_m2"], _cell(p["dE_uber_J_m2"], "%.6f"),
                               _cell(p["resid_J_m2"], "%.6f"), "1" if p["in_fit"] else "0", _cell(p["T_num_GPa"], "%.5f"),
                               _cell(p["T_uber_GPa"], "%.5f")]) + "\n")
    return True


def summary_rows(rep):
    return [(q, get(rep), u, dfn, di) for q, u, dfn, di, get in SUMMARY_ROWS]


def write_summary_csv(rep, path):
    """한 줄 한 양 CSV (SUMMARY_COLS · ASCII) — dem_input 'yes' 는 W_sep_rigid 하나 · 곡선이 없으면 쓰지 않고 False."""
    if not rep.get("points"):
        return False
    with open(path, "w", encoding="ascii", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(SUMMARY_COLS)
        for q, v, u, dfn, di in summary_rows(rep):
            w.writerow([q, _cell(v, "%.6g"), u, dfn, di])
    return True


# ── 2 단계 이완 (결과 전 개정 3 · θ 카드 §5 DFT_쪽_게이트 R0–R5 · 강체 경로는 위 그대로) ───────────────────
RELAX_CARD_KEY = "⏩_개정_3_2026_12_08_결과_전 (2 단계 · 1저자 12-08 밤 결정)"
RELAX_DECISION = "D-2026-12-08-dem-req03-gb-sep-amend3-stage2"
THETA_CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
RELAX_READ_SCHEMA = "gb_rigid_separation.read_relax v1 (결과 전 개정 3 · 2026-12-08)"
OPEN_DELTA_A = 10.0
DIP_WIDTH_A, DIP_MIN_CLEAR_A = 1.0, 4.0
DIP_RULE = ("진공 [z_top, c + z_bot] 가운데 · 폭 1 Å · 양쪽 핵에서 ≥ 4 Å (선례 db/inputs/wad_aprime_s3v2_2026_09_26 · "
            "build_aprime_interfaces.dip_region) · emaxpos = lo / c · eopreg = 1 Å / c (분율 · 소수 5 자리 · QE 톱니가 내려가는 구간)")
RELAX_GATES = {"R0_mem_per_card_GB": 23.0, "R2_force_eVA": 0.026, "R3_tol_J_m2": 0.01, "R4_B_GPa": 21.7, "R4_tol_J_m2": 0.01,
               "R5_flag_J_m2": 0.005, "setting_tol_J_m2": 0.10, "control_tol_meV": 2.0,
               "G1_force_flag_eVA": GATES["G1_force_flag_eVA"], "G1_force_stop_eVA": GATES["G1_force_stop_eVA"],
               "G2_plateau_abs_J_m2": GATES["G2_plateau_abs_J_m2"], "G2_plateau_rel": GATES["G2_plateau_rel"]}
# R0 어림 (장마다 · 힘 할당까지) = 기준 × (N/156)² — 카드가 식을 준 장 수만. 3 · 4 장은 실측이 없다 (none → 실행기가 시작하지 않는다).
R0_BASES = {1: (27.4, "27.4 GB × (N/156)² — 398789 한 장 (SCF 견적 12.56 + 힘 할당 14.87 GB) 한 점 외삽 · 카드 R0 '지금은'"),
            2: (23922 / 1024.0, "398866 gpumem.csv 장마다 최대 23,922 MiB (÷1024) × (N/156)² — 두 장 실측 · tstress 없음 · "
                                "δ 10 근처 점 (탐침 k 포함)")}
R0_GATE_FILE = "r0_gate.txt"   # 실행기가 쓰는 R0 기록 (R0.txt 와 이름이 대소문자만 다르면 Windows 체크아웃에서 겹친다)
R0_NONE = "식 없음 — 이 장 수의 실측이 없다 (카드 R0 은 398866 으로 맞춘 M(N) · 장 수에 따른 꼴은 안 정했다) · 1저자가 장 수 · 식을 정한다"
REDUCE_T = {"a2": (0.5, 0.0, 0.0), "b2": (0.0, 0.5, 0.0), "ab2": (0.5, 0.5, 0.0)}
REDUCE_TOL_A = 0.05   # θ 카드 §4 ④ 같음 문턱과 같은 값 (구조 점검 최악 0.026 Å)
PS_BOND_A = 2.6
RELAX_SETTINGS = dict(SETTINGS, relax="relax · BFGS · forc_conv_thr 1.0d-3 Ry/Bohr · etot_conv_thr 1.0d-5 Ry · 셀 고정 (이온만) · "
                                      "tstress · tprnfor",
                      dipfield="열린 상태만 · tefield · dipfield · edir 3 · eamp 0 · " + DIP_RULE)
_RELAX_ADDED = ("    tstress     = .true.", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5", "    tefield     = .true.",
                "    dipfield    = .true.", "    edir        = 3", "    eamp        = 0.0d0", "&IONS", "    ion_dynamics = 'bfgs'")


def _frac_inplane(m):
    """데카르트 → 분율 (c ∥ z · a · b 면내) 함수."""
    a, b, c = m
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-12:
        raise ValueError("면내 기저가 겹친다")

    def f(r):
        return [(r[0] * b[1] - r[1] * b[0]) / det, (a[0] * r[1] - a[1] * r[0]) / det, r[2] / c[2]]
    return f


def _min_image(df, m, ncs=(0,)):
    """분율 차 df 의 최소 영상 거리 — 면내는 반올림 ± 1 을 다 보고 (빗각 셀), c 방향은 ncs 의 정수만."""
    a, b, c = m
    best = None
    for nc in ncs:
        for na in (-1, 0, 1):
            for nb in (-1, 0, 1):
                fa = df[0] - round(df[0]) + na
                fb = df[1] - round(df[1]) + nb
                fc = df[2] + nc
                v = [fa * a[i] + fb * b[i] + fc * c[i] for i in range(3)]
                d = _norm(v)
                if best is None or d < best[0]:
                    best = (d, v)
    return best


def reduce_by_translation(m, sites, t=REDUCE_T["a2"], tol=REDUCE_TOL_A):
    """면내 반 이동 t (분율) 가 모든 원자를 같은 원소 원자로 보내면 셀을 반으로 줄인다 (111_0.45 312 → 156 원자).

    조건 (하나라도 어기면 ValueError · 최악 원자를 이름으로): 같은 원소 최근접 짝이 tol 안 · 짝이 1:1 (순열) · 두 번 옮기면 제자리
    (반 이동) · 고정점 없음 · 짝이 셀 경계 (여는 면) 양쪽에 갈리지 않음.
    새 기저: a2 → (a/2, b) · b2 → (a, b/2) · ab2 → ((a+b)/2, b) 다음 v₂ −= round(v₁·v₂/|v₁|²) v₁ (111: b − 2·(a/2) = b − a).
    짝은 평균 (짝 거리의 반만큼 움직인다 · 최소 제곱으로 가장 가까운 대칭 구조) · 순서 = 짝의 앞 원자 순서."""
    if abs(t[2]) > 0 or sorted(abs(x) for x in t[:2]) not in ([0.0, 0.5], [0.5, 0.5]):
        raise ValueError(f"반 이동만 (면내 a/2 · b/2 · (a+b)/2) — {t}")
    a, b, c = m
    n = len(sites)
    if n % 2:
        raise ValueError(f"원자 수 {n} 이 홀수 — 반 이동 대칭일 수 없다")
    cart = [[f[0] * a[i] + f[1] * b[i] + f[2] * c[i] for i in range(3)] for _, f in sites]
    tc = [t[0] * a[i] + t[1] * b[i] for i in range(3)]
    part, dist = [None] * n, [None] * n
    for i, (el, f) in enumerate(sites):
        g = [f[0] + t[0], f[1] + t[1], f[2]]
        best = None
        for j, (el2, f2) in enumerate(sites):
            if el2 != el:
                continue
            d, _ = _min_image([f2[0] - g[0], f2[1] - g[1], f2[2] - g[2] - round(f2[2] - g[2])], m)
            if best is None or d < best[0]:
                best = (d, j)
        if best is None:
            raise ValueError(f"원자 {i} ({el}) 의 짝이 없다")
        dist[i], part[i] = best
    worst = max(dist)
    wi = dist.index(worst)
    if worst > tol:
        raise ValueError(f"이동 {list(t)} 은 대칭이 아니다 — 최악 원자 {wi} ({sites[wi][0]}) {worst:.3f} Å > {tol} Å")
    if sorted(part) != list(range(n)):
        raise ValueError("짝이 1:1 이 아니다 (두 원자가 같은 짝)")
    if any(part[part[i]] != i for i in range(n)):
        raise ValueError("두 번 옮겨 제자리로 안 온다 (반 이동이 아니다)")
    if any(part[i] == i for i in range(n)):
        raise ValueError("자기 자신이 짝인 원자가 있다")
    for i in range(n):
        if abs(cart[part[i]][2] - cart[i][2]) > c[2] / 2:
            raise ValueError(f"원자 {i} 와 짝 {part[i]} 이 여는 면 (셀 경계) 양쪽에 갈렸다")
    if t[0] and t[1]:
        v1, v2 = [(a[i] + b[i]) / 2 for i in range(3)], list(b)
    elif t[0]:
        v1, v2 = [x / 2 for x in a], list(b)
    else:
        v1, v2 = list(a), [x / 2 for x in b]
    k = round(_dot(v1, v2) / _dot(v1, v1))
    v2 = [v2[i] - k * v1[i] for i in range(3)]
    m2 = [v1, v2, list(c)]
    to_f = _frac_inplane(m2)
    new, pairs, moves = [], [], []
    for i in range(n):
        j = part[i]
        if j < i:
            continue
        # 짝 j 를 −t 로 되돌린 영상 가운데 i 에 가장 가까운 것 (면내만 · z 는 그대로)
        rj = [cart[j][q] - tc[q] for q in range(3)]
        fi, fj = to_f(cart[i]), to_f(rj)
        _, dv = _min_image([fj[0] - fi[0], fj[1] - fi[1], fj[2] - fi[2]], m2)
        r = [cart[i][q] + dv[q] / 2 for q in range(3)]
        moves.append(_norm(dv) / 2)
        fr = to_f(r)
        new.append((sites[i][0], [fr[0] % 1.0, fr[1] % 1.0, fr[2]]))
        pairs.append([i, j])
    area0, area1 = _norm(_cross(a, b)), _norm(_cross(v1, v2))
    if abs(area1 - area0 / 2) > 1e-6 * area0:
        raise ValueError("새 넓이가 반이 아니다")
    info = {"translation_frac": list(t), "tol_A": tol, "worst_A": round(worst, 4),
            "worst_atom": {"index": wi, "element": sites[wi][0], "partner": part[wi]},
            "pairs_0based": pairs, "pick": "짝 평균 (최소 제곱으로 가장 가까운 대칭 구조 · 원자마다 짝 거리의 반만큼)",
            "max_move_A": round(max(moves), 4), "basis": f"v1 · v2 = {'(a+b)/2 · b' if t[0] and t[1] else ('a/2 · b' if t[0] else 'a · b/2')}"
                                                       f" 다음 v2 −= {k} v1",
            "basis_vectors_A": [[round(x, 6) for x in v1], [round(x, 6) for x in v2]], "nat_source": n,
            "area_source_A2": round(area0, 6)}
    return m2, new, info


def ps_bonds_check(m, cart, cutoff=PS_BOND_A):
    """P 마다 S 넷 (cutoff 안 · 주기) · 셀 경계 (여는 면 z = 0 ≡ c) 를 가로지르는 P–S 결합 0 — 어기면 ValueError."""
    to_f = _frac_inplane(m)
    fr = [(el, to_f(p)) for el, p in cart]
    s_list = [f for el, f in fr if el == "S"]
    counts, cross = [], []
    for ip, (el, fp) in enumerate(fr):
        if el != "P":
            continue
        n_in = 0
        for fs in s_list:
            df = [fs[q] - fp[q] for q in range(3)]
            d0, _ = _min_image(df, m, (0,))
            d1, _ = _min_image(df, m, (-1, 1))
            if d0 < cutoff or d1 < cutoff:
                n_in += 1
            if d1 < cutoff and d1 < d0:
                cross.append(ip)
        counts.append(n_in)
    if not counts:
        raise ValueError("P 가 없다")
    if cross:
        raise ValueError(f"여는 면 (셀 경계) 을 가로지르는 P–S 결합 {len(cross)} 개 (P 자리 {sorted(set(cross))[:5]}) — PS₄ 가 갈린다")
    if any(x != 4 for x in counts):
        raise ValueError(f"S 가 넷이 아닌 P 가 있다 ({sorted(set(counts))} · {cutoff} Å 안)")
    return {"P": len(counts), "S_per_P": 4, "cutoff_A": cutoff, "bonds_across_open_plane": 0}


def dip_region(zs, c, width=DIP_WIDTH_A, min_clear=DIP_MIN_CLEAR_A):
    """열린 셀 (높이 c) 의 쌍극자 보정 구간 — QE 톱니가 내려가는 분율 구간 [emaxpos, emaxpos + eopreg] 를 진공 가운데에.

    진공 = [z_top, c + z_bot] (핵 z 는 [0, c) 안) · 가운데 ± 폭/2 · 소수 5 자리로 적은 뒤의 구간으로 다시 잰다 ·
    양쪽 핵까지 min_clear (반올림 여유 1e-3 Å) 미만이거나 구간 안에 핵이 있으면 ValueError."""
    z_top, z_bot = max(zs), min(zs)
    if z_bot < 0 or z_top >= c:
        raise ValueError(f"핵 z [{z_bot:.3f}, {z_top:.3f}] 가 셀 [0, {c:.3f}) 밖")
    lo_u = 0.5 * (z_top + c + z_bot) - width / 2            # 펼친 좌표 (진공 [z_top, c + z_bot] 안)
    emaxpos, eopreg = round((lo_u % c) / c, 5), round(width / c, 5)
    lo_r, w_r = lo_u - (lo_u % c) + emaxpos * c, eopreg * c   # 적은 값으로 다시 펼친 구간
    mid_r = lo_r + w_r / 2
    inside = [z for z in zs if min((z - mid_r) % c, (mid_r - z) % c) <= w_r / 2]
    clear = (lo_r - z_top, (c + z_bot) - (lo_r + w_r))
    if inside or min(clear) < min_clear - 1e-3:
        raise ValueError(f"쌍극자 구간 [{lo_r:.3f}, {lo_r + w_r:.3f}] Å 이 진공에 안 든다 — 핵까지 {min(clear):.2f} Å "
                         f"(규칙 ≥ {min_clear} Å) · 구간 안 핵 {len(inside)} 개")
    return {"tefield": True, "dipfield": True, "edir": 3, "eamp": 0.0, "emaxpos": emaxpos, "eopreg": eopreg,
            "region_A": [round(lo_r, 4), round(lo_r + w_r, 4)], "c_A": round(c, 6),
            "clearance_A": {"to_top_atom": round(clear[0], 3), "to_bottom_image": round(clear[1], 3)},
            "min_clear_rule_A": min_clear, "width_A": width, "rule": DIP_RULE}


def write_relax_input(tag, m, cart, delta, k, calc="relax", dip=None, nstep=None):
    """write_input (1 단계와 같은 줄) 에 이완 · 쌍극자 줄만 끼운다 — 다른 줄은 바이트까지 같다 (대조 잡 · strip_to_rigid 로 확인)."""
    L = write_input(tag, m, cart, delta, k).split("\n")
    anchors = {"    calculation = 'scf'": 0, "    tprnfor     = .true.": 0, "    degauss     = 0.01": 0, "ATOMIC_SPECIES": 0}
    out = []
    for ln in L:
        if ln in anchors:
            anchors[ln] += 1
        if ln == "    calculation = 'scf'" and calc == "relax":
            out.append("    calculation = 'relax'")
            continue
        if ln == "ATOMIC_SPECIES" and calc == "relax":
            out += ["&IONS", "    ion_dynamics = 'bfgs'", "/"]
        out.append(ln)
        if ln == "    tprnfor     = .true.":
            if calc == "relax":
                out += ["    tstress     = .true.", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5"]
                if nstep:
                    out.append(f"    nstep       = {int(nstep)}")
            if dip:
                out += ["    tefield     = .true.", "    dipfield    = .true."]
        if ln == "    degauss     = 0.01" and dip:
            out += ["    edir        = 3", "    eamp        = 0.0d0", f"    emaxpos     = {dip['emaxpos']:.5f}",
                    f"    eopreg      = {dip['eopreg']:.5f}"]
    if any(v != 1 for v in anchors.values()):
        raise ValueError(f"write_input 꼴이 바뀌었다 — 끼울 자리 {anchors}")
    return "\n".join(out)


def strip_to_rigid(txt):
    """write_relax_input 이 끼운 줄을 빼고 calculation → 'scf' · prefix · outdir → 자리표 — 1 단계 입력과 바이트 대조용."""
    out, skip_slash = [], False
    for ln in txt.split("\n"):
        if skip_slash:
            skip_slash = False
            if ln == "/":
                continue
        if ln in _RELAX_ADDED or ln.startswith(("    emaxpos     = ", "    eopreg      = ", "    nstep       = ")):
            skip_slash = ln == "    ion_dynamics = 'bfgs'"
            continue
        if ln == "    calculation = 'relax'":
            ln = "    calculation = 'scf'"
        elif ln.startswith("    prefix      = "):
            ln = "    prefix      = '<tag>'"
        elif ln.startswith("    outdir      = "):
            ln = "    outdir      = './tmp_<tag>'"
        out.append(ln)
    return "\n".join(out)


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _rel(path, need=False):
    """저장소 안이면 저장소 상대 경로 (홈 · 기계 경로를 manifest 에 남기지 않는다) · 밖이면 이름만 —
    need = True (판독이 그 경로로 다시 찾는 파일: 대조 잡 기준 · 빌릴 G2) 면 저장소 밖을 거부한다."""
    p, r = os.path.abspath(path), _repo_root()
    if p.startswith(r + os.sep):
        return os.path.relpath(p, r)
    if need:
        raise ValueError(f"{os.path.basename(p)}: 저장소 밖 경로 — 판독이 저장소 상대 경로로 다시 찾는다 (db/raw · db/inputs 안에 두고 준다)")
    return os.path.basename(p)


def _sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def r0_lines(nat):
    """R0.txt 본문 — 장 수마다 '장마다 어림 GB (힘 할당까지)' 와 근거 · 카드가 식을 안 준 장 수는 none."""
    f = (nat / 156.0) ** 2
    L = ["# R0 — θ 카드 §5 DFT_쪽_게이트 R0 (개정 3 게이트): 힘 할당까지 센 장마다 메모리 ≤ LIMIT_GB · 넘으면 멈추고 장 수를 묻는다",
         "# run_gb_relax_ibb.sbatch 가 NGPU 줄을 읽는다 — 줄이 없거나 none 이거나 LIMIT_GB 를 넘으면 시작하지 않는다 (SHA256SUMS 에 든다)",
         f"N={nat}", f"LIMIT_GB={RELAX_GATES['R0_mem_per_card_GB']:g}"]
    for g in (1, 2, 3, 4):
        if g in R0_BASES:
            L.append(f"NGPU={g} PER_CARD_GB={R0_BASES[g][0] * f:.2f} BASIS={R0_BASES[g][1]}")
        else:
            L.append(f"NGPU={g} PER_CARD_GB=none BASIS={R0_NONE}")
    return "\n".join(L) + "\n"


def prepare_relax(src, name, out, source_repo, boundary, ref_wad=None, reduce=None, control_ref=None, g2_borrow=None,
                  rigid_deltas=(), rigid_dipfield=None, gb_type=None, nstep=None):
    """2 단계 이완 입력 — 입계 상태 (δ 0) · 열린 상태 (δ 10 · dipfield) relax 둘 [+ 강체 점 scf]. 확인을 못 넘으면 ValueError (파일 안 씀)."""
    if not source_repo or not boundary:
        raise ValueError("--source_repo · --boundary 를 적는다 (출처 · 입계 꼴을 이름으로 남긴다)")
    m, sites = load_structure(src)
    red = None
    if reduce:
        if reduce not in REDUCE_T:
            raise ValueError(f"--reduce {reduce} — {sorted(REDUCE_T)} 만")
        m, sites, red = reduce_by_translation(m, sites, REDUCE_T[reduce])
    area, c0, cart = geometry(m, sites)
    ps = ps_bonds_check(m, cart)
    k = kmesh(m, KXL_MAIN)
    zs = [p[2] for _, p in cart]
    dip_open = dip_region(zs, c0 + OPEN_DELTA_A)
    states = [("01_gb_relax", "gb", 0.0, "relax", None), ("02_open_relax", "open", OPEN_DELTA_A, "relax", dip_open)]
    if rigid_deltas:
        if rigid_dipfield not in ("open_rule", "none"):
            raise ValueError("--rigid_deltas 는 --rigid_dipfield (open_rule | none) 를 같이 준다 — 카드가 강체 점의 dipfield 를 정하지 않았다")
        for i, d in enumerate(rigid_deltas, start=3):
            if not 0 < d < OPEN_DELTA_A:
                raise ValueError(f"강체 점 δ {d} 는 0 과 {OPEN_DELTA_A} 사이만")
            dip = dip_region(zs, c0 + d) if rigid_dipfield == "open_rule" else None
            states.append((f"{i:02d}_rigid_d{d:05.2f}".replace(".", "p"), "rigid", float(d), "scf", dip))
    texts = {tag: write_relax_input(tag, m, cart, d, k, calc=calc, dip=dip, nstep=nstep) for tag, _, d, calc, dip in states}
    for tag, _, d, calc, dip in states:  # 끼운 줄을 빼면 1 단계 꼴 입력과 같다 (모든 상태 · 대조 기준이 없어도)
        if strip_to_rigid(texts[tag]) != strip_to_rigid(write_input(tag, m, cart, d, k)):
            raise ValueError(f"{tag}: 끼운 줄 밖에서 1 단계 꼴과 다르다")
    control = None
    if control_ref:
        rman = json.load(open(os.path.join(control_ref, "manifest.json"), encoding="utf-8"))
        control = {"tol_meV_per_cell": RELAX_GATES["control_tol_meV"], "ref_dir": _rel(control_ref, True), "pairs": []}
        for tag, state, d, calc, dip in states:
            if state == "rigid":
                continue
            rp = [p for p in rman["points"] if p["kind"] == "main" and p["delta_A"] == d]
            if len(rp) != 1:
                raise ValueError(f"대조 기준에 δ {d} 주 점이 하나가 아니다")
            rin, rout = (os.path.join(control_ref, rp[0]["tag"] + x) for x in (".in", ".out"))
            if strip_to_rigid(open(rin).read()) != strip_to_rigid(texts[tag]):
                raise ValueError(f"대조 잡: {tag} 가 기준 {rp[0]['tag']}.in 과 (이완 · 쌍극자 · prefix · outdir 줄 밖에서) 다르다")
            control["pairs"].append({"tag": tag, "ref_tag": rp[0]["tag"], "delta_A": d, "ref_in": _rel(rin, True), "ref_in_sha256": _sha_file(rin),
                                     "ref_out": _rel(rout, True), "ref_out_sha256": _sha_file(rout),
                                     "same_input_except": "calculation · tstress · forc_conv_thr · etot_conv_thr · &IONS · prefix · outdir"
                                                          + (" · tefield · dipfield · edir · eamp · emaxpos · eopreg" if dip else "")})
    rigid_tags = [tag for tag, state, *_ in states if state == "rigid"]
    if rigid_tags:
        g2 = {"source": "강체 점", "tags": rigid_tags, "dipfield": rigid_dipfield}
    elif g2_borrow:
        g2 = {"source": "1 단계 판독", "path": _rel(g2_borrow, True), "sha256": _sha_file(g2_borrow),
              "label": f"고원 = 1 단계 ({name} · 17 점 곡선) G2"}
    else:
        g2 = {"source": None, "note": "δ 8 점 없음 · 빌릴 1 단계 판독 없음 — 이 입계에서 G2 를 못 본다"}
    os.makedirs(out, exist_ok=True)
    rs = dict(RELAX_SETTINGS, nstep=(int(nstep) if nstep else "카드에 없음 → QE 기본 (relax 50)"))
    man = {"tool": "tools/wad/gb_rigid_separation.py", "mode": "relax", "card": "db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json",
           "card_key": RELAX_CARD_KEY, "theta_card": THETA_CARD, "decision": RELAX_DECISION, "name": name,
           "source": os.path.basename(src), "source_path": _rel(src), "source_sha256": _sha_file(src), "source_repo": source_repo,
           "boundary": boundary, "gb_type": gb_type,
           "gb_type_check": "이 도구는 입계 꼴을 확인하지 않는다 — 받은 글을 옮겨 적는다 (점검 함수는 θ 도구 gb_csl_bicrystal.py 몫)",
           "nat": len(cart), "area_A2": round(area, 6), "c0_A": round(c0, 6),
           "composition": {el: sum(1 for e, _ in cart if e == el) for el in sorted({e for e, _ in cart})},
           "reduction": red, "ps4": ps,
           "open_interface": f"셀 경계 (z = 0 ≡ c) 입계 · 데카르트 좌표 그대로 · 열린 상태 c → c + {OPEN_DELTA_A:g} Å",
           "settings": rs, "gates": RELAX_GATES, "ref_wad_xie_J_m2": ref_wad, "k": k, "dipole_open": dip_open,
           "states": [{"tag": tag, "state": state, "delta_A": d, "calc": calc, "dipfield": bool(dip), "dipole": dip, "k": k}
                      for tag, state, d, calc, dip in states],
           "control": control, "g2": g2,
           "r0": {"file": "R0.txt", "limit_GB": RELAX_GATES["R0_mem_per_card_GB"],
                  "per_card_GB": {str(g): (round(R0_BASES[g][0] * (len(cart) / 156.0) ** 2, 2) if g in R0_BASES else None) for g in (1, 2, 3, 4)}},
           "chain": "01 → 02 (→ 03 …) · 한 상태라도 R1 을 못 넘으면 실행기가 멈춘다 (run_gb_relax_ibb.sbatch)",
           "input_contract": "load_structure 의 꼴 (relaxed_structures · lattice.matrix · sites[].species[0].element · abc)"}
    sums = []
    for tag, *_ in states:
        open(os.path.join(out, tag + ".in"), "w").write(texts[tag])
        sums.append(f"{sha256_text(texts[tag])}  {tag}.in")
    mtxt = json.dumps(man, ensure_ascii=False, indent=1) + "\n"
    r0t = r0_lines(len(cart))
    open(os.path.join(out, "manifest.json"), "w").write(mtxt)
    open(os.path.join(out, "R0.txt"), "w").write(r0t)
    sums += [f"{sha256_text(mtxt)}  manifest.json", f"{sha256_text(r0t)}  R0.txt"]
    open(os.path.join(out, "SHA256SUMS"), "w").write("\n".join(sums) + "\n")
    open(os.path.join(out, "PSEUDO_SHA256"), "w").write("".join(f"{v}  {k}\n" for k, v in sorted(PSEUDO_SHA256.items())))
    return man


# ── 이완 출력 판독 ──────────────────────────────────────────────────────────────
_FINAL_E = re.compile(r"^\s+Final energy\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_BFGS_DONE = re.compile(r"bfgs converged in\s+(\d+)\s+scf cycles and\s+(\d+)\s+bfgs steps")
_CONV = re.compile(r"convergence (has been achieved|NOT achieved)")
_EFIELD = re.compile(r"^\s+electric field correction\s+=\s+(-?\d+\.\d+)\s+Ry", re.M)
_DIPOLE = re.compile(r"^\s+Dipole\s+(-?\d+\.\d+)\s+Ry au,\s+(-?\d+\.\d+)\s+Debye", re.M)
_STRESS = re.compile(r"total\s+stress\s+\(Ry/bohr\*\*3\)\s+\(kbar\)\s+P=\s*(-?[\d.]+)")
_POS = re.compile(r"^\s*([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)")


def _force_blocks(t, nat=None):
    """'Forces acting on atoms' 뒤 이어지는 원자 줄만 (성분 기여 줄 · 덜 쓴 블록은 뺀다) — [[(fx, fy, fz), …], …] (Ry/au)."""
    out = []
    for chunk in t.split("Forces acting on atoms")[1:]:
        if "Total force" not in chunk:
            continue
        rows, started = [], False
        for ln in chunk.split("\n")[1:]:
            mm = _F.search(ln)
            if mm:
                rows.append(tuple(float(x) for x in mm.groups()))
                started = True
            elif started or ln.strip():
                break
        if rows and (nat is None or len(rows) == nat):
            out.append(rows)
    return out


def _positions_after(text, header="ATOMIC_POSITIONS (angstrom)"):
    if header not in text:
        return None
    rows = []
    for ln in text.split(header, 1)[1].split("\n")[1:]:
        mm = _POS.match(ln)
        if not mm:
            if not rows and not ln.strip():
                continue
            break
        rows.append((mm.group(1), [float(x) for x in mm.groups()[1:]]))
    return rows


def parse_relax_out(path, nat=None):
    """이완 · scf 출력 하나 → 수렴 · 에너지 (처음 · 끝) · 힘 (처음 · 끝 블록 · 크기 / 성분) · σ_zz · 쌍극자 · 끝 좌표 · 견적."""
    if not os.path.exists(path):
        return {"status": "없음"}
    t = open(path, errors="replace").read()
    r = {"status": "있음", "job_done": "JOB DONE" in t, "bfgs_converged": "bfgs converged" in t,
         "max_steps": "maximum number of steps has been reached" in t}
    es = [float(x) for x in _E.findall(t)]
    r["n_scf"] = len(es)
    if es:
        r["E_first_Ry"], r["E_last_Ry"] = es[0], es[-1]
    fe = _FINAL_E.findall(t)
    r["E_final_line_Ry"] = float(fe[-1]) if fe else None
    r["n_final_energy_lines"] = len(fe)   # relax 출력에 하나 — 둘 이상이면 이어 붙인 출력 (무결성 게이트가 본다)
    cv = _CONV.findall(t)
    r["first_scf_converged"] = bool(cv) and cv[0] == "has been achieved"
    r["last_scf_converged"] = bool(cv) and cv[-1] == "has been achieved"
    r["n_scf_not_converged"] = cv.count("NOT achieved")
    mb = _BFGS_DONE.search(t)
    r["bfgs_scf_cycles"], r["bfgs_steps"] = (int(mb.group(1)), int(mb.group(2))) if mb else (None, None)
    fb = _force_blocks(t, nat)
    r["n_force_blocks"] = len(fb)
    for key, blk in (("first", fb[0] if fb else None), ("last", fb[-1] if fb else None)):
        r[f"Fmax_norm_{key}_eVA"] = max(math.sqrt(sum(x * x for x in f)) for f in blk) * RYBOHR_TO_EVA if blk else None
        r[f"Fmax_comp_{key}_eVA"] = max(abs(x) for f in blk for x in f) * RYBOHR_TO_EVA if blk else None
    r["sigma_zz_kbar"] = r["P_kbar"] = None
    sm = list(_STRESS.finditer(t))
    if sm:
        rows = t[sm[-1].end():].split("\n")[1:4]
        vals = [ln.split() for ln in rows]
        if len(vals) == 3 and all(len(v) == 6 for v in vals):
            r["sigma_zz_kbar"], r["P_kbar"] = float(vals[2][5]), float(sm[-1].group(1))
    ef = [float(x) for x in _EFIELD.findall(t)]
    r["efield_first_Ry"], r["efield_last_Ry"] = (ef[0], ef[-1]) if ef else (None, None)
    dp = _DIPOLE.findall(t)
    r["dipole_last"] = {"Ry_au": float(dp[-1][0]), "Debye": float(dp[-1][1])} if dp else None
    r["dipole_first"] = {"Ry_au": float(dp[0][0]), "Debye": float(dp[0][1])} if dp else None
    fin = None
    if "Begin final coordinates" in t and "End final coordinates" in t:
        fin = _positions_after(t.split("Begin final coordinates", 1)[1].split("End final coordinates", 1)[0])
    r["final_positions"] = fin
    mm = _RAM.search(t)
    r["ram_GB"] = float(mm.group(1)) / (1024.0 if mm.group(2) == "MB" else 1.0) if mm else None
    return r


def _input_geom(path):
    """입력 (.in) 의 격자 · 원소 · 좌표 (Å) — d3_energies 와 같은 읽기."""
    txt = open(path).read()
    cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
    body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
    return [ln.split()[0] for ln in body], [[float(x) for x in ln.split()[1:4]] for ln in body], cell


def d3_geoms(geoms):
    """d3_energies 와 같은 길 (numpy 배열 · Å → Bohr · Ha × 2 = Ry · D3(BJ) PBE · method 이름 = 2 체) 을 기하 사전 {열쇠: (원소, Å, 격자 Å)} 에."""
    try:
        import numpy as np
        from dftd3.interface import DispersionModel, RationalDampingParam
    except Exception as e:  # noqa: BLE001
        return None, f"D3 없음 ({type(e).__name__})"
    num = {"Li": 3, "P": 15, "S": 16, "Cl": 17}
    out = {}
    for key, (els, pos, cell) in geoms.items():
        model = DispersionModel(np.asarray([num[e] for e in els], dtype=int),
                                np.asarray([[float(x) / 0.529177210903 for x in p] for p in pos], dtype=float),
                                np.asarray([[x / 0.529177210903 for x in v] for v in cell], dtype=float),
                                periodic=np.array([True, True, True]))
        out[key] = model.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0  # Ha → Ry
    return out, "D3(BJ) · simple-dftd3 · PBE 매개변수 · 2 체 · 사후 (이완 = PBE 이완 끝 기하 · 강체 끝점 = 첫 기하)"


def _rmsd(m, p0, p1):
    """같은 셀 · 같은 원자 순서의 이동 — 면내 최소 영상 · z 는 그대로 (셀 고정 · QE 는 좌표를 접지 않는다)."""
    to_f = _frac_inplane(m)
    ds = []
    for a, b in zip(p0, p1):
        fa, fb = to_f(a), to_f(b)
        d, _ = _min_image([fb[0] - fa[0], fb[1] - fa[1], fb[2] - fa[2]], m)
        ds.append(d)
    return math.sqrt(sum(d * d for d in ds) / len(ds)), max(ds)


def _check_sums(dirpath):
    path = os.path.join(dirpath, "SHA256SUMS")
    if not os.path.exists(path):
        return {"pass": False, "note": "SHA256SUMS 없음"}
    bad = []
    for ln in open(path).read().strip().split("\n"):
        h, f = ln.split(None, 1)
        p = os.path.join(dirpath, f.strip())
        if not os.path.exists(p) or _sha_file(p) != h:
            bad.append(f.strip())
    return {"pass": not bad, "bad": bad, "note": "입력 · manifest · R0.txt = 봉인 sha256 (도구 무결성 · 카드 게이트 아님)"}


def _gpumem_peaks(dirpath, tags):
    """gpumem.csv (장 번호, MiB · 5 s) 의 장마다 최대 · chain.log '시작 <tag> (gpumem 줄 N)' 표가 있으면 상태마다 최대 (GiB = MiB/1024).
    N = 실행기가 그 상태를 시작할 때 gpumem.csv 의 줄 수 (wc -l) — 못 읽는 줄도 센다 (원래 줄 번호로 가른다) ·
    같은 상태를 다시 시작했으면 (이어 돌리기) 구간들의 최대."""
    gp = os.path.join(dirpath, "gpumem.csv")
    if not os.path.exists(gp):
        return None
    rows = []
    for i, ln in enumerate(open(gp, errors="replace")):
        p = [x.strip() for x in ln.split(",")]
        if len(p) == 2 and p[0].isdigit() and p[1].replace(".", "", 1).isdigit():
            rows.append((i, float(p[1])))
    if not rows:
        return None
    out = {"max_per_card_GiB": max(v for _, v in rows) / 1024.0, "n_samples": len(rows), "per_state_GiB": {}}
    cl = os.path.join(dirpath, "chain.log")
    if os.path.exists(cl):
        marks = re.findall(r"시작 (\S+) \(gpumem 줄 (\d+)\)", open(cl, errors="replace").read())
        starts = [(t, int(n)) for t, n in marks if t in tags]
        for k, (t, n0) in enumerate(starts):
            n1 = starts[k + 1][1] if k + 1 < len(starts) else math.inf
            seg = [v for i, v in rows if n0 <= i < n1]
            new = max(seg) / 1024.0 if seg else None
            old = out["per_state_GiB"].get(t)
            out["per_state_GiB"][t] = new if old is None else (old if new is None else max(old, new))
    return out


def _r0_state(dirpath, man):
    """R0 — 실행기 기록 r0_gate.txt (장 수 · 어림) + gpumem 실측. 어림 > 문턱이거나 실측 장마다 최대 > 문턱이면 걸림 · 실행 기록 없으면 None."""
    lim = RELAX_GATES["R0_mem_per_card_GB"]
    g = {"limit_GB": lim, "per_card_GB_by_ngpu": man.get("r0", {}).get("per_card_GB")}
    rp = os.path.join(dirpath, R0_GATE_FILE)
    peaks = _gpumem_peaks(dirpath, [s["tag"] for s in man["states"]])
    g["gpumem"] = peaks
    if not os.path.exists(rp):
        g.update({"pass": None, "note": f"실행 기록 ({R0_GATE_FILE}) 없음 — 실행기가 R0 를 본 기록이 없다"})
        return g
    txt = open(rp, errors="replace").read()
    mm = re.search(r"NGPU=(\d+) PER_CARD_GB=([0-9.]+|none)", txt)
    if not mm:
        g.update({"pass": False, "note": f"{R0_GATE_FILE} 를 못 읽는다"})
        return g
    est = None if mm.group(2) == "none" else float(mm.group(2))
    g.update({"ngpu": int(mm.group(1)), "per_card_GB": est})
    over = peaks is not None and peaks["max_per_card_GiB"] > lim
    g["peak_over_limit"] = over
    g["pass"] = est is not None and est <= lim and not over
    return g


def r1_check(r, calc="relax"):
    """카드 R1 — 상태 하나의 수렴 (parse_relax_out 결과) → (통과, 못 넘은 까닭 목록). read --relax 가 쓰고,
    실행기 (run_gb_relax_ibb.sbatch 의 ok_out · grep -a) 와 같은 규칙인지는 test_run_gb_relax_ibb.sh 가 같은 가짜 출력으로 맞대 본다.
    relax: 'bfgs converged' · 최대 스텝 아님 · 'convergence NOT achieved' 없음 · 마지막 SCF 'convergence has been achieved' · JOB DONE.
    scf: 미수렴 없음 · 마지막 SCF 수렴 · JOB DONE. (중간 미수렴은 기본 scf_must_converge 면 그 자리에서 멈춰 '마지막' 과 같다 — 둘 다 센다)"""
    if r.get("status") == "없음":
        return False, ["출력 없음"]
    nbad = r["n_scf_not_converged"] > 0
    if calc in ("relax", "vc-relax"):
        bad = (("bfgs converged 없음", not r["bfgs_converged"]), ("최대 스텝에 닿음", r["max_steps"]),
               ("중간 SCF 미수렴", nbad and r["last_scf_converged"]), ("마지막 SCF 미수렴", not r["last_scf_converged"]),
               ("JOB DONE 없음", not r["job_done"]))
    else:
        bad = (("SCF 미수렴", nbad or not r["last_scf_converged"]), ("JOB DONE 없음", not r["job_done"]))
    why = [w for w, b in bad if b]
    return not why, why


def _jm2(e1, e0, A):
    """1 단계 판독과 같은 식 — (E1 − E0) [Ry] × Ry→eV / A × 16.0217663 = J/m²."""
    return (e1 - e0) * RY_EV / A * EV_A2_TO_J_M2


def read_relax(dirpath, want_d3=False):
    man = json.load(open(os.path.join(dirpath, "manifest.json"), encoding="utf-8"))
    if man.get("mode") != "relax":
        raise ValueError("이완 manifest 가 아니다 (prepare --relax 가 만든 폴더만)")
    A, c0, nat = man["area_A2"], man["c0_A"], man["nat"]
    G = man["gates"]
    by = {s["tag"]: s for s in man["states"]}
    gb = [s for s in man["states"] if s["state"] == "gb"][0]["tag"]
    op = [s for s in man["states"] if s["state"] == "open"][0]["tag"]
    res = {t: parse_relax_out(os.path.join(dirpath, t + ".out"), nat) for t in by}
    rep = {"report_schema": RELAX_READ_SCHEMA, "read_decision": RELAX_DECISION, "theta_card": man.get("theta_card"),
           "name": man["name"], "area_A2": A, "c0_A": c0, "card": man.get("card"), "card_key": man.get("card_key"),
           "structure": {k: man.get(k) for k in STRUCT_KEYS + ("source_path", "boundary", "gb_type", "gb_type_check", "reduction", "ps4")},
           "settings": man.get("settings"), "k": man.get("k"), "dipole_open": man.get("dipole_open"),
           "dem_input": {"quantities": ["W_sep_relax"], "note": "카드 개정 3 보고_꼴 — 요약 CSV 의 dem_input 'yes' = W_sep_relax 한 줄"},
           "definitions": {q: {"unit": u, "definition": dfn, "dem_input": di} for q, u, dfn, di, _ in RELAX_SUMMARY_ROWS},
           "states": {}, "gates": {}, "verdict": None}
    gates = rep["gates"]
    gates["inputs_sha256"] = _check_sums(dirpath)
    gates["R0_mem"] = _r0_state(dirpath, man)
    E = {}
    for t, s in by.items():
        r = res[t]
        keep = {k: v for k, v in r.items() if k != "final_positions"}
        keep.update({"state": s["state"], "delta_A": s["delta_A"], "calc": s["calc"], "dipfield": s["dipfield"]})
        rep["states"][t] = keep
        if r["status"] == "없음":
            continue
        if s["calc"] == "relax":
            ok1, why = r1_check(r, "relax")
            gates[f"R1_converged_{s['state']}"] = {"pass": ok1, "why": why,
                                                   "rule": "카드 R1 — 'bfgs converged' + 마지막 SCF 'convergence has been achieved' + JOB DONE "
                                                           "(최대 스텝 · 중간 미수렴도 실패 — 실행기 ok_out 과 같은 규칙)"}
            fe = r["E_final_line_Ry"]
            fe_ok = fe is not None and r["n_final_energy_lines"] == 1 and "E_last_Ry" in r and abs(fe - r["E_last_Ry"]) <= 1e-6
            gates[f"E_final_line_{s['state']}"] = {
                "pass": fe_ok if ok1 else None, "Final_minus_last_Ry": (fe - r["E_last_Ry"]) if fe is not None and "E_last_Ry" in r else None,
                "n_final_energy_lines": r["n_final_energy_lines"],
                "note": "도구 무결성 (카드 게이트 아님) — 'Final energy' 줄이 하나 · 그 값 = 마지막 '!' (1e-6 Ry) · 어기면 값을 내지 않는다 "
                        "(이어 붙이거나 잘린 출력)"}
            f2, c2 = r["Fmax_norm_last_eVA"], r["Fmax_comp_last_eVA"]
            ok2 = f2 is not None and f2 <= G["R2_force_eVA"]
            g2 = {"Fmax_norm_eVA": f2, "Fmax_comp_eVA": c2, "pass": ok2,
                  "definition": "마지막 힘 블록 · 원자마다 힘 벡터 크기의 최댓값 (1 단계 G1 과 같은 정의) · 성분 최댓값은 기록"}
            if not ok2 and c2 is not None and c2 <= G["R2_force_eVA"]:
                g2["note"] = "정의 갈림 — 크기는 문턱을 넘고 성분 (QE forc_conv_thr 의 뜻) 은 안 넘는다 · 카드 '최대 원자 힘 (forc_conv_thr)' · 1저자가 정한다"
            gates[f"R2_force_{s['state']}"] = g2
            if ok1 and ok2 and fe_ok:
                E[(t, "final")] = r["E_last_Ry"]
        elif r1_check(r, "scf")[0] and "E_last_Ry" in r:
            E[(t, "final")] = r["E_last_Ry"]
        if r["first_scf_converged"] and "E_first_Ry" in r:
            E[(t, "first")] = r["E_first_Ry"]
    for st in ("gb", "open"):
        if f"R1_converged_{st}" not in gates:
            gates[f"R1_converged_{st}"] = {"pass": False, "why": ["출력 없음"]}
    f0 = res[gb].get("Fmax_norm_first_eVA")
    g1 = "통과" if f0 is not None and f0 <= G["G1_force_flag_eVA"] else (
        "표지" if f0 is not None and f0 <= G["G1_force_stop_eVA"] else "멈춤")
    gates["G1_force_first_scf"] = {"Fmax_eVA": f0, "state": g1, "rule": "입계 상태 첫 SCF 의 힘 (1 단계 G1 문턱)"}
    wr = _jm2(E[(op, "first")], E[(gb, "first")], A) if (op, "first") in E and (gb, "first") in E else None
    wx = _jm2(E[(op, "final")], E[(gb, "final")], A) if (op, "final") in E and (gb, "final") in E else None
    rep["W_sep_rigid_J_m2"], rep["W_sep_relax_J_m2"] = wr, wx
    if wx is not None and wr is not None:
        gates["R3_sign"] = {"W_relax_minus_W_rigid_J_m2": wx - wr, "pass": wx > 0 and wx <= wr + G["R3_tol_J_m2"]}
    else:   # W^relax 가 없으면 R1 · R2 가 이미 걸렸다 (None) · W^relax 만 있고 끝점이 없으면 부호를 못 본 채 값을 낼 수 없다 (걸림)
        gates["R3_sign"] = {"pass": None if wx is None else False, "note": "W^relax 또는 끝점이 없다"}
    sz = res[gb].get("sigma_zz_kbar")
    if res[gb]["status"] == "없음":
        gates["R4_pressure"] = {"pass": None, "note": "입계 상태 출력 없음"}
        rep["R4_correction_J_m2"] = rep["W_sep_relax_R4_after_J_m2"] = None
    elif sz is None:
        gates["R4_pressure"] = {"pass": False, "note": "입계 상태 출력에 σ_zz 가 없다 (tstress)"}
        rep["R4_correction_J_m2"] = rep["W_sep_relax_R4_after_J_m2"] = None
    else:
        corr = (sz / 10.0) ** 2 * c0 / (2.0 * G["R4_B_GPa"]) * 0.1   # GPa² · Å / GPa = GPa·Å = 0.1 J/m²
        gates["R4_pressure"] = {"sigma_zz_GPa": sz / 10.0, "c_A": c0, "B_GPa": G["R4_B_GPa"], "correction_J_m2": corr,
                                "pass": corr <= G["R4_tol_J_m2"], "rule": "σ_zz² c / (2 B) · 넘으면 그 입계만 c 두 점 더 (이 도구 밖)"}
        rep["R4_correction_J_m2"] = corr
        rep["W_sep_relax_R4_after_J_m2"] = None if wx is None else wx + corr
    ro = res[op]
    if by[op]["dipfield"] and ro["status"] == "없음":
        gates["R5_dipole"] = {"pass": None, "note": "열린 상태 출력 없음"}
    elif by[op]["dipfield"]:
        if ro.get("efield_last_Ry") is None:
            gates["R5_dipole"] = {"pass": False, "note": "열린 상태 입력은 dipfield 인데 출력에 'electric field correction' 줄이 없다"}
        else:
            e5 = abs(ro["efield_last_Ry"]) * RY_EV / A * EV_A2_TO_J_M2
            gates["R5_dipole"] = {"efield_corr_last_J_m2": e5, "efield_corr_first_J_m2": abs(ro["efield_first_Ry"]) * RY_EV / A * EV_A2_TO_J_M2,
                                  "dipole_first": ro.get("dipole_first"), "dipole_last": ro.get("dipole_last"),
                                  "state": "표지" if e5 > G["R5_flag_J_m2"] else "기록"}
    else:
        gates["R5_dipole"] = {"state": "해당 없음 (열린 상태 dipfield 아님)"}
    ref = man.get("ref_wad_xie_J_m2")
    gates["setting_check"] = {"ref_wad_xie_J_m2": ref, "pass": None if (ref is None or wx is None) else abs(wx - ref) <= G["setting_tol_J_m2"],
                              "rule": "|W^relax − Xie W_ad| ≤ 0.10 J/m² · 넘으면 멈추고 설정을 본다 (판정 아님)"}
    ctl = man.get("control")
    if ctl:
        rows, okc = [], True
        for p in ctl["pairs"]:
            rp = os.path.join(_repo_root(), p["ref_out"])
            row = {"tag": p["tag"], "ref_tag": p["ref_tag"]}
            if not os.path.exists(rp) or _sha_file(rp) != p["ref_out_sha256"]:
                row["note"], okc = "기준 출력 없음 또는 sha256 불일치", False
            elif (p["tag"], "first") not in E:
                row["note"], okc = "첫 SCF 없음", False
            else:
                eref = parse_out(rp).get("E_Ry")
                row["dE_meV"] = (E[(p["tag"], "first")] - eref) * RY_EV * 1000.0
                okc = okc and abs(row["dE_meV"]) <= ctl["tol_meV_per_cell"]
            rows.append(row)
        gates["control_job"] = {"pairs": rows, "tol_meV_per_cell": ctl["tol_meV_per_cell"], "pass": okc}
    g2m = man.get("g2") or {}
    if g2m.get("source") == "강체 점":
        tg = g2m["tags"][-1]
        e8 = E.get((tg, "final"))
        if e8 is None or wr is None:
            gates["G2_plateau"] = {"pass": False, "note": f"{tg} 또는 끝점이 없다"}
        else:
            y8 = _jm2(e8, E[(gb, "first")], A)
            dpl = abs(wr - y8)
            gates["G2_plateau"] = {"diff_J_m2": dpl, "delta_A": by[tg]["delta_A"], "rigid_dipfield": g2m.get("dipfield"),
                                   "pass": dpl <= G["G2_plateau_abs_J_m2"] and dpl <= G["G2_plateau_rel"] * abs(wr)}
    elif g2m.get("source") == "1 단계 판독":
        gp = os.path.join(_repo_root(), g2m["path"])
        if not os.path.exists(gp) or _sha_file(gp) != g2m["sha256"]:
            gates["G2_plateau"] = {"pass": False, "note": "빌릴 판독 없음 또는 sha256 불일치"}
        else:
            gates["G2_plateau"] = {"pass": json.load(open(gp, encoding="utf-8"))["gates"]["G2_plateau"]["pass"], "label": g2m["label"]}
    else:
        gates["G2_plateau"] = {"pass": None, "note": g2m.get("note", "G2 정보 없음")}
    # 이완 전후 RMSD · 끝 구조 (load_structure 꼴) · D3 사후
    rep["rmsd"], rep["final_structures"], geoms = {}, {}, {}
    for t in (gb, op):
        if not os.path.exists(os.path.join(dirpath, t + ".in")):
            rep["rmsd"][t] = None   # 입력이 없으면 inputs_sha256 이 이미 걸렸다
            continue
        els, p0, cell = _input_geom(os.path.join(dirpath, t + ".in"))
        geoms[(t, "start")] = (els, p0, cell)
        fin = res[t].get("final_positions")
        if res[t]["status"] == "없음" or not fin or [e for e, _ in fin] != els:
            rep["rmsd"][t] = None
            continue
        p1 = [p for _, p in fin]
        mcell = [list(v) for v in cell]
        r_, mx = _rmsd(mcell, p0, p1)
        rep["rmsd"][t] = {"rmsd_A": r_, "max_A": mx}
        geoms[(t, "final")] = (els, p1, cell)
        to_f = _frac_inplane(mcell)
        rep["final_structures"][t] = {"lattice": {"matrix": cell},
                                      "sites": [{"species": [{"element": e, "occu": 1.0}], "abc": to_f(p)} for e, p in zip(els, p1)]}
    if want_d3:
        e3, note = d3_geoms(geoms)
        rep["d3_note"] = note
        if e3:
            have0 = (op, "start") in e3 and (gb, "start") in e3
            rep["W_sep_rigid_D3_J_m2"] = None if (wr is None or not have0) else wr + _jm2(e3[(op, "start")], e3[(gb, "start")], A)
            have = (op, "final") in e3 and (gb, "final") in e3
            rep["W_sep_relax_D3_J_m2"] = None if (wx is None or not have) else wx + _jm2(e3[(op, "final")], e3[(gb, "final")], A)
    stops = [k for k, v in gates.items() if v.get("pass") is False or v.get("state") == "멈춤"]
    unseen = [k for k, v in gates.items() if "pass" in v and v["pass"] is None]
    rep["unseen_gates"] = unseen   # 못 봄 (None) ≠ 통과 — 판정 줄에 이름으로 남긴다
    rep["verdict"] = ("게이트 통과" if not stops else "게이트 걸림: " + " · ".join(stops)) + (
        " (못 본 게이트: " + " · ".join(unseen) + ")" if unseen else "")
    return rep


RELAX_SUMMARY_ROWS = (  # (양 · 단위 · 정의 (ASCII) · DEM 입력 · 값 꺼내기) — 카드 개정 3 보고_꼴
    ("W_sep_relax", "J/m^2", "[E(open, relaxed) - E(boundary, relaxed)] / A, PBE (no vdW); a value only when R1 and R2 pass "
     "for both states", "yes", lambda r: r.get("W_sep_relax_J_m2")),
    ("W_sep_relax_R4_after", "J/m^2", "W_sep_relax + sigma_zz^2 c / (2 B) of the boundary state, B = 21.7 GPa (gate R4 reports "
     "before and after)", "no", lambda r: r.get("W_sep_relax_R4_after_J_m2")),
    ("R4_correction", "J/m^2", "sigma_zz^2 c / (2 B) of the relaxed boundary state (gate R4 passes if <= 0.01)", "no",
     lambda r: r.get("R4_correction_J_m2")),
    ("W_sep_rigid_endpoints", "J/m^2", "[E(open, first SCF) - E(boundary, first SCF)] / A at delta = 10 A; two rigid endpoints, "
     "no curve", "no", lambda r: r.get("W_sep_rigid_J_m2")),
    ("W_sep_relax_D3", "J/m^2", "W_sep_relax + [E_D3(open) - E_D3(boundary)] / A on the relaxed PBE geometries; D3(BJ) PBE "
     "two-body, post hoc, outside every gate", "no", lambda r: r.get("W_sep_relax_D3_J_m2")),
    ("W_sep_rigid_D3", "J/m^2", "W_sep_rigid_endpoints + D3(BJ) two-body difference on the same two start geometries; post hoc",
     "no", lambda r: r.get("W_sep_rigid_D3_J_m2")),
    ("R5_efield_correction", "J/m^2", "|electric field correction| of the relaxed open state / A (flag if > 0.005)", "no",
     lambda r: r.get("gates", {}).get("R5_dipole", {}).get("efield_corr_last_J_m2")),
    ("RMSD_boundary", "A", "RMS displacement of the boundary state, start to relaxed (in-plane minimum image)", "no",
     lambda r: (r.get("rmsd", {}).get("01_gb_relax") or {}).get("rmsd_A")),
    ("RMSD_open", "A", "RMS displacement of the open state, start to relaxed (in-plane minimum image)", "no",
     lambda r: (r.get("rmsd", {}).get("02_open_relax") or {}).get("rmsd_A")),
)


def write_relax_summary_csv(rep, path):
    """한 줄 한 양 CSV (SUMMARY_COLS · ASCII) — dem_input 'yes' 는 W_sep_relax 하나 · W 가 하나도 없으면 쓰지 않고 False."""
    if rep.get("W_sep_relax_J_m2") is None and rep.get("W_sep_rigid_J_m2") is None:
        return False
    with open(path, "w", encoding="ascii", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(SUMMARY_COLS)
        for q, u, dfn, di, get in RELAX_SUMMARY_ROWS:
            w.writerow([q, _cell(get(rep), "%.6g"), u, dfn, di])
    return True


# ── selftest ─────────────────────────────────────────────────────────────────
def _fake_out(e_ry, conv=True, done=True, force=0.001, ram="9.50 GB"):
    s = f"     Estimated max dynamical RAM per process >       {ram}\n"
    s += "     convergence has been achieved in  18 iterations\n" if conv else "     convergence NOT achieved after 300 iterations: stopping\n"
    s += f"!    total energy              =   {e_ry:.8f} Ry\n"
    s += f"     atom    1 type  1   force =     {force:.8f}    0.00000000    0.00000000\n"
    s += "     JOB DONE.\n" if done else ""
    return s


def selftest():
    import tempfile
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL", name)

    T = tempfile.mkdtemp()
    st = {"lattice": {"matrix": [[10.0, 0, 0], [0, 8.0, 0], [0, 0, 20.0]]},
          "sites": [{"species": [{"element": "Li", "occu": 1}], "abc": [0.1, 0.1, 0.05]},
                    {"species": [{"element": "S", "occu": 1}], "abc": [0.5, 0.5, 0.95]},
                    {"species": [{"element": "P", "occu": 1}], "abc": [0.3, 0.3, 0.5]},
                    {"species": [{"element": "Cl", "occu": 1}], "abc": [0.7, 0.2, 1.02]}]}
    src = os.path.join(T, "x.json")
    json.dump({"relaxed_structures": st}, open(src, "w"))
    man = prepare(src, "x", os.path.join(T, "run"), ref_wad=0.28)
    chk("점 수 15 + 탐침 2", len(man["points"]) == 17)
    chk("넓이 80", abs(man["area_A2"] - 80.0) < 1e-9)
    chk("k 주 2 3 1 · 탐침 3 4 1", man["points"][0]["k"] == [2, 3, 1] and man["points"][-1]["k"] == [3, 4, 1])
    t10 = open(os.path.join(T, "run", man["points"][14]["tag"] + ".in")).read()
    chk("δ 10 → c 30", "0.0000000000  0.0000000000  30.0000000000" in t10)
    chk("좌표는 그대로 (abc 1.02 → 0.02 로 접힘)", "Cl  7.0000000000  1.6000000000  0.4000000000" in t10)
    chk("local-TF", "mixing_mode  = 'local-TF'" in t10)
    chk("SHA256SUMS 17 줄", len(open(os.path.join(T, "run", "SHA256SUMS")).read().strip().split("\n")) == 17)
    # 음성: 기울어진 c · 부분 점유 · 모르는 원소
    for nm, mod in (("기울어진 c", lambda s: s["lattice"].update(matrix=[[10, 0, 0], [0, 8, 0], [1.0, 0, 20]])),
                    ("부분 점유", lambda s: s["sites"][0]["species"][0].update(occu=0.5)),
                    ("모르는 원소", lambda s: s["sites"][0]["species"][0].update(element="Na"))):
        s2 = json.loads(json.dumps(st))
        mod(s2)
        p2 = os.path.join(T, "bad.json")
        json.dump({"relaxed_structures": s2}, open(p2, "w"))
        try:
            prepare(p2, "bad", os.path.join(T, "bad"))
            chk("음성 " + nm + " 거부", False)
        except ValueError:
            chk("음성 " + nm + " 거부", True)
    # 판독: 가짜 UBER 곡선 (W 0.5 J/m² · l 0.8 Å) → 되찾는가
    W, l, A = 0.5, 0.8, 80.0
    run = os.path.join(T, "run")
    e0 = -1000.0
    for p in man["points"]:
        d = p["delta_A"]
        y = W * (1 - (1 + d / l) * math.exp(-d / l))
        e = e0 + y / EV_A2_TO_J_M2 * A / RY_EV + (0.0002 / EV_A2_TO_J_M2 * A / RY_EV if p["kind"] == "kprobe" and d > 0 else 0.0)
        open(os.path.join(run, p["tag"] + ".out"), "w").write(_fake_out(e))
    rep = read(run)
    chk("양성 판정 통과", rep["verdict"] == "게이트 통과")
    chk("W 되찾음", abs(rep["uber"]["W_J_m2"] - W) < 2e-3)
    chk("l 되찾음", abs(rep["uber"]["l_A"] - l) < 2e-3)
    chk("T_max = W/(e l) × 10", abs(rep["uber"]["T_max_GPa"] - W / (math.e * l) * 10) < 0.01)
    chk("고원 W_sep 강체", rep["W_sep_rigid_J_m2"] is not None and abs(rep["W_sep_rigid_J_m2"] - W * (1 - (1 + 12.5) * math.exp(-12.5))) < 1e-6)
    chk("k 탐침 통과", rep["gates"]["kprobe"]["pass"] is True)
    # 개정 2 판독 출력 — 점마다 ΔE_UBER · 잔차 · in_fit · RMSE · 구조 메타 · δ_c 두 정의 · CSV 둘
    pt = rep["points"]
    fm = {p["delta_A"]: p["in_fit"] for p in pt}
    chk("in_fit = δ ≤ 6 (6.0 포함 · 8 · 10 제외 · 13 점)", fm[6.0] is True and fm[8.0] is False and fm[10.0] is False
        and sum(fm.values()) == 13)
    chk("ΔE_UBER 채움 · 잔차 ≈ 0 (가짜 곡선 = UBER)", all(p["dE_uber_J_m2"] is not None for p in pt)
        and max(abs(p["resid_J_m2"]) for p in pt) < 1e-6)
    u = rep["uber"]
    chk("RMSE 맞춤 · 전체 ≈ 0 · G4 기록에 RMSE · 점 수", u["RMSE_fit_J_m2"] < 1e-6 and u["RMSE_all_J_m2"] < 1e-6
        and rep["gates"]["G4_uber"]["n_fit"] == 13 and rep["gates"]["G4_uber"]["RMSE_fit_J_m2"] == u["RMSE_fit_J_m2"])
    chk("δ_c99 = 6.638 l", abs(u["delta_c99_A"] - UBER_C99 * u["l_A"]) < 1e-9)
    chk("δ_c 선형 = T_max / K_n = l/e (δ_c99 와 다름)", abs(u["delta_c_lin_A"] - u["T_max_GPa"] / u["K_n_GPa_per_A"]) < 1e-9
        and abs(u["delta_c_lin_A"] - u["l_A"] / math.e) < 1e-9 and u["delta_c_lin_A"] < u["delta_c99_A"] / 10)
    s = rep["structure"]
    chk("구조 메타 = manifest (sha256 · 저장소 · 원자 수 · 조성 · 넓이 · c)",
        all(s.get(k) == man[k] for k in ("name", "source", "source_sha256", "source_repo", "nat", "composition", "area_A2",
                                          "c0_A", "open_interface")) and "missing" not in s and s["boundary"] == BOUNDARY_KIND)
    chk("계산 조건 · k 주/탐침", rep["settings"] == SETTINGS and rep["k"] == {"main": [2, 3, 1], "probe": [3, 4, 1]})
    pc, sc = os.path.join(T, "pts.csv"), os.path.join(T, "sum.csv")
    chk("점 CSV 씀", write_points_csv(rep, pc))
    rows = list(csv.reader(open(pc)))
    chk("점 CSV 머리 = 개정 2 순서 · 15 줄", rows[0] == ["delta_A", "dE_per_A_J_m2", "dE_uber_J_m2", "resid_J_m2", "in_fit",
                                                   "T_num_GPa", "T_uber_GPa"] and len(rows) == 16)
    chk("점 CSV in_fit 1/0 · UBER 칸 채움 · 양 끝 T_num 비움", [r[4] for r in rows[1:]] == ["1"] * 13 + ["0"] * 2
        and all(r[2] and r[3] and r[6] for r in rows[1:]) and rows[1][5] == "" and rows[-1][5] == "")
    chk("요약 CSV 씀", write_summary_csv(rep, sc))
    srows = list(csv.DictReader(open(sc)))
    sm = {r["quantity"]: r for r in srows}
    chk("요약 CSV 열 · 줄 = 정의표", list(srows[0].keys()) == list(SUMMARY_COLS)
        and [r["quantity"] for r in srows] == [q[0] for q in SUMMARY_ROWS])
    chk("요약 CSV dem_input yes 는 W_sep_rigid 하나", [r["quantity"] for r in srows if r["dem_input"] == "yes"] == ["W_sep_rigid"]
        and all(r["dem_input"] in ("yes", "no") for r in srows))
    chk("요약 W_sep_rigid = 판독값 · 하한 칸 비움", abs(float(sm["W_sep_rigid"]["value"]) - rep["W_sep_rigid_J_m2"]) < 1e-6
        and sm["W_sep_rigid_lower_bound"]["value"] == "")
    chk("요약 δ_c 두 줄 따로 · T_n,max · K_n 은 값 있고 no",
        abs(float(sm["delta_c99"]["value"]) - u["delta_c99_A"]) < 1e-4
        and abs(float(sm["delta_c_lin"]["value"]) - u["delta_c_lin_A"]) < 1e-4
        and sm["T_n_max_int"]["value"] != "" and sm["T_n_max_int"]["dem_input"] == "no" and sm["K_n_int"]["dem_input"] == "no")
    chk("JSON 정의표 = 요약 CSV 줄 · DEM 입력 W 하나", set(rep["definitions"]) == set(sm)
        and rep["dem_input"]["quantities"] == ["W_sep_rigid"] and set(rep["definitions_points_csv"]) == set(POINT_CSV_COLS))
    chk("JSON 직렬화 (NaN 없음)", bool(json.dumps(rep, ensure_ascii=False, allow_nan=False)))
    # D3 부 곡선 — 가짜 D3 에너지로 경로만 본다 (simple-dftd3 없이)
    real_d3 = globals()["d3_energies"]
    try:
        globals()["d3_energies"] = lambda dp, ps: ({p["tag"]: 0.0 for p in ps}, "가짜 D3 (0)")
        r3 = read(run, want_d3=True)
        chk("D3 0 → D3 UBER = PBE UBER · RMSE 둘", "state" not in r3["uber_d3"] and abs(r3["uber_d3"]["W_J_m2"] - W) < 2e-3
            and r3["uber_d3"]["RMSE_all_J_m2"] < 1e-6)
        spike = 0.5 / EV_A2_TO_J_M2 * A / RY_EV
        globals()["d3_energies"] = lambda dp, ps: ({p["tag"]: spike if p["delta_A"] == 1.0 else 0.0 for p in ps},
                                                   "가짜 D3 (δ 1 에 +0.5)")
        r3 = read(run, want_d3=True)
        chk("음성 D3 맞춤 R² < 0.99 → D3 UBER 비움 · PBE 판정 그대로", r3["uber_d3"].get("state", "").startswith("맞춤 실패")
            and "W_J_m2" not in r3["uber_d3"] and r3["verdict"] == "게이트 통과")
    finally:
        globals()["d3_energies"] = real_d3
    # D3 실제 호출 — simple-dftd3 가 있을 때만 (없으면 건너뛰고 셈에 안 넣는다). 가짜 D3 로는 못 잡는 길이다:
    # 12-08 판독 전 시험에서 리스트를 넘겨 dftd3 1.6.0 이 죽었다. 기준 = 같은 기하 (selftest 구조 · δ 0) 를 직접 불러
    # Bohr · Ha 로 셈한 값의 2 배 (Ry) · 열면 (δ 10) 분산 인력이 준다.
    try:
        import numpy as np
        from dftd3.interface import DispersionModel, RationalDampingParam
        have_d3 = True
    except Exception:  # noqa: BLE001
        have_d3 = False
        print("  ℹ D3 실제 호출 — simple-dftd3 없음 · 건너뜀 (셈에 안 넣음)")
    if have_d3:
        p0, p10 = man["points"][0], man["points"][14]
        try:
            d3r, _ = d3_energies(run, [p0, p10])
            err = None
        except Exception as e:  # noqa: BLE001
            d3r, err = None, f"{type(e).__name__}: {e}"
        chk(f"D3 실제 호출 — 두 점 다 유한 실수 ({err or 'ok'})", d3r is not None
            and all(isinstance(d3r.get(q["tag"]), float) and math.isfinite(d3r[q["tag"]]) for q in (p0, p10)))
        bo = 0.529177210903
        ref = DispersionModel(np.array([3, 16, 15, 17]), np.array([[1.0, 0.8, 1.0], [5.0, 4.0, 19.0], [3.0, 2.4, 10.0],
                                                                  [7.0, 1.6, 0.4]]) / bo,
                              np.array([[10.0, 0, 0], [0, 8.0, 0], [0, 0, 20.0]]) / bo, periodic=np.array([True, True, True]))
        e_ref = ref.get_dispersion(RationalDampingParam(method="pbe"), grad=False)["energy"] * 2.0
        chk("D3 실제 호출 — δ 0 = 같은 기하 직접 호출 (Bohr · Ha × 2 = Ry · 2 체 · method 이름이면 ATM 끔)", d3r is not None and abs(d3r[p0["tag"]] - e_ref) < 1e-10)
        chk("D3 실제 호출 — 열면 분산 인력이 준다 (E_D3(δ 10) > E_D3(δ 0))", d3r is not None and d3r[p10["tag"]] > d3r[p0["tag"]])
        try:
            r3d = read(run, want_d3=True)
            dd = r3d["d3_curve_J_m2"][-1] - r3d["points"][-1]["dE_per_A_J_m2"]
            want = (d3r[p10["tag"]] - d3r[p0["tag"]]) * RY_EV / A * EV_A2_TO_J_M2
        except Exception:  # noqa: BLE001
            dd = want = None
        chk("D3 실제 호출 — 부 곡선 = PBE + (E_D3(δ) − E_D3(0))/A · 열면 W 가 는다", dd is not None and want is not None
            and dd > 0 and abs(dd - want) < 1e-9)
    # 음성 1: 한 점 미수렴 → 곡선 없음
    tg = man["points"][5]["tag"]
    good = open(os.path.join(run, tg + ".out")).read()
    open(os.path.join(run, tg + ".out"), "w").write(good.replace("convergence has been achieved", "convergence NOT achieved"))
    rep = read(run)
    chk("음성 미수렴 → G3 걸림 · 곡선 없음", rep["gates"]["G3_converged"]["pass"] is False and not rep["points"])
    pc2 = os.path.join(T, "none.csv")
    chk("음성 곡선 없음 → CSV 둘 다 안 씀 · 구조 메타는 남음", not write_points_csv(rep, pc2) and not write_summary_csv(rep, pc2)
        and not os.path.exists(pc2) and rep["structure"]["source_sha256"] == man["source_sha256"])
    open(os.path.join(run, tg + ".out"), "w").write(good)
    # 음성 2: JOB DONE 없음
    open(os.path.join(run, tg + ".out"), "w").write(good.replace("JOB DONE", "JOB"))
    chk("음성 미완 → G3 걸림", read(run)["gates"]["G3_converged"]["pass"] is False)
    open(os.path.join(run, tg + ".out"), "w").write(good)
    # 음성 3: 고원 실패 (마지막 점을 0.02 J/m² 더 올림) → 하한으로만
    last = man["points"][14]["tag"]
    lg = open(os.path.join(run, last + ".out")).read()
    e_last = float(_E.findall(lg)[-1]) + 0.02 / EV_A2_TO_J_M2 * A / RY_EV
    open(os.path.join(run, last + ".out"), "w").write(_fake_out(e_last))
    rep = read(run)
    chk("음성 고원 실패 → G2 걸림 · 하한", rep["gates"]["G2_plateau"]["pass"] is False and rep["W_sep_rigid_J_m2"] is None
        and rep["W_sep_rigid_lower_bound_J_m2"] is not None)
    write_summary_csv(rep, sc)
    sm = {r["quantity"]: r for r in csv.DictReader(open(sc))}
    chk("음성 고원 실패 → 요약 W_sep_rigid 비움 · 하한 줄에만 값 · yes 는 W_sep_rigid 그대로",
        sm["W_sep_rigid"]["value"] == "" and sm["W_sep_rigid_lower_bound"]["value"] != ""
        and sm["W_sep_rigid"]["dem_input"] == "yes" and sm["W_sep_rigid_lower_bound"]["dem_input"] == "no")
    open(os.path.join(run, last + ".out"), "w").write(lg)
    # 음성 4: δ=0 잔류 힘 0.5 eV/Å → 멈춤
    t0 = man["points"][0]["tag"]
    g0 = open(os.path.join(run, t0 + ".out")).read()
    open(os.path.join(run, t0 + ".out"), "w").write(_fake_out(float(_E.findall(g0)[-1]), force=0.5 / RYBOHR_TO_EVA))
    rep = read(run)
    chk("음성 힘 0.5 → G1 멈춤", rep["gates"]["G1_force_delta0"]["state"] == "멈춤" and rep["verdict"] != "게이트 통과")
    open(os.path.join(run, t0 + ".out"), "w").write(g0)
    # 음성 5: 메모리 견적 30 GB → G0 걸림
    open(os.path.join(run, t0 + ".out"), "w").write(g0.replace("9.50 GB", "30.00 GB"))
    chk("음성 메모리 30 GB → G0 걸림", read(run)["gates"]["G0_mem"]["pass"] is False)
    open(os.path.join(run, t0 + ".out"), "w").write(g0)
    # 음성 6: W_sep 이 Xie 기준보다 0.1 낮음 → G5 걸림
    man2 = json.load(open(os.path.join(run, "manifest.json")))
    man2["ref_wad_xie_J_m2"] = 0.62
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    chk("음성 G5 (기준 0.62 > W 0.5 + 0.05)", read(run)["gates"]["G5_sanity"]["pass"] is False)
    man2["ref_wad_xie_J_m2"] = 0.28
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    # 음성 7: k 탐침이 0.05 J/m² 어긋남 → 걸림
    kt = man["points"][-1]["tag"]
    kg = open(os.path.join(run, kt + ".out")).read()
    open(os.path.join(run, kt + ".out"), "w").write(_fake_out(float(_E.findall(kg)[-1]) + 0.05 / EV_A2_TO_J_M2 * A / RY_EV))
    chk("음성 k 탐침 0.05 → 걸림", read(run)["gates"]["kprobe"]["pass"] is False)
    open(os.path.join(run, kt + ".out"), "w").write(kg)
    # 음성 8: 맞춤 구간 안 점 (δ 1) +0.01 J/m² → RMSE 맞춤이 오르고 그 점 잔차가 가장 크고 양수 (원자료 − UBER)
    t4 = man["points"][4]["tag"]
    g4o = open(os.path.join(run, t4 + ".out")).read()
    open(os.path.join(run, t4 + ".out"), "w").write(_fake_out(float(_E.findall(g4o)[-1]) + 0.01 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    g4p = rep["gates"]["G4_uber"]["pass"] is True
    pt = rep["points"]
    rr = [abs(p["resid_J_m2"]) for p in pt] if g4p else [0.0]
    chk("음성 δ 1 +0.01 → RMSE 맞춤 오름 · 그 점 잔차 최대 · 양수", g4p and rep["uber"]["RMSE_fit_J_m2"] > 1e-3
        and rr.index(max(rr)) == 4 and pt[4]["resid_J_m2"] > 0)
    fp = [(p["delta_A"], p["dE_per_A_J_m2"]) for p in pt if p["in_fit"]]
    chk("RMSE 맞춤 = 맞춤 점의 √(Σ잔차²/n)", g4p and abs(rep["uber"]["RMSE_fit_J_m2"] - rmse(
        [d for d, _ in fp], [y for _, y in fp], rep["uber"]["W_J_m2"], rep["uber"]["l_A"])) < 1e-12)
    open(os.path.join(run, t4 + ".out"), "w").write(g4o)
    # 음성 9: 맞춤 구간 밖 점 (δ 8) +0.003 J/m² → RMSE 맞춤은 그대로 · RMSE 전체만 오른다 (= 0.003/√15)
    t8 = man["points"][13]["tag"]
    g8o = open(os.path.join(run, t8 + ".out")).read()
    open(os.path.join(run, t8 + ".out"), "w").write(_fake_out(float(_E.findall(g8o)[-1]) + 0.003 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    chk("음성 δ 8 +0.003 → RMSE 맞춤 그대로 · 전체 = 0.003/√15", rep["verdict"] == "게이트 통과"
        and rep["uber"]["RMSE_fit_J_m2"] < 1e-6 and abs(rep["uber"]["RMSE_all_J_m2"] - 0.003 / math.sqrt(15)) < 1e-6)
    open(os.path.join(run, t8 + ".out"), "w").write(g8o)
    # 음성 10: δ 1 에 +0.5 J/m² (맞춤 실패) → G4 걸림 · UBER 칸 · 요약 UBER 줄 비움 · 원자료 · in_fit · W_sep 은 남음
    open(os.path.join(run, t4 + ".out"), "w").write(_fake_out(float(_E.findall(g4o)[-1]) + 0.5 / EV_A2_TO_J_M2 * A / RY_EV))
    rep = read(run)
    pt = rep["points"]
    chk("음성 맞춤 실패 → G4 걸림 · UBER 칸 비움 (dE_uber · resid · T_uber)", rep["gates"]["G4_uber"]["pass"] is False
        and "G4_uber" in rep["verdict"] and "state" in rep["uber"] and len(pt) == 15
        and all(p["dE_uber_J_m2"] is None and p["resid_J_m2"] is None and p["T_uber_GPa"] is None for p in pt)
        and sum(p["in_fit"] for p in pt) == 13 and rep["W_sep_rigid_J_m2"] is not None)
    write_points_csv(rep, pc)
    rows = list(csv.reader(open(pc)))
    chk("음성 맞춤 실패 → 점 CSV UBER 열 비움 · 원자료 열 채움",
        len(rows) == 16 and all(r[2] == "" and r[3] == "" and r[6] == "" and r[1] != "" for r in rows[1:]))
    write_summary_csv(rep, sc)
    sm = {r["quantity"]: r for r in csv.DictReader(open(sc))}
    chk("음성 맞춤 실패 → 요약 UBER 줄 비움 · W_sep_rigid 는 남음",
        all(sm[q]["value"] == "" for q in ("UBER_W", "UBER_l", "UBER_R2", "UBER_RMSE_fit", "UBER_RMSE_all", "T_n_max_int",
                                           "K_n_int", "K_n_int_MPa_per_nm", "delta_c99", "delta_c_lin"))
        and sm["W_sep_rigid"]["value"] != "")
    open(os.path.join(run, t4 + ".out"), "w").write(g4o)
    # 음성 11: manifest 에 저장소 키 없음 → 구조 메타 'missing' 에 이름 (못 찾음 ≠ 없음)
    man2 = json.load(open(os.path.join(run, "manifest.json")))
    keep = man2.pop("source_repo")
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    s = read(run)["structure"]
    chk("음성 manifest 저장소 키 없음 → missing 에 이름 · 값 None", s.get("missing") == ["source_repo"] and s["source_repo"] is None)
    man2["source_repo"] = keep
    json.dump(man2, open(os.path.join(run, "manifest.json"), "w"), ensure_ascii=False)
    chk("복원 뒤 다시 통과", read(run)["verdict"] == "게이트 통과")
    print(f"selftest {ok}/{ok + bad}")
    return bad == 0


# ── selftest (이완 길 · 개정 3) ──────────────────────────────────────────────────────
def _fake_relax_out(els, steps, final_pos=None, mid_pos=None, bfgs=True, maxstep=False, done=True, last_conv=True,
                    ram="18.66 GB", efield=None, dipole=None, final_e=None, stress=True, extra_tail=""):
    """가짜 QE 7.4 relax · scf 출력 — 줄 꼴은 QE 원천 그대로 (forces.f90 9035 · stress.f90 9000 · electrons.f90 9061 ·
    add_efield.f90 'Dipole' · bfgs_module 'bfgs converged' · 'Final energy' · output_tau (A3,3X,3F20.10)).
    steps = [(E_Ry, F, σ_zz kbar), …] — F = 원자 1 의 힘 (eV/Å): 수 하나면 x 성분 · 셋이면 벡터 (나머지 원자 0)."""
    out = ["", "     Program PWSCF v.7.4.1 starts on  8Dec2026 at 10: 0: 0 ", "",
           f"     Estimated max dynamical RAM per process >      {ram}", ""]
    n = len(steps)
    for i, (e, f, szz) in enumerate(steps):
        if efield is not None:
            dp = dipole[i] if dipole else 0.0
            out += ["", "     Adding external electric field", "", "     Computed dipole along edir(3) : ",
                    f"        Dipole       {dp:15.4f} Ry au, {dp * 2.541746:15.4f} Debye",
                    f"        Dipole field {dp * 0.01:15.4f} Ry au, ", "", "        Potential amp.        0.0001 Ry",
                    "        Total length         75.0000 bohr", ""]
        conv = last_conv or i < n - 1
        out += ["     convergence has been achieved in  14 iterations" if conv else
                "     convergence NOT achieved after 300 iterations: stopping", "",
                f"!    total energy              = {e:17.8f} Ry", "     estimated scf accuracy    <       0.00000001 Ry", ""]
        if efield is not None:
            out.append(f"     electric field correction = {efield[i]:17.8f} Ry")
        fv = (float(f), 0.0, 0.0) if isinstance(f, (int, float)) else tuple(float(x) for x in f)
        out += ["", "     Forces acting on atoms (cartesian axes, Ry/au):", ""]
        for j in range(len(els)):
            v = [x / RYBOHR_TO_EVA for x in fv] if j == 0 else [0.0, 0.0, 0.0]
            out.append(f"     atom {j + 1:4d} type {1:2d}   force = {v[0]:14.8f}{v[1]:14.8f}{v[2]:14.8f}")
        out += ["", f"     Total force = {math.sqrt(sum(x * x for x in fv)) / RYBOHR_TO_EVA:12.6f}     Total SCF correction = "
                    f"{0.000001:12.6f}", ""]
        if stress:
            out += ["", "     Computing stress (Cartesian axis) and pressure", "",
                    f"          total   stress  (Ry/bohr**3)                   (kbar)     P={(szz - 2.0) / 3:12.2f}",
                    f"{-0.0000068:13.8f}{0.0:13.8f}{0.0:13.8f}    {-1.0:12.2f}{0.0:12.2f}{0.0:12.2f}",
                    f"{0.0:13.8f}{-0.0000068:13.8f}{0.0:13.8f}    {0.0:12.2f}{-1.0:12.2f}{0.0:12.2f}",
                    f"{0.0:13.8f}{0.0:13.8f}{szz / 147105.08:13.8f}    {0.0:12.2f}{0.0:12.2f}{szz:12.2f}", ""]
        if mid_pos is not None and i < n - 1:
            out += ["     BFGS Geometry Optimization", "", f"     number of scf cycles    = {i + 1:3d}",
                    f"     number of bfgs steps    = {i:3d}", "", "ATOMIC_POSITIONS (angstrom)"]
            out += [f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for el, p in zip(els, mid_pos)]
            out.append("")
    if bfgs:
        fe = steps[-1][0] if final_e is None else final_e
        out += ["", f"     bfgs converged in {n:3d} scf cycles and {n - 1:3d} bfgs steps",
                "     (criteria: energy <  1.0E-05 Ry, force <  1.0E-03Ry/Bohr)", "", "     End of BFGS Geometry Optimization", "",
                f"     Final energy             = {fe:18.10f} Ry", "", "Begin final coordinates", "", "ATOMIC_POSITIONS (angstrom)"]
        out += [f"{el:3s}   {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}" for el, p in zip(els, final_pos)]
        out += ["End final coordinates", ""]
    if maxstep:
        out += ["", "     The maximum number of steps has been reached.", "", "     End of BFGS Geometry Optimization", ""]
    out += [extra_tail, "     Writing all to output data dir ./tmp/", ""]
    if done:
        out.append("     JOB DONE.")
    return "\n".join(out) + "\n"


def selftest_relax():
    """이완 길 (개정 3) — prepare --relax · read --relax 양성 + 음성. 시험 폴더를 '저장소' 로 놓는다 (_repo_root 를 바꿨다 되돌린다)."""
    import shutil
    import tempfile
    from collections import Counter
    ok = bad = 0

    def chk(name, cond):
        nonlocal ok, bad
        if cond:
            ok += 1
        else:
            bad += 1
            print("FAIL (이완)", name)

    def raises(fn):
        try:
            fn()
        except ValueError as e:
            return str(e)
        return None

    def jdump(path, obj):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False)

    def struct(cart, lat):
        to_f = _frac_inplane(lat)
        return {"relaxed_structures": {"lattice": {"matrix": lat},
                                       "sites": [{"species": [{"element": el, "occu": 1}], "abc": to_f(r)} for el, r in cart]}}

    def put(d, tag, txt):
        open(os.path.join(d, tag + ".out"), "w").write(txt)

    def rd(path):
        return open(path).read()

    T = tempfile.mkdtemp()
    T_out = tempfile.mkdtemp()   # '저장소' 밖
    real_root, real_wi, real_d3g = globals()["_repo_root"], globals()["write_input"], globals()["d3_geoms"]
    globals()["_repo_root"] = lambda: T
    try:
        # ── 시험 구조: 10 × 8 × 30 Å · PS₄ 하나 (P–S 2.05 Å) · Li 둘 (z 2 · 27) · Cl 하나 → 열린 셀 40 Å · 진공 [27, 42] ──
        lat = [[10.0, 0.0, 0.0], [0.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        tet = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))

        def ps4(p):
            return [("P", list(p))] + [("S", [p[q] + 1.1836 * t[q] for q in range(3)]) for t in tet]
        cart0 = [("Li", [1.0, 1.0, 2.0]), ("Li", [6.0, 6.0, 27.0])] + ps4((5.0, 4.0, 15.0)) + [("Cl", [8.0, 6.0, 20.0])]
        src = os.path.join(T, "syn.json")
        jdump(src, struct(cart0, lat))
        # 1 단계 꼴 강체 폴더 (대조 잡 기준 · 같은 식 대조) — UBER W 0.40 · l 0.8 가짜 곡선
        rig = os.path.join(T, "rig")
        rman = prepare(src, "syn", rig)
        A, Wu, lu, e0 = 80.0, 0.40, 0.8, -1000.0
        KJ = A / (EV_A2_TO_J_M2 * RY_EV)   # Ry per (J/m²)
        for p in rman["points"]:
            open(os.path.join(rig, p["tag"] + ".out"), "w").write(_fake_out(e0 + uber_curve(p["delta_A"], Wu, lu) * KJ,
                                                                             force=0.08 / RYBOHR_TO_EVA))
        w10 = uber_curve(10.0, Wu, lu)
        rr = read(rig)
        bdir = os.path.join(T, "b")
        os.makedirs(bdir)
        g2ok, g2no = os.path.join(bdir, "read_ok.json"), os.path.join(bdir, "read_no.json")
        jdump(g2ok, {"gates": {"G2_plateau": {"pass": True}}})
        jdump(g2no, {"gates": {"G2_plateau": {"pass": False}}})
        rx = os.path.join(T, "rx")
        man = prepare_relax(src, "syn", rx, "시험 구조", "시험 입계", ref_wad=0.28, control_ref=rig, g2_borrow=g2ok, gb_type="시험")
        st_ = man["states"]
        chk("상태 둘 (입계 relax · 열린 relax) · dipfield 는 열린 상태만", [s["tag"] for s in st_] == ["01_gb_relax", "02_open_relax"]
            and [s["calc"] for s in st_] == ["relax", "relax"] and [s["dipfield"] for s in st_] == [False, True]
            and [s["delta_A"] for s in st_] == [0.0, 10.0])
        chk("넓이 · c0 · k = 1 단계 prepare 와 같다 (2 3 1)", man["area_A2"] == rman["area_A2"] and man["c0_A"] == rman["c0_A"]
            and man["k"] == rman["points"][0]["k"] == [2, 3, 1])
        tg, to = rd(os.path.join(rx, "01_gb_relax.in")), rd(os.path.join(rx, "02_open_relax.in"))

        def namelists(txt):
            cur, d = None, {}
            for ln in txt.split("\n"):
                if ln.startswith("&"):
                    cur = ln[1:]
                    d[cur] = []
                elif ln == "/":
                    cur = None
                elif cur:
                    d[cur].append(ln.split("=")[0].strip())
            return d
        ng, no = namelists(tg), namelists(to)
        chk("입계 입력 — relax · tstress · forc_conv_thr · etot_conv_thr (&CONTROL) · &IONS bfgs · dipfield · nstep 없음",
            "    calculation = 'relax'" in tg and {"tstress", "forc_conv_thr", "etot_conv_thr", "tprnfor"} <= set(ng["CONTROL"])
            and ng.get("IONS") == ["ion_dynamics"] and "    ion_dynamics = 'bfgs'" in tg and "dipfield" not in tg
            and "tefield" not in tg and "nstep" not in tg and "    forc_conv_thr = 1.0d-3" in tg and "    etot_conv_thr = 1.0d-5" in tg)
        chk("열린 입력 — tefield · dipfield 는 &CONTROL · edir 3 · eamp 0 · emaxpos · eopreg 는 &SYSTEM",
            {"tefield", "dipfield"} <= set(no["CONTROL"]) and {"edir", "eamp", "emaxpos", "eopreg"} <= set(no["SYSTEM"])
            and "    edir        = 3" in to and "    eamp        = 0.0d0" in to and ng["SYSTEM"] == [x for x in no["SYSTEM"]
                                                                                           if x not in ("edir", "eamp", "emaxpos", "eopreg")])
        chk("forc_conv_thr 1.0d-3 Ry/Bohr = 0.0257 eV/Å ≤ R2 0.026 (카드 '(forc_conv_thr)')",
            1e-3 * RYBOHR_TO_EVA <= RELAX_GATES["R2_force_eVA"] < 1.02e-3 * RYBOHR_TO_EVA)

        def dip_gap(txt):   # 입력 파일에서 다시 잰다 (dip_region 을 안 쓴다)
            cell = [list(map(float, ln.split())) for ln in txt.split("CELL_PARAMETERS angstrom\n")[1].split("\n")[:3]]
            c = cell[2][2]
            body = txt.split("ATOMIC_POSITIONS angstrom\n")[1].split("K_POINTS")[0].strip().split("\n")
            zs = [float(ln.split()[3]) for ln in body]
            ep = float(re.search(r"emaxpos\s+=\s+([\d.]+)", txt).group(1))
            eo = float(re.search(r"eopreg\s+=\s+([\d.]+)", txt).group(1))
            lo, hi = ep * c, (ep + eo) * c

            def gap(z):
                return min(0.0 if lo <= x <= hi else min(abs(x - lo), abs(x - hi)) for x in (z - c, z, z + c))
            return min(gap(z) for z in zs), lo, hi, c
        gmin, lo, hi, c_open = dip_gap(to)
        chk("열린 입력 쌍극자 구간 [34, 35] Å = 진공 가운데 · 핵에서 ≥ 4 Å (입력에서 다시 잼) · c = c0 + 10",
            gmin >= 4.0 - 1e-3 and abs(c_open - 40.0) < 1e-9 and abs(lo - 34.0) < 1e-3 and abs(hi - 35.0) < 1e-3)

        def ldiff(txt, ref):
            a_, b_ = Counter(txt.split("\n")), Counter(ref.split("\n"))
            return a_ - b_, b_ - a_
        rg0, rg10 = rd(os.path.join(rig, "01_d00p00.in")), rd(os.path.join(rig, "15_d10p00.in"))
        relax_add = {"    calculation = 'relax'", "    tstress     = .true.", "    forc_conv_thr = 1.0d-3", "    etot_conv_thr = 1.0d-5",
                     "&IONS", "    ion_dynamics = 'bfgs'", "/"}
        plus, minus = ldiff(tg, rg0)
        chk("입계 입력 = 1 단계 δ 0 입력 + 이완 줄만 (줄 집합 차 · strip_to_rigid 와 따로)",
            set(plus) == relax_add | {"    prefix      = '01_gb_relax'", "    outdir      = './tmp_01_gb_relax'"}
            and all(v == 1 for v in plus.values())
            and set(minus) == {"    calculation = 'scf'", "    prefix      = '01_d00p00'", "    outdir      = './tmp_01_d00p00'"})
        plus, minus = ldiff(to, rg10)
        chk("열린 입력 = 1 단계 δ 10 입력 + 이완 줄 + 쌍극자 줄만 (그 밖 바이트까지 같다)",
            set(plus) == relax_add | {"    prefix      = '02_open_relax'", "    outdir      = './tmp_02_open_relax'", "    tefield     = .true.",
                                      "    dipfield    = .true.", "    edir        = 3", "    eamp        = 0.0d0",
                                      "    emaxpos     = 0.85000", "    eopreg      = 0.02500"}
            and all(v == 1 for v in plus.values())
            and set(minus) == {"    calculation = 'scf'", "    prefix      = '15_d10p00'", "    outdir      = './tmp_15_d10p00'"})
        chk("strip_to_rigid (입계 · 열린) = 1 단계 입력 (순서까지)", strip_to_rigid(tg) == strip_to_rigid(rg0)
            and strip_to_rigid(to) == strip_to_rigid(rg10))
        sums = {f: h for h, f in (ln.split("  ", 1) for ln in rd(os.path.join(rx, "SHA256SUMS")).strip().split("\n"))}
        chk("SHA256SUMS = 입력 둘 · manifest · R0.txt (다 맞음)", set(sums) == {"01_gb_relax.in", "02_open_relax.in", "manifest.json", "R0.txt"}
            and all(_sha_file(os.path.join(rx, f)) == h for f, h in sums.items()))
        r0t = rd(os.path.join(rx, "R0.txt"))
        chk("R0.txt — 장 1 · 2 만 어림 (27.4 · 23,922 MiB × (N/156)²) · 3 · 4 none · N · 문턱 23",
            dict(re.findall(r"^NGPU=(\d) PER_CARD_GB=(\S+)", r0t, re.M)) == {
                "1": f"{27.4 * (8 / 156) ** 2:.2f}", "2": f"{23922 / 1024 * (8 / 156) ** 2:.2f}", "3": "none", "4": "none"}
            and "\nN=8\n" in r0t and "\nLIMIT_GB=23\n" in r0t and man["r0"]["per_card_GB"]["3"] is None)
        ctl = man["control"]
        chk("대조 잡 기준 = 1 단계 δ 0 · δ 10 주 점 (저장소 상대 경로 · sha256)",
            [(p["tag"], p["ref_tag"]) for p in ctl["pairs"]] == [("01_gb_relax", "01_d00p00"), ("02_open_relax", "15_d10p00")]
            and ctl["pairs"][0]["ref_out"] == os.path.join("rig", "01_d00p00.out")
            and ctl["pairs"][1]["ref_out_sha256"] == _sha_file(os.path.join(rig, "15_d10p00.out")))
        chk("G2 = 빌린 1 단계 판독 (저장소 상대 경로 · sha256 · 표지)", man["g2"]["source"] == "1 단계 판독"
            and man["g2"]["path"] == os.path.join("b", "read_ok.json") and "고원" in man["g2"]["label"]
            and man["source_path"] == "syn.json" and man["gb_type"] == "시험")
        # 강체 δ 8 점 (open_rule · none) · nstep
        r8 = os.path.join(T, "r8")
        m8 = prepare_relax(src, "syn", r8, "시험", "시험", rigid_deltas=(8.0,), rigid_dipfield="open_rule", nstep=200)
        t8, rg8 = rd(os.path.join(r8, "03_rigid_d08p00.in")), rd(os.path.join(rig, "14_d08p00.in"))
        chk("강체 δ 8 점 (scf · open_rule) = 1 단계 δ 8 입력 + 쌍극자 줄만 · G2 = 강체 점",
            [s["tag"] for s in m8["states"]] == ["01_gb_relax", "02_open_relax", "03_rigid_d08p00"] and m8["states"][2]["calc"] == "scf"
            and "    calculation = 'scf'" in t8 and "tstress" not in t8 and "&IONS" not in t8 and "    dipfield    = .true." in t8
            and strip_to_rigid(t8) == strip_to_rigid(rg8) and m8["g2"]["source"] == "강체 점" and m8["g2"]["dipfield"] == "open_rule")
        chk("nstep 200 → relax 입력 &CONTROL 한 줄 · scf 점엔 없음 · manifest", "    nstep       = 200" in rd(os.path.join(r8, "01_gb_relax.in"))
            and "nstep" in namelists(rd(os.path.join(r8, "01_gb_relax.in")))["CONTROL"] and m8["settings"]["nstep"] == 200 and "nstep" not in t8)
        rn = os.path.join(T, "rn")
        mn = prepare_relax(src, "syn", rn, "시험", "시험", rigid_deltas=(8.0,), rigid_dipfield="none")
        tn = rd(os.path.join(rn, "03_rigid_d08p00.in"))
        chk("강체 δ 8 · dipfield none → 1 단계 δ 8 입력과 prefix · outdir 밖 같다", "dipfield" not in tn
            and strip_to_rigid(tn) == strip_to_rigid(rg8) and mn["states"][2]["dipfield"] is False)
        # 음성 prepare — 거부 · 폴더 안 씀
        shutil.copytree(rig, os.path.join(T_out, "rig"))

        def prep_neg(nm, **kw):
            out = os.path.join(T, "neg_" + nm)
            msg = raises(lambda: prepare_relax(kw.pop("src", src), "x", out, kw.pop("repo", "시험"), kw.pop("bnd", "시험"), **kw))
            return msg, os.path.exists(out)
        for nm, kw, want in (("출처 없음", {"repo": ""}, "--source_repo"),
                             ("강체 점 + dipfield 안 정함", {"rigid_deltas": (8.0,)}, "--rigid_dipfield"),
                             ("강체 점 δ 10 (0 < δ < 10 만)", {"rigid_deltas": (10.0,), "rigid_dipfield": "none"}, "사이만"),
                             ("모르는 --reduce", {"reduce": "c2"}, "--reduce"),
                             ("대조 기준이 저장소 밖", {"control_ref": os.path.join(T_out, "rig")}, "저장소 밖"),
                             ("빌릴 G2 가 저장소 밖", {"g2_borrow": os.path.join(T_out, "rig", "manifest.json")}, "저장소 밖")):
            msg, made = prep_neg(nm.replace(" ", "_"), **kw)
            chk(f"음성 prepare {nm} → 거부 · 폴더 안 씀", msg is not None and want in msg and not made)

        def prep_cart(nm, cart, lat_=lat, **kw):
            p = os.path.join(T, nm + ".json")
            jdump(p, struct(cart, lat_))
            return prep_neg(nm, src=p, **kw)
        msg, made = prep_cart("cross", [("Li", [1.0, 1.0, 5.0]), ("Li", [6.0, 6.0, 27.0])] + ps4((5.0, 4.0, 0.8))
                              + [("Cl", [8.0, 6.0, 20.0])])
        chk("음성 P–S 결합이 여는 면 (셀 경계) 을 가로지름 → 거부", msg is not None and "가로지르는" in msg and not made)
        msg, made = prep_cart("three", cart0[:6] + cart0[7:])
        chk("음성 S 셋인 P → 거부", msg is not None and "넷이 아닌" in msg and not made)
        thin = [("Li", [1.0, 1.0, 0.1]), ("Li", [6.0, 6.0, 29.8])] + ps4((5.0, 4.0, 15.0)) + [("Cl", [8.0, 6.0, 20.0])]
        msg, made = prep_cart("thin", thin, rigid_deltas=(8.0,), rigid_dipfield="open_rule")
        chk("음성 δ 8 쌍극자 구간이 핵까지 3.65 Å (< 4) → 거부 · 같은 구조 열린 δ 10 만이면 통과",
            msg is not None and "쌍극자 구간" in msg and not made and prep_cart("thin_ok", thin)[0] is None)
        chk("음성 dip_region — 진공 < 폭 (구간 안에 핵)", raises(lambda: dip_region([0.0, 9.6], 10.0)) is not None)
        chk("음성 dip_region — 핵이 셀 밖 (z ≥ c)", raises(lambda: dip_region([0.0, 10.0], 10.0)) is not None)
        dz = dip_region([2.0, 27.0], 40.0)
        chk("dip_region 양성 — 분율 0.85 · 0.025 · 양쪽 7 Å", dz["emaxpos"] == 0.85 and dz["eopreg"] == 0.025
            and dz["clearance_A"] == {"to_top_atom": 7.0, "to_bottom_image": 7.0} and dz["region_A"] == [34.0, 35.0])
        globals()["write_input"] = lambda *a_: real_wi(*a_).replace("    degauss     = 0.01", "    degauss     = 0.02")
        try:
            msg = raises(lambda: write_relax_input("x", lat, cart0, 0.0, [2, 3, 1]))
        finally:
            globals()["write_input"] = real_wi
        chk("음성 write_input 꼴이 바뀜 (끼울 자리 없음) → 거부", msg is not None and "끼울 자리" in msg)
        # ── 축소 (111 꼴): 기울어진 셀 a = (16, 0) · b = (14, 8) 에 a/2 이동 대칭 → (8, 0) · (−2, 8) = b − 2 a₁ ──
        mf = [[16.0, 0.0, 0.0], [14.0, 8.0, 0.0], [0.0, 0.0, 30.0]]
        motif = [("Li", [1.0, 2.0, 2.0]), ("Li", [5.0, 6.0, 27.0])] + ps4((3.0, 4.0, 15.0)) + [("Cl", [6.0, 2.0, 20.0])]
        full = motif + [(el, [r[0] + 8.0, r[1], r[2]]) for el, r in motif]
        to_full = _frac_inplane(mf)
        sites_full = [(el, [f % 1.0 for f in to_full(r)[:2]] + [r[2] / 30.0]) for el, r in full]
        m2, new, info = reduce_by_translation(mf, sites_full, REDUCE_T["a2"])
        chk("축소 a/2 — 16 → 8 원자 · 최악 0 · 기저 (8, 0) · (−2, 8) · 넓이 반", len(new) == 8 and info["worst_A"] < 1e-6
            and info["nat_source"] == 16 and len(info["pairs_0based"]) == 8
            and all(abs(x - y) < 1e-9 for u, v in zip(m2[:2], ([8.0, 0.0, 0.0], [-2.0, 8.0, 0.0])) for x, y in zip(u, v))
            and abs(_norm(_cross(m2[0], m2[1])) - 64.0) < 1e-9)

        def worst_match(s1, s2, m):
            to_f = _frac_inplane(m)
            w = 0.0
            for el, r in s1:
                fr = to_f(r)
                w = max(w, min(_min_image([to_f(r2)[q] - fr[q] for q in range(3)], m)[0] for el2, r2 in s2 if el2 == el))
            return w
        cn = [(el, [f[0] * m2[0][q] + f[1] * m2[1][q] + f[2] * m2[2][q] for q in range(3)]) for el, f in new]
        unf = cn + [(el, [r[0] + 8.0, r[1], r[2]]) for el, r in cn]
        chk("축소 → 되펼치면 (+ a₁ 영상) 원 구조 (양쪽 대응 1e-6 Å 안)", worst_match(unf, full, mf) < 1e-6 and worst_match(full, unf, mf) < 1e-6)
        s2 = [(el, list(f)) for el, f in sites_full]
        s2[0][1][0] += 0.02 / 16.0
        _, _, info2 = reduce_by_translation(mf, s2, REDUCE_T["a2"])
        chk("축소 — 원자 0 을 0.02 Å 밀면 통과 (최악 0.02 · 짝 평균으로 0.01 씩)", abs(info2["worst_A"] - 0.02) < 1e-4
            and abs(info2["max_move_A"] - 0.01) < 1e-4)
        s3 = [(el, list(f)) for el, f in sites_full]
        s3[0][1][0] += 0.1 / 16.0
        msg = raises(lambda: reduce_by_translation(mf, s3, REDUCE_T["a2"]))
        chk("음성 축소 — 원자 0 을 0.1 Å 밀면 거부 (최악 원자를 이름으로)", msg is not None and "최악 원자 0 (Li)" in msg)
        for nm, t_ in (("b/2 (대칭 아님)", REDUCE_T["b2"]), ("(a+b)/2", REDUCE_T["ab2"]), ("a/4 (반 이동 아님)", (0.25, 0.0, 0.0))):
            chk(f"음성 축소 — 이동 {nm} 거부", raises(lambda: reduce_by_translation(mf, sites_full, t_)) is not None)
        chk("음성 축소 — 원자 하나 뺌 (홀수) 거부 (짝 찾기 전에 · 홀수라고)", "홀수" in (raises(lambda: reduce_by_translation(mf, sites_full[1:], REDUCE_T["a2"])) or ""))
        for t_, nm in (((0.25, 0.0, 0.0), "a/4"), ((0.5, 0.0, 0.5), "c 성분 +½"), ((0.5, 0.0, -0.5), "c 성분 −½")):
            chk(f"음성 축소 — 이동 {nm} 은 반 이동이 아니다 (짝 찾기 전에 거부)", "반 이동만" in (raises(lambda: reduce_by_translation(mf, sites_full, t_)) or ""))
        _, new_m, _ = reduce_by_translation(mf, sites_full, (-0.5, 0.0, 0.0))
        chk("축소 — −a/2 이동 = a/2 이동 (같은 반 이동 · 같은 자리)", len(new_m) == len(new) and all(
            e1 == e2 and all(abs((x1 - x2 + 0.5) % 1.0 - 0.5) < 1e-9 for x1, x2 in zip(f1, f2)) for (e1, f1), (e2, f2) in zip(new_m, new)))
        mq = [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 20.0]]
        q4 = [("Li", [x, 0.0, 0.5]) for x in (0.13, 0.85, 0.76, 0.26)]
        chk("음성 축소 — 두 원자가 같은 짝 (문턱을 10 Å 로 넓혀도) → 1:1 아님 거부", "1:1" in (raises(lambda: reduce_by_translation(mq, q4, REDUCE_T["a2"], 10.0)) or ""))
        qf = [("Li", [0.0, 0.0, 0.5]), ("Li", [0.5, 0.0, 0.5]), ("Cl", [0.25, 0.0, 0.5]), ("S", [0.75, 0.0, 0.5])]
        chk("음성 축소 — 짝이 자기 자신 (원소마다 하나 · 문턱을 넓혀도) → 거부", "자기 자신" in (raises(lambda: reduce_by_translation(mq, qf, REDUCE_T["a2"], 10.0)) or ""))
        sb = [("Li", [f % 1.0 for f in to_full([1.0, 2.0, 0.0])[:2]] + [0.01 / 30.0]),
              ("Li", [f % 1.0 for f in to_full([9.0, 2.0, 0.0])[:2]] + [29.99 / 30.0])]
        msg = raises(lambda: reduce_by_translation(mf, sb, REDUCE_T["a2"]))
        chk("음성 축소 — 짝이 셀 경계 양쪽 (z 0.01 · 29.99 Å) 거부", msg is not None and "갈렸다" in msg)
        srcf = os.path.join(T, "full.json")
        jdump(srcf, struct(full, mf))
        mr = prepare_relax(srcf, "full", os.path.join(T, "rred"), "시험", "시험", reduce="a2")
        chk("prepare --reduce a2 — 8 원자 · 넓이 64 · k 3 3 1 · 축소 기록 (짝 · 최악 · 기저)", mr["nat"] == 8
            and abs(mr["area_A2"] - 64.0) < 1e-6 and mr["k"] == [3, 3, 1] and len(mr["reduction"]["pairs_0based"]) == 8
            and mr["reduction"]["worst_A"] < 1e-6 and mr["reduction"]["basis_vectors_A"] == [[8.0, 0.0, 0.0], [-2.0, 8.0, 0.0]])
        # ── 판독: 가짜 relax 출력 ──
        els, p0g, _ = _input_geom(os.path.join(rx, "01_gb_relax.in"))
        _, p0o, _ = _input_geom(os.path.join(rx, "02_open_relax.in"))
        pfg = [list(p) for p in p0g]
        pfg[0][0] += 0.05
        pfo = [list(p) for p in p0o]
        pfo[1][2] += 0.10
        Eg0, Eo0 = e0, e0 + w10 * KJ          # 첫 SCF = 1 단계 δ 0 · δ 10 (대조 잡 0 meV)
        Egf = e0 - 0.002
        Eof = Egf + 0.35 * KJ                 # W^relax 0.35
        gb_steps = [(Eg0, 0.08, 5.0), (e0 - 0.0015, 0.03, 2.0), (Egf, 0.01, -1.0)]
        op_steps = [(Eo0, 0.05, 0.3), (Eo0 - 0.01, 0.02, 0.2), (Eof, 0.012, 0.1)]
        ef, dp = [-2.0e-5, -1.5e-5, -1.0e-5], [-0.0030, -0.0025, -0.0020]

        def good_gb(steps=None, **kw):
            a_ = dict(final_pos=pfg, mid_pos=p0g)
            a_.update(kw)
            return _fake_relax_out(els, steps or gb_steps, **a_)

        def good_op(steps=None, **kw):
            a_ = dict(final_pos=pfo, mid_pos=p0o, efield=ef, dipole=dp)
            a_.update(kw)
            return _fake_relax_out(els, steps or op_steps, **a_)
        gb_good, op_good = good_gb(), good_op()
        put(rx, "01_gb_relax", gb_good)
        put(rx, "02_open_relax", op_good)
        open(os.path.join(rx, R0_GATE_FILE), "w").write("NGPU=3 PER_CARD_GB=0.06 BASIS=시험\n")
        open(os.path.join(rx, "gpumem.csv"), "w").write("0, 12000\n1, 12100\nNVIDIA-SMI 오류 줄\n0, 16000\n1, 15000\n")
        open(os.path.join(rx, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 끝 01_gb_relax\n"
                                                       "[t] 시작 02_open_relax (gpumem 줄 3)\n[t] 끝 02_open_relax\n")
        rep = read_relax(rx)
        G_ = rep["gates"]
        chk("양성 이완 판독 — 게이트 통과 · 못 본 게이트 없음", rep["verdict"] == "게이트 통과" and rep["unseen_gates"] == [])
        chk("W_sep^relax = (E 열린 끝 − E 입계 끝)/A · W_sep^rigid = 첫 SCF 차/A", abs(rep["W_sep_relax_J_m2"] - 0.35) < 1e-6
            and abs(rep["W_sep_rigid_J_m2"] - w10) < 1e-6)
        chk("W_sep^rigid (이완 첫 SCF) = 1 단계 read 의 W(δ 10) (같은 넓이 · 같은 식 · 1e-12)", rr["W_sep_rigid_J_m2"] is not None
            and abs(rep["W_sep_rigid_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12)
        corr = 0.1 ** 2 * 30.0 / (2 * 21.7) * 0.1
        chk("R4 — 마지막 σ_zz (−1 kbar · 첫 블록 5 아님) · σ² c / (2 B) · 뒤 = W + 보정", G_["R4_pressure"]["pass"] is True
            and abs(G_["R4_pressure"]["sigma_zz_GPa"] + 0.1) < 1e-12 and abs(rep["R4_correction_J_m2"] - corr) < 1e-12
            and abs(rep["W_sep_relax_R4_after_J_m2"] - (rep["W_sep_relax_J_m2"] + corr)) < 1e-12)
        e5 = 1.0e-5 * RY_EV / A * EV_A2_TO_J_M2
        chk("R5 — 마지막 보정 에너지 / A · 쌍극자 처음 · 끝 · '기록' (표지 아님)", abs(G_["R5_dipole"]["efield_corr_last_J_m2"] - e5) < 1e-12
            and G_["R5_dipole"]["state"] == "기록" and G_["R5_dipole"]["dipole_last"]["Ry_au"] == -0.002
            and G_["R5_dipole"]["dipole_first"]["Ry_au"] == -0.003)
        chk("R5 — 쌍극자 Debye (처음 · 끝) · 첫 보정 에너지 / A (절대값)", abs(G_["R5_dipole"]["dipole_last"]["Debye"] + 0.0051) < 1e-12
            and abs(G_["R5_dipole"]["dipole_first"]["Debye"] + 0.0076) < 1e-12
            and abs(G_["R5_dipole"]["efield_corr_first_J_m2"] - 2.0e-5 * RY_EV / A * EV_A2_TO_J_M2) < 1e-12)
        chk("무결성 — Final energy − 마지막 ! 를 적는다 (양성 ≈ 0 · '!' 는 소수 8 자리 · Final 은 10 자리라 반올림 차만)",
            abs(G_["E_final_line_gb"]["Final_minus_last_Ry"]) < 1e-8 and abs(G_["E_final_line_open"]["Final_minus_last_Ry"]) < 1e-8)
        chk("R1 · R2 · 무결성 · R3 · 설정 점검 · 대조 잡 0 meV · G2 빌림 · 입력 sha · G1 통과 (0.08)",
            all(G_[k]["pass"] is True for k in ("R1_converged_gb", "R1_converged_open", "R2_force_gb", "R2_force_open", "E_final_line_gb",
                                                "E_final_line_open", "R3_sign", "setting_check", "control_job", "G2_plateau", "inputs_sha256"))
            and all(abs(p["dE_meV"]) < 1e-6 for p in G_["control_job"]["pairs"]) and G_["G1_force_first_scf"]["state"] == "통과"
            and abs(G_["G1_force_first_scf"]["Fmax_eVA"] - 0.08) < 1e-6)
        chk("R2 — 마지막 힘 블록 (중간 0.03 · 끝 0.01)", abs(G_["R2_force_gb"]["Fmax_norm_eVA"] - 0.01) < 1e-6
            and abs(G_["R2_force_open"]["Fmax_norm_eVA"] - 0.012) < 1e-6)
        r0g = G_["R0_mem"]
        chk("R0 — 실행기 기록 (3 장 · 0.06) · gpumem 원래 줄 번호로 상태마다 최대 (못 읽는 줄 건너뜀)", r0g["pass"] is True
            and r0g["ngpu"] == 3 and abs(r0g["gpumem"]["per_state_GiB"]["01_gb_relax"] - 12100 / 1024) < 1e-9
            and abs(r0g["gpumem"]["per_state_GiB"]["02_open_relax"] - 16000 / 1024) < 1e-9 and r0g["gpumem"]["n_samples"] == 4)
        rm = rep["rmsd"]
        chk("RMSD — 끝 좌표 (중간 좌표 아님) · 입계 √(0.05²/8) · 열린 √(0.1²/8)",
            abs(rm["01_gb_relax"]["rmsd_A"] - math.sqrt(0.05 ** 2 / 8)) < 1e-6 and abs(rm["01_gb_relax"]["max_A"] - 0.05) < 1e-6
            and abs(rm["02_open_relax"]["rmsd_A"] - math.sqrt(0.1 ** 2 / 8)) < 1e-6)
        fs = os.path.join(T, "fin.json")
        jdump(fs, {"relaxed_structures": rep["final_structures"]["01_gb_relax"]})
        mfin, sfin = load_structure(fs)
        _, _, cfin = geometry(mfin, sfin)
        chk("끝 구조 = load_structure 꼴 (다시 읽으면 끝 좌표)", max(_norm([x - y for x, y in zip(r, p)]) for (_, r), p in zip(cfin, pfg)) < 1e-6)
        sc = os.path.join(T, "sum.csv")
        chk("요약 CSV 씀", write_relax_summary_csv(rep, sc))
        srows = list(csv.DictReader(open(sc)))
        smap = {r["quantity"]: r for r in srows}
        chk("요약 CSV 열 · 줄 = 정의표 · dem_input yes 는 W_sep_relax 하나", list(srows[0].keys()) == list(SUMMARY_COLS)
            and [r["quantity"] for r in srows] == [q[0] for q in RELAX_SUMMARY_ROWS]
            and [r["quantity"] for r in srows if r["dem_input"] == "yes"] == ["W_sep_relax"])
        chk("요약 값 — W_sep_relax · 끝점 · RMSD 채움 · D3 칸 비움 (--d3 없음)", abs(float(smap["W_sep_relax"]["value"]) - 0.35) < 1e-5
            and abs(float(smap["W_sep_rigid_endpoints"]["value"]) - w10) < 1e-5 and smap["W_sep_relax_D3"]["value"] == ""
            and smap["RMSD_boundary"]["value"] != "" and smap["RMSD_open"]["value"] != "")
        chk("JSON 직렬화 (NaN 없음) · 정의표 = 요약 줄 · DEM 입력 W_sep_relax 하나", bool(json.dumps(rep, ensure_ascii=False, allow_nan=False))
            and set(rep["definitions"]) == set(smap) and rep["dem_input"]["quantities"] == ["W_sep_relax"])
        # CLI — read --relax 가 이완 판독을 부른다 (강체 read 로 새지 않는다) · JSON · 요약 CSV 를 쓴다 · --csv (점 CSV) 는 거부
        import contextlib
        import io
        jp, cp_ = os.path.join(T, "cli.json"), os.path.join(T, "cli.csv")
        argv0 = sys.argv
        try:
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--json", jp, "--summary_csv", cp_]
            with contextlib.redirect_stdout(io.StringIO()) as so:
                main()
            cj = json.load(open(jp, encoding="utf-8"))
            chk("CLI read --relax — 이완 판독 (schema · 판정 · W 같음) · JSON · 요약 CSV 를 쓴다", cj.get("report_schema") == RELAX_READ_SCHEMA
                and cj["verdict"] == rep["verdict"] and cj["W_sep_relax_J_m2"] == rep["W_sep_relax_J_m2"] and '"verdict"' in so.getvalue()
                and [r_["quantity"] for r_ in csv.DictReader(open(cp_))] == [r_["quantity"] for r_ in srows])
            sys.argv = ["gb_rigid_separation.py", "read", "--relax", "--dir", rx, "--csv", os.path.join(T, "cli_pts.csv")]
            code = 0
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    main()
                except SystemExit as e_:
                    code = e_.code
            chk("CLI read --relax --csv → 거부 (점 CSV 는 강체 곡선에만)", code == 2 and not os.path.exists(os.path.join(T, "cli_pts.csv")))
        finally:
            sys.argv = argv0
        # 강체 같은 가짜 (1 스텝 · 좌표 그대로) — 이완 판독 = 1 단계 판독
        rl = os.path.join(T, "rl")
        shutil.copytree(rx, rl)
        put(rl, "01_gb_relax", _fake_relax_out(els, [(Eg0, 0.001, -1.0)], final_pos=p0g))
        put(rl, "02_open_relax", _fake_relax_out(els, [(Eo0, 0.001, 0.0)], final_pos=p0o, efield=[-1e-5], dipole=[-0.002]))
        rlr = read_relax(rl)
        chk("강체 같은 가짜 — W^relax = W^rigid = 1 단계 read W(δ 10) (1e-12) · RMSD 0 · 설정 점검만 걸림 (W 0.40 ↔ Xie 0.28)",
            abs(rlr["W_sep_relax_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12 and abs(rlr["W_sep_rigid_J_m2"] - rr["W_sep_rigid_J_m2"]) < 1e-12
            and rlr["rmsd"]["01_gb_relax"]["rmsd_A"] < 1e-9 and rlr["verdict"] == "게이트 걸림: setting_check")
        # D3 — 가짜 함수로 길만 (끝 기하 ↔ 첫 기하 · 부호)
        try:
            globals()["d3_geoms"] = lambda g: ({k: 0.0 for k in g}, "가짜 D3 (0)")
            r3 = read_relax(rx, want_d3=True)
            chk("D3 0 → D3 칸 = PBE 칸 (이완 · 끝점) · 판정 그대로", abs(r3["W_sep_relax_D3_J_m2"] - r3["W_sep_relax_J_m2"]) < 1e-12
                and abs(r3["W_sep_rigid_D3_J_m2"] - r3["W_sep_rigid_J_m2"]) < 1e-12 and r3["verdict"] == rep["verdict"])
            x = 0.01 * KJ
            for key, d_rel, d_rig, nm in ((("02_open_relax", "final"), 0.01, 0.0, "열린 끝 → 이완 D3 만 +0.01"),
                                          (("02_open_relax", "start"), 0.0, 0.01, "열린 첫 → 끝점 D3 만 +0.01"),
                                          (("01_gb_relax", "final"), -0.01, 0.0, "입계 끝 → 이완 D3 −0.01 (부호)"),
                                          (("01_gb_relax", "start"), 0.0, -0.01, "입계 첫 → 끝점 D3 −0.01")):
                globals()["d3_geoms"] = lambda g, key=key: ({k: (x if k == key else 0.0) for k in g}, "가짜 D3")
                r3 = read_relax(rx, want_d3=True)
                chk(f"D3 기하 고르기 — {nm}", abs(r3["W_sep_relax_D3_J_m2"] - (r3["W_sep_relax_J_m2"] + d_rel)) < 1e-9
                    and abs(r3["W_sep_rigid_D3_J_m2"] - (r3["W_sep_rigid_J_m2"] + d_rig)) < 1e-9)
            for drop, nm in ((("02_open_relax", "final"), "열린 끝 기하 없음 → 이완 D3 비움 · 끝점 D3 는 남음"),
                             (("02_open_relax", "start"), "열린 첫 기하 없음 → 끝점 D3 비움 · 이완 D3 는 남음"),
                             (("01_gb_relax", "final"), "입계 끝 기하 없음 → 이완 D3 비움 · 끝점 D3 는 남음")):
                globals()["d3_geoms"] = lambda g, drop=drop: ({k: 0.0 for k in g if k != drop}, "가짜 D3 (기하 하나 빠짐)")
                r3 = read_relax(rx, want_d3=True)
                chk(f"D3 — {nm}", (r3["W_sep_relax_D3_J_m2"] is None) == (drop[1] == "final")
                    and (r3["W_sep_rigid_D3_J_m2"] is None) == (drop[1] == "start"))
        finally:
            globals()["d3_geoms"] = real_d3g
        try:
            import numpy  # noqa: F401
            from dftd3.interface import DispersionModel  # noqa: F401
            have_d3 = True
        except Exception:  # noqa: BLE001
            have_d3 = False
            print("  ℹ D3 실제 호출 (이완) — simple-dftd3 없음 · 건너뜀 (셈에 안 넣음)")
        if have_d3:
            e3g, _ = d3_geoms({("01_gb_relax", "start"): _input_geom(os.path.join(rx, "01_gb_relax.in")),
                               ("02_open_relax", "start"): _input_geom(os.path.join(rx, "02_open_relax.in"))})
            e3r, _ = d3_energies(rig, [rman["points"][0], rman["points"][14]])
            chk("D3 실제 — 이완 첫 기하 = 1 단계 δ 0 · δ 10 (d3_geoms = d3_energies · 1e-12)",
                abs(e3g[("01_gb_relax", "start")] - e3r["01_d00p00"]) < 1e-12 and abs(e3g[("02_open_relax", "start")] - e3r["15_d10p00"]) < 1e-12)
            r3, r3s = read_relax(rx, want_d3=True), read(rig, want_d3=True)
            chk("D3 실제 — 끝점 D3 = 1 단계 D3 부 곡선 δ 10 · 이완 D3 유한", abs(r3["W_sep_rigid_D3_J_m2"] - r3s["d3_curve_J_m2"][-1]) < 1e-9
                and math.isfinite(r3["W_sep_relax_D3_J_m2"]))

        # ── 음성 판독 (출력 하나를 바꿔 읽고 되돌린다) ──
        def with_out(tag, txt, d=rx):
            put(d, tag, txt)
            try:
                return read_relax(d)
            finally:
                put(d, tag, gb_good if tag == "01_gb_relax" else op_good)
        r = with_out("01_gb_relax", good_gb(bfgs=False))
        g = r["gates"]
        chk("음성 bfgs converged 없음 → R1 걸림 · W^relax 비움 · 끝점 W 남음 · R3 · 무결성 못 봄", g["R1_converged_gb"]["pass"] is False
            and g["R1_converged_gb"]["why"] == ["bfgs converged 없음"] and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is not None
            and g["R3_sign"]["pass"] is None and g["E_final_line_gb"]["pass"] is None and "R1_converged_gb" in r["verdict"]
            and "R3_sign" in r["unseen_gates"])
        r = with_out("01_gb_relax", good_gb(bfgs=False, maxstep=True))
        chk("음성 최대 스텝 → R1 걸림 (이유 둘)", r["gates"]["R1_converged_gb"]["pass"] is False and r["W_sep_relax_J_m2"] is None
            and r["gates"]["R1_converged_gb"]["why"] == ["bfgs converged 없음", "최대 스텝에 닿음"])
        r = with_out("01_gb_relax", good_gb(maxstep=True))
        chk("음성 'bfgs converged' 와 최대 스텝이 같이 (이어 붙인 출력) → R1 걸림 (예전 식은 통과시켰다)",
            r["gates"]["R1_converged_gb"]["pass"] is False and r["gates"]["R1_converged_gb"]["why"] == ["최대 스텝에 닿음"]
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb().replace("convergence has been achieved in  14 iterations",
                                                      "convergence NOT achieved after 300 iterations: stopping", 1))
        chk("음성 중간 SCF 미수렴 · 마지막은 수렴 (scf_must_converge 끈 꼴) → R1 걸림 · 실행기 ok_out 과 같다 · 첫 SCF 미수렴이라 끝점 W 도 비움",
            r["gates"]["R1_converged_gb"]["why"] == ["중간 SCF 미수렴"] and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is None)
        r_ok = read_relax(rx)
        head, tail = gb_good.rsplit("\n\n     Total force =", 1)
        contrib = "".join(f"\n     atom {j + 1:4d} type {1:2d}   force = {0.5:14.8f}{0.0:14.8f}{0.0:14.8f}" for j in range(len(els)))
        r = with_out("01_gb_relax", head + "\n\n     The non-local contrib.  to forces" + contrib + "\n\n     Total force =" + tail)
        chk("성분 기여 줄 (verbosity high) 은 힘 블록에 안 든다 — 마지막 블록 = 합힘 줄만",
            r["states"]["01_gb_relax"]["Fmax_norm_last_eVA"] == r_ok["states"]["01_gb_relax"]["Fmax_norm_last_eVA"]
            and r["states"]["01_gb_relax"]["n_force_blocks"] == r_ok["states"]["01_gb_relax"]["n_force_blocks"])
        lines = gb_good.split("\n")
        last_row = max(i for i, ln in enumerate(lines) if ln.startswith(f"     atom {len(els):4d} type"))
        r = with_out("01_gb_relax", "\n".join(lines[:last_row] + lines[last_row + 1:]))
        chk("음성 원자 줄이 nat 보다 적은 힘 블록 (Total force 는 있음) → 그 블록을 안 쓴다 (앞 블록이 마지막)",
            r["states"]["01_gb_relax"]["n_force_blocks"] == r_ok["states"]["01_gb_relax"]["n_force_blocks"] - 1
            and abs(r["states"]["01_gb_relax"]["Fmax_norm_last_eVA"] - 0.03) < 1e-6)
        r = with_out("01_gb_relax", gb_good.replace("Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\n",
                                                    "Begin final coordinates\n\nATOMIC_POSITIONS (angstrom)\n\n", 1))
        chk("끝 좌표 머리 뒤 빈 줄 → 그대로 읽는다 (RMSD 같음)", r["rmsd"]["01_gb_relax"] == r_ok["rmsd"]["01_gb_relax"]
            and r["rmsd"]["01_gb_relax"] is not None)
        def pr_txt(txt):
            put(T_out, "r1", txt)
            return parse_relax_out(os.path.join(T_out, "r1.out"))
        chk("_rel — 이름이 저장소 경로로 시작하는 옆 폴더는 밖 (이름만 · need 면 거부)",
            _rel(T + "x" + os.sep + "y.json") == "y.json" and raises(lambda: _rel(T + "x" + os.sep + "y.json", True)) is not None)
        d_w = dip_region([12.0, 30.0], 40.0)
        chk("dip_region — 진공이 셀 경계 (z = c) 를 넘는 꼴: emaxpos 는 감아 적고 구간 · 거리는 펼친 좌표로",
            d_w["emaxpos"] == round(0.5 / 40.0, 5) and d_w["region_A"] == [40.5, 41.5]
            and d_w["clearance_A"] == {"to_top_atom": 10.5, "to_bottom_image": 10.5})
        chk("음성 dip_region — 핵 z < 0 (셀 밖 · 진공은 넉넉해도)", "밖" in (raises(lambda: dip_region([-1.0, 5.0], 40.0)) or ""))
        chk("음성 _frac_inplane — 면내 기저가 겹치면 (a ∥ b) 거부", raises(lambda: _frac_inplane([[1.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.0, 0.0, 10.0]])) is not None)
        chk("_frac_inplane — 왼손 면내 기저 (b_y < 0) 도 읽는다", [round(x, 12) for x in _frac_inplane([[10.0, 0.0, 0.0], [0.0, -10.0, 0.0], [0.0, 0.0, 20.0]])([5.0, -5.0, 10.0])] == [0.5, 0.5, 0.5])
        mq0 = [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 20.0]]
        chk("음성 ps_bonds_check — P 가 없다", "P 가 없다" in (raises(lambda: ps_bonds_check(mq0, [("Li", [1.0, 1.0, 1.0]), ("S", [2.0, 2.0, 2.0])])) or ""))
        chk("r1_check scf — 수렴 줄이 없음 (미수렴 0 개 · 마지막 수렴 아님) → SCF 미수렴", r1_check(
            {"status": "있음", "n_scf_not_converged": 0, "last_scf_converged": False, "job_done": True}, "scf") == (False, ["SCF 미수렴"]))
        r_g = pr_txt(gb_good)
        chk("판독 — P · σ_zz 는 마지막 stress 블록 (P −1.00 · 첫 블록 +1.00 아님) · 견적 18.66 GB", r_g["P_kbar"] == -1.0 and r_g["sigma_zz_kbar"] == -1.0
            and r_g["ram_GB"] == 18.66)
        chk("판독 — 견적 MB → GB (÷ 1024)", pr_txt(_fake_relax_out(els, gb_steps, final_pos=pfg, ram="1234.00 MB"))["ram_GB"] == 1234.0 / 1024.0)
        hd_, tl_ = gb_good.rsplit("total   stress", 1)
        tl_l = tl_.split("\n")
        tl_l[2] = " ".join(tl_l[2].split()[:5])
        r_s = pr_txt(hd_ + "total   stress" + "\n".join(tl_l))
        chk("음성 판독 — 마지막 stress 둘째 줄이 5 칸 → σ_zz · P 없음 (셋째 줄이 멀쩡해도)", r_s["sigma_zz_kbar"] is None and r_s["P_kbar"] is None)
        r_t = pr_txt(gb_good[:gb_good.index("End final coordinates")])
        chk("음성 판독 — 끝 좌표 블록이 잘림 (Begin 만 · End 없음) → 끝 좌표 없음", r_t["final_positions"] is None)
        r_n = pr_txt(_fake_relax_out(els, [(Eg0, (-0.05, 0.0, 0.0), 1.0)], final_pos=pfg))
        chk("판독 — 힘 성분 최대는 절대값 (−0.05 → 0.05) · 크기도 0.05", abs(r_n["Fmax_comp_last_eVA"] - 0.05) < 1e-6
            and abs(r_n["Fmax_norm_last_eVA"] - 0.05) < 1e-6)
        gd_ = os.path.join(T, "gpm")
        os.makedirs(gd_)
        open(os.path.join(gd_, "gpumem.csv"), "w").write("0, 12000\n0, 11000\n0, 14000\n0, 13000\n0, 9000\n")
        open(os.path.join(gd_, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 시작 01_gb_relax (gpumem 줄 2)\n"
                                                        "[t] 시작 02_open_relax (gpumem 줄 4)\n")
        gpk = _gpumem_peaks(gd_, ["01_gb_relax", "02_open_relax"])["per_state_GiB"]
        chk("gpumem — 같은 상태를 다시 시작 (이어 돌리기) → 두 구간의 최대 (뒤 구간이 더 커도)", abs(gpk["01_gb_relax"] - 14000 / 1024) < 1e-12
            and abs(gpk["02_open_relax"] - 9000 / 1024) < 1e-12)
        open(os.path.join(gd_, "chain.log"), "w").write("[t] 시작 01_gb_relax (gpumem 줄 0)\n[t] 시작 01_gb_relax (gpumem 줄 5)\n")
        gpk = _gpumem_peaks(gd_, ["01_gb_relax", "02_open_relax"])["per_state_GiB"]
        chk("gpumem — 다시 시작한 구간에 표본이 없으면 앞 구간 최대를 남긴다", abs(gpk["01_gb_relax"] - 14000 / 1024) < 1e-12)
        chk("r1_check — 출력 없음 · scf 꼴 (미수렴 · JOB DONE 없음 · 양성)",
            r1_check({"status": "없음"}) == (False, ["출력 없음"])
            and r1_check(pr_txt(good_gb(bfgs=False, last_conv=False, done=False)), "scf") == (False, ["SCF 미수렴", "JOB DONE 없음"])
            and r1_check(pr_txt(good_gb(bfgs=False)), "scf") == (True, [])
            and r1_check(pr_txt(good_gb()), "vc-relax") == (True, [])
            and r1_check(pr_txt(good_gb(bfgs=False)), "vc-relax") == (False, ["bfgs converged 없음"]))
        r = with_out("01_gb_relax", good_gb(done=False))
        chk("음성 JOB DONE 없음 → R1 걸림 · W^relax 비움", r["gates"]["R1_converged_gb"]["why"] == ["JOB DONE 없음"]
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(last_conv=False))
        chk("음성 마지막 SCF 미수렴 → R1 걸림 · 첫 SCF 는 수렴이라 끝점 W 남음", r["gates"]["R1_converged_gb"]["why"] == ["마지막 SCF 미수렴"]
            and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is not None)
        r = with_out("01_gb_relax", good_gb(final_e=Egf + 1e-4))
        chk("음성 Final energy ≠ 마지막 ! (1e-4 Ry) → 무결성 걸림 · W^relax 비움 · R1 은 통과", r["gates"]["E_final_line_gb"]["pass"] is False
            and r["gates"]["R1_converged_gb"]["pass"] is True and r["W_sep_relax_J_m2"] is None and "E_final_line_gb" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf + 0.001, 0.01, -1.0)]) + gb_good)
        chk("음성 다 끝난 출력 둘을 이어 붙임 (앞 판 끝 E 가 다름 · R1 은 통과 · 마지막 ! = 마지막 Final) → 'Final energy' 줄 둘 · 무결성 걸림 · W^relax 비움",
            r["gates"]["R1_converged_gb"]["pass"] is True and r["gates"]["E_final_line_gb"]["pass"] is False
            and r["gates"]["E_final_line_gb"]["n_final_energy_lines"] == 2 and abs(r["gates"]["E_final_line_gb"]["Final_minus_last_Ry"]) < 1e-8
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(final_e=Egf - 5e-6))
        chk("음성 Final energy 가 마지막 ! 보다 5e-6 Ry 아래 → 무결성 걸림 (문턱 1e-6 · 차의 부호 무관)", r["gates"]["E_final_line_gb"]["pass"] is False
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.03, -1.0)]))
        chk("음성 입계 끝 힘 0.03 eV/Å → R2 걸림 · W^relax 비움", r["gates"]["R2_force_gb"]["pass"] is False
            and "note" not in r["gates"]["R2_force_gb"] and r["W_sep_relax_J_m2"] is None and "R2_force_gb" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, (0.02, 0.02, 0.0), -1.0)]))
        chk("음성 힘 (0.02, 0.02, 0) — 크기 0.028 > 0.026 · 성분 0.02 → R2 걸림 + '정의 갈림'", r["gates"]["R2_force_gb"]["pass"] is False
            and "정의 갈림" in r["gates"]["R2_force_gb"].get("note", "") and abs(r["gates"]["R2_force_gb"]["Fmax_comp_eVA"] - 0.02) < 1e-6
            and abs(r["gates"]["R2_force_gb"]["Fmax_norm_eVA"] - 0.02 * math.sqrt(2)) < 1e-6)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.025, -1.0)]))
        chk("R2 경계 — 끝 힘 0.025 → 통과", r["gates"]["R2_force_gb"]["pass"] is True and r["verdict"] == "게이트 통과")
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Eof, 0.03, 0.1)]))
        chk("음성 열린 상태 끝 힘 0.03 → R2_force_open 걸림 · W^relax 비움", r["gates"]["R2_force_open"]["pass"] is False
            and r["W_sep_relax_J_m2"] is None)
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf - 0.01, 0.012, 0.1)]))
        chk("음성 W^relax ≤ 0 → R3 걸림 (값은 남고 판정 줄에)", r["gates"]["R3_sign"]["pass"] is False and r["W_sep_relax_J_m2"] < 0
            and "R3_sign" in r["verdict"])
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf + 0.42 * KJ, 0.012, 0.1)]))
        chk("음성 W^relax 0.42 > W^rigid + 0.01 → R3 걸림", r["gates"]["R3_sign"]["pass"] is False
            and abs(r["gates"]["R3_sign"]["W_relax_minus_W_rigid_J_m2"] - (0.42 - w10)) < 1e-6)
        r = with_out("02_open_relax", good_op(steps=op_steps[:-1] + [(Egf + (w10 + 0.009) * KJ, 0.012, 0.1)]))
        chk("R3 경계 — W^relax = W^rigid + 0.009 → 통과", r["gates"]["R3_sign"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.01, 20.0)]))
        c4 = 2.0 ** 2 * 30.0 / (2 * 21.7) * 0.1
        chk("음성 σ_zz 20 kbar → R4 걸림 · 보정 전 · 후 둘 다", r["gates"]["R4_pressure"]["pass"] is False
            and abs(r["R4_correction_J_m2"] - c4) < 1e-9 and abs(r["W_sep_relax_R4_after_J_m2"] - (r["W_sep_relax_J_m2"] + c4)) < 1e-9
            and "R4_pressure" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=gb_steps[:-1] + [(Egf, 0.01, 3.7)]))
        chk("R4 경계 — σ_zz 3.7 kbar (보정 0.0095) → 통과", r["gates"]["R4_pressure"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(stress=False))
        chk("음성 입계 출력에 σ 없음 (tstress 빠짐) → R4 걸림", r["gates"]["R4_pressure"]["pass"] is False and r["R4_correction_J_m2"] is None)
        r = with_out("02_open_relax", good_op(efield=[-2e-5, -1.5e-5, -0.002]))
        chk("R5 보정 0.0054 > 0.005 J/m² → 표지 (멈춤 아님 · 판정 그대로)", r["gates"]["R5_dipole"]["state"] == "표지"
            and r["verdict"] == "게이트 통과")
        r = with_out("02_open_relax", good_op(efield=None))
        chk("음성 dipfield 입력인데 'electric field correction' 줄 없음 → R5 걸림", r["gates"]["R5_dipole"]["pass"] is False
            and "R5_dipole" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0, 0.5, 5.0)] + gb_steps[1:]))
        chk("음성 입계 첫 SCF 힘 0.5 → G1 멈춤 · 판정 걸림", r["gates"]["G1_force_first_scf"]["state"] == "멈춤"
            and "G1_force_first_scf" in r["verdict"])
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0, 0.2, 5.0)] + gb_steps[1:]))
        chk("입계 첫 SCF 힘 0.2 → G1 표지 (멈춤 아님)", r["gates"]["G1_force_first_scf"]["state"] == "표지" and r["verdict"] == "게이트 통과")
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 + 0.003 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("음성 대조 잡 입계 첫 SCF +3 meV → 걸림", r["gates"]["control_job"]["pass"] is False
            and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] - 3.0) < 1e-3)
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 + 0.0019 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("대조 잡 경계 +1.9 meV → 통과", r["gates"]["control_job"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(steps=[(Eg0 - 0.003 / RY_EV, 0.08, 5.0)] + gb_steps[1:]))
        chk("음성 대조 잡 입계 첫 SCF −3 meV → 걸림 (차의 부호 무관)", r["gates"]["control_job"]["pass"] is False
            and abs(r["gates"]["control_job"]["pairs"][0]["dE_meV"] + 3.0) < 1e-3)
        rp_ = os.path.join(rig, "15_d10p00.out")
        keep = rd(rp_)
        open(rp_, "w").write(keep + "\n")
        r = read_relax(rx)
        open(rp_, "w").write(keep)
        chk("음성 대조 기준 출력이 바뀜 (sha256) → 대조 잡 걸림", r["gates"]["control_job"]["pass"] is False
            and "sha256" in r["gates"]["control_job"]["pairs"][1]["note"])
        rin_ = os.path.join(rig, "01_d00p00.in")
        keep = rd(rin_)
        open(rin_, "w").write(keep.replace("ecutrho     = 520", "ecutrho     = 416"))
        msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_ctl"), "시험", "시험", control_ref=rig))
        open(rin_, "w").write(keep)
        chk("음성 대조 기준 입력이 다름 (ecutrho) → prepare 거부 · 폴더 안 씀", msg is not None and "대조 잡" in msg
            and not os.path.exists(os.path.join(T, "n_ctl")))
        real_wri = globals()["write_relax_input"]
        globals()["write_relax_input"] = lambda *a_, **k_: real_wri(*a_, **k_).replace("ecutrho     = 520", "ecutrho     = 416")
        try:
            msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_self"), "시험", "시험"))
        finally:
            globals()["write_relax_input"] = real_wri
        chk("음성 이완 입력이 끼운 줄 밖에서 1 단계 꼴과 다름 (대조 기준 없이도) → prepare 거부 · 폴더 안 씀", msg is not None
            and "1 단계 꼴과 다르다" in msg and not os.path.exists(os.path.join(T, "n_self")))
        rig2 = os.path.join(T, "rig2")
        shutil.copytree(rig, rig2)
        rm2 = json.load(open(os.path.join(rig2, "manifest.json"), encoding="utf-8"))
        rm2["points"] = [p for p in rm2["points"] if not (p["kind"] == "main" and p["delta_A"] == OPEN_DELTA_A)]
        jdump(os.path.join(rig2, "manifest.json"), rm2)
        msg = raises(lambda: prepare_relax(src, "syn", os.path.join(T, "n_ctl2"), "시험", "시험", control_ref=rig2))
        chk("음성 대조 기준에 δ 10 주 점이 없다 → prepare 거부 (하나가 아니다)", msg is not None and "하나가 아니다" in msg)
        for f_, old, newt in (("manifest.json", '"ref_wad_xie_J_m2": 0.28', '"ref_wad_xie_J_m2": 0.35'),
                              ("01_gb_relax.in", "ecutwfc     = 52", "ecutwfc     = 50"), ("R0.txt", "LIMIT_GB=23", "LIMIT_GB=30")):
            fp = os.path.join(rx, f_)
            keep = rd(fp)
            open(fp, "w").write(keep.replace(old, newt))
            r = read_relax(rx)
            open(fp, "w").write(keep)
            chk(f"음성 {f_} 고침 → inputs_sha256 걸림", keep.count(old) == 1 and r["gates"]["inputs_sha256"]["pass"] is False
                and f_ in r["gates"]["inputs_sha256"]["bad"] and "inputs_sha256" in r["verdict"])
        keep = rd(g2ok)
        open(g2ok, "a").write(" ")
        r = read_relax(rx)
        open(g2ok, "w").write(keep)
        chk("음성 빌린 1 단계 판독이 바뀜 (sha256) → G2 걸림", r["gates"]["G2_plateau"]["pass"] is False and "sha256" in r["gates"]["G2_plateau"]["note"])
        for nm, pre in (("rb", dict(g2_borrow=g2no)), ("rs", dict(ref_wad=0.20)), ("rs2", dict(ref_wad=0.50))):
            prepare_relax(src, "syn", os.path.join(T, nm), "시험", "시험", **pre)
            for f_ in ("01_gb_relax", "02_open_relax"):
                shutil.copy(os.path.join(rx, f_ + ".out"), os.path.join(T, nm))
        r = read_relax(os.path.join(T, "rb"))
        chk("음성 빌린 1 단계 G2 걸림 → G2 걸림", r["gates"]["G2_plateau"]["pass"] is False and "G2_plateau" in r["verdict"])
        r = read_relax(os.path.join(T, "rs"))
        chk("음성 설정 점검 |W^relax − Xie 0.20| = 0.15 > 0.10 → 걸림 · G2 · R0 정보 없음 → 못 본 게이트 · 대조 없음",
            r["gates"]["setting_check"]["pass"] is False and "setting_check" in r["verdict"] and r["unseen_gates"] == ["R0_mem", "G2_plateau"]
            and "control_job" not in r["gates"] and r["verdict"].endswith("(못 본 게이트: R0_mem · G2_plateau)"))
        r = read_relax(os.path.join(T, "rs2"))
        chk("음성 설정 점검 W^relax 가 Xie 0.50 보다 0.15 아래 → 걸림 (차의 부호 무관)", r["gates"]["setting_check"]["pass"] is False)
        # 강체 δ 8 점 G2 (r8)
        E8 = e0 + uber_curve(8.0, Wu, lu) * KJ
        g2a, g2r = RELAX_GATES["G2_plateau_abs_J_m2"], RELAX_GATES["G2_plateau_rel"] * abs(w10)
        chk("G2 시험 — 두 문턱 (절대 · 2 %) 이 시험 W 에서 갈린다 (사이 점이 뜻을 가진다)", abs(g2a - g2r) > 1e-3)
        put(r8, "01_gb_relax", gb_good)
        put(r8, "02_open_relax", op_good)
        for e8, dn, want, nm in ((E8, True, True, "δ 8 강체 점 → G2 = |W(10) − W(8)| ≤ 0.005 · 2 % → 통과"),
                                 (E8 - 0.01 * KJ, True, False, "음성 δ 8 점 0.01 J/m² 아래 → G2 걸림"),
                                 (E8, False, False, "음성 δ 8 점 미완 (JOB DONE 없음) → G2 걸림"),
                                 (E8 + 0.01 * KJ, True, False, "음성 δ 8 점 0.01 J/m² 위 → G2 걸림 (차의 부호 무관)"),
                                 (e0 + (w10 - 0.5 * (g2a + g2r)) * KJ, True, False, "음성 δ 8 점 — 두 문턱 사이 → G2 걸림 (둘 다 지켜야 통과)")):
            put(r8, "03_rigid_d08p00", _fake_relax_out(els, [(e8, 0.001, 0.0)], bfgs=False, stress=False, done=dn,
                                                       efield=[-1e-5], dipole=[-0.002]))
            r = read_relax(r8)
            chk(nm, r["gates"]["G2_plateau"]["pass"] is want and (not want or abs(r["gates"]["G2_plateau"]["diff_J_m2"]
                                                                                 - abs(w10 - uber_curve(8.0, Wu, lu))) < 1e-6))
        # G2 는 강체 고원 (첫 SCF W(10) ↔ δ 8) · 상대 문턱은 |W(10)| 의 2 % — W(10) 이 음수여도 문턱은 양수 (δ 8 점이 W(10) 과 같으면 통과)
        wneg = _jm2(Eg0 - 0.01, Eg0, A)
        put(r8, "02_open_relax", good_op(steps=[(Eg0 - 0.01,) + tuple(op_steps[0][1:])] + op_steps[1:]))
        put(r8, "03_rigid_d08p00", _fake_relax_out(els, [(Eg0 + wneg * KJ, 0.001, 0.0)], bfgs=False, stress=False, efield=[-1e-5], dipole=[-0.002]))
        r = read_relax(r8)
        chk("G2 — 강체 W(10) < 0 · δ 8 점 = W(10) → 차 0 · 상대 문턱 2 % |W(10)| (양수) → 통과", wneg < 0
            and abs(r["W_sep_rigid_J_m2"] - wneg) < 1e-9 and r["gates"]["G2_plateau"]["pass"] is True and r["gates"]["G2_plateau"]["diff_J_m2"] < 1e-9)
        put(r8, "02_open_relax", op_good)
        # R0
        r0p = os.path.join(rx, R0_GATE_FILE)
        keep = rd(r0p)
        for nm, txt in (("3 장 none", "NGPU=3 PER_CARD_GB=none BASIS=식 없음\n"), ("2 장 23.36 GB", "NGPU=2 PER_CARD_GB=23.36 BASIS=x\n"),
                        ("못 읽음", "엉뚱한 줄\n")):
            open(r0p, "w").write(txt)
            r = read_relax(rx)
            chk(f"음성 R0 기록 {nm} → R0 걸림", r["gates"]["R0_mem"]["pass"] is False and "R0_mem" in r["verdict"])
        os.remove(r0p)
        r = read_relax(rx)
        chk("R0 기록 없음 → 못 봄 (None) · 판정 '게이트 통과 (못 본 게이트: R0_mem)'", r["gates"]["R0_mem"]["pass"] is None
            and r["verdict"] == "게이트 통과 (못 본 게이트: R0_mem)")
        open(r0p, "w").write(keep)
        gp = os.path.join(rx, "gpumem.csv")
        keep = rd(gp)
        open(gp, "w").write(keep + "0, 24000\n")
        r = read_relax(rx)
        open(gp, "w").write(keep)
        chk("음성 gpumem 실측 24,000 MiB (23.4 GiB) > 23 → R0 걸림 (어림 통과여도)", r["gates"]["R0_mem"]["pass"] is False
            and r["gates"]["R0_mem"]["peak_over_limit"] is True)
        r = with_out("02_open_relax", good_op(bfgs=False))
        sc2 = os.path.join(T, "sum2.csv")
        wrote = write_relax_summary_csv(r, sc2)
        sm2 = {q["quantity"]: q for q in csv.DictReader(open(sc2))} if wrote else {}
        chk("음성 열린 상태 R1 걸림 → 요약 W_sep_relax 칸 비움 · 끝점 칸 남음 · yes 줄 그대로", wrote
            and sm2["W_sep_relax"]["value"] == "" and sm2["W_sep_rigid_endpoints"]["value"] != "" and sm2["W_sep_relax"]["dem_input"] == "yes"
            and r["gates"]["R1_converged_open"]["pass"] is False)
        rz = os.path.join(T, "rz")
        prepare_relax(src, "syn", rz, "시험", "시험")
        r = read_relax(rz)
        sc3 = os.path.join(T, "sum3.csv")
        chk("음성 출력 없음 → R1 둘 다 '출력 없음' · W 없음 · 요약 CSV 안 씀", r["gates"]["R1_converged_gb"]["why"] == ["출력 없음"]
            and r["gates"]["R1_converged_open"]["pass"] is False and r["W_sep_relax_J_m2"] is None and r["W_sep_rigid_J_m2"] is None
            and not write_relax_summary_csv(r, sc3) and not os.path.exists(sc3))
        tail1 = ("\n     Forces acting on atoms (cartesian axes, Ry/au):\n\n     atom    1 type  1   force =     1.00000000"
                 "    0.00000000    0.00000000\n\n     Total force =     1.000000     Total SCF correction =     0.000001\n")
        tail2 = "\n     Forces acting on atoms (cartesian axes, Ry/au):\n\n" + "".join(
            f"     atom {j + 1:4d} type  1   force =     1.00000000    0.00000000    0.00000000\n" for j in range(8))
        tail3 = tail2 + "\n     Total force =     2.828427     Total SCF correction =     0.000001\n"
        r = with_out("01_gb_relax", good_gb(extra_tail=tail1))
        chk("원자 수가 모자란 힘 블록 (1 / 8) 은 안 센다 → R2 그대로", r["gates"]["R2_force_gb"]["pass"] is True
            and abs(r["gates"]["R2_force_gb"]["Fmax_norm_eVA"] - 0.01) < 1e-6)
        r = with_out("01_gb_relax", good_gb(extra_tail=tail2))
        chk("'Total force' 없는 (덜 쓴) 힘 블록은 안 센다 → R2 그대로", r["gates"]["R2_force_gb"]["pass"] is True)
        r = with_out("01_gb_relax", good_gb(extra_tail=tail3))
        chk("음성 다 쓴 힘 블록 (8 / 8 · Total force) 은 센다 → R2 걸림", r["gates"]["R2_force_gb"]["pass"] is False)
        chk("음성 read_relax 에 1 단계 폴더 → 거부", raises(lambda: read_relax(rig)) is not None)
        chk("복원 뒤 다시 통과 (출력 · 입력 · 기록 그대로)", read_relax(rx)["verdict"] == "게이트 통과")
    finally:
        globals()["_repo_root"], globals()["write_input"], globals()["d3_geoms"] = real_root, real_wi, real_d3g
    print(f"selftest_relax {ok}/{ok + bad}")
    return bad == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["prepare", "read"])
    ap.add_argument("--src")
    ap.add_argument("--name")
    ap.add_argument("--out")
    ap.add_argument("--ref_wad", type=float)
    ap.add_argument("--dir")
    ap.add_argument("--json")
    ap.add_argument("--csv")
    ap.add_argument("--summary_csv")
    ap.add_argument("--d3", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--relax", action="store_true", help="2 단계 이완 길 (prepare · read)")
    ap.add_argument("--source_repo", help="prepare --relax: 구조 출처 (저장소 @ 판 · 또는 만든 도구)")
    ap.add_argument("--boundary", help="prepare --relax: 입계 꼴 (글)")
    ap.add_argument("--gb_type", help="prepare --relax: 입계 메타 (받은 글 · 확인 안 함)")
    ap.add_argument("--reduce", choices=sorted(REDUCE_T), help="prepare --relax: 면내 반 이동 대칭으로 셀을 반으로")
    ap.add_argument("--control_ref", help="prepare --relax: 대조 잡 기준 (1 단계 원자료 폴더 · manifest + .in + .out)")
    ap.add_argument("--g2_borrow", help="prepare --relax: G2 를 빌릴 1 단계 봉인 판독 JSON")
    ap.add_argument("--rigid_deltas", type=float, nargs="*", default=[], help="prepare --relax: 강체 점 δ (Å · scf)")
    ap.add_argument("--rigid_dipfield", choices=["open_rule", "none"], help="prepare --relax: 강체 점의 dipfield (카드가 안 정함)")
    ap.add_argument("--nstep", type=int, help="prepare --relax: BFGS 최대 스텝 (카드에 없음 · 안 주면 QE 기본)")
    a = ap.parse_args()
    if a.selftest:
        r1 = selftest()
        r2 = selftest_relax()
        sys.exit(0 if (r1 and r2) else 1)
    if a.cmd == "prepare" and a.relax:
        if not (a.src and a.name and a.out):
            ap.error("prepare --relax 는 --src --name --out --source_repo --boundary")
        try:
            man = prepare_relax(a.src, a.name, a.out, a.source_repo, a.boundary, ref_wad=a.ref_wad, reduce=a.reduce,
                                control_ref=a.control_ref, g2_borrow=a.g2_borrow, rigid_deltas=tuple(a.rigid_deltas),
                                rigid_dipfield=a.rigid_dipfield, gb_type=a.gb_type, nstep=a.nstep)
        except ValueError as e:
            print(f"멈춤 — {e} (파일 안 씀)", file=sys.stderr)
            sys.exit(2)
        red = man["reduction"]
        print(f"{a.name}: 원자 {man['nat']}{' (원 ' + str(red['nat_source']) + ' · 최악 ' + str(red['worst_A']) + ' Å)' if red else ''} · "
              f"넓이 {man['area_A2']:.3f} Å² · c0 {man['c0_A']:.3f} Å · k {man['k']} · 상태 {[s['tag'] for s in man['states']]} · "
              f"쌍극자 구간 {man['dipole_open']['region_A']} Å (핵까지 {min(man['dipole_open']['clearance_A'].values()):.2f} Å) · "
              f"대조 {'있음' if man['control'] else '없음'} · G2 {man['g2']['source']} · R0 장마다 {man['r0']['per_card_GB']}")
        return
    if a.cmd == "read" and a.relax:
        if not a.dir or a.csv:
            ap.error("read --relax 는 --dir (점 CSV --csv 는 강체 곡선에만)")
        try:
            rep = read_relax(a.dir, a.d3)
        except ValueError as e:
            print(f"멈춤 — {e}", file=sys.stderr)
            sys.exit(2)
        if a.json:
            open(a.json, "w").write(json.dumps(rep, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
        if a.summary_csv and not write_relax_summary_csv(rep, a.summary_csv):
            print(f"요약 CSV 안 씀 — W 가 없다 ({rep['verdict']})", file=sys.stderr)
        print(json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1))
        return
    if a.cmd == "prepare":
        if not (a.src and a.name and a.out):
            ap.error("prepare 는 --src --name --out")
        man = prepare(a.src, a.name, a.out, a.ref_wad)
        print(f"{a.name}: 원자 {man['nat']} · 넓이 {man['area_A2']:.3f} Å² · c0 {man['c0_A']:.3f} Å · 점 {len(man['points'])} · k 주 {man['points'][0]['k']} · 탐침 {man['points'][-1]['k']}")
    elif a.cmd == "read":
        if not a.dir:
            ap.error("read 는 --dir")
        rep = read(a.dir, a.d3)
        if a.json:
            open(a.json, "w").write(json.dumps(rep, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
        for path, write, what in ((a.csv, write_points_csv, "점 CSV"), (a.summary_csv, write_summary_csv, "요약 CSV")):
            if path and not write(rep, path):
                print(f"{what} 안 씀 — 곡선이 없다 ({rep['verdict']})", file=sys.stderr)
        print(json.dumps({"verdict": rep["verdict"], "gates": rep["gates"]}, ensure_ascii=False, indent=1))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
