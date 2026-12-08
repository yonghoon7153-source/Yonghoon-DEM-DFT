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
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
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
