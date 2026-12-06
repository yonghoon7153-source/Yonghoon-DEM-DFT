#!/usr/bin/env python3
"""수영 2D K02 탈압 판정 규칙 r1 확인 — CPU · 몇 초 · MPM 0 걸음 · 쓰기 0.

결정안 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` 의
r0 (리뷰 핀 1255e9743 판) 규칙과 r1 (12-06 밤 · agy 반박 SUY2D-K10K02-1206 반영) 규칙을
  ① agy 반례 (CE-1a · CE-1b · CE-2a · CE-2b — 판정문 §1 · 그 증거 출력 §4)
  ② 우리가 더한 반례 (CE-2c · CE-2d · CE-2e 한계 · CE-4 행정 끝 분리 · TECH 기록 셋)
  ③ 원자료 관측값 (K02 µ 0.5 A05 · F05 12 팔의 h_u · s101 g12 탈압 짝)
에 적용해 판정을 나란히 보인다.  기대와 다르면 rc 1.

읽는 것 (리포 안 · 바이트 그대로):
  - scripts/suyoung_planA_step2_driver.py (핀 드라이버 · sha256 대조 · 코드 줄 대조 · 팩 생성기로 W · 격자 대조)
  - docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json (핀 해시)
  - docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/3b_k02_summary.json (A-2)
  - docs/reviews/suyoung_planA_step2b_g16_multiseed_20261203/results/arm_receipts/ (A-2B)
  - docs/reviews/agy_supp_20261206/02_suyoung_2d_decision_package/arm_receipts/ (A-2C)
쓰기 · 하위 프로세스 · 네트워크 없음.  돌리는 법: python3 -I -B <이 파일>.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DRIVER_REL = "scripts/suyoung_planA_step2_driver.py"
A2C_ANALYSIS_REL = "docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json"
A2_SUMMARY_REL = "docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/3b_k02_summary.json"
A2B_DIR_REL = "docs/reviews/suyoung_planA_step2b_g16_multiseed_20261203/results/arm_receipts"
A2C_DIR_REL = "docs/reviews/agy_supp_20261206/02_suyoung_2d_decision_package/arm_receipts"

STROKE_FRAC = 0.15      # 핀 드라이버 n_unload = ceil(0.15 W / (v_wall dt))
SEP_P_OVER_E = 1e-3     # 핀 드라이버 smax[i] <= 1e-3
NEAR_CAP_U = 0.95       # r1 경계 표지 (SUY2D-P204): 행정 사용 u > 0.95
FLOOR, OFFSET = 0.08, 0.04
SEEDS = (101, 202, 303)
GRIDS = (12, 16)

FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  [OK]   " if cond else "  [FAIL] ") + msg)
    if not cond:
        FAILS.append(msg)


# ---------------------------------------------------------------------------
# 규칙
# ---------------------------------------------------------------------------

def band_r0(d_a, d_f):
    """r0: max(0.08, 3·max(Δ_A, Δ_F) + 0.04) · 결측 Δ 는 버리고 남은 쪽만 · 둘 다 없으면 None."""
    ds = [d for d in (d_a, d_f) if d is not None]
    if not ds:
        return None
    return max(FLOOR, 3.0 * max(ds) + OFFSET)


def band_r1(d_a, d_f):
    """r1 (SUY2D-P201): max(0.08, 4.5·max(Δ_A, Δ_F) + 0.04, 3·(Δ_A + Δ_F) + 0.04)."""
    return max(FLOOR, 4.5 * max(d_a, d_f) + OFFSET, 3.0 * (d_a + d_f) + OFFSET)


def verdict_from(l_val, band):
    if l_val > band:
        return "A>F 갈림"
    if l_val < -band:
        return "F>A 갈림"
    return "밴드 안"


def classify_r0(arms):
    """r0 판정선 (결정안 §3 L122–124 그대로).  arm = dict(e: float | None (= 미분리), e_max)."""
    a12, a16, f12, f16 = arms[("A", 12)], arms[("A", 16)], arms[("F", 12)], arms[("F", 16)]
    d_a = abs(math.log(a16["e"] / a12["e"])) if (a12["e"] is not None and a16["e"] is not None) else None
    d_f = abs(math.log(f16["e"] / f12["e"])) if (f12["e"] is not None and f16["e"] is not None) else None
    band = band_r0(d_a, d_f)
    info = dict(d_a=d_a, d_f=d_f, band=band)
    if band is None:
        return "미정", info
    if a16["e"] is None and f16["e"] is None:
        return "미정", info
    if a16["e"] is None:          # 한쪽 경계: e_A16 >= e_max
        l_lo, l_hi = math.log(a16["e_max"] / f16["e"]), math.inf
    elif f16["e"] is None:
        l_lo, l_hi = -math.inf, math.log(a16["e"] / f16["e_max"])
    else:
        l_lo = l_hi = math.log(a16["e"] / f16["e"])
    info.update(l_lo=l_lo, l_hi=l_hi)
    if l_lo > band:
        return "A>F 갈림", info
    if l_hi < -band:
        return "F>A 갈림", info
    if math.isfinite(l_lo) and math.isfinite(l_hi) and abs(l_lo) <= band:
        return "밴드 안", info
    return "미정", info


def classify_r1(arms, near_cap_rule=True):
    """r1 판정선 (결정안 r1 §3): 네 팔 가운데 하나라도 미분리 → 미정 (CENSORED_STROKE) ·
    near_cap_rule 이면 하나라도 u > 0.95 → 미정 (NEAR_CAP_MARGINAL) · 그 밖 = 점 판정 (r1 밴드)."""
    reasons = []
    for key in (("A", 12), ("A", 16), ("F", 12), ("F", 16)):
        arm = arms[key]
        if arm["e"] is None:
            reasons.append(f"CENSORED_STROKE({key[0]}{key[1]})")
        elif near_cap_rule and arm["e"] / arm["e_max"] > NEAR_CAP_U:
            reasons.append(f"NEAR_CAP_MARGINAL({key[0]}{key[1]})")
    a12, a16, f12, f16 = arms[("A", 12)], arms[("A", 16)], arms[("F", 12)], arms[("F", 16)]
    if reasons:
        side = None                     # 판정 밖 기술 보고 (한쪽 경계)
        if a16["e"] is None and f16["e"] is not None:
            side = f"L_s >= {math.log(a16['e_max'] / f16['e']):.6f}"
        elif f16["e"] is None and a16["e"] is not None:
            side = f"L_s <= {math.log(a16['e'] / f16['e_max']):.6f}"
        return "미정", dict(reasons=reasons, one_sided=side)
    d_a = abs(math.log(a16["e"] / a12["e"]))
    d_f = abs(math.log(f16["e"] / f12["e"]))
    band = band_r1(d_a, d_f)
    l_val = math.log(a16["e"] / f16["e"])
    return verdict_from(l_val, band), dict(d_a=d_a, d_f=d_f, band=band, l_val=l_val)


def bundle_r1(seed_verdicts):
    """묶음 꼴 (r0 이름 그대로) + 미정 사유 꼬리."""
    n_af = sum(v == "A>F 갈림" for v in seed_verdicts.values())
    n_fa = sum(v == "F>A 갈림" for v in seed_verdicts.values())
    n_in = sum(v == "밴드 안" for v in seed_verdicts.values())
    n_un = sum(v == "미정" for v in seed_verdicts.values())
    if n_af == 3:
        name = "K02UL_A_GT_F_ALL"
    elif n_af >= 1 and n_fa == 0:
        name = "K02UL_A_GT_F_PARTIAL"
    elif n_fa >= 1 and n_af == 0:
        name = "K02UL_F_GT_A"
    elif n_af >= 1 and n_fa >= 1:
        name = "K02UL_MIXED"
    elif n_in == 3:
        name = "K02UL_WITHIN_BAND"
    else:
        name = "K02UL_UNDET"
    return f"{name} (A>F {n_af} · F>A {n_fa} · 밴드 안 {n_in} · 미정 {n_un})"


def tech_r0(rec):
    """r0 문구 그대로 읽은 TECH (결정안 §3 L125): 미완주 · 상한 정지로 탈압 없음 · U4 FAIL (비유한 · 가압 구간 차는 여기 없음)."""
    out = []
    if rec["status"] != "COMPLETE":
        out.append("미완주")
    if rec["hit_cap"] and rec["e_springback"] is None:
        out.append("상한 정지로 탈압 없음")
    if rec["u4_neg_top_steps"] != 0:
        out.append("U4 FAIL")
    return out


def tech_r1(rec, n_unload_expected):
    """r1 TECH (SUY2D-P203): status · hit_cap · phi_m_at_target · h_u · 탈압 행 수 · U4 · 비유한."""
    out = []
    if rec["status"] != "COMPLETE":
        out.append("status!=COMPLETE")
    if rec["hit_cap"] is True:
        out.append("hit_cap")
    if rec["phi_m_at_target"] is None:
        out.append("phi_m_at_target=None")
    if rec["h_u"] is None:
        out.append("h_u=None")
    if rec["n_unload_rows"] != n_unload_expected:
        out.append(f"unload_rows={rec['n_unload_rows']}!=n_unload={n_unload_expected}")
    if rec["u4_neg_top_steps"] != 0:
        out.append("U4")
    for k in ("h_u", "h_sep", "e_springback"):
        v = rec.get(k)
        if v is not None and not math.isfinite(v):
            out.append(f"nonfinite:{k}")
    return out


# ---------------------------------------------------------------------------
# 원자료
# ---------------------------------------------------------------------------

def load_arm(contact, cells, seed):
    a2 = json.loads((REPO / A2_SUMMARY_REL).read_text(encoding="utf-8"))["arms"]
    for name in (f"K02_{contact}_g{cells}_s{seed}", f"K02_{contact}_g{cells}_s{seed}_UL"):
        if name in a2:
            return "A-2", name, a2[name]
    p = REPO / A2B_DIR_REL / f"K02_{contact}_g{cells}_s{seed}_result.json"
    if p.exists():
        return "A-2B", p.name, json.loads(p.read_text(encoding="utf-8"))
    p = REPO / A2C_DIR_REL / f"K02_{contact}_g{cells}_s{seed}" / "result.json"
    if p.exists():
        return "A-2C", p.parent.name, json.loads(p.read_text(encoding="utf-8"))
    raise SystemExit(f"원자료 없음: K02_{contact}_g{cells}_s{seed}")


def main() -> int:
    print("=== 0. 핀 드라이버 · 코드 줄 대조 ===")
    a2c = json.loads((REPO / A2C_ANALYSIS_REL).read_text(encoding="utf-8"))
    drv_bytes = (REPO / DRIVER_REL).read_bytes()
    drv_sha = hashlib.sha256(drv_bytes).hexdigest()
    check(drv_sha == a2c["pinned_drivers"][DRIVER_REL], f"핀 드라이버 sha256 = A-2C 핀 ({drv_sha[:12]})")
    src = drv_bytes.decode("utf-8")
    for needle, why in (
        ("n_unload = math.ceil((0.15 * width) / (v_wall * dt)) if do_unload and max_steps_override is None else 0", "행정 0.15 W"),
        ('if stop_kind == "CAP":\n                    hit_cap = True\n                    k_u, h_u, p_u = k, height, p_bot_smooth', "CAP 가지가 h_u 를 채움"),
        ("if status == \"COMPLETE\" and do_unload and n_unload > 0 and h_u is not None:", "탈압 조건에 hit_cap 없음"),
        ("if smax[i] <= 1e-3:", "분리 = 접미 최댓값 <= 1e-3"),
        ("if p_top < -1e-4:\n                    u4_neg_steps += 1", "U4 = p_top/E < -1e-4"),
    ):
        check(needle in src, f"드라이버 줄 있음 — {why}")

    sys.path.insert(0, str(REPO / "scripts"))
    import suyoung_planA_step2_driver as s2  # noqa: E402  (읽기 전용 · 팩 생성기만 부름)

    print("\n=== 1. K02 µ 0.5 A05 · F05 12 팔 — h_u · e_max · n_unload · P 파 왕복 (원자료) ===")
    obs = {}
    for seed in SEEDS:
        pk = s2.generate_loose_polydisperse_packing(64, 0.20, 0.70, seed=seed)
        width, d_min = pk["width"], 2.0 * pk["r_min"]
        for cells in GRIDS:
            for contact in ("A05", "F05"):
                src_name, arm_name, r = load_arm(contact, cells, seed)
                grid = round(cells / d_min)
                check(grid == r["grid"], f"s{seed} g{cells} {contact}: 격자 {grid} = 기록 {r['grid']} ({src_name})")
                n_ul = math.ceil(STROKE_FRAC * width / (r["v_wall"] * r["dt"]))
                e_max = STROKE_FRAC * width / r["h_u"]
                rt_steps = 2.0 * r["h_u"] * r["grid"] / 0.30          # dt = 0.30 / (grid c_P) → c_P dt = 0.30 / grid
                obs[(contact, cells, seed)] = dict(r=r, width=width, n_unload=n_ul, e_max=e_max, rt_steps=rt_steps)
                print(f"  s{seed} g{cells} {contact}: src={src_name:4s} W={width:.4f} grid={r['grid']} h_u={r['h_u']:.6f} "
                      f"e_max={e_max:.6f} n_unload={n_ul} P파왕복={rt_steps:.1f}걸음 ({100*rt_steps/n_ul:.2f}% 행정) "
                      f"phi_m={r['phi_m_at_target']:.6f} hit_cap={r['hit_cap']} do_unload={r['do_unload']}")
    e_maxes = [v["e_max"] for v in obs.values()]
    rt_fr = [v["rt_steps"] / v["n_unload"] for v in obs.values()]
    print(f"  e_max 범위 = [{min(e_maxes):.6f}, {max(e_maxes):.6f}] · P 파 왕복 / n_unload = [{100*min(rt_fr):.2f}, {100*max(rt_fr):.2f}] %")
    check(all(abs(v["width"] - 0.70) < 1e-15 for v in obs.values()), "W = 0.70 (12 팔)")
    check(all(v["r"]["hit_cap"] is False for v in obs.values()), "12 팔 가압 기록 hit_cap = False (12/12)")

    a12 = obs[("A05", 12, 101)]
    f12 = obs[("F05", 12, 101)]
    for tag, o in (("A05", a12), ("F05", f12)):
        r = o["r"]
        u = (r["h_sep"] - r["h_u"]) / (STROKE_FRAC * o["width"])
        m_sep = (r["h_sep"] - r["h_u"]) / (r["dt"] * r["v_wall"])
        rem = o["n_unload"] - m_sep
        print(f"  s101 g12 {tag} 탈압 (A-2): e={r['e_springback']:.6f} e/e_max={r['e_springback']/o['e_max']:.6f} "
              f"u={u:.6f} 분리 걸음≈{m_sep:.1f} 남은 확인≈{rem:.1f} 걸음 (P 파 왕복 {o['rt_steps']:.1f}) U4={r['u4_pass']}")
        check(abs(u - r["e_springback"] / o["e_max"]) < 1e-12, f"s101 g12 {tag}: u = e/e_max")
    check((a12["r"]["e_springback"] / a12["e_max"]) > NEAR_CAP_U, "s101 g12 A05 (옛 런) = r1 경계 표지 대상 (u > 0.95)")
    check((f12["r"]["e_springback"] / f12["e_max"]) <= NEAR_CAP_U, "s101 g12 F05 (옛 런) = 경계 표지 아님 (u <= 0.95)")
    lo5, hi5 = a12["r"]["e_springback"] - 0.005, a12["r"]["e_springback"] + 0.005
    print(f"  P-UL-5 범위 (|Δe| <= 0.005) 에서 s101 g12 A05 의 u = [{lo5/a12['e_max']:.4f}, {hi5/a12['e_max']:.4f}] "
          f"(> 1 이면 미분리 = 절단)")
    check(lo5 / a12["e_max"] > NEAR_CAP_U, "P-UL-5 가 맞으면 s101 g12 A05 는 경계 표지 또는 절단 → s101 = 미정 (r1)")

    print("\n=== 2. r1 밴드 산술 (SUY2D-P201) — 잔여 오차 배수 m(p, ρ) = 1/(ρ^p − 1) ===")
    def mult(p, rho):
        return 1.0 / (rho ** p - 1.0)
    for lab, rho in (("16→24 (A-1)", 1.5), ("12→16 명목", 16 / 12)):
        print(f"  {lab}: ρ={rho:.6f} · p=1 → {mult(1, rho):.4f} · p=0.72 → {mult(0.72, rho):.4f} · p=0.5 → {mult(0.5, rho):.4f}")
    p_star_a1 = math.log(4 / 3) / math.log(1.5)
    p_star_45 = math.log(1 + 1 / 4.5) / math.log(16 / 12)
    print(f"  A-1 의 3 (16→24) 이 덮는 한 팔 p 하한 = {p_star_a1:.4f} · r0 의 3 (12→16) = 1.0000 · r1 의 4.5 (12→16) = {p_star_45:.4f}")
    for seed in SEEDS:
        g12 = obs[("A05", 12, seed)]["r"]["grid"]
        g16 = obs[("A05", 16, seed)]["r"]["grid"]
        rho = g16 / g12
        ps = math.log(1 + 1 / 4.5) / math.log(rho)
        print(f"  실제 정수 격자 s{seed}: {g12} → {g16} (ρ={rho:.6f}) · p=1 → {mult(1, rho):.4f} · p=0.72 → {mult(0.72, rho):.4f} · 4.5 가 덮는 p 하한 {ps:.4f}")
    check(abs(mult(1, 16 / 12) - 3.0) < 1e-12 and abs(mult(0.72, 16 / 12) - 4.3451) < 5e-5, "agy 산술 재현 (12→16: 3.0000 · 4.3451)")
    check(mult(0.72, 242 / 182) < 4.5, "s101 실제 격자 (242/182) 에서도 p=0.72 한 팔 배수 < 4.5")

    print("\n=== 3. P1-01 반례 (agy CE-1a · CE-1b) — r0 · r1(절단 규칙만) · r1(전체) ===")
    a16 = obs[("A05", 16, 101)]
    f16 = obs[("F05", 16, 101)]
    e_a12 = a12["r"]["e_springback"]
    e_f12 = f12["r"]["e_springback"]

    def arms_of(e_a12_, e_a16_, e_f12_, e_f16_):
        return {("A", 12): dict(e=e_a12_, e_max=a12["e_max"]), ("A", 16): dict(e=e_a16_, e_max=a16["e_max"]),
                ("F", 12): dict(e=e_f12_, e_max=f12["e_max"]), ("F", 16): dict(e=e_f16_, e_max=f16["e_max"])}

    for tag, arms in (("CE-1a", arms_of(e_a12, None, e_f12, e_f12)), ("CE-1b", arms_of(0.100, None, 0.135, 0.135))):
        v0, i0 = classify_r0(arms)
        v1c, i1c = classify_r1(arms, near_cap_rule=False)
        v1, i1 = classify_r1(arms, near_cap_rule=True)
        print(f"  {tag}: r0 → {v0} (band {i0['band']:.6f} · L 아래 경계 {i0.get('l_lo', float('nan')):.6f}) "
              f"| r1 절단 규칙만 → {v1c} {i1c.get('reasons')} | r1 전체 → {v1} {i1.get('reasons')} · 판정 밖 보고 {i1.get('one_sided')}")
        check(v0 == "A>F 갈림", f"{tag}: r0 는 거짓 'A>F 갈림' (agy 반례 재현)")
        check(v1c == "미정" and v1 == "미정", f"{tag}: r1 → 미정 (CENSORED_STROKE)")
    l_lo_ce1a = math.log(a16["e_max"] / e_f12)
    check(abs(l_lo_ce1a - 0.277585) < 5e-7, f"CE-1a 한쪽 경계 L_lo = {l_lo_ce1a:.6f} (agy 0.277585)")

    print("\n=== 4. P2-01 반례 (agy CE-2a · CE-2b) + 우리 CE-2c · CE-2d · 한계 CE-2e — 밴드만 (절단 · 경계 없음) ===")
    def one_term(c, p):
        d = abs(c) * (12.0 ** -p - 16.0 ** -p)
        return d, abs(c) * 16.0 ** -p
    cases = []
    d, x16 = one_term(1.2, 1.0)
    cases.append(("CE-2a agy (p=1 · 두 팔 반대 · c=±1.2 · 참 L=0)", d, d, 2 * x16, "밴드 안"))
    d, x16 = one_term(1.2, 0.72)
    cases.append(("CE-2b agy (p=0.72 · 한 팔 · c=1.2 · 참 L=0)", d, 0.0, x16, "밴드 안"))
    d, x16 = one_term(2.4, 1.0)
    cases.append(("CE-2c 우리 (p=1 · 두 팔 반대 · c=±2.4 · 참 L=0)", d, d, 2 * x16, "밴드 안"))
    d, x16 = one_term(3.0, 0.72)
    cases.append(("CE-2d 우리 (p=0.72 · 한 팔 · c=3.0 · 참 L=0)", d, 0.0, x16, "밴드 안"))
    d, x16 = one_term(3.0, 0.6)
    cases.append(("CE-2e 한계 (p=0.6 · 한 팔 · c=3.0 · 참 L=0)", d, 0.0, x16, "A>F 갈림"))
    for tag, d_a, d_f, l_val, expect_r1 in cases:
        b0 = band_r0(d_a, d_f)
        b45 = max(FLOOR, 4.5 * max(d_a, d_f) + OFFSET)
        bsum = max(FLOOR, 3.0 * (d_a + d_f) + OFFSET)
        b1 = band_r1(d_a, d_f)
        print(f"  {tag}: Δ_A={d_a:.5f} Δ_F={d_f:.5f} L(16)={l_val:.5f} | r0 band {b0:.5f} → {verdict_from(l_val, b0)} "
              f"| 4.5·max 만 {b45:.5f} → {verdict_from(l_val, b45)} | 3·합 만 {bsum:.5f} → {verdict_from(l_val, bsum)} "
              f"| r1 band {b1:.5f} → {verdict_from(l_val, b1)}")
        check(verdict_from(l_val, b1) == expect_r1, f"{tag}: r1 = {expect_r1}" + (" (알려진 한계 · §7)" if "한계" in tag else ""))
    check(abs(cases[0][1] - 0.025) < 1e-12 and abs(cases[0][3] - 0.15) < 1e-12, "CE-2a 수치 = agy (Δ 0.02500 · L 0.15000)")
    check(abs(cases[1][1] - 0.03752) < 5e-6 and abs(cases[1][3] - 0.16301) < 5e-6, "CE-2b 수치 = agy (Δ 0.03752 · L 0.16301)")

    print("\n=== 5. 행정 끝 분리 (P2-04 · CE-4 우리) — A g16 가 마지막 탈압 걸음에서야 p_top/E <= 1e-3 ===")
    ra16 = a16["r"]
    e_last = a16["n_unload"] * ra16["dt"] * ra16["v_wall"] / ra16["h_u"]
    u_last = e_last / a16["e_max"]
    arms = arms_of(0.170, e_last, e_f12, e_f12)
    v0, i0 = classify_r0(arms)
    v1c, i1c = classify_r1(arms, near_cap_rule=False)
    v1, i1 = classify_r1(arms, near_cap_rule=True)
    print(f"  e_A12=0.170 (u={0.170/a12['e_max']:.5f}) · e_A16=마지막 걸음 {e_last:.6f} (u={u_last:.5f}) · e_F12=e_F16={e_f12:.6f}")
    print(f"  r0 → {v0} (band {i0['band']:.5f} · L {i0['l_lo']:.5f}) | r1 밴드만 (경계 규칙 없음) → {v1c} (band {i1c['band']:.5f} · L {i1c['l_val']:.5f}) "
          f"| r1 전체 → {v1} {i1['reasons']}")
    check(v0 == "A>F 갈림" and v1c == "A>F 갈림", "CE-4: 경계 규칙이 없으면 r0 · r1 밴드 둘 다 'A>F 갈림' (P1-01 의 뒷문)")
    check(v1 == "미정", "CE-4: r1 전체 → 미정 (NEAR_CAP_MARGINAL)")
    e_true = 0.20
    arms_t = arms_of(0.170, e_true, e_f12, e_f12)
    vt, it = classify_r1(arms_t, near_cap_rule=False)
    print(f"  같은 관측을 낳을 수 있는 연장 행정 값 e_A16=0.200 (뒤에 다시 닿음) 이면 r1 밴드 → {vt} (band {it['band']:.5f} · L {it['l_val']:.5f})")
    check(vt == "밴드 안", "CE-4: 연장 값에서는 밴드 안 → 행정 끝 값만으로 갈림을 보증할 수 없음")

    print("\n=== 6. 관측 짝 (s101 g12 A-2) 을 g12 팔로 둔 r1 — g16 값과 무관하게 s101 = 미정 ===")
    n_tot = n_un = 0
    grid_vals = [0.10 + 0.005 * k for k in range(0, 16)] + [None]
    for ea in grid_vals:
        for ef in grid_vals:
            if ea is not None and ea > a16["e_max"]:
                continue
            if ef is not None and ef > f16["e_max"]:
                continue
            v, _ = classify_r1(arms_of(e_a12, ea, e_f12, ef))
            n_tot += 1
            n_un += (v == "미정")
    print(f"  g16 가정값 {n_tot} 쌍 (0.100–0.175 · 미분리 포함) 가운데 r1 = 미정 {n_un}")
    check(n_un == n_tot, "관측 A g12 (u 0.9847) 를 쓰면 s101 은 g16 과 무관하게 미정 (결과 전에 정해짐)")
    v_obs0, _ = classify_r0(arms_of(e_a12, e_a12, e_f12, e_f12))
    v_obs1, _ = classify_r1(arms_of(e_a12, e_a12, e_f12, e_f12), near_cap_rule=False)
    print(f"  참고: g16 = g12 (Δ 0) 가정이면 r0 → {v_obs0} · r1 밴드만 → {v_obs1} · r1 전체 → 미정")

    print("\n=== 7. 절단 · 경계 없는 경우 — r1 은 r0 판정을 '갈림 → 밴드 안' 쪽으로만 바꾸고, 바뀌는 곳은 두 밴드 사이뿐 ===")
    n_same = n_diff = n_bad = 0
    for ia in range(0, 21):
        for jf in range(0, 21):
            d_a, d_f = 0.005 * ia, 0.005 * jf
            b0, b1 = band_r0(d_a, d_f), band_r1(d_a, d_f)
            for kl in range(-240, 241):
                l_val = 0.0025 * kl
                v0_, v1_ = verdict_from(l_val, b0), verdict_from(l_val, b1)
                if v0_ == v1_:
                    n_same += 1
                    continue
                n_diff += 1
                ok = (v0_ in ("A>F 갈림", "F>A 갈림") and v1_ == "밴드 안" and b0 < abs(l_val) <= b1)
                n_bad += (not ok)
    print(f"  격자 (Δ_A, Δ_F ∈ 0–0.10 · L ∈ ±0.60) {n_same + n_diff} 점: 같음 {n_same} · 다름 {n_diff} (모두 r0 갈림 → r1 밴드 안 · 두 밴드 사이) · 어긋남 {n_bad}")
    check(n_bad == 0, "r1 이 r0 의 '밴드 안' 을 '갈림' 으로 바꾸는 점 = 0 · 다른 점은 모두 두 밴드 사이")
    clean = arms_of(0.150, 0.145, 0.120, 0.118)
    va, ia_ = classify_r0(clean)
    vb, ib_ = classify_r1(clean)
    print(f"  보기 (모두 분리 · u <= 0.95): r0 → {va} (Δ_A {ia_['d_a']:.5f} · Δ_F {ia_['d_f']:.5f}) · r1 → {vb} (같은 Δ · L {ib_['l_val']:.5f} · band {ib_['band']:.5f})")
    check(abs(ia_["d_a"] - ib_["d_a"]) == 0 and abs(ia_["d_f"] - ib_["d_f"]) == 0, "절단 · 경계 없으면 r1 의 L · Δ = r0 와 같음 (밴드식만 다름)")
    seed_v = {"101": "미정", "202": "밴드 안", "303": "밴드 안"}
    print(f"  P-UL-4′ 예측 꼴 (s101 미정 · s202 · s303 밴드 안) → {bundle_r1(seed_v)}")
    check(bundle_r1(seed_v).startswith("K02UL_UNDET"), "예측 묶음 꼴 = K02UL_UNDET")

    print("\n=== 8. TECH (P2-03) — 합성 기록 셋 · n_unload 기대 = s101 g16 값 ===")
    n_exp = a16["n_unload"]
    recs = {
        "T1 상한 정지 (hit_cap · 드라이버는 탈압을 돌려 e 를 남김)": dict(
            status="COMPLETE", hit_cap=True, phi_m_at_target=None, h_u=0.57, h_sep=0.65,
            e_springback=0.65 / 0.57 - 1.0, n_unload_rows=n_exp, u4_neg_top_steps=0),
        "T2 목표 미도달 (가압 걸음 다 씀 · h_u 없음)": dict(
            status="COMPLETE", hit_cap=False, phi_m_at_target=None, h_u=None, h_sep=None,
            e_springback=None, n_unload_rows=0, u4_neg_top_steps=0),
        "T3 탈압 중 시간 한도 (잘린 탈압에서 h_sep 계산됨)": dict(
            status="TIME_LIMIT", hit_cap=False, phi_m_at_target=0.83, h_u=0.589, h_sep=0.60,
            e_springback=0.60 / 0.589 - 1.0, n_unload_rows=n_exp // 3, u4_neg_top_steps=0),
    }
    for tag, rec in recs.items():
        t0, t1 = tech_r0(rec), tech_r1(rec, n_exp)
        print(f"  {tag}: r0 TECH {t0 or '없음'} | r1 TECH {t1}")
        check(bool(t1), f"{tag}: r1 = TECH")
    check(not tech_r0(recs["T1 상한 정지 (hit_cap · 드라이버는 탈압을 돌려 e 를 남김)"]),
          "T1: r0 문구 ('상한 정지로 탈압 없음') 로는 못 잡음 = agy P2-03 재현")

    print("\n=== 끝 ===")
    if FAILS:
        print(f"FAIL {len(FAILS)}")
        for m in FAILS:
            print("  - " + m)
        return 1
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
