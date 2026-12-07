#!/usr/bin/env python3
"""REQ03B r2 확인 스크립트 — 요청문_03 트랙 B 사전등록 초안 r2 (결과 0 건 · LAMMPS 0 · 시뮬레이션 0 걸음).

읽기만 한다 (파일 쓰기 · 하위 프로세스 · 네트워크 없음 · 표준 라이브러리만):
  - 초안 (기본 = docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md · --draft 로 다른 판)
  - docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json
        (agy 의 상류 LAMMPS 소스 발췌 · 고치지 않음 · 상류 원문은 받지 않는다)
  - docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/_repro_ours_20261207/lammps_excerpt_vs_upstream_ours.txt
        (우리 재현 = 발췌 ↔ 상류 원문 글자 대조 출력)
  - docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_summary.json (B3 실측)

명령 (리포 맨 위에서):
  python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py
  python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py --draft <r1 사본>
    (r1 사본 = `git show 37bf0dc11:docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` 를 리포 밖에 저장한 것)

검사 표지:
  [모형] 초안과 무관한 산술 · 작은 해석 모형 · 발췌 글자 대조 (두 판 모두 같은 결과)
  [문서] 초안의 등록 글자를 읽는다 (r1 판이면 FAIL · r2 판이면 PASS 가 기대)
  [규약] 초안이 등록한 규약을 읽어 모형에 넣는다 (r1 규약이면 FAIL · r2 규약이면 PASS 가 기대)

절:
  §0 입력 sha256
  §1 RQ3BR-P101 — 발췌 인용 줄 글자 · 자동 특수 갱신 결정 모형 · 남은 렌즈 겹침 Hertz · G-O pair 규약
  §2 T1b · T1b-음성 · T1c 기대값 (걸음마다 · 전환 걸음 · 칼날 여유 · 한정 등급)
  §3 RQ3BR-P201 — frame average 압축 파단 산술 · 등록
  §4 RQ3BR-P202 — k_s 규약별 아핀 Voigt E_aff · ν_aff · E/d 팔 dt
  §5 RQ3BR-P203 — 횡 경계 M/E · 등록
  §6 RQ3BR-P204 — smooth yes 의 engpot (1.5 W A_b) ↔ ∫F du · 등록
  §7 RQ3BR-P301 — B3 운동학 재현 (`>=` · 1e-11) · 등호 칼날 · 허용치
  §8 RQ3BR-P302 — 그림 (a) 곡선 ⊂ T1 ∪ T2
  §9 RQ3BR-P303 — T8 `run 0` (조화 진동자 VV) · VV dt 표 · 첫 상자 10 λ_ref
  §10 r2 초안 글자 (표지 · 옛 문장 · 새 값)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

N_OK = 0
N_FAIL = 0
FAILS: list[str] = []


def chk(label: str, cond: bool, extra: str = "") -> None:
    global N_OK, N_FAIL
    if cond:
        N_OK += 1
        print(f"[OK]   {label}" + (f" — {extra}" if extra else ""))
    else:
        N_FAIL += 1
        FAILS.append(label)
        print(f"[FAIL] {label}" + (f" — {extra}" if extra else ""))


# ---------------------------------------------------------------- 초안 글자 도구
def live_part(line: str) -> str:
    """한 줄에서 첫 '옛' 앞 (= 지금 유효한 글자).  '옛:' · '옛 (r1):' · '옛 (r0):' 뒤는 틀린 옛 문장이다."""
    i = line.find("옛")
    return line if i < 0 else line[:i]


def live_text(doc: str) -> str:
    return "\n".join(live_part(ln) for ln in doc.splitlines())


def section(doc: str, start: str, stop_prefixes: tuple[str, ...]) -> str:
    out, on = [], False
    for ln in doc.splitlines():
        if ln.startswith(start):
            on = True
        elif on and ln.startswith(stop_prefixes):
            break
        if on:
            out.append(ln)
    return "\n".join(out)


def only_in_old(doc: str, s: str) -> tuple[int, list[str]]:
    """문장 s 가 나오는 자리마다 그 줄의 첫 '옛' 뒤인지."""
    n, bad = 0, []
    for ln in doc.splitlines():
        j = ln.find(s)
        while j >= 0:
            n += 1
            i = ln.find("옛")
            if i < 0 or i > j:
                bad.append(ln)
            j = ln.find(s, j + 1)
    return n, bad


# ---------------------------------------------------------------- 물성 · 단위 (units micro)
E_GPA, NU, R_UM, RHO = 22.06, 0.356, 0.5, 1.64
ES_KPA = E_GPA * 1e6 / (2.0 * (1.0 - NU * NU))      # E* [kPa = pg/(µm µs²)]
HERTZ_C = 4.0 / 3.0 * ES_KPA * math.sqrt(R_UM / 2.0)  # F_H = C δ^1.5 [nN · δ µm]
M_P = 4.0 / 3.0 * math.pi * R_UM ** 3 * RHO            # pg
M_RED = M_P / 2.0


def bond(a_um: float, w_jm2: float):
    """평편 펀치 + 에너지 등가 (smooth no) — §2-2 식 그대로 (micro 단위)."""
    kr = 2.0 * ES_KPA * a_um                  # pg/µs²
    ab = math.pi * a_um * a_um                # µm²
    frc = math.sqrt(2.0 * kr * (w_jm2 * 1e3) * ab)   # nN
    uc = frc / kr                             # µm
    z0 = 2.0 * math.sqrt(R_UM ** 2 - a_um ** 2)
    return kr, ab, frc, uc, z0


def f_hertz(delta_um: float) -> float:
    return HERTZ_C * max(0.0, delta_um) ** 1.5


def u_hertz(delta_um: float) -> float:
    return 0.4 * HERTZ_C * max(0.0, delta_um) ** 2.5     # ∫ F dδ = (2/5) C δ^2.5


def excerpt_lines(exc: dict) -> dict:
    """{경로: {줄번호: 글자}} — 'NNN: ' 접두를 뗀다."""
    out = {}
    for f in exc["files"]:
        d = {}
        for sn in f["snippets"]:
            for c in sn["code"]:
                m = re.match(r"^(\d+): ?(.*)$", c, re.S)
                if m:
                    d[int(m.group(1))] = m.group(2)
        out[f["path"]] = d
    return out


def vv_rel(h: float) -> float:
    """조화 진동자 velocity-Verlet: 참 에너지의 (최대 − 최소)/최소 = (h²/4)/(1 − h²/4) · h = ω dt."""
    q = h * h / 4.0
    return q / (1.0 - q)


def main() -> int:
    here = Path(__file__).resolve().parent
    repo = here.parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", default=str(repo / "docs" / "reviews" / "w_ad_req03_trackB_prereg_draft_20261206.md"))
    args = ap.parse_args()
    doc_p = Path(args.draft)
    exc_p = repo / "docs" / "reviews" / "agy_req03_trackB_r1_recheck_evidence_20261207" / "lammps_098ffdefa525_bpm_excerpt.json"
    rep_p = repo / "docs" / "reviews" / "agy_req03_trackB_r1_recheck_evidence_20261207" / "_repro_ours_20261207" / "lammps_excerpt_vs_upstream_ours.txt"
    b3_p = repo / "docs" / "reviews" / "dft_carbon_peel_front_20261130" / "stepB3_lammps_bpm_summary.json"

    print("=" * 78)
    print("REQ03B r2 확인 스크립트 (트랙 B 사전등록 초안 r2 · LAMMPS 0 · 시뮬레이션 0 걸음)")
    print("=" * 78)

    # ------------------------------------------------------------ §0
    print("\n§0 입력")
    for p in (doc_p, exc_p, rep_p, b3_p):
        b = p.read_bytes()
        try:
            name = p.resolve().relative_to(repo).as_posix()
        except ValueError:
            name = "(리포 밖 초안 사본) " + p.name
        print(f"  {name}  sha256 {hashlib.sha256(b).hexdigest()}  bytes {len(b)}")
    doc = doc_p.read_text(encoding="utf-8")
    live = live_text(doc)
    exc = json.loads(exc_p.read_text(encoding="utf-8"))
    rep = rep_p.read_text(encoding="utf-8")
    b3 = {x["case_id"]: x for x in json.loads(b3_p.read_text(encoding="utf-8"))}
    title = doc.splitlines()[0]
    print(f"  초안 첫 줄: {title[:90]}")
    print(f"  E* = {ES_KPA:.6e} kPa · Hertz 계수 (4/3)E*√(R/2) = {HERTZ_C:.6e} · m = {M_P:.6f} pg · m_red = {M_RED:.6f} pg")

    # ------------------------------------------------------------ §1
    print("\n§1 RQ3BR-P101 — 상류 발췌 인용 줄 · 자동 특수 갱신 · 남은 렌즈 겹침 Hertz · G-O pair 규약")
    chk("[모형] 우리 재현 = 발췌 20 조각이 상류 원문과 글자 같음 (FILES 5/5 · SNIPPETS 20/20)",
        "FILES_CONTENT_MATCH 5/5 · SNIPPETS_SAME 20/20" in rep)
    L = excerpt_lines(exc)
    bb, fx, rot, pg, rst = (L["src/BPM/bond_bpm.cpp"], L["src/BPM/fix_update_special_bonds.cpp"],
                            L["src/BPM/bond_bpm_rotational.cpp"], L["src/GRANULAR/pair_granular.cpp"],
                            L["doc/src/bond_bpm_rotational.rst"])
    cites = [
        ("bond_bpm.cpp", bb, 134, "if (!ignore_special_flag && break_flag) {"),
        ("bond_bpm.cpp", bb, 135, "if (overlay_flag) {"),
        ("bond_bpm.cpp", bb, 145, "With overlay/pair no and break yes, BPM bond styles require Newton bond off"),
        ("bond_bpm.cpp", bb, 148, "force->special_lj[1] != 0.0 || force->special_lj[2] != 1.0 || force->special_lj[3] != 1.0"),
        ("bond_bpm.cpp", bb, 153, "force->special_coul[1] != 1.0"),
        ("bond_bpm.cpp", bb, 165, 'id_fix_update_special_bonds = utils::strdup("BPM_UPDATE_SPECIAL_BONDS");'),
        ("bond_bpm.cpp", bb, 168, "all UPDATE_SPECIAL_BONDS"),
        ("bond_bpm.cpp", bb, 333, "if (break_flag == 0 && overlay_flag == 0)"),
        ("bond_bpm.cpp", bb, 334, "ignore_special_flag = 1;"),
        ("bond_bpm.cpp", bb, 450, "if (check) fix_update_special_bonds->add_broken_bond(i, j);"),
        ("bond_bpm.cpp", bb, 538, "if (!fix_bond_history->stored_flag) {"),
        ("bond_bpm.cpp", bb, 542, "store_data();"),
        ("fix_update_special_bonds.cpp", fx, 51, "mask |= PRE_FORCE;"),
        ("fix_update_special_bonds.cpp", fx, 166, "void FixUpdateSpecialBonds::pre_force(int /*vflag*/)"),
        ("fix_update_special_bonds.cpp", fx, 203, "j &= SPECIALMASK;"),
        ("pair_granular.cpp", pg, 214, "factor_lj = special_lj[sbmask(j)];"),
        ("pair_granular.cpp", pg, 217, "if (factor_lj == 0) continue;"),
        ("bond_bpm_rotational.cpp", rot, 114, "smooth_flag = 1;"),
        ("bond_bpm_rotational.cpp", rot, 118, "frame_style = AVERAGE;"),
        ("bond_bpm_rotational.cpp", rot, 119, "damping_style = DERIVATIVE;"),
        ("bond_bpm_rotational.cpp", rot, 311, "double Fr_elastic_mag = Kr_type * (rc_norm - ri_norm);"),
        ("bond_bpm_rotational.cpp", rot, 334, "Fs_elastic_mag = Ks_type * rc_norm * gamma;"),
        ("bond_bpm_rotational.cpp", rot, 481, "// Breaking criterion (use undamped magnitudes)"),
        ("bond_bpm_rotational.cpp", rot, 482, "double breaking = fabs(Fr_elastic_mag) / Fcr[type]"),
        ("bond_bpm_rotational.cpp", rot, 487, "ebond = 0.5 * (Kr_type * (rc_norm - ri_norm) * (rc_norm - ri_norm) +"),
        ("bond_bpm_rotational.cpp", rot, 564, "Fs_mag = Ks_type * r_mag * gamma;"),
        ("bond_bpm_rotational.cpp", rot, 726, "Includes damping contribution (unlike in average_frame_forces)"),
        ("bond_bpm_rotational.cpp", rot, 727, "breaking = Fr / Fcr[type]"),
        ("bond_bpm_rotational.cpp", rot, 880, "if ((breaking >= 1.0) && break_flag) {"),
        ("bond_bpm_rotational.cpp", rot, 882, "process_broken(i1, i2);"),
        ("bond_bpm_rotational.cpp", rot, 888, "smooth = 1.0 - smooth * smooth;"),
        ("bond_bpm_rotational.cpp", rot, 893, "MathExtra::scale3(smooth, force1on2);"),
        ("bond_bpm_rotational.cpp", rot, 918, "ev_tally_xyz(i1, i2, nlocal, newton_bond, ebond,"),
        ("bond_bpm_rotational.cpp", rot, 1226, "svector[0] = ri_norm;"),
        ("bond_bpm_rotational.cpp", rot, 1243, "return ebond;"),
        ("bond_bpm_rotational.rst", rst, 99, r"\frac{f_r}{f_{r,c}}"),
        ("bond_bpm_rotational.rst", rst, 279, "returns 0.0 for the energy"),
        ("bond_bpm_rotational.rst", rst, 330, "*smooth* = *yes*"),
    ]
    miss = [f"{f} L{n}" for f, d, n, tok in cites if tok not in d.get(n, "")]
    chk(f"[모형] 초안이 인용하는 발췌 줄 {len(cites)} 개의 글자가 발췌와 같다", not miss, ", ".join(miss[:5]))
    kw_block = "\n".join(bb.get(n, "") for n in range(229, 277))
    kws = sorted(set(re.findall(r'strcmp\(arg\[iarg\], "([^"]+)"\)', kw_block)))
    chk("[모형] BondBPM::settings (L229–276) 키워드 = store/local (+ 그 값 id1 … z/ref) · overlay/pair · break 뿐 · ignore_special_flag 를 건드리지 않음",
        set(kws) == {"store/local", "id1", "id2", "time", "x", "y", "z", "x/ref", "y/ref", "z/ref", "overlay/pair", "break"}
        and "ignore_special_flag" not in kw_block, str(kws))
    rst330 = rst.get(330, "")
    chk("[모형] 문서 기본값 (rst L330) = overlay/pair no · smooth yes · break yes · frame average · damping derivative",
        all(t in rst330 for t in ("*overlay/pair* = *no*", "*smooth* = *yes*", "*break* = *yes*",
                                  "*frame* = *average*", "*damping* = *derivative*")))

    def update_fix_created(overlay: bool, brk: bool) -> bool:
        """bond_bpm.cpp L134–173 · L333–334 를 그대로 옮긴 결정."""
        ignore = (not brk) and (not overlay)
        return (not ignore) and brk and (not overlay)

    combos = {(o, b): update_fix_created(o, b) for o in (False, True) for b in (False, True)}
    chk("[모형] 자동 특수 갱신 fix 가 생기는 조합 = overlay/pair no ∧ break yes 하나뿐",
        [k for k, v in combos.items() if v] == [(False, True)],
        " · ".join(f"overlay {'yes' if o else 'no'} break {'yes' if b else 'no'} → {v}" for (o, b), v in combos.items()))

    print("  남은 렌즈 겹침 Hertz (파단 순간 u = u_c · E* 원물성 · R* = R/2 · agy §1 꼴):")
    rows = {}
    for a in (0.10, 0.25, 0.2764, 0.30, 0.40):
        for w in (0.11, 0.43):
            kr, ab, frc, uc, z0 = bond(a, w)
            drem = 2 * R_UM - z0 - uc
            fh, uh = f_hertz(drem), u_hertz(drem)
            rows[(a, w)] = (drem, fh, fh / frc, uh / (w * 1e3 * ab))
            print(f"    a {a:.4f} µm (a/R {a / R_UM:.3f}) W {w:.2f}: δ_rem {drem * 1e3:7.2f} nm · F_H {fh / 1e3:8.2f} µN "
                  f"({fh / frc:5.1f} f_rc) · U_H {uh:10.1f} fJ ({uh / (w * 1e3 * ab):7.1f} W A_b)")
    sub = [rows[(a, w)] for a in (0.25, 0.2764, 0.30) for w in (0.11, 0.43)]
    chk("[모형] a 0.25 · W 0.43: δ_rem 128.80 nm · F_H 389.25 µN = 11.9 f_rc · 237.5 W A_b (agy 와 같음)",
        f"{rows[(0.25, 0.43)][0] * 1e3:.2f}" == "128.80" and f"{rows[(0.25, 0.43)][1] / 1e3:.2f}" == "389.25"
        and f"{rows[(0.25, 0.43)][2]:.1f}" == "11.9" and f"{rows[(0.25, 0.43)][3]:.1f}" == "237.5")
    chk("[모형] a 0.25–0.30 · W 0.11–0.43 범위 = 11.9–33.9 f_rc · 237.5–1,868.6 W A_b (원장 RQ3BR-P101 제목)",
        f"{min(s[2] for s in sub):.1f}" == "11.9" and f"{max(s[2] for s in sub):.1f}" == "33.9"
        and f"{min(s[3] for s in sub):.1f}" == "237.5" and f"{max(s[3] for s in sub):.1f}" == "1868.6")

    sec31 = section(live, "### 3-1.", ("### 3-2.",))
    if "비결합 힘 = 없음 (`pair_style zero`" in sec31:
        rule = "zero"
    elif "비결합 접촉 = `granular` Hertz" in sec31:
        rule = "granular"
    else:
        rule = "unregistered"
    kr, ab, frc, uc, z0 = bond(0.25, 0.43)
    du = 1.5 * uc / 2000
    k_next = 1335
    post = 0.0 if rule == "zero" else f_hertz(2 * R_UM - (z0 + k_next * du))
    print(f"  초안 §3-1 G-O pair 규약 = {rule} · overlay/pair no ∧ break yes → 자동 특수 갱신 {update_fix_created(False, True)}")
    chk("[규약] G-O 파단 다음 걸음 (a 0.25 · W 0.43 · A1335) 의 쌍 힘 = 0 (≤ 1e-12 f_rc)",
        rule != "unregistered" and post <= 1e-12 * frc, f"규약 {rule} · 힘 {post:.4e} nN = {post / frc:.3f} f_rc")
    sec32 = section(live, "### 3-2.", ("### 3-3.",))
    chk("[문서] §3-2 G-O 행에 pair_style zero", "`pair_style zero`" in sec32)

    # ------------------------------------------------------------ §2
    print("\n§2 T1b · T1b-음성 · T1c 기대값 (a 0.25 · W 0.43 · 처방 운동 · 걸음마다)")
    na, nb_steps, g, d3 = 2000, 3000, 0.02, 0.05
    du_b = 2.3 * uc / nb_steps
    dx = (g + d3) / nb_steps
    print(f"  k_r {kr:.6e} · A_b {ab:.6f} µm² · f_rc {frc:.6e} nN · u_c {uc:.6e} µm · z0 {z0:.6f} µm")
    print(f"  단계 A {na} 걸음 Δu {du:.6e} µm · 단계 B {nb_steps} 걸음 Δu_B {du_b:.6e} µm (2.3 u_c) · Δx {dx:.6e} µm (g {g} + d3 {d3})")

    def rho_class(r: float) -> str:
        return "none" if r < 0.1 else ("qualified" if r < 1.0 else "pure_bond_network")

    # 걸음 표 만들기
    states = []
    broken_at = None
    for ph, nsteps in (("A", na), ("B", nb_steps)):
        for k in range(1, nsteps + 1):
            if ph == "A":
                z2, x3 = z0 + k * du, 2 * R_UM + g
            else:
                z2, x3 = z0 + na * du - k * du_b, 2 * R_UM + g - k * dx
            r12, r13, r23 = z2, x3, math.hypot(x3, z2)
            b = kr * abs(r12 - z0) / frc
            if broken_at is None and b >= 1.0:
                broken_at = (ph, k)
            broken = broken_at is not None
            f2 = 0.0 if broken else -kr * (r12 - z0)
            nb_broken = int(broken and r12 < 2 * R_UM)
            pen = [2 * R_UM - r for r in (r13, r23) if r < 2 * R_UM]
            nb_never = len(pen)
            dmax = max(pen) if pen else 0.0
            closure = (z0 - r12) / uc if (broken and r12 < z0) else 0.0
            rho_nb = f_hertz(dmax) / frc
            rho = max(rho_nb, closure)
            neg2 = (f_hertz(2 * R_UM - r12) if (broken and (ph, k) != broken_at) else 0.0)
            neg3 = f_hertz(2 * R_UM - r13)
            states.append(dict(ph=ph, k=k, r12=r12, x3=x3, f2=f2, broken=broken, nb_broken=nb_broken,
                               nb_never=nb_never, n_nb=nb_broken + nb_never, dmax=dmax, closure_flag=int(broken and r12 < z0),
                               rho_cl=closure, rho_nb=rho_nb, cls=rho_class(rho), neg2=neg2, neg3=neg3))

    def first(pred):
        for s in states:
            if pred(s):
                return (s["ph"], s["k"])
        return None

    last_intact = max((s for s in states if not s["broken"]), key=lambda s: (s["ph"], s["k"]))
    tr = {
        "파단": broken_at,
        "n_nb_overlap_broken 0→1": first(lambda s: s["nb_broken"] == 1),
        "n_nb_overlap_never 0→1": first(lambda s: s["nb_never"] == 1),
        "n_nonbonded_overlap =2": first(lambda s: s["n_nb"] == 2),
        "균열 닫힘 r12<r0": first(lambda s: s["closure_flag"] == 1),
        "ρ_nb ≥ 0.1": first(lambda s: s["rho_nb"] >= 0.1),
        "ρ_nb ≥ 1": first(lambda s: s["rho_nb"] >= 1.0),
        "ρ_cl ≥ 0.1": first(lambda s: s["rho_cl"] >= 0.1),
        "등급 qualified": first(lambda s: s["cls"] == "qualified"),
        "등급 pure_bond_network": first(lambda s: s["cls"] == "pure_bond_network"),
    }
    for k, v in tr.items():
        print(f"  전환 {k:26s}: {v[0]}{v[1]}" if v else f"  전환 {k}: 없음")
    end = states[-1]
    print(f"  끝 (B{nb_steps}): 깊이 {end['dmax'] * 1e3:.6f} nm · ρ_nb {end['rho_nb']:.6f} · ρ_cl {end['rho_cl']:.6f} · 등급 {end['cls']}"
          f" · n_nonbonded_overlap {end['n_nb']}")
    # 칼날 여유 (전환 문턱과 걸음 사이 거리)
    d01 = (0.1 * frc / HERTZ_C) ** (2.0 / 3.0)
    d1 = (1.0 * frc / HERTZ_C) ** (2.0 / 3.0)
    marg = {
        "x3 − 2R": min(abs(s["x3"] - 2 * R_UM) for s in states),
        "r12 − r0 (B)": min(abs(s["r12"] - z0) for s in states if s["ph"] == "B"),
        "깊이 − δ(ρ 0.1)": min(abs((2 * R_UM - s["x3"]) - d01) for s in states if s["ph"] == "B"),
        "깊이 − δ(ρ 1)": min(abs((2 * R_UM - s["x3"]) - d1) for s in states if s["ph"] == "B"),
        "닫힘 − 0.1 u_c": min(abs((z0 - s["r12"]) - 0.1 * uc) for s in states if s["ph"] == "B"),
        "B − 1 (A)": min(abs(kr * abs(s["r12"] - z0) / frc - 1.0) for s in states if s["ph"] == "A"),
    }
    print("  칼날 여유 (걸음 위치와 문턱의 최소 거리 · µm, 마지막은 B 무차원): "
          + " · ".join(f"{k} {v:.3e}" for k, v in marg.items()))
    print(f"  δ(ρ_nb 0.1) = {d01 * 1e3:.4f} nm · δ(ρ_nb 1) = {d1 * 1e3:.4f} nm")
    chk("[모형] T1b 결합 = A1333 까지 · A1334 파단 (T1 과 같음 · `>=`)",
        broken_at == ("A", 1334) and last_intact["ph"] == "A" and last_intact["k"] == 1333,
        f"마지막 결합 F/f_rc {-last_intact['f2'] / frc:.12f}")
    chk("[모형] T1b 파단 뒤 (A1334–B3000) 쌍 힘 0 (pair_style zero)",
        all(s["f2"] == 0.0 for s in states if s["broken"]))
    chk("[모형] T1b 전환 = broken A1334 · never B858 · =2 B858 · 닫힘 B1957 · ρ_nb 0.1 B1086 · 1 B1916 · ρ_cl 0.1 B2087",
        tr["n_nb_overlap_broken 0→1"] == ("A", 1334) and tr["n_nb_overlap_never 0→1"] == ("B", 858)
        and tr["n_nonbonded_overlap =2"] == ("B", 858) and tr["균열 닫힘 r12<r0"] == ("B", 1957)
        and tr["ρ_nb ≥ 0.1"] == ("B", 1086) and tr["ρ_nb ≥ 1"] == ("B", 1916) and tr["ρ_cl ≥ 0.1"] == ("B", 2087))
    chk("[모형] T1b 등급 = A1334 부터 none (깨진 쌍 r12 > r0) · qualified B1086 · pure_bond_network B1916",
        tr["등급 qualified"] == ("B", 1086) and tr["등급 pure_bond_network"] == ("B", 1916))
    chk("[모형] T1b 끝값 = 깊이 50.000 nm · ρ_nb 2.8829 · ρ_cl 0.8000 · n_nonbonded_overlap 2",
        f"{end['dmax'] * 1e3:.3f}" == "50.000" and f"{end['rho_nb']:.4f}" == "2.8829"
        and f"{end['rho_cl']:.4f}" == "0.8000" and end["n_nb"] == 2)
    pos_min = min(v for k, v in marg.items() if k != "B − 1 (A)")
    chk("[모형] T1b 칼날 없음 — 위치 문턱 여유 ≥ 1e-7 µm (배정밀도 위치 반올림 ~1e-15 µm 의 10⁸ 배 이상) · B 여유 ≥ 1e-4",
        pos_min >= 1e-7 and marg["B − 1 (A)"] >= 1e-4, f"최소 위치 여유 {pos_min:.3e} µm · B 여유 {marg['B − 1 (A)']:.3e}")
    s1334 = next(s for s in states if s["ph"] == "A" and s["k"] == 1334)
    s1335 = next(s for s in states if s["ph"] == "A" and s["k"] == 1335)
    print(f"  T1b-음성 (granular Hertz): A1334 F₂ = {s1334['neg2']:.3f} · A1335 F₂,z = {s1335['neg2']:.6e} nN "
          f"= {s1335['neg2'] / 1e3:.2f} µN = {s1335['neg2'] / frc:.4f} f_rc · 끝 1–2 {end['neg2'] / 1e3:.2f} µN · 1–3 {end['neg3'] / 1e3:.2f} µN ({end['neg3'] / frc:.4f} f_rc)")
    chk("[모형] T1b-음성 기대 = A1334 0 · A1335 389.2 µN (11.92 f_rc) · B 끝 1–3 94.14 µN (2.88 f_rc)",
        s1334["neg2"] == 0.0 and f"{s1335['neg2'] / 1e3:.1f}" == "389.2" and f"{s1335['neg2'] / frc:.2f}" == "11.92"
        and f"{end['neg3'] / 1e3:.2f}" == "94.14" and f"{end['neg3'] / frc:.2f}" == "2.88")
    # T1c 압축
    t1c_break = None
    t1c_last = None
    for k in range(1, na + 1):
        r = z0 - k * du
        b = kr * abs(r - z0) / frc
        if b >= 1.0:
            t1c_break = k
            break
        t1c_last = (k, kr * (r - z0) / frc)
    chk("[모형] T1c (순수 압축 · frame average |F_r|) = A1333 F/f_rc −0.99975 · A1334 파단",
        t1c_break == 1334 and t1c_last[0] == 1333 and f"{t1c_last[1]:.5f}" == "-0.99975", f"{t1c_last[1]:.12f}")
    sec54 = section(live, "### 5-4.", ("### 5-5.",))
    sec55 = section(live, "### 5-5.", ("### 5-6.",))
    for tok in ("| T1b", "| T1b-음성", "| T1c"):
        chk(f"[문서] §5-4 사례표에 '{tok}' 행", any(ln.startswith(tok) for ln in sec54.splitlines()))
    for tok in ("A1334", "B858", "B1957", "B1086", "B1916", "B2087", "2.8829", "389.2 µN", "11.92 f_rc", "−0.99975"):
        chk(f"[문서] §5-5 판정선에 '{tok}'", tok in sec55)

    # ------------------------------------------------------------ §3
    print("\n§3 RQ3BR-P201 — frame average |F_r| 압축 파단")
    nu_aff = (1 - 2 * (1 - NU) / (2 - NU)) / (4 + 2 * (1 - NU) / (2 - NU))
    r3 = {"A3 ν 0.356": NU * math.sqrt(1.02 / 0.11), "A1 ν 0.356": NU * math.sqrt(0.56 / 0.11),
          "A3 ν_aff": nu_aff * math.sqrt(1.02 / 0.11), "A1 ν_aff": nu_aff * math.sqrt(0.56 / 0.11)}
    print("  옆 약한 결합의 압축비 ν √(W_강/W_약): " + " · ".join(f"{k} {v:.4f}" for k, v in r3.items())
          + f" (아핀 ν_aff = {nu_aff:.5f})")
    chk("[모형] 압축비 = A3 1.084 · A1 0.803 (결정 ν) · 0.138 · 0.102 (아핀 ν_aff 0.045)",
        [f"{v:.3f}" for v in r3.values()] == ["1.084", "0.803", "0.138", "0.102"] and f"{nu_aff:.3f}" == "0.045")
    chk("[문서] §3-1 결합 규약 = frame average 명시", "frame average" in sec31)
    sec34 = section(live, "### 3-4.", ("### 3-5.",))
    chk("[문서] §3-4 압축 파단 기록 열 (`n_broken_compression`)", "n_broken_compression" in sec34)
    chk("[문서] §3-1 결합 규약 = smooth no 명시 (상류 기본 yes)", "smooth no" in sec31)

    # ------------------------------------------------------------ §4
    print("\n§4 RQ3BR-P202 — K_n = E/d 팔의 k_s 규약 · 아핀 Voigt (λ 1.20 · agy 식)")
    lam = 1.20
    a_s = R_UM * math.sqrt(1 - 1 / lam ** 2)
    d_s = 2 * R_UM / lam
    n_p = 0.64 / (4 / 3 * math.pi * (R_UM / lam) ** 3)
    ks_mind = 2 * (1 - NU) / (2 - NU)
    ks_beam = 1 / (2 * (1 + NU))
    kn_p = 2 * ES_KPA * a_s
    kn_b = E_GPA * 1e6 * math.pi * a_s ** 2 / d_s
    print(f"  a/R {a_s / R_UM:.4f} · d {d_s:.4f} µm · n_p {n_p:.4f} µm⁻³ · k_s/k_r Mindlin {ks_mind:.4f} · 보 {ks_beam:.4f} · K_BPM/K_punch {kn_b / kn_p:.4f}")
    conv = {"주 (punch + Mindlin)": (kn_p, ks_mind * kn_p), "② E/d + Mindlin 고정": (kn_b, ks_mind * kn_p),
            "① E/d + 0.783 k_r^BPM": (kn_b, ks_mind * kn_b), "③ E/d + 보 G A_b/d": (kn_b, ks_beam * kn_b)}
    eaff = {}
    for nm, (kn, ks) in conv.items():
        vals = []
        for z in (6, 8, 10):
            kk = n_p * z * d_s ** 2 * kn / 18
            gg = n_p * z * d_s ** 2 * (kn + 1.5 * ks) / 30
            vals.append(9 * kk * gg / (3 * kk + gg) / 1e6)
        nu_e = (1 - ks / kn) / (4 + ks / kn)
        eaff[nm] = vals
        print(f"  {nm:24s}: E_aff Z6/8/10 = {vals[0]:.2f} / {vals[1]:.2f} / {vals[2]:.2f} GPa · k_s/k_r {ks / kn:.4f} · ν_aff {nu_e:.4f}")
    base = eaff["주 (punch + Mindlin)"][1]
    rel = {k: v[1] / base - 1 for k, v in eaff.items()}
    print("  주 대비 (Z 8): " + " · ".join(f"{k} {v * 100:+.1f} %" for k, v in rel.items()))
    chk("[모형] 주 9.31/12.42/15.52 · ② 8.79/11.71/14.64 · ① 8.47/11.30/14.12 · ③ 6.63/8.83/11.04 GPa (agy 와 같음)",
        [f"{x:.2f}" for x in eaff["주 (punch + Mindlin)"]] == ["9.31", "12.42", "15.52"]
        and [f"{x:.2f}" for x in eaff["② E/d + Mindlin 고정"]] == ["8.79", "11.71", "14.64"]
        and [f"{x:.2f}" for x in eaff["① E/d + 0.783 k_r^BPM"]] == ["8.47", "11.30", "14.12"]
        and [f"{x:.2f}" for x in eaff["③ E/d + 보 G A_b/d"]] == ["6.63", "8.83", "11.04"])
    chk("[모형] 주 대비 (Z 8) ② −5.7 % · ① −9.0 % · ③ −28.9 %",
        [f"{rel[k] * 100:.1f}" for k in ("② E/d + Mindlin 고정", "① E/d + 0.783 k_r^BPM", "③ E/d + 보 G A_b/d")]
        == ["-5.7", "-9.0", "-28.9"])
    a6 = 0.30
    kr_p6 = 2 * ES_KPA * a6
    kr_b6 = E_GPA * 1e6 * math.pi * a6 ** 2 / (2 * math.sqrt(R_UM ** 2 - a6 ** 2))
    tb_p6 = 2 * math.pi * math.sqrt(M_RED / kr_p6) * 1e3
    tb_b6 = 2 * math.pi * math.sqrt(M_RED / kr_b6) * 1e3
    print(f"  a/R 0.60: k_r^BPM/k_r^punch {kr_b6 / kr_p6:.4f} · T_b punch {tb_p6:.4f} ns (/100 {tb_p6 * 10:.2f} ps) · E/d {tb_b6:.4f} ns (/100 {tb_b6 * 10:.2f} ps)")
    chk("[모형] E/d 팔 a/R 0.60: k_r 비 1.029 · T_b 1.4745 ns · /100 = 14.74 ps (주 1.4955 ns · 14.96 ps)",
        f"{kr_b6 / kr_p6:.3f}" == "1.029" and f"{tb_b6:.4f}" == "1.4745" and f"{tb_b6 * 10:.2f}" == "14.74"
        and f"{tb_p6:.4f}" == "1.4955")
    sec33 = section(live, "### 3-3.", ("### 3-4.",))
    chk("[문서] §3-3 E/d 팔 k_s = 주 팔 Mindlin 값 고정 등록", "k_s = 주 팔 Mindlin" in sec33)
    chk("[문서] §3-3 ② 의 E_aff 8.79 / 11.71 / 14.64 · E/d 팔 자기 dt 점검 (14.74 ps)",
        "8.79 / 11.71 / 14.64" in sec33 and "14.74 ps" in sec33)

    # ------------------------------------------------------------ §5
    print("\n§5 RQ3BR-P203 — 횡 경계: 일축 변형 (L_x · L_y 고정) 이면 P 파 탄성률 M")

    def m_over_e(nu: float) -> float:
        return (1 - nu) / ((1 + nu) * (1 - 2 * nu))

    me = {"ν_aff (주)": m_over_e(nu_aff), "ν_eff 0.25": m_over_e(0.25), "ν 0.356": m_over_e(NU)}
    print("  M/E: " + " · ".join(f"{k} {v:.4f}" for k, v in me.items()))
    chk("[모형] M/E = 1.004 (아핀 ν_aff 0.045) · 1.200 (0.25) · 1.649 (0.356)",
        [f"{v:.3f}" for v in me.values()] == ["1.004", "1.200", "1.649"])
    chk("[문서] §3-1 횡 경계 σ_xx = σ_yy = 0 등록", "σ_xx = σ_yy = 0" in sec31)
    chk("[문서] §3-4 횡 제어 확인 열 (`sigma_lat_max_frac` · `nu_eff`)", "sigma_lat_max_frac" in sec34 and "nu_eff" in sec34)

    # ------------------------------------------------------------ §6
    print("\n§6 RQ3BR-P204 — smooth yes: engpot (비평활 ½ k_r Δr²) ↔ ∫F du")
    k6 = 1.0
    uc6 = 1.0
    n6 = 2000
    d6 = 1.5 * uc6 / n6
    us, fs = [], []
    for k in range(0, n6 + 1):
        u = k * d6
        bb6 = k6 * u / (k6 * uc6)
        if bb6 >= 1.0:
            break
        us.append(u)
        fs.append(k6 * u * (1 - bb6 ** 4))
    trap = sum(0.5 * (fs[i] + fs[i + 1]) * (us[i + 1] - us[i]) for i in range(len(us) - 1))
    w_ab = k6 * uc6 ** 2 / 3.0
    eb_break = 0.5 * k6 * uc6 ** 2
    fpk = max(fs)
    half_f2k = 0.5 * (k6 * uc6 * (1 - 1.0)) ** 2 / k6
    print(f"  ∫F du (사다리꼴 · {len(us) - 1} 칸) / W A_b = {trap / w_ab:.9f} · ebond(u_c)/W A_b = {eb_break / w_ab:.6f} · "
          f"½F²/k (u_c) / W A_b = {half_f2k / w_ab:.1f} · F_peak/f_rc = {fpk:.6f} (식 0.8·5^-1/4 = {0.8 * 5 ** -0.25:.6f})")
    chk("[모형] smooth yes: ∫F du = W A_b (1e-4 안) · engpot 파단 순간 = 1.5 W A_b · ½F²/k = 0",
        abs(trap / w_ab - 1) < 1e-4 and abs(eb_break / w_ab - 1.5) < 1e-12 and half_f2k == 0.0)
    t6 = next((ln for ln in sec54.splitlines() if ln.startswith("| T6")), "")
    chk("[문서] §5-4 T6 행 = G_out ∫F du · engpot 안 씀", "∫F du" in t6 and "engpot 안 씀" in t6)
    sec56 = section(live, "### 5-6.", ("### 5-7.",))
    chk("[문서] §5-6 engpot = 비평활 ebond (L487–490) · smooth yes 1.5 W A_b", "L487–490" in sec56 and "1.5 W A_b" in sec56)

    # ------------------------------------------------------------ §7
    print("\n§7 RQ3BR-P301 — B3 운동학 재현 (`>=` · 1e-11) · 등호 칼날 · 허용치")

    def path(z0_, k_r, k_s, f_rc, f_sc, sx, sz, nmax, op=">="):
        out = []
        for n in range(nmax + 1):
            x, z = n * sx, z0_ + n * sz
            rr_ = math.hypot(x, z)
            sa, ca = x / rr_, z / rr_
            al = math.atan2(x, z)
            fr = k_r * (rr_ - z0_)
            fsl = k_s * rr_ * al
            b = abs(fr) / f_rc + abs(fsl) / f_sc
            if (b >= 1.0) if op == ">=" else (b > 1.0):
                break
            out.append(dict(n=n, x=x, fr_loc=fr / f_rc, fs_loc=fsl / f_sc, b_loc=b,
                            fr_g=(fr * ca - fsl * sa) / f_rc, fs_g=(fr * sa + fsl * ca) / f_sc,
                            fs_g_abs=(fr * sa + fsl * ca)))
        return out

    rb, k_r3, k_s3, f_rc3, f_sc3, u_c3 = 0.1, 1e5, 5e4, 100.0, 50.0, 1e-3
    st = 1.5 * u_c3 / 1000
    p4 = path(2 * rb, k_r3, k_s3, f_rc3, f_sc3, st, st, 2000)
    p3 = path(2 * rb, k_r3, k_s3, f_rc3, f_sc3, st, 0.0, 2000)
    m4, m3 = b3["B3_4_combined_tension_shear"], b3["B3_3_shear_nosmooth"]
    l4 = p4[-1]
    bg4 = l4["fr_g"] + abs(l4["fs_g"])
    dB = abs(bg4 - m4["F_max_ratio"])
    dfr = abs(l4["fr_g"] - m4["W_break_ratio"] * 0.5)
    dfs = abs(p3[-1]["fs_g"] - m3["F_max_ratio"])
    w3 = sum(0.5 * (p3[i]["fs_g_abs"] + p3[i + 1]["fs_g_abs"]) * (p3[i + 1]["x"] - p3[i]["x"]) for i in range(len(p3) - 1))
    w3r = w3 / (0.5 * f_sc3 ** 2 / k_s3)
    dW = abs(w3r - m3["W_break_ratio"])
    print(f"  B3_4 |ΔB| {dB:.3e} · |Δf_r| {dfr:.3e} · B3_3 |Δf_s| {dfs:.3e} · B3_3 적분 일 |ΔW| {dW:.3e} (n_b {l4['n']} · {p3[-1]['n']})")
    chk("[모형] 힘 · B 재현 1e-11 안 (B3_4 B · f_r · B3_3 f_s) — §5-1 '1e-11 안' 과 같은 허용치",
        dB < 1e-11 and dfr < 1e-11 and dfs < 1e-11)
    chk("[모형] B3_3 적분 일은 1e-11 밖 · 3e-11 안 (§5-1 문장 밖 · 따로 적음)", 1e-11 <= dW < 3e-11, f"{dW:.3e}")
    # 등호 칼날: Δ = 2^-10 이면 1024 걸음째 B = 1 이 정확
    st_k = 2.0 ** -10

    def brk(op):
        for n in range(1, 3000):
            b = n * st_k
            if (b >= 1.0) if op == ">=" else (b > 1.0):
                return n
    ge, gt = brk(">="), brk(">")
    chk("[모형] 등호 칼날 (Δ = 2^-10): `>=` 는 1024 걸음 = LAMMPS L880 · r1 스크립트의 `>` 는 1025 (1 걸음 늦음)",
        ge == 1024 and gt == 1025, f">= {ge} · > {gt}")
    resid = 5e-11
    chk("[모형] 허용치: 잔차 5e-11 을 r1 허용치 1e-10 은 받고 · r2 허용치 1e-11 은 거부 (문장 '1e-11 안' 과 맞춤)",
        resid < 1e-10 and not resid < 1e-11)
    t14 = next((ln for ln in sec55.splitlines() if ln.startswith("| T1–T4")), "")
    chk("[문서] §5-5 T1–T4 판정선에 `breaking >= 1.0` (L880) 과 정수 칼날 단서", "breaking >= 1.0" in t14 and "L880" in t14)
    sec51 = section(live, "### 5-1.", ("### 5-2.",))
    chk("[문서] §5-1 '1e-11' 줄에 적분 일 2.843e-11 따로", "2.843e-11" in sec51)

    # ------------------------------------------------------------ §8
    print("\n§8 RQ3BR-P302 — 그림 (a) 곡선 W ⊂ T1 ∪ T2")
    sec43 = section(doc, "### 4-3.", ("---",))
    abul = next((ln for ln in sec43.splitlines() if ln.startswith("- **(a)")), "")
    alive = live_part(abul).replace("0.95/3", " CMEANTOKEN ")
    anums = [float(x) for x in re.findall(r"(?<![\d.])(\d\.\d+)(?![\d.])(?! µm)(?!°)", alive)]
    if "CMEANTOKEN" in alive:
        anums.append(0.95 / 3)
    t1 = next((ln for ln in sec54.splitlines() if ln.startswith("| T1 |")), "")
    t2 = next((ln for ln in sec54.splitlines() if ln.startswith("| T2 |")), "")
    tw = [float(x) for x in re.findall(r"W (\d\.\d+)", t1)]
    m2 = re.search(r"T1 을 W ((?:[\d./]+)(?: · [\d./]+)*)", t2)
    for tok in (m2.group(1).split(" · ") if m2 else []):
        tw.append(0.95 / 3 if tok == "0.95/3" else float(tok))
    missing = [x for x in anums if not any(abs(x - y) <= 1e-3 for y in tw)]
    print(f"  그림 (a) W = {[round(x, 4) for x in anums]} · T1 ∪ T2 W = {[round(x, 4) for x in tw]}")
    chk("[규약] 그림 (a) 곡선 W 가 모두 T1 ∪ T2 에 있다 (점 = 두 입자 시험 출력)", bool(anums) and not missing,
        "빠짐 " + str([round(x, 4) for x in missing]))

    # ------------------------------------------------------------ §9
    print("\n§9 RQ3BR-P303 — T8 `run 0` · VV dt · 첫 상자 10 λ_ref")
    kr8, _, _, uc8, _ = bond(0.25, 0.43)
    t_free = 2 * math.pi * math.sqrt(M_RED / kr8)           # µs
    dt8 = t_free / 200

    def vv_dimer(stretch0: float, fixed1: bool, nper: int = 10):
        """두 입자 (질량 m) 를 잇는 선형 결합 (k_r) · velocity-Verlet · s = 늘음 (기준 길이 대비)."""
        x1, x2, v1, v2 = 0.0, stretch0, 0.0, 0.0
        if not fixed1:
            x1, x2 = -stretch0 / 2, stretch0 / 2
        f2 = -kr8 * (x2 - x1)
        f1 = -f2
        es, ss, ts = [], [], []
        nstep = int(round(nper * (t_free * (math.sqrt(2) if fixed1 else 1)) / dt8))
        for n in range(nstep + 1):
            s = x2 - x1
            es.append(0.5 * M_P * (v1 * v1 + v2 * v2) + 0.5 * kr8 * s * s)
            ss.append(s)
            ts.append(n * dt8)
            v2 += 0.5 * dt8 * f2 / M_P
            x2 += dt8 * v2
            if not fixed1:
                v1 += 0.5 * dt8 * f1 / M_P
                x1 += dt8 * v1
            f2 = -kr8 * (x2 - x1)
            f1 = -f2
            v2 += 0.5 * dt8 * f2 / M_P
            if not fixed1:
                v1 += 0.5 * dt8 * f1 / M_P
        ups = []
        for i in range(1, len(ss)):
            if ss[i - 1] < 0 <= ss[i]:
                ups.append(ts[i - 1] + (ts[i] - ts[i - 1]) * (-ss[i - 1]) / (ss[i] - ss[i - 1]))
        per = (ups[-1] - ups[0]) / (len(ups) - 1) if len(ups) > 1 else float("nan")
        amp = max(abs(s) for s in ss)
        de = (max(es) - min(es)) / min(es) if min(es) > 0 else float("nan")
        return per, amp, de

    per_ok, amp_ok, de_ok = vv_dimer(0.1 * uc8, False)
    per_no0, amp_no0, de_no0 = vv_dimer(0.0, False)        # run 0 없이 변위 → 기준 길이 = 변위 뒤 → 늘음 0
    per_fix, amp_fix, _ = vv_dimer(0.1 * uc8, True)
    print(f"  T_b {t_free * 1e3:.4f} ns · dt = T_b/200 = {dt8 * 1e6:.3f} ps")
    print(f"  run 0 있음: 주기 {per_ok * 1e3:.4f} ns · 진폭 {amp_ok / uc8:.6f} u_c · (E 최대−최소)/최소 {de_ok:.4e} (식 {vv_rel(2 * math.pi / 200):.4e})")
    print(f"  run 0 없음: 진폭 {amp_no0 / uc8:.3e} u_c (진동 없음) · 입자 1 고정: 주기 {per_fix * 1e3:.4f} ns")
    chk("[모형] T8 (run 0 뒤 변위) = 주기 1.6383 ns ±1 % · 진폭 0.1 u_c · 에너지 요동 2.47e-4 (≤ 1e-3)",
        abs(per_ok * 1e3 / 1.6383 - 1) < 0.01 and abs(amp_ok / uc8 - 0.1) < 1e-9 and abs(de_ok - vv_rel(2 * math.pi / 200)) < 1e-6 and de_ok <= 1e-3,
        f"{per_ok * 1e3:.6f} ns · {de_ok:.6e}")
    chk("[모형] 음성 표지: run 0 없으면 진폭 0 (< 1e-6 u_c) · 입자 1 고정이면 2.3169 ns (√2 배)",
        amp_no0 < 1e-6 * uc8 and abs(per_fix * 1e3 / 2.3169 - 1) < 0.01)
    t8 = next((ln for ln in sec54.splitlines() if ln.startswith("| T8")), "")
    chk("[문서] §5-4 T8 행 = `run 0` 뒤 변위 · 진폭 음성 표지", "`run 0`" in t8 and "1e-6 u_c" in t8)
    print("  VV 최고 모드 하나 (ω_max = √(Z/2) ω_b) 의 (E 최대−최소)/최소:")
    vv = {}
    for z, div in ((8, 100), (10, 100), (10, 200), (10, 400), (2, 200)):
        h = math.sqrt(z / 2) * 2 * math.pi / div
        vv[(z, div)] = vv_rel(h)
        print(f"    Z {z:2d} · T_b/{div}: ω dt {h:.4f} · {vv[(z, div)]:.4e}")
    chk("[모형] VV = Z10 /100 4.96e-3 · /200 1.24e-3 · /400 3.09e-4 · Z8 /100 3.96e-3 (agy 와 같음)",
        [f"{vv[k]:.2e}" for k in ((10, 100), (10, 200), (10, 400), (8, 100))] == ["4.96e-03", "1.24e-03", "3.09e-04", "3.96e-03"])
    sec36 = section(live, "### 3-6.", ("---",))
    divs = sorted({int(x) for x in re.findall(r"T_b,min/(\d+)", sec36)})
    ok_div = [d for d in divs if vv[(10, d)] <= 1e-3] if all((10, d) in vv for d in divs) else []
    print(f"  초안 §3-6 dt 후보 = {['T_b,min/%d' % d for d in divs]} · Z10 최고 모드 1e-3 안 = {ok_div}")
    chk("[규약] dt 후보 안에 최고 모드 어림이 1e-3 안인 값이 있다 (예비 /400)", bool(ok_div))
    lam_ref, phi0 = 1.20, 0.64
    l0 = 10 * lam_ref
    npart = phi0 * (l0 / R_UM) ** 3 / (4 / 3 * math.pi)
    lf = (l0 / 1.25, l0 / 1.15)
    nb6, nb10 = 6 * npart / 2, 10 * npart / 2
    n2 = phi0 * (2 * l0 / R_UM) ** 3 / (4 / 3 * math.pi)
    print(f"  첫 상자 L0 = 10 λ_ref = {l0:.1f} µm · 입자 {npart:.2f} · 최종 L = L0/λ = {lf[0]:.2f}–{lf[1]:.2f} µm (λ 1.25–1.15) · "
          f"결합 Z6 {nb6:.0f} · Z10 {nb10:.0f} · 상자 2 배 입자 {n2:.0f}")
    chk("[모형] L0 12 µm → 입자 2,112 · 최종 9.60–10.43 µm · 결합 6.3–10.6 × 10³ · 상자 2 배 16,897",
        round(npart) == 2112 and f"{lf[0]:.2f}" == "9.60" and f"{lf[1]:.2f}" == "10.43"
        and f"{nb6 / 1e3:.1f}" == "6.3" and f"{nb10 / 1e3:.1f}" == "10.6" and round(n2) == 16897)
    chk("[문서] §3-1 첫 상자 10 λ_ref µm = 12 µm 등록", "10 λ_ref" in sec31 and "12 µm" in sec31)

    # ------------------------------------------------------------ §10
    print("\n§10 r2 초안 글자 — 표지 · 옛 문장 · 새 값")
    marks = re.findall(r"\[r2 · ([^\]]+)\]", doc)
    ids = set()
    for mk in marks:
        pre = None
        for tok in re.findall(r"RQ3BR?-P\d{3}|(?<![\w-])P\d{3}", mk):
            if tok.startswith("RQ3B"):
                pre = tok.split("-")[0]
                ids.add(tok)
            elif pre:
                ids.add(f"{pre}-{tok}")
    need = {"RQ3BR-P101", "RQ3BR-P201", "RQ3BR-P202", "RQ3BR-P203", "RQ3BR-P204",
            "RQ3BR-P301", "RQ3BR-P302", "RQ3BR-P303", "RQ3B-P202"}
    chk("[문서] r2 표지가 원장 9 ID (RQ3BR-P101–P303 · 재개방 RQ3B-P202) 를 모두 덮는다", need <= ids,
        f"표지 {len(marks)} · 빠짐 {sorted(need - ids)}")
    old = ["비결합 접촉 = `granular` Hertz", "`fix update/special/bonds` 를 쓰지 않음", "→ 제외는 그대로",
           "{T_b,min/100, T_b,min/200}", "입자 ≈ 1.8 × 10³", "(2γ 0.44 · 결정 내부", "균일 대조 (C-mean 0.317)",
           "T1 을 W 0.11 · 0.28 · 0.56 · 1.02", "없으면 ½F²/k 로 재구성", "`fix update/special/bonds` · bpm `store/local` 사용법"]
    for s in old:
        n, bad = only_in_old(doc, s)
        chk(f"[문서] r1 문장 '{s}' = '옛' 뒤에만 ({n} 곳)", not bad, "" if not bad else bad[0][:110])
    need_live = ["`pair_style zero`", "n_nonbonded_overlap", "frame average", "n_broken_compression", "σ_xx = σ_yy = 0",
                 "k_s = 주 팔 Mindlin", "engpot 안 씀", "breaking >= 1.0", "`run 0`", "T_b,min/400", "10 λ_ref", "0.95/3",
                 "pure_bond_network", "rho_omitted_max"]
    for s in need_live:
        chk(f"[문서] 유효 글자에 '{s}'", s in live)
    chk("[문서] 첫 줄 = 초안 r2", "초안 r2" in title)

    print("\n" + "=" * 78)
    print(f"[OK] {N_OK} · [FAIL] {N_FAIL}")
    if FAILS:
        tags = {}
        for f in FAILS:
            t = re.match(r"\[(\S+)\]", f)
            tags[t.group(1) if t else "?"] = tags.get(t.group(1) if t else "?", 0) + 1
        print("FAIL 표지별: " + " · ".join(f"{k} {v}" for k, v in sorted(tags.items())))
    print("ALL CHECKS PASS" if N_FAIL == 0 else "SOME CHECKS FAILED")
    return 0 if N_FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
