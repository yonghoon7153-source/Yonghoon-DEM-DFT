#!/usr/bin/env python3
"""Independent verification script for SUY2D-K10K02-1206 (0 MPM steps).

Verifies:
  1. Pinned driver/source SHA-256 hashes and Step A-2C 19-arm receipt integrity.
  2. All K10 g12/g16/g20 pressure ratios, geometric means, 12 ln P & 9 Phi_d series,
     monotonicity, Memo 3.2 A/B windows, big-change flags, gaps, and exact g24 grids.
  3. Exact K02 W, dt, v_wall, n_unload, h_u, e_max, stroke usage, and step rates.
  4. Timing & RAM arithmetic for K10 g24 and K02 unload.
  5. Concrete counterexamples for SUY2D-P1-01 (missing-Delta censoring bug) and
     SUY2D-P2-01 (12->16 band multiplier loss).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_planA_step2_driver as s2  # noqa: E402


def main() -> int:
    a2c_path = REPO / "docs/reviews/agy_master_handoff_20261206/results_summaries/stepA2c_offline_analysis.json"
    pkg_dir = REPO / "docs/reviews/agy_supp_20261206/02_suyoung_2d_decision_package"
    k02_s2_path = REPO / "docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/3b_k02_summary.json"
    rem6_path = REPO / "docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/rem6_summary.json"
    a2b_rec_dir = REPO / "docs/reviews/suyoung_planA_step2b_g16_multiseed_20261203/results/arm_receipts"

    a2c = json.loads(a2c_path.read_text(encoding="utf-8"))
    k02_s2 = json.loads(k02_s2_path.read_text(encoding="utf-8"))
    rem6 = json.loads(rem6_path.read_text(encoding="utf-8"))

    print("=== 1. PINNED HASHES & A-2C RECEIPTS ===")
    pin_ok = True
    for grp in ("pinned_drivers", "pinned_sources"):
        for rel, exp in a2c[grp].items():
            act = hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
            ok = (act == exp)
            pin_ok = pin_ok and ok
            print(f"  {grp:14s} {rel}: ok={ok} ({act[:12]})")
    sum_sha = hashlib.sha256((pkg_dir / "summaries/stepA2c_summary.json").read_bytes()).hexdigest()
    sum_ok = (sum_sha == a2c["production_summary_link"]["sha256"])
    print(f"  stepA2c_summary.json link sha match: {sum_ok} ({sum_sha[:12]})")
    assert pin_ok and sum_ok

    arm_dirs = sorted([d for d in (pkg_dir / "arm_receipts").iterdir() if d.is_dir() and not d.name.startswith("_")])
    assert len(arm_dirs) == 19
    hit_cap_true = 0
    k10_g20 = {}
    k02_g16 = {}
    for d in arm_dirs:
        meta = json.loads((d / "arm_meta.json").read_text(encoding="utf-8"))
        res = json.loads((d / "result.json").read_text(encoding="utf-8"))
        rec = json.loads((d / "receipt.json").read_text(encoding="utf-8"))
        rsha = hashlib.sha256((d / "result.json").read_bytes()).hexdigest()
        assert rsha == rec["result_sha256"] == meta["result_sha256"], d.name
        assert meta["u4_status"] == "NOT_MEASURED_LOAD_ONLY"
        if res["hit_cap"]:
            hit_cap_true += 1
        if d.name.startswith("K10_"):
            k10_g20[d.name] = (res["elapsed_s"], res["steps_done"], res["grid"], meta["max_rss_mb"])
        else:
            k02_g16[d.name] = (res["elapsed_s"], res["steps_done"], res["grid"], res["h_u"], res["am_load_share_at_target"], meta["max_rss_mb"])
    print(f"  19/19 arm_receipts SHA verified, hit_cap_true={hit_cap_true}, crosscheck_ok={a2c['crosscheck_ok']}, diffs={a2c['diffs']}")

    print("\n=== 2. K10 PRESSURE RATIOS, 12 ln P SERIES & 9 Phi_d SERIES ===")
    k10a = a2c["analysis"]["k10_analysis"]
    pr = k10a["pressure_ratios_S_over_F05"]
    all_r = []
    for phi_k in ("0.86", "0.90"):
        for g_k in ("g12", "g16", "g20"):
            rs = [pr[g_k][phi_k]["per_seed"][s]["ratio_S_over_F05"] for s in ("101", "202", "303")]
            all_r.extend(rs)
            gm = math.exp(sum(math.log(x) for x in rs) / 3.0)
            print(f"  R phi={phi_k} {g_k}: {[round(x, 6) for x in rs]} geom_mean={gm:.6f}")
    print(f"  18/18 R > 1: {all(x > 1.0 for x in all_r)} range=[{min(all_r):.6f}, {max(all_r):.6f}]")

    proj_lo = (1.0 / 20.0 - 1.0 / 24.0) / (1.0 / 16.0 - 1.0 / 20.0)
    proj_hi = math.log(24.0 / 20.0) / math.log(20.0 / 16.0)
    print(f"  Nominal one-term projection multiplier (p=1..p->0): [{proj_lo:.6f}, {proj_hi:.6f}]")

    lnp_mono = 0
    lnp_step_abs = []
    lnp_a_closed = []
    lnp_d1_big = []
    lnp_d16_20_big = []
    lnp_proj_big = []
    for arm in ("S", "F05"):
        key = "p_S" if arm == "S" else "p_F05"
        for phi_k in ("0.86", "0.90"):
            for s in ("101", "202", "303"):
                x12 = math.log(pr["g12"][phi_k]["per_seed"][s][key])
                x16 = math.log(pr["g16"][phi_k]["per_seed"][s][key])
                x20 = math.log(pr["g20"][phi_k]["per_seed"][s][key])
                d1, d16_20 = x16 - x12, x20 - x16
                lnp_step_abs.extend([abs(d1), abs(d16_20)])
                mono = (d1 * d16_20 > 0)
                if mono:
                    lnp_mono += 1
                assert abs(d1) > 0.02
                if mono and abs(d16_20) > 1.1 * abs(d1):
                    lnp_a_closed.append(f"{arm}_{phi_k}_s{s}({d16_20/d1:.4f})")
                if abs(d1) > 0.173:
                    lnp_d1_big.append(f"{arm}_{phi_k}_s{s}(|d1|={abs(d1):.5f})")
                if mono and abs(d16_20) > 0.173:
                    lnp_d16_20_big.append(f"{arm}_{phi_k}_s{s}(|d16_20|={abs(d16_20):.5f})")
                d2_hi = abs(d16_20) * (1.0 + proj_hi)
                if not (abs(d1) > 0.173 or (mono and abs(d16_20) > 0.173)) and d2_hi > 0.173:
                    lnp_proj_big.append(f"{arm}_{phi_k}_s{s}(|d2|_proj=[{abs(d16_20)*(1+proj_lo):.4f},{d2_hi:.4f}])")
    print(f"  lnP monotonic={lnp_mono}/12, |step|=[{min(lnp_step_abs):.5f}, {max(lnp_step_abs):.5f}]")
    print(f"  lnP A-closed if mono (3): {lnp_a_closed}")
    print(f"  lnP |d1|>0.173 unconditional (1): {lnp_d1_big}")
    print(f"  lnP |d16_20|>0.173 if mono (3): {lnp_d16_20_big}")
    print(f"  lnP projected |d2|>0.173 extra (2): {lnp_proj_big}")

    r9 = k10a["richardson_9_series"]
    phi_q = {}
    phi_a_closed = []
    for k, v in sorted(r9.items()):
        vv = v["phi_d_native25_target"]
        g12, g16, g20 = vv["q"]
        d1, d16_20 = g16 - g12, g20 - g16
        assert d1 * d16_20 > 0
        phi_q[k] = (g12, g16, g20, d1, d16_20, vv)
        if abs(d16_20) > 1.1 * abs(d1):
            phi_a_closed.append(f"{k}({d16_20/d1:.4f})")
        print(f"  {k:12s}: q=({g12:.6f},{g16:.6f},{g20:.6f}) d1={d1:+.6f} d16_20={d16_20:+.6f} status={vv['status']} p={vv['p_obs']}")
    print(f"  Phi_d monotonic=9/9, A-closed if mono (2): {phi_a_closed}")

    g12_101, g16_101, g20_101, d1_101, d16_20_101, _ = phi_q["K10_F00_s101"]
    g12_202, g16_202, g20_202, d1_202, d16_20_202, _ = phi_q["K10_F00_s202"]
    g12_303, g16_303, g20_303, d1_303, d16_20_303, vv_303 = phi_q["K10_F00_s303"]
    print(f"  F00 s101 A-win=[{g16_101+0.5*d1_101:.5f},{g16_101+1.1*d1_101:.5f}] g20={g20_101:.5f} big_inc_thr={g16_101+0.015-g20_101:.6f} d2_proj=[{d16_20_101*(1+proj_lo):.5f},{d16_20_101*(1+proj_hi):.5f}]")
    print(f"  F00 s202 big_inc_thr={g16_202+0.015-g20_202:.6f} A_hi_thr={g16_202+1.1*d1_202-g20_202:.6f} inc_proj=[{d16_20_202*proj_lo:.5f},{d16_20_202*proj_hi:.5f}]")
    p303 = vv_303["p_obs"]
    m303 = (20.0**(-p303) - 24.0**(-p303)) / (16.0**(-p303) - 20.0**(-p303))
    x24_303 = g20_303 + d16_20_303 * m303
    d2_303 = x24_303 - g16_303
    print(f"  F00 s303 (p_obs={p303:.4f}): mult={m303:.4f} x24={x24_303:.5f} A_int=[{x24_303-0.002:.5f},{x24_303+3*d2_303+0.002:.5f}] big_inc_thr={g16_303+0.015-g20_303:.6f}")

    for s in ("101", "202", "303"):
        S, F05, F00 = phi_q[f"K10_S_s{s}"], phi_q[f"K10_F05_s{s}"], phi_q[f"K10_F00_s{s}"]
        g_fs = [F05[i] - S[i] for i in range(3)]
        sp_fs = [(F05[2] + F05[4] * m) - (S[2] + S[4] * m) for m in (proj_lo, proj_hi)]
        cp_fs = [(F05[2] + F05[4] * m1) - (S[2] + S[4] * m2) for m1 in (proj_lo, proj_hi) for m2 in (proj_lo, proj_hi)]
        sp_ff = [(F00[2] + F00[4] * m) - (F05[2] + F05[4] * m) for m in (proj_lo, proj_hi)]
        cp_ff = [(F00[2] + F00[4] * m1) - (F05[2] + F05[4] * m2) for m1 in (proj_lo, proj_hi) for m2 in (proj_lo, proj_hi)]
        print(f"  Gap s{s}: F05-S={[round(x, 4) for x in g_fs]} same-p=[{min(sp_fs):.4f},{max(sp_fs):.4f}] cross-p=[{min(cp_fs):.4f},{max(cp_fs):.4f}] | F00-F05 same-p=[{min(sp_ff):.4f},{max(sp_ff):.4f}] cross-p=[{min(cp_ff):.4f},{max(cp_ff):.4f}]")

    print("\n=== 3. EXACT INTEGER GRIDS (Q5), TIMING & RAM ===")
    for s in (101, 202, 303):
        pk = s2.generate_loose_polydisperse_packing(64, 1.0, 0.70, seed=s)
        dmin = 2.0 * pk["r_min"]
        gr = {c: round(c / dmin) for c in (8, 12, 16, 20, 24, 36)}
        h12, h16, h24 = 1.0 / gr[12], 1.0 / gr[16], 1.0 / gr[24]
        rel_dh = abs((h16 - h24) - (h12 - h16)) / (h12 - h16)
        lo, hi = 0.01, 5.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            val = (gr[16]**(-mid) - gr[24]**(-mid)) / (gr[12]**(-mid) - gr[16]**(-mid))
            if val > 1.1:
                lo = mid
            else:
                hi = mid
        rem_mult = 1.0 / ((gr[24] / gr[16])**mid - 1.0)
        print(f"  K10 s{s}: grids={gr} |dh2-dh1|/dh1={rel_dh:.4%} p(d2/d1=1.1)={mid:.4f} rem_err/d2={rem_mult:.4f} (g24/g20)^3={(gr[24]/gr[20])**3:.4f}")

    # g16 -> g20 timing ratios (a2b s202/s303 + rem6 s101)
    exc_list = []
    for s in (101, 202, 303):
        for c in ("S", "F05", "F00"):
            k16, k20 = f"K10_{c}_g16_s{s}", f"K10_{c}_g20_s{s}"
            d16 = rem6["arms"][k16] if s == 101 else json.loads((a2b_rec_dir / f"{k16}_result.json").read_text(encoding="utf-8"))
            t20, _, gr20, _ = k10_g20[k20]
            cube = (gr20 / d16["grid"]) ** 3
            exc = ((t20 / d16["elapsed_s"]) / cube - 1.0) * 100.0
            exc_list.append((k16, d16["elapsed_s"] / 3600.0, t20 / 3600.0, exc))
    print(f"  K10 g16->g20 excess over cube (9 arms): [{min(x[3] for x in exc_list):+.2f}%, {max(x[3] for x in exc_list):+.2f}%]")
    t20_h = [v[0] / 3600.0 for v in k10_g20.values()]
    rss20 = [v[3] for v in k10_g20.values()]
    print(f"  K10 g20 h=[{min(t20_h):.4f},{max(t20_h):.4f}], g24 cube=[{min(t20_h)*1.7165:.2f},{max(t20_h)*1.7309:.2f}] h, +18%={max(t20_h)*1.7309*1.18:.2f} h, RAM*1.44=[{min(rss20)*1.44:.1f},{max(rss20)*1.44:.1f}] MiB")

    print("\n=== 4. K02 UNLOAD STROKE, STEPS, e_max, & COUNTEREXAMPLES ===")
    eng = s2.load_engine(REPO)
    mat = s2.make_3b_elastic_material(eng, nu=0.49)
    c_p, c_s = math.sqrt(mat.LAM + 2.0 * mat.MU), math.sqrt(mat.MU)
    v_wall = 0.034 * c_s
    for s in (101, 202, 303):
        pk = s2.generate_loose_polydisperse_packing(64, 0.20, 0.70, seed=s)
        W, dmin = pk["width"], 2.0 * pk["r_min"]
        for c in (12, 16):
            gr = round(c / dmin)
            dt = 0.30 / (gr * c_p)
            n_ul = math.ceil((0.15 * W) / (v_wall * dt))
            print(f"  K02 s{s} g{c}: W={W:.4f} grid={gr} n_unload={n_ul}")

    a_ul = k02_s2["arms"]["K02_A05_g12_s101_UL"]
    f_ul = k02_s2["arms"]["K02_F05_g12_s101_UL"]
    print(f"  s101 g12 UL: e(A)={a_ul['e_springback']:.6f} stroke={(a_ul['h_sep']-a_ul['h_u'])/(0.15*0.70):.4%}; e(F)={f_ul['e_springback']:.6f} stroke={(f_ul['h_sep']-f_ul['h_u'])/(0.15*0.70):.4%}; ratio={a_ul['e_springback']/f_ul['e_springback']:.6f}")

    # P1-01 counterexamples
    eA12, eF12, eF16 = a_ul["e_springback"], f_ul["e_springback"], f_ul["e_springback"]
    e_max_A16 = 0.15 * 0.70 / k02_s2["arms"]["K02_A05_g16_s101"]["h_u"]
    L_lo = math.log(e_max_A16 / eF16)
    band_drop = max(0.08, 3.0 * abs(math.log(eF16 / eF12)) + 0.04)
    eA16_crit = math.exp(0.5 * (3.0 * math.log(eA12) - math.log(eF16) - 0.04))
    eA16_true = 0.250
    L_true = math.log(eA16_true / eF16)
    band_true = max(0.08, 3.0 * abs(math.log(eA16_true / eA12)) + 0.04)
    print(f"  [SUY2D-P1-01 CE-1a] eA12={eA12:.6f}, eF12=eF16={eF16:.6f}, A censored g16 (e_max={e_max_A16:.6f}):")
    print(f"    draft(drop Delta_A): L_lo={L_lo:.6f} > band={band_drop:.6f} => FALSE A>F")
    print(f"    true eA16>{eA16_crit:.6f} (e.g. 0.250): L_true={L_true:.6f} <= band_true={band_true:.6f} => WITHIN_BAND")

    dA_obs_min = math.log(e_max_A16 / 0.100)
    print(f"  [SUY2D-P1-01 CE-1b] eA12=0.100, eF12=eF16=0.135, A censored g16 (e_max={e_max_A16:.6f}):")
    print(f"    draft(drop Delta_A): L_lo={math.log(e_max_A16/0.135):.6f} > band=0.080000 => FALSE A>F")
    print(f"    observable lower bound alone: Delta_A>={dA_obs_min:.6f} => band>={3*dA_obs_min+0.04:.6f} >> L_lo")

    # P2-01 (Q7) counterexamples
    print("  [SUY2D-P2-01 Q7] Remaining-error multiplier 1/((n2/n1)^p - 1):")
    for label, r in (("16->24", 24.0 / 16.0), ("12->16", 16.0 / 12.0)):
        print(f"    {label}: p=1.00 -> {1/(r**1.0-1):.4f}x, p=0.72 -> {1/(r**0.72-1):.4f}x, p=0.50 -> {1/(r**0.5-1):.4f}x")
    dA_2a = 1.2 * (1.0 / 12.0 - 1.0 / 16.0)
    L_2a = 2.4 / 16.0
    b_2a = max(0.08, 3.0 * dA_2a + 0.04)
    print(f"    CE-2a (true L=0, p=1 +/-1.2/n): Delta={dA_2a:.5f}, draft band={b_2a:.5f}, L(g16)={L_2a:.5f} > band => FALSE A>F")
    dA_2b = 1.2 * (12.0**(-0.72) - 16.0**(-0.72))
    L_2b = 1.2 * (16.0**(-0.72))
    b_2b = max(0.08, 3.0 * dA_2b + 0.04)
    print(f"    CE-2b (true L=0, single-arm p=0.72 +1.2*n^-0.72): Delta={dA_2b:.5f}, draft band={b_2b:.5f}, L(g16)={L_2b:.5f} > band => FALSE A>F")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
