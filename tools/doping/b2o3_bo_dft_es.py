#!/usr/bin/env python3
"""b2o3 B·O 배치 카드 — 12a · 12b 단계 (띠틈 · DOS/PDOS) 입력 만들기 · 판독.

카드 db/properties/b2o3_bo_placement_estimand_2026_11_09.json — 개정_1_셀구축_v1_2026_11_09.단계별_값.12a_12b_띠틈_DOS
(active · 비준 2026-11-09 v1.3): '9 단계 ③ 이완 구조에서 SCF (occupations fixed) → nscf fixed (k 7×4×2) → 띠틈 · DOS/PDOS
(−8..0 eV 창) · 정본 1.9671 과는 같은 비교군 (gap-fixedocc-eigenvalue-v1 · 같은 PP) 일 때만 견준다 · 비점유 밴드 포함 ·
에너지 기준점 · −8..0 eV 창 일치 확인 (DU Q9)'. 이 판의 **운영값 (아래 ES) 은 제안이다** — 개정 (운영값 · 기계 · 순서 · 비용)
을 사용자가 비준하기 전에는 GPU run 을 띄우지 않는다 (9 단계 개정 5 와 같은 꼴). 입력 만들기 · 검사용 프로브는 결과를 내지 않는다.

왜 새 파일인가: 9 단계 도구 tools/doping/b2o3_bo_dft.py 는 **판 고정** (sha256 0c3b7f51… · 카드 개정 5 · 원장 · gabia 블록이
지문을 대조한다) 이고 스스로 '띠틈 · DOS 는 다른 도구 · relax_verdict 를 쓰는 다음 단계 도구는 이 판정을 다시 결속해야 한다' 고
적었다 → 개정 6 (2 번 후보 이완) 과 같은 꼴로 **판 고정 모듈을 불러 쓰는 얇은 도구**다 (고치지 않는다). 띠틈 계산은
tools/sei/extract_gap.py 의 gap_from_text (SEI · CEI · [혁주] 체인의 정본 판독) 를 그대로 부른다.

  prepare   9 단계 판정 사슬 (relax_verdict → kprobe_verdict → sp_verdict → dft_plan · 각 {rel · sha256}) 을 결속 →
            EOS 생략 · 전자구조 대상 셋 (F_B · F_P · F_free) 확인 → 대상마다 이완 출력을 **판 고정 검사 (out_problems relax)
            로 다시** 보고, 최종 crystal 좌표 × 이완 입력 셀로 구조를 다시 만들어 relaxed/*.xyz 와 **바이트까지** 대조 →
            유사포텐셜을 9 단계 계획과 sha256 · md5 · z_valence 까지 대조 → 잡마다 02_scf.in (fixed · 3×2×1) ·
            03_nscf_gap.in (fixed · 7×4×2 · nbnd 388) · 05_dos.in · 06_projwfc.in · 01_NONE.json · 04_NONE.json
            (tools/sei/run_sei_dft.sh 의 이완 · DOS-nscf 없음 표지) + es_plan.json · --probe 면 검사용 프로브 입력 둘
            (probe/ — 실행기가 보지 않는 자리)
  read      계획을 다시 결속 (도구 · 판 고정 모듈 · extract_gap 같은 판 · 계약 같음 · 9 단계 사슬 · 입력을 다시 만들어 sha256) →
            잡마다 SCF · nscf · projwfc 출력 검사 → 띠틈 = fixed-occ nscf 고유값 (QE 'highest occupied, lowest unoccupied' 줄과
            띠 블록 재계산이 0.002 eV 안 · DOS 문턱 판독 없음) → PDOS 파일 (원자 1…128 · 원소 · 격자) → 원자가 전자 수 대조
            (∫ DOS 가 띠틈 가운데까지 596 ± 1) → −8..0 eV 창 (각 가족 자기 VBM 영점) 의 Origin CSV · 창 평균류 기록 ·
            es_gap.json · es_verdict.json (맨 끝)

출력 결속 (잡마다 · 하나라도 걸리면 아무것도 안 쓴다): utf-8 strict · 한 출력 = 한 실행 · JOB DONE 하나 · QE 판 7.4.1 · 입력 이름 ·
원자 수 · 전자 수 = Σ 조성 × 가전자 (총전하 0) · PP 이름 · MD5 · Zval = 9 단계 계획 · ecut · PBE · 비스핀 · 셀 축 · 처음 좌표 =
입력 · **smearing · Fermi 줄 없음 (fixed 점유의 증거)** · k 점이 요청 격자를 시간 반전만으로 정확히 덮음 (판 고정 kmesh_problems) ·
SCF 수렴 · nscf: 'Band Structure Calculation' · 'End of band structure calculation' 한 번 · ethr = max(1e-13, 0.1·conv_thr/nelec)
(QE 7.4.1 PW/src/setup.f90 의 바닥 — 12-28 에 첫 실측 출력을 보고 고친 꼴) ·
nbnd 388 · 띠 블록 30 개 × 388 값 (유한) · projwfc: 같은 k · 같은 고유값 (0.002 eV) · 'Program PROJWFC v.7.4.1' · JOB DONE.

⛔ 이 도구가 못 하는 것
  · pw.x · dos.x · projwfc.x 를 돌리지 않는다 (실행기 tools/sei/run_sei_dft.sh — 01_NONE.json · 04_NONE.json 표지를 읽는다).
  · DOS 곡선에서 띠틈을 읽지 않는다 — 그런 경로가 없다 (QE 줄이 없거나 띠 블록과 어긋나면 멈춘다 · DOS 로 대신하지 않는다).
  · 9 단계 판정 사슬을 8 단계까지 다시 내지 않는다 (그건 gabia 에서 판 고정 read_relax 가 했다 · 판정 지문 relax ede4ba08) —
    여기서는 사슬 파일 지문 · 이완 출력 3 의 판 고정 검사 · 구조 재생성 대조까지다.
  · 금속 · 스핀분극 계를 다루지 않는다 (CBM ≤ VBM · SPIN 출력 → 멈춘다 · fixed 점유 가정이 안 선다).
  · 정본 1.9671 eV 와 견주지 않는다 — 비교군 꼬리표 (방법 · PP) 와 다른 점 (컷오프 · 셀 · 구조 계보) 을 기록할 뿐이다.
  · 띠틈을 '가족의 띠틈' 으로 일반화하지 않는다 (카드 판독_계약 서술_한계 — '선택한 대표 구조의 띠틈' · 부모 · 자식 해시).
  · 위조 방지 장치가 아니다 — 형식 · 내부 관계까지 일관되게 바꾼 숫자는 못 가린다 (9 단계 도구 범위_밖 과 같다).
  · 출력 형식은 QE 7.4.1 의 SCF · nscf (fixed · verbosity 기본) · projwfc.x (nspin 1) 출력 꼴이다 — 다른 판 · verbosity high ·
    스핀은 범위 밖 (만나면 멈춘다). nscf · projwfc 꼴은 QE 소스의 출력 형식으로 맞췄다 — 첫 실측 출력 (12-28 · db/raw/b2o3_bo_relax2_es_2026_12_27)
    에서 ethr 하나가 어긋나 값을 읽기 전에 멈췄고, 그 꼴만 고쳤다.
  · 풀리지 않은 띠 (c_bands: N eigenvalues not converged) 가 어느 띠인지 출력이 말해 주지 않는다 — 줄 수만 적는다 (판정 아님).

쓰는 법
  python3 b2o3_bo_dft_es.py --selftest
  python3 b2o3_bo_dft_es.py prepare --stage9 <9 단계 폴더 (relax_verdict.json · relaxed · relax)> --pseudo_dir <PP 6>
          --out_dir <새 폴더> [--probe]
  python3 b2o3_bo_dft_es.py check --plan <out_dir>/es_plan.json          # GPU 직전 — 계획 · 입력 바이트 다시 결속
  QE_FROM_LDD=1 PW=… DOSX=… PROJ=… WORK=<out_dir>/es bash tools/sei/run_sei_dft.sh <잡>
  python3 b2o3_bo_dft_es.py read --plan <out_dir>/es_plan.json --window -8 0
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SELF = Path(__file__).resolve()
HERE = SELF.parent
REPO = HERE.parent.parent
PINNED_DFT = HERE / "b2o3_bo_dft.py"
PINNED_DFT_SHA256 = "0c3b7f51dbebff7ab9b818e165f0a4cf36a627a93efc878d2db04ff69b08cd0b"   # 카드 개정 5 v6 · 판 고정
EXTRACT_GAP = REPO / "tools" / "sei" / "extract_gap.py"

KIND_PLAN = "b2o3_bo_es_plan/v1"
KIND_VERDICT = "b2o3_bo_es_verdict/v1"
KIND_GAP = "b2o3_bo_es_gap/v1"
#: nscf 의 ethr 는 이 아래로 안 내려간다 (QE 7.4.1 PW/src/setup.f90: ethr = MAX(1.D-13, 0.1D0*MIN(1.D-2, tr2/nelec)))
#: ⇒ conv_thr 가 1e-12·nelec 보다 작으면 ethr 만 보고 conv_thr 를 못 가린다 (그건 입력 대조가 한다)
QE_NSCF_ETHR_FLOOR = 1.0e-13
#: 이 판이 이어 읽는 계획의 판 — 출력 검사의 꼴만 다르다 (계약 ES · 입력 · 띠틈을 읽는 법은 바이트까지 같은 것을 아래 결속이 다시 본다)
READS_PLANS_OF = {"dfdb6e44708da203730629afae5521b4da1a7d87072744ce4d07b511669194f4": "2026-12-01 판 (개정 7) — ethr 검사에 QE 의 바닥이 없었다"}
GAP_METHOD = "fixed-occupation nscf eigenvalues (QE 'highest occupied, lowest unoccupied level' + band blocks) — NOT DOS threshold"
EL_ORDER = ["Li", "P", "S", "Cl", "B", "O"]       # b2o3 DOS 가족 CSV 열 순서 (b2o3_pdos_element_smooth.csv)


def _sha_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _load_module(path, name, want_sha=None):
    p = Path(path).resolve()
    if not p.is_file():
        raise SystemExit(f"⛔ {p} 가 없다")
    sha = _sha_file(p)
    if want_sha and sha != want_sha:
        raise SystemExit(f"⛔ {p.name} sha256 {sha[:12]}… 이 판 고정 값 {want_sha[:12]}… 이 아니다 — 판 고정 도구만 불러 쓴다")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.__es_path__, mod.__es_sha256__ = str(p), sha
    return mod


D = _load_module(PINNED_DFT, "b2o3_bo_dft_pinned_for_es", PINNED_DFT_SHA256)   # 9 단계 판 고정 (고치지 않는다)
EG = _load_module(EXTRACT_GAP, "extract_gap_for_es")                           # SEI 체인 띠틈 정본 판독
FAM, TAG = D.FAM, D.TAG
NELEC = int(round(sum(n * {"Li": 3, "B": 3, "O": 6, "P": 5, "S": 6, "Cl": 7}[el] for el, n in D.DFT["composition"].items())))

#: 12a · 12b 운영값 — [제안 · 개정 7 · 사용자 비준 전] (카드 개정 1 의 12a_12b 를 채운다 · 9 단계 개정 5 운영값을 이어받는다)
ES = {
    "stage": "12a_12b",
    "card": "db/properties/b2o3_bo_placement_estimand_2026_11_09.json#개정_1_셀구축_v1_2026_11_09/단계별_값/12a_12b_띠틈_DOS",
    "status": "제안 — 운영값 · 기계 · 순서 · 비용은 사용자 비준 전 (설계 = 개정 1 v1.3 active)",
    "ecutwfc": D.DFT["ecutwfc"], "ecutrho": D.DFT["ecutrho"], "nspin": 1, "nosym": True, "tot_charge": 0.0,
    "composition": D.DFT["composition"], "nat": D.DFT["nat"], "nelec": NELEC, "nocc": NELEC // 2,
    "scf": {"calculation": "scf", "occupations": "fixed", "k": [3, 2, 1], "nk": 4, "nbnd": None, "conv_thr": 1.0e-8,
            "mixing_mode": "plain", "mixing_beta": 0.3, "electron_maxstep": 200, "diagonalization": "david",
            "disk_io": "medium", "tprnfor": False, "tstress": False},
    "nscf": {"calculation": "nscf", "occupations": "fixed", "k": [7, 4, 2], "nk": 30, "nbnd": 388, "conv_thr": 1.0e-10,
             "diagonalization": "david", "disk_io": "medium"},
    "dos": {"ngauss": 0, "degauss_Ry": 0.0036749, "DeltaE_eV": 0.01},
    "projwfc": {"ngauss": 0, "degauss_Ry": 0.0036749, "DeltaE_eV": 0.01},
    "window_eV": [-8.0, 0.0], "grid_eV": 0.01, "reference": "각 가족 자기 VBM (같은 nscf 고유값 · es_gap.json 과 같은 값)",
    "gap_match_eV": 0.002, "eig_match_eV": 0.002, "k_match": 1e-5, "valence_count_tol": 1.0, "runner_gap_tol_eV": 1e-4,
    "qe_version": "7.4.1", "comparison_group": "gap-fixedocc-eigenvalue-v1",
    "structure_source": "9 단계 ③ 이완 출력의 최종 crystal 좌표 × 이완 입력 셀 (기준 셀 V₀) — relaxed/*.xyz 와 바이트까지 같아야",
}


# ───────────────────────── 공통 ─────────────────────────
def _tools() -> dict:
    return {"es_tool": {"path": str(SELF), "sha256": _sha_file(SELF)},
            "pinned_dft_tool": {"path": D.__es_path__, "sha256": D.__es_sha256__},
            "extract_gap": {"path": EG.__es_path__, "sha256": EG.__es_sha256__}}


def _norm(o):
    return json.loads(json.dumps(o, ensure_ascii=False, default=D._jdefault))


def _same_tools(d, what):
    t = d.get("tools") or {}
    now = _tools()
    for k in ("es_tool", "pinned_dft_tool", "extract_gap"):
        s = (t.get(k) or {}).get("sha256")
        if s != now[k]["sha256"] and not (k == "es_tool" and s in READS_PLANS_OF):
            raise SystemExit(f"⛔ {k} sha256 이 {what} 를 만든 판과 다르다 — 같은 판으로만 잇는다")


def _fnum(x) -> str:
    return D._fnum(x)


# ───────────────────────── 입력 ─────────────────────────
def es_pw_text(atoms, *, prefix, mode, pseudo_dir) -> str:
    """12a · 12b pw.x 입력 — 9 단계 입력과 같은 구조 줄 (셀 angstrom · crystal 좌표 · 원자 순서 · 소수 10 자리) · fixed 점유.

    mode: 'scf' (02 · k 3×2×1 · nbnd 기본 = nocc) · 'nscf' (03 · k 7×4×2 · nbnd 388) · 'nscf_proxy' (검사용 프로브 — calculation
    scf 로 nscf 의 nbnd · k 를 가진 입력: nscf 는 SCF 밀도 없이 시작을 못 해서 메모리 견적만 보는 대리 입력 · 결과에 안 쓴다).
    결정론 (같은 구조 · 인자 → 같은 바이트) — read 가 다시 만들어 sha256 으로 대조한다.
    """
    if mode not in ("scf", "nscf", "nscf_proxy"):
        raise SystemExit(f"⛔ mode {mode!r}")
    S = ES["scf"] if mode == "scf" else ES["nscf"]
    calc = "scf" if mode in ("scf", "nscf_proxy") else "nscf"
    syms = atoms.get_chemical_symbols()
    if set(syms) - set(D.SPECIES):
        raise SystemExit(f"⛔ 모르는 원소 {sorted(set(syms) - set(D.SPECIES))}")
    present = [e for e in D.SPECIES if e in set(syms)]
    cell = np.asarray(atoms.cell.array, float)
    frac = atoms.get_scaled_positions(wrap=False)
    L = ["&CONTROL", f"    calculation = '{calc}'", f"    prefix = '{prefix}'", "    outdir = './tmp'",
         f"    pseudo_dir = '{pseudo_dir}'", f"    disk_io = '{S['disk_io']}'", "/",
         "&SYSTEM", "    ibrav = 0", f"    nat = {len(atoms)}", f"    ntyp = {len(present)}",
         f"    ecutwfc = {ES['ecutwfc']}", f"    ecutrho = {ES['ecutrho']}", f"    occupations = '{S['occupations']}'"]
    if S.get("nbnd"):
        L.append(f"    nbnd = {S['nbnd']}")
    L += [f"    nspin = {ES['nspin']}", "    nosym = .true.", f"    tot_charge = {ES['tot_charge']}", "/",
          "&ELECTRONS", f"    conv_thr = {_fnum(S['conv_thr'])}"]
    if mode == "scf":
        L += [f"    mixing_mode = '{S['mixing_mode']}'", f"    mixing_beta = {S['mixing_beta']}",
              f"    electron_maxstep = {S['electron_maxstep']}"]
    L += [f"    diagonalization = '{S['diagonalization']}'", "/", "ATOMIC_SPECIES"]
    L += [f"  {e} {D.MASS[e]} {D.PP[e]}" for e in present]
    L.append("CELL_PARAMETERS angstrom")
    L += ["  " + "  ".join(f"{x:.10f}" for x in row) for row in cell]
    L.append("ATOMIC_POSITIONS crystal")
    L += [f"  {s} " + "  ".join(f"{x:.10f}" for x in f) for s, f in zip(syms, frac)]
    L += ["K_POINTS automatic", " ".join(str(int(x)) for x in S["k"]) + " 0 0 0", ""]
    return "\n".join(L)


def es_post_text(prog, prefix) -> str:
    """05_dos.in (dos.x) · 06_projwfc.in (projwfc.x) — fixed 점유라 degauss 를 직접 준다 (가우시안 0.05 eV · 0.01 eV 격자)."""
    if prog == "dos":
        P = ES["dos"]
        return "\n".join(["&DOS", f"    prefix = '{prefix}'", "    outdir = './tmp'", f"    fildos = '{prefix}.dos'",
                          f"    ngauss = {P['ngauss']}", f"    degauss = {P['degauss_Ry']}", f"    DeltaE = {P['DeltaE_eV']}",
                          "/", ""])
    if prog == "projwfc":
        P = ES["projwfc"]
        return "\n".join(["&PROJWFC", f"    prefix = '{prefix}'", "    outdir = './tmp'", f"    filpdos = '{prefix}'",
                          f"    ngauss = {P['ngauss']}", f"    degauss = {P['degauss_Ry']}", f"    DeltaE = {P['DeltaE_eV']}",
                          "/", ""])
    raise SystemExit(f"⛔ prog {prog!r}")


def _marker(why, lineage) -> str:
    return D._dumps({"why": why, "lineage": lineage, "by": "b2o3_bo_dft_es.py prepare"})


# ───────────────────────── 9 단계 사슬 결속 ─────────────────────────
def bind_stage9(stage9_dir, pseudo_dir):
    """9 단계 판정 사슬 · 이완 출력 · 구조 · 유사포텐셜 → (대상 [{family · job · atoms · 계보}], 계보 기록, PP 기록) — 하나라도
    걸리면 멈춘다 (아무것도 안 쓴다)."""
    from ase import Atoms
    s9 = Path(stage9_dir).resolve()
    rvp = s9 / "relax_verdict.json"
    rv = D._load(rvp, D.KIND_RX)
    kpp = D._bound(rv.get("prev"), s9, "탐침 판정 (relax_verdict.prev)")
    kv = D._load(kpp, D.KIND_KP)
    spp = D._bound(kv.get("sp_verdict"), s9, "단일점 판정 (kprobe_verdict.sp_verdict)")
    sv = D._load(spp, D.KIND_SP)
    plp = D._bound(sv.get("plan"), s9, "9 단계 계획 (sp_verdict.plan)")
    plan = D._load(plp, D.KIND_PLAN)
    for nm, v in (("relax_verdict", rv), ("kprobe_verdict", kv), ("sp_verdict", sv), ("dft_plan", plan)):
        if ((v.get("tools") or {}).get("dft_tool") or {}).get("sha256") != PINNED_DFT_SHA256:
            raise SystemExit(f"⛔ {nm} 를 만든 도구가 판 고정 9 단계 도구 (0c3b7f51…) 가 아니다")
    if kv.get("triggered"):
        raise SystemExit("⛔ k 탐침이 발동한 판 — 이 이완은 전자구조 대상이 아니다")
    eos = rv.get("eos") or {}
    tg = rv.get("electronic_targets")
    if eos.get("skip_eos") is not True or not tg:
        raise SystemExit("⛔ relax_verdict 가 EOS 생략 판정이 아니거나 전자구조 대상이 없다 (EOS 보류 → 대상 null · 실행 대상이 아니다)")
    if sorted(t.get("family") for t in tg) != sorted(FAM) or len(tg) != len(FAM):
        raise SystemExit(f"⛔ 전자구조 대상 가족 {[t.get('family') for t in tg]} ≠ {FAM}")
    pp_plan = plan["pseudo"]["files"]
    ps = D.pseudo_record(pseudo_dir)
    if _norm(ps["files"]) != _norm(pp_plan):
        bad = [el for el in D.SPECIES if (ps["files"].get(el) or {}) != (pp_plan.get(el) or {})]
        raise SystemExit(f"⛔ 유사포텐셜이 9 단계 계획과 다르다 ({bad} · 파일 · sha256 · md5 · z_valence) — 같은 PP 로만 잇는다")
    V0 = D.DFT["ref_cell"]["V0_A3"]
    targets = []
    for F in FAM:
        t = next(x for x in tg if x["family"] == F)
        rel = (rv.get("relaxed") or {}).get(F) or {}
        rows = [r for r in rv.get("rows") or [] if r.get("family") == F]
        jrs = [j for j in kv.get("jobs_relax") or [] if j.get("family") == F]
        if len(rows) != 1 or len(jrs) != 1 or not rel:
            raise SystemExit(f"⛔ {F}: relax_verdict · kprobe_verdict 의 이완 기록이 하나가 아니다")
        row, jr = rows[0], jrs[0]
        job = rel.get("job")
        if not (job == row.get("job") == jr.get("job")) or not re.fullmatch(r"rx_(FB|FP|Ffree)_cfg\d{4}", str(job)):
            raise SystemExit(f"⛔ {F}: 이완 잡 이름이 기록마다 다르다 ({job} · {row.get('job')} · {jr.get('job')})")
        if {"rel": t.get("rel"), "sha256": t.get("sha256")} != rel.get("file"):
            raise SystemExit(f"⛔ {F}: electronic_targets 의 구조가 relaxed 기록과 다르다")
        xyz = D._bound(rel["file"], s9, f"{F} 이완 구조")
        outp = D._bound(row.get("output"), s9, f"{F} 이완 출력")
        d_, inp_path, out_path = D._job_dirs(s9, "relax", job)
        if outp != out_path.resolve():
            raise SystemExit(f"⛔ {F}: 이완 출력 기록 경로가 relax/{job}/scf.out 이 아니다")
        if not inp_path.is_file() or _sha_file(inp_path) != jr.get("input_sha256"):
            raise SystemExit(f"⛔ {F}: 이완 입력 relax/{job}/scf.in 이 탐침 판정의 기록과 다르다 (sha256)")
        o = D.parse_pw_out(out_path)
        inp = D.parse_pw_in(inp_path)
        q = D.out_problems(o, inp, stage="relax", pp=pp_plan, V0=V0)
        if q:
            raise SystemExit(f"⛔ {F}: 이완 출력이 판 고정 검사에 걸린다 — " + " · ".join(q[:3]))
        fin = o["final"]
        if fin["units"] != "crystal":
            raise SystemExit(f"⛔ {F}: 최종 좌표 단위 {fin['units']} ≠ crystal")
        a = Atoms(fin["symbols"], scaled_positions=np.array(fin["xyz"]), cell=inp["cell"], pbc=True)
        if D._geom_bad(a):
            raise SystemExit(f"⛔ {F}: 최종 구조가 유한 · 정칙이 아니다")
        if D._xyz_text(a).encode("utf-8") != xyz.read_bytes():
            raise SystemExit(f"⛔ {F}: relaxed/{job}.xyz 가 이완 출력의 최종 좌표로 다시 만든 구조와 바이트까지 같지 않다")
        comp = dict(sorted(Counter(a.get_chemical_symbols()).items()))
        if comp != D.DFT["composition"]:
            raise SystemExit(f"⛔ {F}: 조성 {comp} ≠ {D.DFT['composition']}")
        targets.append({"family": F, "job": "es_" + job[3:], "relax_job": job, "name": row.get("name"), "rank": jr.get("rank"),
                        "atoms": a, "relaxed_xyz": {"path": xyz, "sha256": _sha_file(xyz)},
                        "relax_output": {"path": out_path, "sha256": _sha_file(out_path)},
                        "relax_input": {"path": inp_path, "sha256": _sha_file(inp_path)},
                        "parent_structure": t.get("parent_structure"), "parent_sp_job": rel.get("parent_sp_job")})
    chain = {"stage9_dir": s9, "relax_verdict": rvp, "kprobe_verdict": kpp, "sp_verdict": spp, "dft_plan": plp}
    return targets, chain, ps


def _texts_for(targets, ps, probe):
    """잡 폴더 상대 경로 → 텍스트 (prepare · read 가 같은 함수로 만든다)."""
    out = {}
    for t in targets:
        j, a = t["job"], t["atoms"]
        lin = {"relax_output_sha256": t["relax_output"]["sha256"], "relaxed_xyz_sha256": t["relaxed_xyz"]["sha256"],
               "relax_job": t["relax_job"], "family": t["family"]}
        out[f"es/{j}/02_scf.in"] = es_pw_text(a, prefix=j, mode="scf", pseudo_dir=ps["dir"])
        out[f"es/{j}/03_nscf_gap.in"] = es_pw_text(a, prefix=j, mode="nscf", pseudo_dir=ps["dir"])
        out[f"es/{j}/05_dos.in"] = es_post_text("dos", j)
        out[f"es/{j}/06_projwfc.in"] = es_post_text("projwfc", j)
        out[f"es/{j}/01_NONE.json"] = _marker("이완 없음 — 기하는 9 단계 ③ 고정셀 이온 이완의 최종 좌표 (02 · 03 입력에 이미 있다)", lin)
        out[f"es/{j}/04_NONE.json"] = _marker("04 (DOS 용 nscf) 없음 — 05 dos.x · 06 projwfc.x 는 03 (fixed-occ nscf 7×4×2) 의 "
                                              "파동함수를 읽는다 (카드 12a_12b: 같은 nscf 로 띠틈 · DOS/PDOS)", lin)
    if probe:
        a0 = targets[0]["atoms"]
        out["probe/p1_scf_fixed.in"] = es_pw_text(a0, prefix="probe_scf", mode="scf", pseudo_dir=ps["dir"])
        out["probe/p2_nscf_proxy.in"] = es_pw_text(a0, prefix="probe_nscf", mode="nscf_proxy", pseudo_dir=ps["dir"])
    return out


def _commit(base, texts, obj, out):
    """쓰기는 모든 검사 뒤 — 판정 · 계획 텍스트 먼저 (유한성) · 이미 있는 파일은 같은 바이트여야 · 실제 경로가 서로 달라야 ·
    없는 것만 쓰고 · 판정 · 계획은 맨 끝 (9 단계 _commit 과 같은 규칙)."""
    body = D._dumps(obj)
    o_ = Path(out).resolve()
    if Path(out).exists():
        raise SystemExit(f"⛔ {out} 가 이미 있다 — 덮지 않는다 (새 폴더 · 새 이름)")
    for d in ("es", "probe"):
        r_ = (Path(base) / d).resolve()
        if o_ == r_ or r_ in o_.parents:
            raise SystemExit(f"⛔ 판정 · 계획 {out} 이 잡 폴더 {d}/ 안이다 — 계획 폴더 바로 아래에 둔다")
    items = [(Path(base) / rel, t) for rel, t in texts.items()]
    seen = {o_: str(out)}
    for p, _ in items:
        r_ = p.resolve()
        if r_ in seen:
            raise SystemExit(f"⛔ {p} 의 실제 경로가 {seen[r_]} 와 겹친다 (링크) — 아무것도 쓰지 않았다")
        seen[r_] = str(p)
    new = []
    for p, t in items:
        if p.exists():
            if p.read_bytes() != t.encode("utf-8"):
                raise SystemExit(f"⛔ {p} 가 이미 있고 다시 만든 것과 다르다 — 덮지 않는다")
            continue
        new.append((p, t))
    for p, t in new:
        D._write_bytes(p, t)
    D._write_bytes(out, body)


def prepare(stage9_dir, pseudo_dir, out_dir, probe=False):
    out_dir = Path(out_dir)
    targets, chain, ps = bind_stage9(stage9_dir, pseudo_dir)
    texts = _texts_for(targets, ps, probe)
    base = out_dir.resolve()
    jobs = []
    for t in targets:
        j = t["job"]
        jobs.append({"job": j, "family": t["family"], "name": t["name"], "rank": t["rank"], "relax_job": t["relax_job"],
                     "relaxed_xyz": D._entry(t["relaxed_xyz"]["path"], base),
                     "relax_output": D._entry(t["relax_output"]["path"], base),
                     "relax_input": D._entry(t["relax_input"]["path"], base),
                     "parent_structure": t["parent_structure"], "parent_sp_job": t["parent_sp_job"],
                     "inputs": {k.split("/")[-1]: D._text_sha(v) for k, v in texts.items() if k.startswith(f"es/{j}/")}})
    plan = {"kind": KIND_PLAN, "card": ES["card"], "tools": _tools(), "contract": ES,
            "stage9": {k: D._entry(v, base) for k, v in chain.items() if k != "stage9_dir"},
            "stage9_dir_rel": D._rel(chain["stage9_dir"], base), "pseudo": ps, "jobs": jobs,
            "probe_inputs": ({k: D._text_sha(v) for k, v in texts.items() if k.startswith("probe/")} if probe else None),
            "runner": "tools/sei/run_sei_dft.sh — WORK=<이 폴더>/es · 01_NONE.json · 04_NONE.json 표지 (02 → 03 → 05 → 06)",
            "rel_base": "stage9 · jobs 의 rel 은 이 계획 폴더 기준 · 입력 sha256 은 es/<잡>/<파일> 텍스트"}
    _commit(base, texts, plan, base / "es_plan.json")
    return plan


def rebind_plan(plan_path):
    """계획을 다시 결속 — 같은 판 · 같은 계약 · 9 단계 사슬 · PP · 입력을 다시 만들어 계획 · 디스크와 바이트 대조."""
    pp_ = Path(plan_path).resolve()
    plan = D._load(pp_, KIND_PLAN)
    _same_tools(plan, "계획")
    if _norm(plan.get("contract")) != _norm(ES):
        raise SystemExit("⛔ 계획의 계약 (contract) 이 이 도구의 ES 와 다르다")
    base = pp_.parent
    for k, e in (plan.get("stage9") or {}).items():
        D._bound(e, base, f"9 단계 {k}")
    s9 = (base / plan["stage9_dir_rel"]).resolve()
    targets, chain, ps = bind_stage9(s9, plan["pseudo"]["dir"])
    if _norm(ps) != _norm(plan["pseudo"]):
        raise SystemExit("⛔ 유사포텐셜 기록이 계획 뒤 바뀌었다")
    for k, v in chain.items():
        if k != "stage9_dir" and D._entry(v, base) != plan["stage9"][k]:
            raise SystemExit(f"⛔ 9 단계 {k} 가 계획의 기록과 다르다")
    texts = _texts_for(targets, ps, plan.get("probe_inputs") is not None)
    for t, j in zip(targets, plan["jobs"]):
        if t["job"] != j["job"] or t["family"] != j["family"]:
            raise SystemExit("⛔ 계획의 잡 · 가족이 다시 고른 대상과 다르다")
        for nm, sha in j["inputs"].items():
            txt = texts[f"es/{j['job']}/{nm}"]
            p = base / "es" / j["job"] / nm
            if D._text_sha(txt) != sha:
                raise SystemExit(f"⛔ {j['job']}/{nm}: 계획의 sha256 이 다시 만든 입력과 다르다")
            if not p.is_file() or p.read_bytes() != txt.encode("utf-8"):
                raise SystemExit(f"⛔ {j['job']}/{nm}: 디스크의 입력이 계획과 다르다 (바뀌었거나 없다)")
    return plan, base, targets


# ───────────────────────── 출력 검사 ─────────────────────────
_RX_NK_FIXED = re.compile(r"(?m)^[ \t]*number of k points=[ \t]*(\S+)[ \t]*$")
_RX_BANDHDR = re.compile(r"(?m)^[ \t]*k =(.{21}) \([ \t]*([0-9]+) PWs\)[ \t]+bands \(ev\):[ \t]*$")
_RX_PJ_K = re.compile(r"(?m)^[ \t]*k =[ \t]*(\S+)[ \t]+(\S+)[ \t]+(\S+)[ \t]*$")
_RX_PJ_E = re.compile(r"(?m)^==== e\([ \t]*([0-9]+)\) =[ \t]*(\S+) eV ====[ \t]*$")
_RX_PDOS = re.compile(r"\.pdos_atm#([0-9]+)\(([A-Za-z]+)\)_wfc#([0-9]+)\(([spdf])\)$")   # collect_results.PDOS_RE 와 같은 꼴
_NM = {"s": 1, "p": 3, "d": 5, "f": 7}


def _klist_fixed(txt):
    """fixed 점유 출력의 k 점 목록 — 'number of k points=  N' (뒤에 smearing · tetrahedron 없음) + 'cart. coord.' + N 줄."""
    m = _RX_NK_FIXED.search(txt)
    if not m:
        return None, None
    nk = D._tok(m.group(1), int)
    if not nk:
        return None, None
    L = D._next_lines(txt, m.start(), nk + 1)
    if not L or not re.fullmatch(r"[ \t]*cart\. coord\. in units 2pi/alat[ \t]*", L[0]):
        return nk, None
    return nk, D._numbered(L[1:], D._RX_KROW, nk, 4)


def occupation_problems(txt) -> list:
    """fixed 점유의 증거 — smearing · tetrahedra · Fermi 줄이 있으면 fixed 출력이 아니다 (띠틈을 고유값으로 읽을 자격 없음)."""
    q = []
    if re.search(r"smearing, width \(Ry\)", txt):
        q.append("smearing 출력 (number of k points 줄에 smearing) — fixed 점유가 아니다")
    if "tetrahedron method" in txt:
        q.append("tetrahedra 출력 — fixed 점유가 아니다")
    if re.search(r"the Fermi energy is", txt) or re.search(r"the spin up/dw Fermi energies are", txt):
        q.append("'the Fermi energy is' 줄 — fixed 점유 출력이 아니다 (띠틈을 이 출력에서 읽지 않는다)")
    return q


def _common_problems(o, txt, inp, pp, input_name) -> list:
    q = []
    if o["decode_error"]:
        q.append(f"출력 바이트 손상 ({o['decode_error']})")
    if o["n_runs"] != 1:
        q.append(f"한 출력에 실행이 {o['n_runs']} 개")
    if o["n_job_done"] != 1:
        q.append(f"JOB DONE {o['n_job_done']} 번")
    if o["version"] != ES["qe_version"]:
        q.append(f"PWSCF 판 {o['version']} ≠ {ES['qe_version']}")
    if o["after_done"]:
        q.append(f"JOB DONE 뒤 계산 기록 {o['after_done'][:2]}")
    if o["input_name"] != input_name:
        q.append(f"입력 이름 {o['input_name']} ≠ {input_name}")
    if o["nat"] != ES["nat"] or o["nat"] != len(inp["symbols"]):
        q.append(f"원자 수 {o['nat']} ≠ {ES['nat']}")
    for k in ("ecutwfc", "ecutrho"):
        if o[k] is None or abs(o[k] - ES[k]) > 1e-6:
            q.append(f"{k} {o[k]} ≠ {ES[k]}")
    if o["xc"] is None or o["xc"][:4] != ["SLA", "PW", "PBX", "PBC"]:
        q.append(f"교환상관 {o['xc']} ≠ PBE")
    if o["spin_polarized"] or "SPIN UP" in txt:
        q.append("스핀 분극 출력 — 이 도구 범위 밖")
    got = {d["el"]: d for d in o["pp"]}
    present = sorted(set(inp["symbols"]))
    if sorted(got) != present or len(o["pp"]) != len(present):
        q.append(f"유사포텐셜 원소 {sorted(got)} ≠ {present}")
    for el in present:
        d, pl = got.get(el), pp.get(el) or {}
        if d and (d["file"] != D.PP[el] or d["md5"] != pl.get("md5") or d["zval"] is None
                  or abs(d["zval"] - float(pl.get("z_valence") or -1)) > 1e-6):
            q.append(f"유사포텐셜 {el}: {d['file']} · md5 {d['md5'][:8]} · Zval {d['zval']} ≠ 계획")
    cnt = Counter(inp["symbols"])
    expect = sum(cnt[el] * float((pp.get(el) or {}).get("z_valence") or 0) for el in present) - ES["tot_charge"]
    if o["nelec"] is None or abs(o["nelec"] - expect) > 1e-6 or abs(expect - ES["nelec"]) > 1e-6:
        q.append(f"전자 수 {o['nelec']} ≠ 기대 {expect:g} (= {ES['nelec']})")
    cin = np.asarray(inp["cell"], float)
    if o["cell_A"] is None or np.abs(np.asarray(o["cell_A"]) - cin).max() > 1e-4:
        q.append("출력의 셀 축이 입력과 다르다")
    ini = o["initial"]
    if ini is None or ini["symbols"] != list(inp["symbols"]):
        q.append("출력의 처음 좌표 · 원소 순서를 못 읽었거나 입력과 다르다")
    elif np.abs(np.asarray(ini["cart_A"]) - np.asarray(inp["frac"], float) @ cin).max() > 1e-4:
        q.append("출력의 처음 좌표가 입력 좌표와 다르다")
    if o["prefixes"] and o["prefixes"] != [inp["keys"].get("prefix")]:
        q.append(f"출력의 prefix {o['prefixes']} ≠ 입력 {inp['keys'].get('prefix')}")
    q += occupation_problems(txt)
    nk, kl = _klist_fixed(txt)
    o2 = dict(o)
    o2["klist"] = kl
    q += D.kmesh_problems(o2, inp["k"])
    return q


def scf_problems(path, inp, pp) -> tuple:
    """02_scf.out (fixed · 3×2×1) → (문제 목록, 기록)."""
    o = D.parse_pw_out(path)
    txt = Path(path).read_bytes().decode("utf-8", errors="replace")
    q = _common_problems(o, txt, inp, pp, "02_scf.in")
    many = {k: c for k, c in o["once"].items() if c != 1}
    if many:
        q.append(f"설정 줄이 한 번씩이 아니다 {many}")
    if o["conv_thr"] is None or abs(o["conv_thr"] / ES["scf"]["conv_thr"] - 1) > 1e-6:
        q.append(f"conv_thr {o['conv_thr']} ≠ {ES['scf']['conv_thr']}")
    if not o["scf_converged"]:
        q.append("SCF 수렴 아님")
    if o["n_scf"] != 1 or o["E_Ry"] is None:
        q.append(f"'!' 총에너지 {o['n_scf']} 번 (한 번 · 유한해야)")
    h = D._line(txt, r"highest occupied level \(ev\):[ \t]*(\S+)")
    hl = D._line(txt, r"highest occupied, lowest unoccupied level \(ev\):[ \t]*(\S+)[ \t]+(\S+)")
    if h is None and hl is None:
        q.append("'highest occupied level' 줄이 없다 (fixed 점유 SCF 의 증거)")
    it = D._line(txt, r"convergence has been achieved in[ \t]*(\S+)[ \t]+iterations", int)
    rec = {"scf_iterations": it, "homo_scf_eV": (hl[0] if hl else h), "nk": o.get("nk") or _klist_fixed(txt)[0],
           "wall": o["wall"], "gpu": o["gpu"], "sha256": o["sha256"]}
    return q, rec


def bands_table(txt, nbnd, nk):
    """nscf 띠 블록 → (k 직교 좌표 (nk×3), 고유값 (nk×nbnd)) · 블록 수 · 값 수 · 유한성이 맞지 않으면 (None, 이유)."""
    hs = list(_RX_BANDHDR.finditer(txt))
    if len(hs) != nk:
        return None, f"띠 블록 {len(hs)} 개 ≠ k 점 {nk}"
    K, E = [], []
    for h in hs:
        ks = h.group(1)
        kv = D._toks([ks[i * 7:(i + 1) * 7].strip() for i in range(3)])
        lines = txt[h.end():].split("\n")[1:]
        vals, started = [], False
        for ln in lines:
            if not ln.strip():
                if started:
                    break
                continue
            started = True
            v = D._toks(ln.split())
            if v is None:
                return None, f"띠 값 줄 {ln.strip()[:40]!r} 이 유한한 숫자가 아니다"
            vals += v
            if len(vals) >= nbnd:
                break
        if kv is None or len(vals) != nbnd:
            return None, f"띠 블록 값 {len(vals)} 개 ≠ nbnd {nbnd} (또는 k 좌표를 못 읽음)"
        K.append(kv)
        E.append(vals)
    return (np.array(K), np.array(E)), None


def nscf_problems(path, inp, pp) -> tuple:
    """03_nscf_gap.out (fixed · 7×4×2 · nbnd 388) → (문제 목록, 기록 · 띠 표)."""
    o = D.parse_pw_out(path)
    txt = Path(path).read_bytes().decode("utf-8", errors="replace")
    q = _common_problems(o, txt, inp, pp, "03_nscf_gap.in")
    many = {k: c for k, c in o["once"].items() if c != (0 if k == "conv_thr" else 1)}
    if many:
        q.append(f"설정 줄 개수가 nscf 꼴이 아니다 {many} (scf convergence threshold 0 · 나머지 1)")
    if txt.count("Band Structure Calculation") != 1 or txt.count("End of band structure calculation") != 1:
        q.append("'Band Structure Calculation' · 'End of band structure calculation' 이 한 번씩이 아니다 (nscf 출력이 아니다)")
    if o["n_scf"] != 0:
        q.append(f"nscf 출력에 '!' 총에너지 {o['n_scf']} 번 — SCF 출력이다")
    nb = D._line(txt, r"number of Kohn-Sham states=[ \t]*(\S+)", int)
    if nb != ES["nscf"]["nbnd"]:
        q.append(f"nbnd {nb} ≠ {ES['nscf']['nbnd']}")
    if nb is not None and nb <= ES["nocc"]:
        q.append(f"nbnd {nb} ≤ 점유 {ES['nocc']} — 빈 밴드가 없어 CBM 을 못 본다")
    eth = re.findall(r"ethr =[ \t]*(\S+),", txt)
    want = max(QE_NSCF_ETHR_FLOOR, 0.1 * min(1e-2, ES["nscf"]["conv_thr"] / ES["nelec"]))
    ev = [D._tok(x) for x in eth]
    if not ev or any(x is None for x in ev) or any(abs(x / want - 1) > 0.01 for x in ev):
        q.append(f"ethr {eth[:2]} ≠ max(1e-13, 0.1·conv_thr/nelec) = {want:.2e} (다른 conv_thr 의 nscf)")
    hl = re.findall(r"highest occupied, lowest unoccupied level \(ev\):", txt)
    if len(hl) != 1:
        q.append(f"'highest occupied, lowest unoccupied level' 줄 {len(hl)} 번 (fixed 점유 · 빈 밴드가 있는 nscf 면 한 번)")
    nk, kl = _klist_fixed(txt)
    tab, why = (None, "k 점 수를 못 읽었다") if not nk else bands_table(txt, nb or 0, nk)
    if tab is None:
        q.append(f"띠 표 — {why}")
    elif kl is None or np.abs(tab[0] - np.array([r[:3] for r in kl], float)).max() > 1e-4:
        q.append("띠 블록의 k (F7.4) 가 k 목록과 같은 순서 · 값이 아니다")
    rec = {"nk": nk, "nbnd": nb, "davidson_not_converged_lines": len(re.findall(r"eigenvalues not converged", txt)),
           "wall": o["wall"], "gpu": o["gpu"], "sha256": o["sha256"], "klist": kl}
    return q, rec, tab, txt


def gap_record(txt, tab, rec):
    """띠틈 — extract_gap.gap_from_text (QE 줄과 띠 블록 재계산의 0.002 eV 대조) + 이 도구의 띠 표로 한 번 더. 못 서면 SystemExit."""
    try:
        r = EG.gap_from_text(txt)
    except ValueError as e:
        raise SystemExit(f"⛔ 띠틈 판독 실패 — {e}")
    q = []
    if r["spin_polarized"]:
        q.append("스핀분극")
    if r["qe_check"] != "일치":
        q.append(f"QE HOMO/LUMO 대조 {r['qe_check']}")
    if r["n_occ_up"] != ES["nocc"] or r["nbnd"] != ES["nscf"]["nbnd"] or r["nk"] != ES["nscf"]["nk"]:
        q.append(f"점유 {r['n_occ_up']} · nbnd {r['nbnd']} · 블록 {r['nk']} ≠ {ES['nocc']} · {ES['nscf']['nbnd']} · {ES['nscf']['nk']}")
    K, E = tab
    vbm, cbm = float(E[:, ES["nocc"] - 1].max()), float(E[:, ES["nocc"]].min())
    if abs(vbm - r["vbm"]) > 1e-9 or abs(cbm - r["cbm"]) > 1e-9:
        q.append("띠 표의 VBM · CBM 이 extract_gap 과 다르다 (판독 경로가 갈린다)")
    if not (cbm > vbm):
        q.append(f"CBM {cbm:.4f} ≤ VBM {vbm:.4f} — fixed 점유 절연체 가정이 안 선다 (금속 · 반금속 · 점유 오류)")
    if q:
        raise SystemExit("⛔ 띠틈 — " + " · ".join(q))
    ik_v, ik_c = int(E[:, ES["nocc"] - 1].argmax()), int(E[:, ES["nocc"]].argmin())
    return {"VBM_eV": vbm, "CBM_eV": cbm, "gap_eV": cbm - vbm, "qe_homo_eV": r["qe_homo"], "qe_lumo_eV": r["qe_lumo"],
            "qe_check": r["qe_check"], "nk": r["nk"], "nbnd": r["nbnd"], "n_occ": r["n_occ_up"],
            "k_VBM_cart_2pi_alat": K[ik_v].tolist(), "k_CBM_cart_2pi_alat": K[ik_c].tolist(),
            "direct": bool(ik_v == ik_c), "method": GAP_METHOD,
            "davidson_not_converged_lines": rec["davidson_not_converged_lines"]}


def gap_provenance_problems(g) -> list:
    """띠틈 기록의 출처 — fixed-occ nscf 고유값만 (DOS 문턱 · smearing · tetrahedra 값은 받지 않는다)."""
    q = []
    m = str((g or {}).get("method") or "")
    if not m.startswith("fixed-occupation nscf eigenvalues"):
        q.append(f"띠틈 방법 {m[:60]!r} — fixed-occ nscf 고유값이 아니다")
    if re.search(r"dos[ _-]?threshold|DOS<|문턱|smear|tetra", m, re.I) and "NOT DOS threshold" not in m:
        q.append("DOS 문턱 · smearing · tetrahedra 띠틈은 받지 않는다 (CLAUDE.md 띠틈 규칙)")
    for k in ("VBM_eV", "CBM_eV", "gap_eV"):
        v = (g or {}).get(k)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
            q.append(f"{k} 가 유한한 숫자가 아니다")
    return q


def projwfc_problems(path, tab, klist, nbnd) -> tuple:
    """06_projwfc.out — 같은 k (nscf 의 k 목록 · 소수 7 자리 — 띠 블록 머리의 F7.4 가 아니다) · 같은 고유값이어야
    (다른 nscf 의 파동함수로 만든 PDOS 를 거른다)."""
    b = Path(path).read_bytes()
    q = []
    try:
        txt = b.decode("utf-8")
    except UnicodeDecodeError as e:
        return [f"projwfc 출력 바이트 손상 ({e.reason})"], {}
    if txt.count("Program PROJWFC v.") != 1 or f"Program PROJWFC v.{ES['qe_version']}" not in txt:
        q.append(f"'Program PROJWFC v.{ES['qe_version']}' 머리가 한 번이 아니다")
    if txt.count("JOB DONE") != 1:
        q.append(f"projwfc JOB DONE {txt.count('JOB DONE')} 번")
    _, E = tab
    K = np.array([row[:3] for row in klist], float)
    ks = list(_RX_PJ_K.finditer(txt))
    if len(ks) != len(K):
        q.append(f"projwfc k 블록 {len(ks)} 개 ≠ nscf {len(K)}")
        return q, {}
    worst = 0.0
    for i, m in enumerate(ks):
        kv = D._toks(m.groups())
        if kv is None or np.abs(np.array(kv) - K[i]).max() > ES["k_match"]:
            q.append(f"projwfc k {i + 1} 좌표 {m.groups()} ≠ nscf {K[i].round(4).tolist()}")
            break
        end = ks[i + 1].start() if i + 1 < len(ks) else len(txt)
        es = [(int(x.group(1)), D._tok(x.group(2))) for x in _RX_PJ_E.finditer(txt, m.end(), end)]
        if [n for n, _ in es] != list(range(1, nbnd + 1)) or any(v is None for _, v in es):
            q.append(f"projwfc k {i + 1}: 고유값 번호가 1…{nbnd} 이 아니거나 유한한 숫자가 아니다")
            break
        d = float(np.abs(np.array([v for _, v in es]) - E[i]).max())
        worst = max(worst, d)
        if d > ES["eig_match_eV"]:
            q.append(f"projwfc k {i + 1}: 고유값이 nscf 와 {d:.4f} eV 다르다 (> {ES['eig_match_eV']}) — 다른 계산의 파동함수")
            break
    sp = D._line(txt, r"Spilling Parameter:[ \t]*(\S+)")
    return q, {"eig_max_diff_eV": worst, "spilling": sp, "sha256": hashlib.sha256(b).hexdigest()}


def _read_table(path, ncol):
    """'#' 머리 + 줄마다 정확히 ncol 개의 유한한 숫자 — 한 줄이라도 아니면 None (건너뛰지 않는다)."""
    rows = []
    for ln in Path(path).read_bytes().decode("utf-8").splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        v = D._toks(ln.split())
        if v is None or len(v) != ncol:
            return None
        rows.append(v)
    return np.array(rows) if rows else None


def pdos_read(job_dir, prefix, symbols):
    """projwfc 산출 → (E 격자, 총 DOS (dos 열), 원소별 ldos 합, 기록) · 원자 1…nat 모두 · 원소 이름 = 구조 · 격자 같음 · ΔE 0.01."""
    jd = Path(job_dir)
    tot = _read_table(jd / f"{prefix}.pdos_tot", 3)
    if tot is None:
        raise SystemExit(f"⛔ {prefix}.pdos_tot 가 없거나 줄마다 유한한 숫자 셋 (E · dos · pdos) 이 아니다")
    E = tot[:, 0]
    dE = np.diff(E)
    if len(E) < 10 or np.abs(dE - ES["projwfc"]["DeltaE_eV"]).max() > 1e-6:
        raise SystemExit(f"⛔ {prefix}.pdos_tot 에너지 격자가 ΔE {ES['projwfc']['DeltaE_eV']} eV 등간격이 아니다")
    by_el = {el: np.zeros_like(E) for el in set(symbols)}
    seen, files = set(), []
    for f in sorted(jd.glob(f"{prefix}.pdos_atm#*")):
        m = _RX_PDOS.search(f.name)
        if not m or not f.name.startswith(prefix + ".pdos_atm#"):
            raise SystemExit(f"⛔ PDOS 파일 이름 {f.name} 이 projwfc 꼴이 아니다")
        ia, el, l = int(m.group(1)), m.group(2), m.group(4)
        if not 1 <= ia <= len(symbols) or symbols[ia - 1] != el:
            raise SystemExit(f"⛔ {f.name}: 원자 {ia} 의 원소 {el} ≠ 구조 {symbols[ia - 1] if 1 <= ia <= len(symbols) else '범위 밖'}")
        t = _read_table(f, 2 + _NM[l])
        if t is None or len(t) != len(E) or np.abs(t[:, 0] - E).max() > 1e-9:
            raise SystemExit(f"⛔ {f.name}: 열 수 · 격자가 pdos_tot 와 다르다")
        by_el[el] += t[:, 1]
        seen.add(ia)
        files.append((f.name, _sha_file(f)))
    if seen != set(range(1, len(symbols) + 1)):
        miss = sorted(set(range(1, len(symbols) + 1)) - seen)
        raise SystemExit(f"⛔ PDOS 파일이 없는 원자 {len(miss)} 개 (예: {miss[:5]}) — 원자 1…{len(symbols)} 이 다 있어야")
    digest = hashlib.sha256("\n".join(f"{n} {s}" for n, s in files).encode()).hexdigest()
    rec = {"pdos_tot_sha256": _sha_file(jd / f"{prefix}.pdos_tot"), "pdos_atm_files": len(files),
           "pdos_atm_digest": digest, "E_range_eV": [float(E[0]), float(E[-1])]}
    return E, tot[:, 1], by_el, rec


def _trap(x, y):
    return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2.0)


def window_grid(window):
    if [float(w) for w in window] != ES["window_eV"]:
        raise SystemExit(f"⛔ 창 {list(window)} ≠ 카드 창 {ES['window_eV']} eV — 그림 · 평균류 지표 · CSV 는 같은 창 하나만 (CLAUDE.md)")
    n = int(round((ES["window_eV"][1] - ES["window_eV"][0]) / ES["grid_eV"]))
    return np.round(ES["window_eV"][0] + ES["grid_eV"] * np.arange(n + 1), 10)


def window_stats(x, y, window) -> dict:
    """창 안 평균류 기록 (판정 아님) — 적분 (states) · 가중 평균 에너지 (E − VBM). 창은 카드 창과 같아야 한다."""
    g = window_grid(window)
    if len(x) != len(g) or np.abs(np.asarray(x) - g).max() > 1e-9:
        raise SystemExit("⛔ 평균류 지표의 격자가 카드 창 격자와 다르다")
    s = _trap(g, y)
    return {"states_in_window": s, "mean_E_minus_VBM_eV": (_trap(g, g * y) / s) if s > 0 else None}


def read(plan_path, window, out=None):
    g = window_grid(window)                                   # 창은 맨 먼저 — 다른 창이면 출력을 보기도 전에 멈춘다
    plan, base, targets = rebind_plan(plan_path)
    out = Path(out) if out else base / "es_verdict.json"
    gap_path, csv_path = base / "es_gap.json", base / "es_dos_pdos_origin.csv"
    for p in (out, gap_path, csv_path):
        if p.exists():
            raise SystemExit(f"⛔ {p} 가 이미 있다 — 덮지 않는다")
    pp = plan["pseudo"]["files"]
    rows, cols, bad = [], {}, []
    for t, j in zip(targets, plan["jobs"]):
        jd = base / "es" / j["job"]
        need = ["02_scf.out", "03_nscf_gap.out", "06_projwfc.out", f"{j['job']}.pdos_tot"]
        miss = [n for n in need if not (jd / n).is_file()]
        if miss:
            raise SystemExit(f"⛔ {j['job']}: 출력 누락 {miss} — 누락은 실패가 아니다 · 다 돈 뒤 판독한다")
        inp2, inp3 = D.parse_pw_in(jd / "02_scf.in"), D.parse_pw_in(jd / "03_nscf_gap.in")
        q2, r2 = scf_problems(jd / "02_scf.out", inp2, pp)
        q3, r3, tab, t3 = nscf_problems(jd / "03_nscf_gap.out", inp3, pp)
        q = [f"02: {x}" for x in q2] + [f"03: {x}" for x in q3]
        if tab is not None and not q3:
            q6, r6 = projwfc_problems(jd / "06_projwfc.out", tab, r3["klist"], ES["nscf"]["nbnd"])
            q += [f"06: {x}" for x in q6]
        if q:
            bad.append(f"{j['job']}: " + " · ".join(q[:4]))
            continue
        gr = gap_record(t3, tab, r3)
        if gap_provenance_problems(gr):
            raise SystemExit("⛔ 띠틈 기록 출처 — " + " · ".join(gap_provenance_problems(gr)))
        rg = jd / "gap.json"                                  # 실행기 (run_sei_dft → extract_gap) 가 쓴 것 — 있으면 같아야
        runner_gap = None
        if rg.is_file():
            rj = json.loads(rg.read_bytes().decode("utf-8"))
            rq = gap_provenance_problems({"method": rj.get("method"), "VBM_eV": rj.get("vbm"), "CBM_eV": rj.get("cbm"),
                                          "gap_eV": rj.get("gap")})
            if rq or abs(rj["vbm"] - gr["VBM_eV"]) > ES["runner_gap_tol_eV"] or abs(rj["cbm"] - gr["CBM_eV"]) > ES["runner_gap_tol_eV"]:
                raise SystemExit(f"⛔ {j['job']}: 실행기 gap.json 이 이 판독과 다르다 ({rq[:1] or 'VBM · CBM 차'}) — 띠틈 출처가 둘로 갈린다")
            runner_gap = {"sha256": _sha_file(rg), "agrees_within_eV": ES["runner_gap_tol_eV"]}
        E, dos, by_el, rp = pdos_read(jd, j["job"], t["atoms"].get_chemical_symbols())
        vbm, cbm = gr["VBM_eV"], gr["CBM_eV"]
        mid = 0.5 * (vbm + cbm)
        m = E <= mid
        nval = _trap(E[m], dos[m]) if m.sum() > 1 else float("nan")
        if not math.isfinite(nval) or abs(nval - ES["nelec"]) > ES["valence_count_tol"]:
            raise SystemExit(f"⛔ {j['job']}: ∫ DOS (띠틈 가운데까지) = {nval:.2f} ≠ 전자 {ES['nelec']} ± {ES['valence_count_tol']} — "
                             "에너지 영점 · 점유 · DOS 파일이 서로 맞지 않는다")
        Erel = E - vbm
        if Erel[0] > g[0] + 1e-9 or Erel[-1] < g[-1] - 1e-9:
            raise SystemExit(f"⛔ {j['job']}: PDOS 에너지 범위 {Erel[0]:.2f}…{Erel[-1]:.2f} 가 창 {ES['window_eV']} 을 다 덮지 않는다")
        F = j["family"]
        cols[(F, "total")] = np.interp(g, Erel, dos)
        stats = {"total": window_stats(g, cols[(F, "total")], window)}
        for el in EL_ORDER:
            cols[(F, el)] = np.interp(g, Erel, by_el[el])
            stats[el] = window_stats(g, cols[(F, el)], window)
        outs = {n: D._entry(jd / n, base) for n in ("02_scf.out", "03_nscf_gap.out", "05_dos.out", "06_projwfc.out")
                if (jd / n).is_file()}
        rows.append({"family": F, "job": j["job"], "relax_job": j["relax_job"], "name": j["name"], "gap": gr,
                     "scf": r2, "nscf": {k: v for k, v in r3.items() if k != "klist"}, "projwfc": r6, "pdos": rp,
                     "valence_count": nval, "window_stats": stats, "outputs": outs, "runner_gap_json": runner_gap,
                     "lineage": {"relax_output": j["relax_output"], "relaxed_xyz": j["relaxed_xyz"],
                                 "parent_structure": j["parent_structure"], "parent_sp_job": j["parent_sp_job"]}})
    if bad:
        raise SystemExit(f"⛔ 출력 검사 실패 {len(bad)} 건 — 판독하지 않는다 (아무것도 안 썼다):\n  " + "\n  ".join(bad))
    gap_obj = {"kind": KIND_GAP, "tools": _tools(), "plan": D._entry(Path(plan_path).resolve(), base),
               "method": GAP_METHOD, "comparison_group": ES["comparison_group"],
               "rows": [{"family": r["family"], "job": r["job"], **{k: r["gap"][k] for k in
                         ("VBM_eV", "CBM_eV", "gap_eV", "nk", "nbnd", "n_occ", "qe_check", "direct", "method")}} for r in rows],
               "scope": ("선택한 가족 대표 구조 (9 단계 ③ 고정 기준 셀 이온 이완 · 가족마다 하나) 의 PBE fixed-occ nscf 띠틈 — "
                         "'가족의 띠틈' 으로 일반화하지 않는다 · 안정성 (11a · 11b) 구조와 다른 구조다")}
    hdr = ["E_minus_VBM_eV"] + [f"{F}_{'total_DOS' if k == 'total' else k + '_PDOS'}_states_per_eV"
                                for F in FAM for k in ["total"] + EL_ORDER]
    lines = ["# b2o3 B-O placement, stage 12b — total DOS (projwfc dos column) + element PDOS (sum of ldos) as computed "
             f"(Gaussian {ES['projwfc']['degauss_Ry']} Ry = 0.05 eV, dE {ES['grid_eV']} eV), declared window "
             f"{ES['window_eV'][0]:g}..{ES['window_eV'][1]:g} eV relative to each family's own VBM. Gaps are fixed-occupation nscf "
             "eigenvalues (es_gap.json), NOT read off these curves. QE 7.4.1 PBE 52/520 Ry, ours."]
    for r in rows:
        lines.append(f"# {r['family']} {r['job']}: VBM {r['gap']['VBM_eV']:.4f} eV, CBM {r['gap']['CBM_eV']:.4f} eV, gap "
                     f"{r['gap']['gap_eV']:.4f} eV (nscf 7x4x2, {r['gap']['nk']} k, nbnd {r['gap']['nbnd']}); parent relax "
                     f"{r['relax_job']} sha256 {r['lineage']['relax_output']['sha256'][:16]}")
    lines.append(",".join(hdr))
    for i, x in enumerate(g):
        lines.append(f"{x:.2f}," + ",".join(f"{cols[(F, k)][i]:.6g}" for F in FAM for k in ["total"] + EL_ORDER))
    csv_text = "\n".join(lines) + "\n"
    verdict = {"kind": KIND_VERDICT, "tools": _tools(), "plan": D._entry(Path(plan_path).resolve(), base),
               "contract": ES, "rows": rows, "window_eV": ES["window_eV"],
               "files": {"gap": {"rel": gap_path.name, "sha256": D._text_sha(D._dumps(gap_obj))},
                         "csv": {"rel": csv_path.name, "sha256": D._text_sha(csv_text)}},
               "comparison_note": ("비교군 gap-fixedocc-eigenvalue-v1 (방법 같음 · PP 이름 · 바이트 = 9 단계 계획) — 정본 +B2O3 "
                                   "1.9671 eV 와 다른 점: 컷오프 52/520 (정본 기록 b2o3_dos_gap.json 60/480) · 셀 1×2×5 (정본 1×1×10) · "
                                   "구조 = DFT 고정 기준 셀 이온 이완 (정본 = 6 월 UMA 챔피언) · k 7×4×2 30 점 (정본 7×7×1 25 점) — "
                                   "견줄지 · 어떤 꼬리표로 견줄지는 사용자 결정 (이 도구는 견주지 않는다)"),
               "rel_base": "rows 의 rel 은 이 계획 폴더 기준"}
    _commit(base, {gap_path.name: D._dumps(gap_obj), csv_path.name: csv_text}, verdict, out)
    return verdict


# ───────────────────────── selftest ─────────────────────────
def _fake_header(inp, *, version="7.4.1", input_name, nbnd, mode, smear=False, pp=None, kmesh=None, nelec=None):
    """이 도구가 읽는 줄만 QE 7.4.1 꼴로 (머리 · PP · 처음 좌표 · k 목록) — 9 단계 _fake_out 과 같은 줄 모양 + fixed 점유 k 줄."""
    cell = inp["cell"]
    alat = float(np.linalg.norm(cell[0])) / D.BOHR_A
    A = cell / (alat * D.BOHR_A)
    vol = abs(np.linalg.det(cell)) / D.BOHR_A ** 3
    present = [e for e in D.SPECIES if e in set(inp["symbols"])]
    ne = sum(inp["symbols"].count(el) * pp[el]["z_valence"] for el in present) if nelec is None else nelec
    L = [f"     Program PWSCF v.{version} starts on  1Dec2026 at 10:00:00 ", "", f"     Reading input from {input_name}", "",
         f"     lattice parameter (alat)  =      {alat:.4f}  a.u.", f"     unit-cell volume          =    {vol:.4f} (a.u.)^3",
         f"     number of atoms/cell      =           {len(inp['symbols'])}",
         f"     number of electrons       =       {ne:.2f}", f"     number of Kohn-Sham states=          {nbnd}",
         f"     kinetic-energy cutoff     =      {ES['ecutwfc']:.4f}  Ry",
         f"     charge density cutoff     =     {ES['ecutrho']:.4f}  Ry"]
    if mode == "scf":
        L += [f"     scf convergence threshold =      {ES['scf']['conv_thr']:.1E}", "     mixing beta               =       0.3000"]
    L += ["     Exchange-correlation=  SLA  PW   PBX  PBC", "                           (   1   4   3   4   0   0   0)", "",
          "     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank", "",
          f"     celldm(1)=  {alat:.6f}  celldm(2)=   0.000000  celldm(3)=   0.000000", "",
          "     crystal axes: (cart. coord. in units of alat)"]
    for n, row in enumerate(A, 1):
        L.append(f"               a({n}) = (  {row[0]:.6f}  {row[1]:.6f}  {row[2]:.6f} )  ")
    L.append("")
    for n, el in enumerate(present, 1):
        L += [f"     PseudoPot. # {n} for {el:<2} read from file:", f"     /x/pseudo/{D.PP[el]}",
              f"     MD5 check sum: {pp[el]['md5']}", f"     Pseudo is Ultrasoft, Zval = {pp[el]['z_valence']:4.1f}", ""]
    L += ["   Cartesian axes", "", "     site n.     atom                  positions (alat units)"]
    for n, (s, x) in enumerate(zip(inp["symbols"], inp["frac"] @ cell), 1):
        t = x / (alat * D.BOHR_A)
        L.append(f"        {n}           {s}  tau(   {n}) = (   {t[0]:.7f}   {t[1]:.7f}   {t[2]:.7f}  )")
    kl = D._kpts_tr(kmesh or inp["k"])
    Ainv_T = np.linalg.inv(A).T
    L.append("")
    L.append(f"     number of k points=    {len(kl)}" + ("  Gaussian smearing, width (Ry)=  0.0100" if smear else ""))
    L.append("                       cart. coord. in units 2pi/alat")
    carts = []
    for n, (f, w) in enumerate(kl, 1):
        k = np.asarray(f, float) @ Ainv_T
        carts.append(k)
        L.append(f"        k({n:5d}) = ( {k[0]:11.7f} {k[1]:11.7f} {k[2]:11.7f}), wk = {w:11.7f}")
    L += ["", "     Dense  grid:  3285041 G-vectors     FFT dimensions: (  96, 192, 486)", "",
          "     Estimated max dynamical RAM per process >      24.00 GB", ""]
    return L, carts, [w for _, w in kl]


def _fake_eigs(nk, seed, vbm=2.4, cbm=4.4):
    """가짜 고유값 (nk × 388) — 점유 298 은 [VBM−8.4, VBM] · 빈 90 은 [CBM, CBM+0.9] · VBM · CBM 은 정확히 한 k 에서."""
    rng = np.random.default_rng(seed)
    v = np.linspace(vbm - 8.4, vbm, ES["nocc"])
    c = np.linspace(cbm, cbm + 0.9, ES["nscf"]["nbnd"] - ES["nocc"])
    E = []
    for i in range(nk):
        dv = 0.0 if i == 3 else -rng.uniform(0.001, 0.05)
        dc = 0.0 if i == 5 else rng.uniform(0.001, 0.05)
        E.append(np.concatenate([v + dv, c + dc]))
    return np.round(np.array(E), 4)


def _fake_scf_out(inp_path, pp, *, smear=False, conv=True, homo=2.40, nelec=None):
    inp = D.parse_pw_in(inp_path)
    L, _, _ = _fake_header(inp, input_name="02_scf.in", nbnd=ES["nocc"], mode="scf", smear=smear, pp=pp, nelec=nelec)
    pre = inp["keys"]["prefix"]
    L += ["     Starting wfcs are  570 randomized atomic wfcs", "",
          "     convergence has been achieved in  15 iterations" if conv else
          "     convergence NOT achieved after 200 iterations: stopping", ""]
    L += [f"     highest occupied level (ev):     {homo:.4f}", "",
          "!    total energy              =   -2622.12345678 Ry", ""]
    if smear:
        L += ["     the Fermi energy is     3.4000 ev", ""]
    L += [f"     Writing all to output data dir ./tmp/{pre}.save/", "", "     PWSCF        :  1h 2m CPU      1h 5m WALL", "",
          "   JOB DONE.", "=------------------------------------------------------------------------------="]
    return "\n".join(L) + "\n"


def _fake_nscf_out(inp_path, pp, eig, *, kmesh=None, nbnd=None, qe_line=True, smear=False, ethr=None, spin=False,
                   append=False, qe_shift=0.0):
    inp = D.parse_pw_in(inp_path)
    nb = nbnd or ES["nscf"]["nbnd"]
    L, carts, _ = _fake_header(inp, input_name="03_nscf_gap.in", nbnd=nb, mode="nscf", smear=smear, pp=pp, kmesh=kmesh)
    pre = inp["keys"]["prefix"]
    et = ethr if ethr is not None else max(QE_NSCF_ETHR_FLOOR, 0.1 * ES["nscf"]["conv_thr"] / ES["nelec"])
    L += ["     The potential is recalculated from file :", f"     ./tmp/{pre}.save/charge-density", "",
          "     Starting wfcs are  570 randomized atomic wfcs", "", "     Band Structure Calculation",
          "     Davidson diagonalization with overlap", "", f"     ethr =  {et:.2E},  avg # of iterations = 31.2", "",
          "     total cpu time spent up to now is     3600.0 secs", "", "     End of band structure calculation", ""]
    if spin:
        L.append(" ------ SPIN UP ------------")
    for k, e in zip(carts, eig[:len(carts)]):
        e = e[:nb]
        L += ["", "          k =" + "".join(f"{x:7.4f}" for x in k) + " ( 96000 PWs)   bands (ev):", ""]
        L += ["  " + "".join(f"{x:9.4f}" for x in e[i:i + 8]) for i in range(0, len(e), 8)]
    L.append("")
    E = np.array([e[:nb] for e in eig[:len(carts)]])
    if smear:
        L += ["     the Fermi energy is     3.4000 ev", ""]
    elif qe_line:
        if nb > ES["nocc"]:
            L.append(f"     highest occupied, lowest unoccupied level (ev):  {E[:, ES['nocc'] - 1].max():10.4f}"
                     f"{E[:, ES['nocc']].min() + qe_shift:10.4f}")
        else:
            L.append(f"     highest occupied level (ev):  {E[:, ES['nocc'] - 1].max():10.4f}")
    L += ["", f"     Writing all to output data dir ./tmp/{pre}.save/", "", "     PWSCF        :  2h 2m CPU      2h 5m WALL", "",
          "   JOB DONE.", "=------------------------------------------------------------------------------="]
    t = "\n".join(L) + "\n"
    return t + t if append else t


def _fake_projwfc(eig, carts, *, bump=0.0, version="7.4.1"):
    L = [f"     Program PROJWFC v.{version} starts on  1Dec2026 at 12:00:00 ", "", "     Atomic states used for projection", ""]
    for i, (k, e) in enumerate(zip(carts, eig)):
        L.append(" k = " + "".join(f"{x:14.10f}" for x in k))
        for b, v in enumerate(e, 1):
            vv = v + (bump if (i == 2 and b == 100) else 0.0)
            L += [f"==== e({b:4d}) = {vv:11.5f} eV ==== ", "     psi = 1.000*[#   1]+", "    |psi|^2 = 1.000"]
    L += ["", "Lowdin Charges: ", "    Spilling Parameter:   0.0100", "", "   JOB DONE."]
    return "\n".join(L) + "\n"


def _fake_pdos(jd, prefix, symbols, eig, wk, *, scale=1.0, drop=None, rename=None):
    sig = ES["projwfc"]["degauss_Ry"] * D.RY_EV
    lo, hi = float(eig.min()) - 3 * sig - 0.2, float(eig.max()) + 3 * sig + 0.2
    E = np.round(np.arange(round(lo, 2), hi, 0.01), 2)
    dos = np.zeros_like(E)
    for w, e in zip(wk, eig):
        dos += w * np.exp(-((E[:, None] - e[None, :]) / sig) ** 2 / 2).sum(1) / (sig * math.sqrt(2 * math.pi))
    dos *= scale
    n = len(symbols)
    Path(jd, f"{prefix}.pdos_tot").write_text("# E (eV)  dos(E)    pdos(E)\n" + "".join(
        f"{x:8.3f}{y:11.3E}{0.98 * y:11.3E}\n" for x, y in zip(E, dos)))
    for ia, el in enumerate(symbols, 1):
        if drop == ia:
            continue
        nm = rename if (rename and ia == 1) else el
        l = 0.98 * dos / n
        Path(jd, f"{prefix}.pdos_atm#{ia}({nm})_wfc#1(s)").write_text("# E (eV)  ldos(E)  pdos(E)\n" + "".join(
            f"{x:8.3f}{y:11.3E}{y:11.3E}\n" for x, y in zip(E, l)))


def _fake_stage9(root):
    """selftest · 실행기 끝-끝 시험용 가짜 9 단계 폴더 (판 고정 도구의 입력 · 가짜 출력 생성기로) → (s9, PP 폴더, PP 기록, 원소 목록, 이완 잡)."""
    from ase import Atoms
    root = Path(root)
    host = REPO / "db" / "structures" / "modelc_V0_k663.xyz"
    pdir = root / "pseudo"
    pdir.mkdir()
    for el in D.SPECIES:
        D._write_fake_pp(pdir, el)
    ps = D.pseudo_record(pdir)
    cell, _ = D.reference_cell(host)
    s9 = root / "s9"
    (s9 / "relaxed").mkdir(parents=True)
    tools9 = {"dft_tool": {"path": "/x/b2o3_bo_dft.py", "sha256": PINNED_DFT_SHA256},
              "readout_tool": {"path": "/x/r.py", "sha256": D.PINNED_RD_SHA256}}
    D._dump({"kind": D.KIND_PLAN, "tools": tools9, "pseudo": ps, "contract": D.DFT}, s9 / "dft_plan.json")
    D._dump({"kind": D.KIND_SP, "tools": tools9, "plan": D._entry(s9 / "dft_plan.json", s9)}, s9 / "sp_verdict.json")
    syms = [el for el in D.SPECIES for _ in range(D.DFT["composition"][el])]
    jobs_rx, rows, relaxed, targets = [], [], {}, []
    for i, (F, rank) in enumerate(zip(FAM, (40, 15, 39))):
        rng = np.random.default_rng(100 + i)
        a = Atoms(syms, scaled_positions=rng.uniform(0, 1, (len(syms), 3)), cell=cell, pbc=True)
        job = f"rx_{TAG[F]}_cfg{rank:04d}"
        d = s9 / "relax" / job
        d.mkdir(parents=True)
        t = D.pw_input_text(a, prefix=job, calc="relax", k=D.DFT["k_main"], pseudo_dir=ps["dir"], tstress=True)
        D._write_bytes(d / "scf.in", t)
        D._write_bytes(d / "scf.out", D._fake_out(d / "scf.in", E_list=[-2254.0, -2254.2, -2254.3], stage="relax",
                                                  pp=ps["files"], P_kbar=0.4))
        o = D.parse_pw_out(d / "scf.out")
        inp = D.parse_pw_in(d / "scf.in")
        a2 = Atoms(o["final"]["symbols"], scaled_positions=np.array(o["final"]["xyz"]), cell=inp["cell"], pbc=True)
        D._write_bytes(s9 / "relaxed" / f"{job}.xyz", D._xyz_text(a2))
        par = {"rel": f"../s8/{job}.xyz", "sha256": "0" * 64}
        jobs_rx.append({"job": job, "family": F, "name": f"cfg{rank:04d}_x", "rank": rank, "parent_sp_job": f"sp_{TAG[F]}_1",
                        "structure": par, "input_sha256": D._sha(d / "scf.in")})
        rows.append({"job": job, "family": F, "name": f"cfg{rank:04d}_x", "output": D._entry(d / "scf.out", s9)})
        fe = D._entry(s9 / "relaxed" / f"{job}.xyz", s9)
        relaxed[F] = {"job": job, "file": fe, "parent_structure": par, "parent_sp_job": f"sp_{TAG[F]}_1"}
        targets.append({"family": F, **fe, "parent_structure": par})
    D._dump({"kind": D.KIND_KP, "tools": tools9, "sp_verdict": D._entry(s9 / "sp_verdict.json", s9), "triggered": False,
             "jobs_relax": jobs_rx}, s9 / "kprobe_verdict.json")
    D._dump({"kind": D.KIND_RX, "tools": tools9, "prev": D._entry(s9 / "kprobe_verdict.json", s9), "rows": rows,
             "relaxed": relaxed, "eos": {"skip_eos": True}, "electronic_targets": targets}, s9 / "relax_verdict.json")
    return s9, pdir, ps, syms, jobs_rx


def _selftest() -> int:
    import shutil
    import tempfile
    res = []

    def chk(cond, msg):
        res.append(bool(cond))
        print(("  ✓ " if cond else "  ✗ ") + msg)

    def refuses(fn, *a, want=None, **k):
        try:
            fn(*a, **k)
        except SystemExit as e:
            s = str(e)
            return (want is None) or (want in s), s
        return False, "멈추지 않았다"

    root = Path(tempfile.mkdtemp(prefix="b2o3es_"))
    try:
        s9, pdir, ps, syms, jobs_rx = _fake_stage9(root)
        chk(D.out_problems(D.parse_pw_out(s9 / "relax" / jobs_rx[0]["job"] / "scf.out"),
                           D.parse_pw_in(s9 / "relax" / jobs_rx[0]["job"] / "scf.in"), stage="relax", pp=ps["files"],
                           V0=D.DFT["ref_cell"]["V0_A3"]) == [], "준비: 가짜 9 단계 이완 출력이 판 고정 검사를 통과한다 (시험 전제)")

        # ── 양성: prepare · 결정론 · 입력 꼴 ──
        out = root / "es_v1"
        plan = prepare(s9, pdir, out, probe=True)
        chk((out / "es_plan.json").is_file() and len(plan["jobs"]) == 3, "양성: prepare → 계획 · 잡 3")
        j0 = plan["jobs"][0]["job"]
        t2 = (out / "es" / j0 / "02_scf.in").read_text()
        t3 = (out / "es" / j0 / "03_nscf_gap.in").read_text()
        chk("occupations = 'fixed'" in t2 and "smearing" not in t2 and "degauss" not in t2 and "tprnfor" not in t2
            and "3 2 1 0 0 0" in t2, "양성: 02 = fixed · smearing 없음 · 힘 없음 · k 3 2 1")
        chk("calculation = 'nscf'" in t3 and "nbnd = 388" in t3 and "7 4 2 0 0 0" in t3 and "conv_thr = 1.0d-10" in t3
            and "occupations = 'fixed'" in t3, "양성: 03 = nscf · fixed · nbnd 388 · k 7 4 2 · conv_thr 1e-10")
        p2 = (out / "probe" / "p2_nscf_proxy.in").read_text()
        chk("calculation = 'scf'" in p2 and "nbnd = 388" in p2 and "7 4 2 0 0 0" in p2, "양성: 프로브 대리 입력 (scf · nbnd 388 · 7 4 2)")
        chk([ln for ln in t2.splitlines() if ln.startswith("  ") and len(ln.split()) == 4][-1] ==
            [ln for ln in (s9 / "relax" / jobs_rx[0]["job"] / "scf.in").read_text().splitlines()
             if ln.startswith("  ") and len(ln.split()) == 4][-1], "양성: 구조 줄 = 9 단계 이완 입력 꼴 (최종 좌표 = 이완 출력)")
        out_b = root / "es_v1b"
        prepare(s9, pdir, out_b, probe=True)
        chk(all((out / "es" / j["job"] / n).read_bytes() == (out_b / "es" / j["job"] / n).read_bytes()
                for j in plan["jobs"] for n in j["inputs"]), "양성: 결정론 — 두 번 만든 입력이 바이트까지 같다")
        ok, s = refuses(prepare, s9, pdir, out, probe=True, want="이미 있다")
        chk(ok, "⛔음성: 계획이 이미 있으면 덮지 않는다")
        chk(main(["check", "--plan", str(out / "es_plan.json")]) == 0, "양성: check — 계획 다시 결속 (입력 바이트 = 계획)")
        bak = (out / "es" / j0 / "06_projwfc.in").read_bytes()
        (out / "es" / j0 / "06_projwfc.in").write_bytes(bak.replace(b"DeltaE = 0.01", b"DeltaE = 0.02"))
        ok, s = refuses(main, ["check", "--plan", str(out / "es_plan.json")], want="디스크의 입력")
        chk(ok, "⛔음성: check — projwfc 입력을 바꿨다 (ΔE 0.02) → 거부")
        (out / "es" / j0 / "06_projwfc.in").write_bytes(bak)

        # ── 가짜 12 단계 출력 ──
        fakes = {}

        def make_outputs(o_dir, **kw):
            for i, j in enumerate(plan["jobs"]):
                jd = o_dir / "es" / j["job"]
                inp3 = D.parse_pw_in(jd / "03_nscf_gap.in")
                _, carts, wk = _fake_header(inp3, input_name="03_nscf_gap.in", nbnd=388, mode="nscf", pp=ps["files"])
                eig = _fake_eigs(len(carts), 7 + i)
                fakes[j["job"]] = (eig, carts, wk)
                D._write_bytes(jd / "02_scf.out", _fake_scf_out(jd / "02_scf.in", ps["files"]))
                D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"], eig))
                D._write_bytes(jd / "06_projwfc.out", _fake_projwfc(eig, carts))
                D._write_bytes(jd / "05_dos.out", "     Program DOS v.7.4.1 starts\n   JOB DONE.\n")
                _fake_pdos(jd, j["job"], syms, eig, wk)
        make_outputs(out)
        v = read(out / "es_plan.json", [-8, 0])
        r0 = v["rows"][0]
        chk(abs(r0["gap"]["VBM_eV"] - 2.4) < 1e-9 and abs(r0["gap"]["CBM_eV"] - 4.4) < 1e-9 and r0["gap"]["qe_check"] == "일치",
            "양성: 띠틈 = 고유값 (VBM 2.4 · CBM 4.4 · QE 줄 일치)")
        chk(abs(r0["valence_count"] - 596) <= 1.0, f"양성: ∫ DOS 가운데까지 = {r0['valence_count']:.2f} ≈ 596")
        csv = (out / "es_dos_pdos_origin.csv").read_text().splitlines()
        dat = [ln for ln in csv if not ln.startswith("#")]
        chk(dat[0].startswith("E_minus_VBM_eV,F_B_total_DOS_states_per_eV,F_B_Li_PDOS") and len(dat) == 802
            and dat[1].startswith("-8.00,") and dat[-1].startswith("0.00,"), "양성: CSV = −8.00…0.00 (801 줄) · 가족 × (총 + 원소 6)")
        chk(all("NOT read off" in csv[0] for _ in [0]) and (out / "es_gap.json").is_file(), "양성: CSV 머리 · es_gap.json")
        g = json.loads((out / "es_gap.json").read_text())
        chk(not gap_provenance_problems({**g["rows"][0], "method": g["method"]}), "양성: es_gap.json 출처 = fixed-occ 고유값")
        ok, s = refuses(read, out / "es_plan.json", [-8, 0], want="이미 있다")
        chk(ok, "⛔음성: 판정이 이미 있으면 덮지 않는다")

        # ── 음성: 판독 (새 폴더마다 같은 계획 · 한 가지만 깬다) ──
        case_n = [0]

        def fresh(mut):
            """새 계획 폴더 (같은 입력) + 기준 출력 사본 → 한 가지만 깬다."""
            case_n[0] += 1
            d = root / f"case{case_n[0]}"
            prepare(s9, pdir, d)
            for j in plan["jobs"]:
                src, dst = out / "es" / j["job"], d / "es" / j["job"]
                for f in src.iterdir():
                    if f.name not in j["inputs"] and f.name != "gap.json":
                        shutil.copy2(f, dst / f.name)
            jd = d / "es" / plan["jobs"][1]["job"]
            mut(jd, plan["jobs"][1]["job"])
            return d

        def rd(d, window=(-8, 0)):
            return read(d / "es_plan.json", list(window))

        def sub(path, a, b, count=1):
            t = Path(path).read_text()
            assert a in t, (path, a)
            Path(path).write_text(t.replace(a, b, count))

        J1 = plan["jobs"][1]["job"]
        d = fresh(lambda jd, j: sub(jd / "02_scf.out", f"number of k points=    4\n",
                                    "number of k points=    4  Gaussian smearing, width (Ry)=  0.0100\n"))
        ok, s = refuses(rd, d, want="smearing")
        chk(ok, "⛔음성: smearing SCF 출력 → 거부 (fixed 점유 아님)")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], smear=True)))
        ok, s = refuses(rd, d, want="smearing")
        chk(ok, "⛔음성: smearing nscf (Fermi 줄 · HOMO/LUMO 줄 없음) → 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], qe_line=False)))
        ok, s = refuses(rd, d, want="highest occupied, lowest unoccupied")
        chk(ok, "⛔음성: QE HOMO/LUMO 줄 없는 nscf → 거부 (DOS 로 대신하지 않는다)")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], qe_shift=0.01)))
        ok, s = refuses(rd, d, want="QE HOMO/LUMO 대조")
        chk(ok, "⛔음성: QE HOMO/LUMO 줄이 띠 블록 재계산과 0.01 eV 어긋난다 → 거부 (점유 해석 · 판독 경로가 갈린다)")
        chk(bool(gap_provenance_problems({"method": "DOS threshold 0.5 states/eV", "VBM_eV": 2.4, "CBM_eV": 4.2, "gap_eV": 1.8})),
            "⛔음성: DOS 문턱 띠틈 기록 → 출처 검사에서 거부")

        def dos_gap_json(jd, j):
            D._write_bytes(jd / "gap.json", json.dumps({"tag": j, "vbm": 2.4, "cbm": 4.1, "gap": 1.7,
                                                        "method": "DOS threshold (legacy)"}))
        d = fresh(dos_gap_json)
        ok, s = refuses(rd, d, want="갈린다")
        chk(ok, "⛔음성: 잡 폴더의 gap.json 이 DOS 문턱 값 → 거부 (띠틈 출처가 둘)")

        def runner_gap_json(jd, j):
            e = fakes[j][0]
            D._write_bytes(jd / "gap.json", json.dumps({"tag": j, "vbm": float(e[:, 297].max()), "cbm": float(e[:, 298].min()),
                                                        "gap": 2.0, "method": "fixed-occupation nscf eigenvalues (NOT DOS threshold)"}))
        d = fresh(runner_gap_json)
        chk(rd(d)["rows"][1]["runner_gap_json"] is not None, "양성: 실행기 gap.json (extract_gap) 이 같으면 통과 · 기록")
        d = fresh(lambda jd, j: None)
        ok, s = refuses(rd, d, window=(-10, 0), want="창")
        chk(ok, "⛔음성: 창 −10..0 → 거부 (카드 창 −8..0 하나)")
        ok, s = refuses(window_stats, window_grid([-8, 0]), np.ones(801), [-8, 1], want="창")
        chk(ok, "⛔음성: 평균류 지표를 다른 창 (−8..1) 으로 → 거부")
        ok, s = refuses(window_stats, np.linspace(-8, 0, 401), np.ones(401), [-8, 0], want="격자")
        chk(ok, "⛔음성: 평균류 지표 격자가 카드 격자가 아니면 → 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], kmesh=[3, 2, 1])))
        ok, s = refuses(rd, d, want="격자")
        chk(ok, "⛔음성: nscf k 가 3×2×1 → 거부 (요청 7×4×2 를 덮지 않는다)")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], nbnd=298)))
        ok, s = refuses(rd, d, want="nbnd")
        chk(ok, "⛔음성: nbnd 298 (= 점유 · 빈 밴드 없음) → 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], ethr=1.0e-12)))
        ok, s = refuses(rd, d, want="ethr")
        chk(ok, "⛔음성: ethr 가 conv_thr 1e-10 의 값이 아니면 → 거부 (다른 수렴 문턱의 nscf)")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], ethr=0.1 * 1e-10 / ES["nelec"])))
        ok, s = refuses(rd, d, want="ethr")
        chk(ok, "⛔음성: ethr 1.68e-14 (바닥 아래 — QE 7.4.1 이 찍을 수 없는 값) → 거부")
        chk(_fake_nscf_out(d / "es" / plan["jobs"][0]["job"] / "03_nscf_gap.in", ps["files"], fakes[plan["jobs"][0]["job"]][0]).count("ethr =  1.00E-13,") == 1,
            "양성: 가짜 출력의 ethr 줄이 실측 (12-28 · 세 잡 모두 1.00E-13) 과 같은 꼴이다")
        old = next(iter(READS_PLANS_OF))
        d = fresh(lambda jd, j: None)
        sub(d / "es_plan.json", _sha_file(SELF), old)
        chk(len(rd(d)["rows"]) == 3 and json.loads((d / "es_plan.json").read_text())["tools"]["es_tool"]["sha256"] == old,
            "양성: 꼴만 고치기 앞 판 (12-01) 이 만든 계획을 이어 읽는다 (계획 파일은 그대로)")
        d = fresh(lambda jd, j: None)
        sub(d / "es_plan.json", _sha_file(SELF), "0" * 64)
        ok, s = refuses(rd, d, want="판과 다르다")
        chk(ok, "⛔음성: 모르는 판이 만든 계획 → 거부")
        d = fresh(lambda jd, j: None)
        sub(d / "es_plan.json", _sha_file(PINNED_DFT), old)
        ok, s = refuses(rd, d, want="pinned_dft_tool")
        chk(ok, "⛔음성: 이어 읽기는 이 도구의 판에만 — 판 고정 모듈의 자리에 옛 지문이 있으면 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], append=True)))
        ok, s = refuses(rd, d, want="실행이 2")
        chk(ok, "⛔음성: 이어 붙인 nscf 출력 (실행 둘) → 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "03_nscf_gap.out", _fake_nscf_out(jd / "03_nscf_gap.in", ps["files"],
                                                                                     fakes[j][0], spin=True)))
        ok, s = refuses(rd, d, want="스핀 분극 출력")
        chk(ok, "⛔음성: 스핀분극 nscf → 이 도구의 범위 검사에서 거부 (extract_gap 의 거부에 기대지 않는다)")
        d = fresh(lambda jd, j: D._write_bytes(jd / "06_projwfc.out",
                                               _fake_projwfc(fakes[j][0], [k + 0.001 for k in fakes[j][1]])))
        ok, s = refuses(rd, d, want="projwfc k")
        chk(ok, "⛔음성: projwfc 의 k 좌표가 nscf k 목록과 다르다 → 거부")
        d = fresh(lambda jd, j: D._write_bytes(jd / "06_projwfc.out", _fake_projwfc(fakes[j][0], fakes[j][1], bump=0.01)))
        ok, s = refuses(rd, d, want="고유값이 nscf")
        chk(ok, "⛔음성: projwfc 고유값이 nscf 와 0.01 eV 다르다 → 거부 (다른 계산의 파동함수)")
        d = fresh(lambda jd, j: Path(jd / f"{j}.pdos_atm#7(Li)_wfc#1(s)").unlink())
        ok, s = refuses(rd, d, want="PDOS 파일이 없는 원자")
        chk(ok, "⛔음성: 원자 하나의 PDOS 파일이 없다 → 거부")
        d = fresh(lambda jd, j: _fake_pdos(jd, j, syms, fakes[j][0], fakes[j][2], scale=1.01))
        ok, s = refuses(rd, d, want="∫ DOS")
        chk(ok, "⛔음성: DOS 가 1 % 크다 (∫ = 602) → 거부 (영점 · 점유 · 파일이 서로 안 맞는다)")
        d = fresh(lambda jd, j: sub(jd / "02_scf.out", "convergence has been achieved in  15 iterations",
                                    "convergence NOT achieved after 200 iterations: stopping"))
        ok, s = refuses(rd, d, want="SCF 수렴 아님")
        chk(ok, "⛔음성: SCF 미수렴 → 거부")
        d = fresh(lambda jd, j: Path(jd / "03_nscf_gap.out").unlink())
        ok, s = refuses(rd, d, want="누락")
        chk(ok, "⛔음성: nscf 출력 누락 → 판독 안 함 (누락 ≠ 실패)")
        d = fresh(lambda jd, j: sub(jd / "03_nscf_gap.in", "nbnd = 388", "nbnd = 400"))
        ok, s = refuses(rd, d, want="디스크의 입력")
        chk(ok, "⛔음성: 디스크의 nscf 입력을 바꿨다 → 거부 (계획과 바이트 대조)")
        d = fresh(lambda jd, j: sub(jd / "02_scf.out", f"MD5 check sum: {ps['files']['B']['md5']}", "MD5 check sum: " + "f" * 32))
        ok, s = refuses(rd, d, want="유사포텐셜 B")
        chk(ok, "⛔음성: 출력의 PP md5 가 9 단계 계획과 다르다 → 거부")

        # ── 음성: prepare (9 단계 사슬 · 구조 · PP) ──
        def s9_copy(mut):
            case_n[0] += 1
            c = root / f"s9_{case_n[0]}"
            shutil.copytree(s9, c)
            mut(c)
            return c
        c = s9_copy(lambda c: sub(c / "relaxed" / f"{jobs_rx[0]['job']}.xyz", "Li ", "Li  ", 1))
        ok, s = refuses(prepare, c, pdir, root / "p1", want="sha256")
        chk(ok, "⛔음성: relaxed xyz 를 바꿨다 → 거부 (기록 sha256)")

        def eos_hold(c):
            r = json.loads((c / "relax_verdict.json").read_text())
            r["eos"]["skip_eos"] = False
            r["electronic_targets"] = None
            D._dump(r, c / "relax_verdict.json")
        c = s9_copy(eos_hold)
        ok, s = refuses(prepare, c, pdir, root / "p2", want="EOS")
        chk(ok, "⛔음성: EOS 보류 판정 (대상 null) → 거부")

        def tamper_out(c):
            p = c / "relax" / jobs_rx[1]["job"] / "scf.out"
            p.write_text(p.read_text().replace("bfgs converged in", "bfgs conver9ed in"))
            r = json.loads((c / "relax_verdict.json").read_text())
            r["rows"][1]["output"] = D._entry(p, c)
            D._dump(r, c / "relax_verdict.json")
        c = s9_copy(tamper_out)
        ok, s = refuses(prepare, c, pdir, root / "p3", want="판 고정 검사")
        chk(ok, "⛔음성: 이완 출력이 판 고정 검사에 걸린다 (bfgs converged 줄 깨짐 · 기록 sha 는 맞춰도) → 거부")

        def xyz_mismatch(c):
            j = jobs_rx[2]["job"]
            from ase.io import read as aread
            a = aread(str(c / "relaxed" / f"{j}.xyz"))
            a.positions[0, 0] += 1e-4
            D._write_bytes(c / "relaxed" / f"{j}.xyz", D._xyz_text(a))
            r = json.loads((c / "relax_verdict.json").read_text())
            r["relaxed"]["F_free"]["file"] = D._entry(c / "relaxed" / f"{j}.xyz", c)
            r["electronic_targets"][2].update(D._entry(c / "relaxed" / f"{j}.xyz", c))
            D._dump(r, c / "relax_verdict.json")
        c = s9_copy(xyz_mismatch)
        ok, s = refuses(prepare, c, pdir, root / "p4", want="바이트까지")
        chk(ok, "⛔음성: relaxed xyz 가 이완 최종 좌표와 1e-4 Å 다르다 (기록은 맞춤) → 거부")
        pbad = root / "pseudo_bad"
        shutil.copytree(pdir, pbad)
        D._write_fake_pp(pbad, "O", extra="<!-- other bytes -->\n")
        ok, s = refuses(prepare, s9, pbad, root / "p5", want="유사포텐셜")
        chk(ok, "⛔음성: PP 바이트가 9 단계 계획과 다르다 → 거부")
        c = s9_copy(lambda c: sub(c / "kprobe_verdict.json", '"triggered": false', '"triggered": true'))
        ok, s = refuses(prepare, c, pdir, root / "p6", want="sha256")
        chk(ok, "⛔음성: 탐침 판정을 손댔다 (발동 · 기록 sha 어긋남) → 거부")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    n_ok = sum(res)
    print(f"selftest: {n_ok}/{len(res)} {'PASS' if n_ok == len(res) else 'FAIL'}")
    return 0 if n_ok == len(res) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    a = sp.add_parser("prepare")
    a.add_argument("--stage9", required=True, help="9 단계 폴더 (relax_verdict.json · kprobe · sp · dft_plan · relaxed · relax)")
    a.add_argument("--pseudo_dir", required=True)
    a.add_argument("--out_dir", required=True)
    a.add_argument("--probe", action="store_true", help="검사용 프로브 입력 둘 (probe/ · 결과에 안 쓴다)")
    c = sp.add_parser("check", help="계획만 다시 결속 (9 단계 사슬 · PP · 입력 바이트) — GPU 를 띄우기 직전 확인 · 출력은 안 본다")
    c.add_argument("--plan", required=True)
    b = sp.add_parser("read")
    b.add_argument("--plan", required=True)
    b.add_argument("--window", nargs=2, type=float, required=True, help="카드 창 −8 0 (다르면 멈춘다)")
    b.add_argument("--out")
    x = ap.parse_args(argv)
    if x.selftest:
        return _selftest()
    if x.cmd == "prepare":
        p = prepare(x.stage9, x.pseudo_dir, x.out_dir, probe=x.probe)
        print(f"  계획 {Path(x.out_dir) / 'es_plan.json'} · sha256 {D._sha(Path(x.out_dir) / 'es_plan.json')[:16]}")
        for j in p["jobs"]:
            print(f"  {j['family']:6s} {j['job']} ← {j['relax_job']} (이완 출력 {j['relax_output']['sha256'][:16]} · "
                  f"구조 {j['relaxed_xyz']['sha256'][:16]})")
        if p.get("probe_inputs"):
            print("  검사용 프로브 입력: " + " · ".join(f"{k} {v[:12]}" for k, v in p["probe_inputs"].items()))
        print("  ⚠ 운영값은 제안 (개정 7 비준 전) — GPU run 은 비준 뒤")
        return 0
    if x.cmd == "check":
        plan, base, targets = rebind_plan(x.plan)
        print(f"  계획 결속 OK · sha256 {D._sha(x.plan)[:16]} · 잡 {[j['job'] for j in plan['jobs']]} · 입력 바이트 = 계획")
        return 0
    if x.cmd == "read":
        v = read(x.plan, x.window, x.out)
        for r in v["rows"]:
            print(f"  {r['family']:6s} {r['job']} · 띠틈 기록 es_gap.json · ∫DOS {r['valence_count']:.2f} · "
                  f"Davidson 경고 줄 {r['gap']['davidson_not_converged_lines']} · spilling {r['projwfc'].get('spilling')}")
        print("  → es_gap.json · es_dos_pdos_origin.csv · es_verdict.json (띠틈은 fixed-occ nscf 고유값 · DOS 문턱 아님)")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
