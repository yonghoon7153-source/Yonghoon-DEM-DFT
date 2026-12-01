#!/usr/bin/env python3
"""k1_alpha.py · 드라이버 K1 경로의 깨기 (변이) 시험 — 게이트를 하나씩 끄고 그 도구의 selftest 가 빨개지는지 본다.

  python3 tools/space/k1_alpha_mutations.py --selftest   # 정적 검사 (몇 초) — 대상이 정확히 한 번씩 · 바꾼 소스가 문법상 맞는지
                                                         #   + 음성 (없는 대상 · 두 번 있는 대상 · 문법이 깨지는 변이를 잡는지)
  python3 tools/space/k1_alpha_mutations.py              # 변이 전부 (판독 · 드라이버 · 약 25–30 분 · CPU 1 코어) → '깨기 N/N 빨강'

변이마다 고친 사본 (tools/space/_mut_k1.py · tools/modelc_v3/_mut_dd.py) 을 만들어 '--selftest' 를 돌리고 지운다 (같은 폴더라 import
경로가 같다). 빨강 = selftest 가 'N/N' 이 아님 (crash 포함) · 줄마다 처음 ✗ 난 시험 이름을 같이 찍는다.
BLAS 스레드는 1 로 묶는다 (이 컨테이너는 작은 고유값 문제에서 스레드 경합으로 100 배 느렸다 · 결과는 같다).

⛔ 이 도구가 못 하는 것
  · 검사 '모든' 경로를 덮는다고 보증하지 않는다 — 목록에 있는 게이트 줄만 끈다 (새 게이트를 넣으면 목록에 더한다).
  · 겹친 방어 (같은 실수를 두 곳이 잡는 것) 는 하나씩 끄면 초록일 수 있다 — 그래서 시험을 겹치지 않게 짰다
    (예: 시작 때 지문 대조는 '--k1_max_runs 0' 으로 · 잡마다 대조는 둘째 측정부터 바뀌는 지문으로 따로 본다).
  · 실제 UMA · QE 출력에 대한 검사가 아니다 — selftest 의 조화 상자 · 합성 자료 · 가짜 QE 출력 위에서 돈다.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "k1_alpha.py"
MUT = HERE / "_mut_k1.py"
DRIVER = HERE.parent / "modelc_v3" / "disorder_ensemble_diffusion.py"
MUT_DRIVER = HERE.parent / "modelc_v3" / "_mut_dd.py"

M = [
 # ── 계획 · 순서 · 상한 · 장부 ──
 ("순열 섞기", "    return [ids[i] for i in rng.permutation(len(ids))]", "    return ids"),
 ("봉인 해시", '    if _sha256_json(plan["sealed"]) != plan.get("sealed_sha256"):', "    if False:"),
 ("G1 결정 없이 MD 안 풂", '    if latest_decision(plan, "g1") is not True:\n        raise MissingDecision',
  "    if False:\n        raise MissingDecision"),
 ("상한", "    ok = cum + float(next_estimate) <= float(cap) + 1e-12", "    ok = True"),
 ("두 번 실패 → 결측", "    if fails >= 2:", "    if False:"),
 # ── 환경 지문 · MTK ──
 ("체크포인트 원장 해시", "        elif s != ledger_checkpoint_sha():", "        elif False:"),
 ("도구 커밋 확인", '        if not tg.get("head") or not tg.get("clean") or not all(tg["clean"].values()):', "        if False:"),
 ("지문 첫 잡 대조", '        bad = compare_fingerprint(ref["fingerprint"], fp)\n        if bad:',
  '        bad = compare_fingerprint(ref["fingerprint"], fp)\n        if False:'),
 ("첫 잡 밝힘", "    if not first_job:", "    if False:"),
 ("MTK 클래스", "    if missing:", "    if False:"),
 # ── 블록 평균 ──
 ("블록 SE NaN", "    if len(x) < 32 or not np.all(np.isfinite(x)):", "    if len(x) < 32:"),
 ("Jonsson 고원", "        if M[j] < chi2.ppf(0.99, d - j):", "        if True:"),
 # ── 홉 ──
 ("홉 골격 COM 빼기", "        f = pos[t][li] @ np.linalg.inv(cells[t]) - com[t]", "        f = pos[t][li] @ np.linalg.inv(cells[t])"),
 ("홉 2 ps 지속", "        sust = [g for g in segs if g[1] >= nmin]", "        sust = segs"),
 ("홉 문턱 표지", '    over = hs["n_hopped_li"] * 100 > round(lim * 100) * hs["n_li"]', "    over = False"),
 # ── 설정 대조 (G0 ⑥) ──
 ("설정 실수 대조", "            if not (_fin(a) and _fin(b) and abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(b)))):",
  "            if False:"),
 ("설정 문자 대조", '        elif a != b:\n            q.append(f"{k}: 런', '        elif False:\n            q.append(f"{k}: 런'),
 ("Berendsen 금지", "    if dyn in BERENDSEN_CLASSES:", "    if False:"),
 ("속도 시드 규칙", '    if rec.get("velocity_seed") != velocity_seed(spec["run_id"], att):', "    if False:"),
 ("런 지문 대조", '        bad = compare_fingerprint(ref_fp, rec.get("fingerprint", {}))\n        if bad:',
  '        bad = compare_fingerprint(ref_fp, rec.get("fingerprint", {}))\n        if False:'),
 # ── G2 ──
 ("압력 열 운동 항", "    if np.any(bad):", "    if False:"),
 ("정상성", '    ok = abs(d) <= G2["stat_nse"] * se if se > 0 else abs(d) == 0', "    ok = True"),
 ("G2 운동 온도", '    C["T_kin"] = {"pass": abs(Tm / T - 1) <= G2["T_kin_rel"], "mean_K": Tm}', '    C["T_kin"] = {"pass": True, "mean_K": Tm}'),
 ("G2 원소별 온도", '            el[c[2:]] = {"mean_K": v, "pass": abs(v / T - 1) <= G2["T_elem_rel"]}',
  '            el[c[2:]] = {"mean_K": v, "pass": True}'),
 ("G2 압력", '        C["pressure"] = {"pass": bool(bp is not None and abs(dP) <= lim),', '        C["pressure"] = {"pass": True,'),
 ("G2 폭주", '    blow = bool(np.any(np.abs(V / V[0] - 1) > G2["blowup_rel"])) if len(V) else True', "    blow = False"),
 ("G2 골격", '        C["framework"] = {"pass": bool(float(msd.max()) < G2["anion_msd_A2"] and ps4 == 1.0),',
  '        C["framework"] = {"pass": True,'),
 ("끝나지 않은 런", '    if rec.get("status") != "done":', "    if False:"),
 ("생산 줄 수", "    if nprod != want:", "    if False:"),
 # ── 파일럿 · 길이 ──
 ("t_prod 범위", "    return float(min(TPROD_MAX, max(TPROD_MIN, t))), float(raw)", "    return float(t), float(raw)"),
 ("과도 판정", '    out.update({"pass": bool(abs(d) <= thr), "nu": int(nu),', '    out.update({"pass": True, "nu": int(nu),'),
 ("파일럿 ⟨V⟩ 숨김", '    return {"run_id": spec["run_id"], "tau_V_ps": tau, "sigma_V_rel": srel, "se_warn": b["warn"],',
  '    return {"run_id": spec["run_id"], "V_mean_A3": b["mean"], "tau_V_ps": tau, "sigma_V_rel": srel, "se_warn": b["warn"],'),
 # ── 기울기 · 배치 · 곡률 ──
 ("짝 깨짐", '    if bad:\n        raise StopReadout(f"배치 짝이', '    if False:\n        raise StopReadout(f"배치 짝이'),
 ("결측 ≥ 4 점", "    if len(Ts) < MIN_WINDOW_PASS:", "    if False:"),
 ("max(σ_within, σ_between)", '"sigma_head": float(max(sw, sb)) if _fin(sb) else sw,', '"sigma_head": sw,'),
 ("G5 일치", "    if p >= G5_PMIN:", "    if True:"),
 ("연장 규칙", "    if sigma_within <= SIGMA_TARGET:", "    if True:"),
 ("불연속 의심", '    out["discontinuity_suspected"] = len(out["configs_with_resid_gt4"]) >= CURV["resid_n_configs"]',
  '    out["discontinuity_suspected"] = False'),
 ("곡률 2σ_c", '    if abs(cbar) >= CURV["c_nsig"] * sc:', "    if True:"),
 # ── G1 · G-mode · G3 · G6 · G7 · C4 · C5 ──
 ("G1 미수렴", '    if bad:\n        return {"pass": None', '    if False:\n        return {"pass": None'),
 ("G1 문턱", '    ok = abs(r["V0"]) <= G1["V0_rel"] and abs(r["B0"]) <= G1["B0_rel"] and abs(r["B0p"]) <= G1["B0p_abs"]', "    ok = True"),
 ("G-mode 입력 ΔP 만", '        if set(r) - {"group", "frame", "dP_mode_GPa"}:', "        if False:"),
 ("G-mode 문턱", '    ok = d_end <= GMODE["end_diff_GPa"] and mx <= GMODE["max_abs_GPa"]', "    ok = True"),
 ("G3", '    return {"pass": bool(abs(rel) <= G3_REL),', '    return {"pass": True,'),
 ("G6", '    return {"pass": bool(abs(alpha_npt - a) <= 2.0 * sc),', '    return {"pass": True,'),
 ("G7", "    ok = abs(a3 - alpha_bar) <= 2.0 * sc", "    ok = True"),
 ("C5 dt", "    ok = abs(lnV_dt1 - lnV_dt2) <= 2.0 * sc", "    ok = True"),
 ("C4 각", '        exc[k] = (abs(m - 90.0) - FLEX["angle_deg"]) > FLEX["nsig"] * (se or 0.0)', "        exc[k] = False"),
 ("C4 파국", '    catastrophic = (ps4 is not None and ps4 < 1.0) or abs(dv) > FLEX["catastrophic_vol_rel"]', "    catastrophic = False"),
 # ── G8 ──
 ("G8 설정 같음", "        if _settings_part(sin) != ref:", "        if False:"),
 ("G8 같은 좌표", '        if f.shape != np.array(r["positions"]).shape or np.abs(dpos).max() > 1e-6:', "        if False:"),
 ("G8 SCF 수렴", '        if not (flags["converged"] and flags["job_done"]):', "        if False:"),
 ("G8 M ≥ 20", '        if len(rs) < G8["M_min"]:', "        if False:"),
 ("G8 간격", "        if sp + 1e-9 < need:", "        if False:"),
 ("G8 공분산 항", "        return float(dP.mean()), -beta[T] * cov", "        return float(dP.mean()), 0.0"),
 ("G8 겹침", '    over = max(v["sigma_beta_dU"] for v in out["per_T"].values()) > G8["overlap_max"]', "    over = False"),
 ("G8 편향", "    elif abs(da) > thr:", "    elif False:"),
 # ── G9 ──
 ("G9 병진 빼기", "        skip = set(order[:3].tolist()) if is_gamma else set()", "        skip = set()"),
 ("G9 허수 비율", '    if frac > G9["imag_frac_max"] or fw_imag > 0:', "    if fw_imag > 0:"),
 ("G9 골격 허수", '    if frac > G9["imag_frac_max"] or fw_imag > 0:', '    if frac > G9["imag_frac_max"]:'),
 ("G9 차가운 끝", '                          if r253 is not None and r253 < G9["R_cold_min"] else None)',
  "                          if False else None)"),
 # ── 캠페인 판독 · 보류 규칙 ──
 ("정본 레지스트리", '    if p.name == "canonical_registry.json" or p == (REPO / "db/properties/canonical_registry.json").resolve():', "    if False:"),
 ("판독 결측 보류", "        if len(miss) >= 2:", "        if False:"),
 ("§3 ⑦ 정상성 보류", "        if len(st) >= 2:", "        if False:"),
 ("상한 멈춤 규칙", "    if capped and not blk1:", "    if False:"),
 ("배치 ≥ 3", "    if len(ac) < len(CONFIGS):", "    if False:"),
 ("G5 보류", '    if g5["action"].startswith("add"):', "    if False:"),
 ("연장 보류", '    if ext["action"] in ("extend", "add c4 c5"):', "    if False:"),
 ("G6 실패 보류", '        if not g6["pass"]:\n            rec["withheld_because"].append("G6',
  '        if False:\n            rec["withheld_because"].append("G6'),
 ("G6 미완 보류", '        rec["withheld_because"].append("G6 미완 — 머리값 없음")', "        pass"),
 ("C4 파국 보류", '        if rec["C4"]["headline_withheld"]:', "        if False:"),
 ("C5 보류", '        if not rec["C5"]["pass"]:', "        if False:"),
 ("불연속 보류", '    if curv.get("discontinuity_suspected"):', "    if False:"),
 ("partially mobile", '    if len(mob) >= HOP["mobile_n_configs"]:', "    if False:"),
 ("판독 G1 결정", '    if latest_decision(plan, "g1") is not True:\n        rec["withheld_because"]',
  '    if False:\n        rec["withheld_because"]'),
 ("판독 G1 실패", '    if extras.get("g1", {}).get("pass") is False:', "    if False:"),
 ("판독 G8 미완", '    if "g8" not in extras or extras["g8"].get("label") is None:', "    if False:"),
 # ── 개정 3 (2026-12-01 저녁 · 같은 날 고침) — Q14 캠페인 멈춤 · 결속 (Q23 끝 창 SE 변이 셋은 개정 4 에서 FD 변이로 바뀌었다) ──
 ("Q14 두 번째 판정", "    discards = [float(eq_ps), float(eq_ps) * TRANSIENT_FACTOR][:TRANSIENT_MAX_CHECKS]", "    discards = [float(eq_ps)]"),
 ("Q14 한 번만 늘림", "    discards = [float(eq_ps), float(eq_ps) * TRANSIENT_FACTOR][:TRANSIENT_MAX_CHECKS]",
  "    discards = [float(eq_ps), float(eq_ps) * TRANSIENT_FACTOR, float(eq_ps) * TRANSIENT_FACTOR ** 2]"),
 ("Q14 캠페인 멈춤 판정", '        verdict = "campaign_stop"', '        verdict = "pass_after_doubling"'),
 ("Q14 멈춘 뒤 잡 안 풂", "    if why:                                              # 개정 3 Q14 (12-01 저녁)",
  "    if False:                                            # 개정 3 Q14 (12-01 저녁)"),
 ("Q14 멈춤 — MD 아닌 잡도", "    why = campaign_stop_problem(plan, run_id)\n",
  '    why = None if r["kind"] != "md" else campaign_stop_problem(plan, run_id)\n'),
 ("Q14 멈춤 남는 잡 = 파일럿까지", '    keep = ids[:ids.index(f"pilot_c1_{_tkey(PILOT_T)}") + 1]',
  '    keep = ids[:ids.index(f"pilot_c1_{_tkey(PILOT_T)}") + 2]'),
 ("Q14 판독 멈춤", "    if stop:                                             # 개정 3 Q14 (12-01 저녁)",
  "    if False:                                            # 개정 3 Q14 (12-01 저녁)"),
 ("Q14 파일럿 결정 멈춤", '    if tr["verdict"] == "campaign_stop":\n        add_decision(plan, CAMPAIGN_STOP_KEY',
  '    if False:\n        add_decision(plan, CAMPAIGN_STOP_KEY'),
 ("Q14 멈춤 이름표 글자", 'CAMPAIGN_STOP_LABEL = "campaign stopped — pilot transient not settled (Q14)"',
  'CAMPAIGN_STOP_LABEL = "campaign stopped (Q14)"'),
 # ── 개정 4 (2026-12-01 · FD 반영) — 과도 판정 (FD Q1 · Q2) · 파일럿 140 ps · 합성 문 · G-mode 세 온도 · 결정 23 · 원장 active · 글자 핀 ──
 ("FD 첫 창 SE 합침 (풀링)", "    se_d = math.sqrt(2.0) * se_w", '    se_d = math.hypot(block_se(a)["se"], se_w)'),
 ("FD √2", "    se_d = math.sqrt(2.0) * se_w", "    se_d = se_w"),
 ("FD 정규 2 (t 대신)", "    tq = _t_quantile(TRANSIENT_T_QUANTILE, nu)", "    tq = 2.0"),
 ("FD ν = K − 1", "    nu = K - 1\n", "    nu = K\n"),
 ("FD 자동 고원 블록 (agy 글자 그대로)",
  "    se_ref = float(bm.std(ddof=1)) / math.sqrt(K)                  # SE_ref = sd(블록 평균, ddof 1)/√K\n    nu = K - 1\n",
  '    _bj = block_se(ref)\n    se_ref = _bj["se"] * math.sqrt(len(ref) / (K * nB))\n    nu = max(1, _bj["n_blocks"] - 1)\n'),
 ("FD 블록 끝에 맞춤 (앞 나머지 버림)", "    bm = ref[len(ref) - K * nB:].reshape(K, nB).mean(axis=1)", "    bm = ref[:K * nB].reshape(K, nB).mean(axis=1)"),
 ("FD ddof 1", "    se_ref = float(bm.std(ddof=1)) / math.sqrt(K)", "    se_ref = float(bm.std(ddof=0)) / math.sqrt(K)"),
 ("FD SE_W 축척 √(K·B/W)", "    se_w = se_ref * math.sqrt(K * nB / nW)", "    se_w = se_ref"),
 ("FD 첫 창 대 끝 창 (기준 구간 평균 아님)", "    d = float(x[-nW:].mean() - a.mean())", "    d = float(ref.mean() - a.mean())"),
 ("FD K < 4 창이 모자라다", "    if K < TRANSIENT_K_MIN:\n        return dict(out, why=TRANSIENT_SHORT)",
  "    if False:\n        return dict(out, why=TRANSIENT_SHORT)"),
 ("FD 비유한 값", '    if not np.all(np.isfinite(x)):\n        return dict(out, why="유한하지', '    if False:\n        return dict(out, why="유한하지'),
 ("Q23 값 W 30 ps", '"window_ps": 30.0,', '"window_ps": 20.0,'),
 ("Q23 값 B 10 ps", '"block_ps": 10.0, "K_min": 4', '"block_ps": 5.0, "K_min": 4'),
 ("Q23 값 K ≥ 4", '"K_min": 4, "t_quantile"', '"K_min": 3, "t_quantile"'),
 ("Q23 값 t 0.975", '"t_quantile": 0.975}', '"t_quantile": 0.95}'),
 ("파일럿 생산 120 ps", "PILOT_T, PILOT_PROD_PS = 333.15, 120.0", "PILOT_T, PILOT_PROD_PS = 333.15, 80.0"),
 ("파일럿 여유 K ≥ 4 · 창 둘", "        if n < 2 * nW or K < TRANSIENT_K_MIN:", "        if False:"),
 ("봉인 전 파일럿 여유", "    pm = pilot_margin_problem()\n    if pm:", "    pm = pilot_margin_problem()\n    if False:"),
 ("Q14 파일럿 버림 뒤 구간", '    m = th["t_ps"] > tr["discard_ps"] + 1e-9', '    m = th["phase"] == "prod"'),
 ("결정 원장 id 결속", "    if len(hit) != 1:", "    if False:"),
 ("카드 결속 Q 집합 (개정 3 ∪ 4)", "    if card_q != tool_dec:", "    if False:"),
 ("개정 3 ∩ 4 = ∅", "    if both:\n        probs.append", "    if False:\n        probs.append"),
 ("FD 키 안 셈 (re.match · 'FD_…' 는 Q 결정 아님)", '    return {int(m.group(1)): k for k in block for m in [re.match(r"Q(\\d+)_", k)] if m}',
  '    return {int(m.group(1)): k for k in block for m in [re.search(r"Q(\\d+)_", k)] if m}'),
 ("미정 0 (결과 뒤 손잡이)", '    if pend:\n        probs.append(f"도구에 미정', '    if False:\n        probs.append(f"도구에 미정'),
 ("개정 4 값 글자 (카드 = 도구 값 · 까닭)", "            if d[CARD_AMEND4_KEY][ck] != want:", "            if False:"),
 ("FD 글자 핀", '    if miss:\n        return "카드 개정 4 FD 글자', '    if False:\n        return "카드 개정 4 FD 글자'),
 ("원장 결정 active", '    if hit[0].get("decision_state") != "active":', "    if False:"),
 ("개정은 본 결정을 amends", "        if DECISION_ID not in am:", "        if False:"),
 ("개정 4 결정을 봉인 전에", "AMEND_DECISIONS = (AMEND3_DECISION_ID, AMEND4_DECISION_ID)", "AMEND_DECISIONS = (AMEND3_DECISION_ID,)"),
 ("봉인 전 카드 결속", '    if cp:\n        raise RefuseStart("카드 결속 문제', '    if False:\n        raise RefuseStart("카드 결속 문제'),
 ("봉인 전 합성 문", '    if not sg["pass"]:\n        raise RefuseStart("합성 문', '    if False:\n        raise RefuseStart("합성 문'),
 ("합성 문 ① 멈춤 문턱", '    ok_noise = stop_frac <= G["stop_max_frac"] + 1e-12', "    ok_noise = True"),
 ("합성 문 ② 경사 문턱", '    ok_ramp = ramp["pass"] <= G["ramp_first_pass_max"]', "    ok_ramp = True"),
 ("합성 문 τ_V 2 ps", '"tau_V_ps": 2.0, "sigma_rel"', '"tau_V_ps": 0.1, "sigma_rel"'),
 ("합성 문 1,000 번", '{"n_trials": 1000,', '{"n_trials": 100,'),
 ("G-mode 세 온도 (293.15 K)", "GMODE_NVT_T = (253.15, 293.15, 333.15)", "GMODE_NVT_T = (253.15, 333.15)"),
 ("G-mode 두 끝 (253 대 333)", 'GMODE_ENDS = (f"nvt_T{min(GMODE_NVT_T):.2f}", f"nvt_T{max(GMODE_NVT_T):.2f}")',
  'GMODE_ENDS = (f"nvt_T{min(GMODE_NVT_T):.2f}", "nvt_T293.15")'),
 ("G-mode 묶음 표 (판독)", "    need = tuple(GMODE_SOURCES)", '    need = ("nvt_T253.15", "nvt_T333.15", "pilot")'),
 ("τ̂_V 기록 문턱", "    if _fin(tau_V_ps) and float(tau_V_ps) > TRANSIENT_TAU_FLAG_PS:", "    if False:"),
 ("τ̂_V 문턱 = B/4", "TRANSIENT_TAU_FLAG_PS = TRANSIENT_BLOCK_PS / 4.0", "TRANSIENT_TAU_FLAG_PS = TRANSIENT_BLOCK_PS / 2.0"),
 ("τ̂_V 기록 → 계획", '    if r.get("transient_tau_flag"):\n        add_decision(plan, TAU_FLAG_KEY', '    if False:\n        add_decision(plan, TAU_FLAG_KEY'),
 ("τ̂_V 기록 → 판독 flags", "    if tf:                                               # 개정 4 FD Q1",
  "    if False:                                            # 개정 4 FD Q1"),
 ("열린 선택 나눔", '    dec = {k: v["value"] for k, v in choices.items() if v.get("status") == "결정"}', "    dec = {}"),
 ("봉인 전 결속", '    if bad:\n        raise RefuseStart("결속 문제', '    if False:\n        raise RefuseStart("결속 문제'),
 ("G8 이름표 글자", '        out["label"] = "DFT 대조 해상도 부족"', '        out["label"] = "DFT 대조 해상도 부족 (insufficient)"'),
 ("쓸 수 있는 시도만", '            if s_.get("usable") and (best is None or s_["attempt"] > best[1]["attempt"]):',
  '            if best is None or s_["attempt"] > best[1]["attempt"]:'),
]

#: 드라이버 (K1 절) 변이 — selftest 는 'disorder_ensemble_diffusion.py --selftest' (옛 시험 + K1 시험)
M_DRIVER = [
 ("앙상블 목록 밖 거부", '    if ens in ("npt_mtk_iso", "npt_mtk_full"):', '    if ens in ("npt_mtk_iso", "npt_mtk_full", "npt_berendsen"):'),
 ("thermo 운동 항", "        st = sp - (p.T @ (p / self.m[:, None])) / V", "        st = sp"),
 ("시작 때 지문 대조", "    ref = k1.check_or_init_reference(root, _K1_FP, first_job=args.k1_first_job)",
  '    ref = {"fingerprint_sha256": "x" * 64} if not args.k1_first_job else k1.check_or_init_reference(root, _K1_FP, first_job=True)'),
 ("잡마다 지문 대조", "        k1.check_or_init_reference(root, _K1_FP)\n        args._k1_n += 1", "        args._k1_n += 1"),
 ("run 순서", "        if undone:", "        if False:"),
 ("run 앙상블", '        if tmpl["kind"] == "md" and args.ensemble != tmpl["ensemble"]:', "        if False:"),
 ("상한 (드라이버)", '        if not ok:\n            k1._write_json(root / "k1_stop.json"', '        if False:\n            k1._write_json(root / "k1_stop.json"'),
 ("계획 계산기", '    if plan["sealed"]["calc"] != args.calc:', "    if False:"),
 ("G2 재시도", '            good = s["G2"]["pass"] or gate_free', "            good = True"),
 ("두 번째 실패 결측", "                if attempt >= 2:", "                if False:"),
 ("MTK 확인 (시작)", "    k1.require_mtk()\n    plan = k1.load_plan(root)", "    plan = k1.load_plan(root)"),
 ("재시도 새 시드", '    seed = k1.velocity_seed(spec["run_id"], attempt)', '    seed = k1.velocity_seed(spec["run_id"], 1)'),
 ("옛 경로 NPT 거부", '    if args.ensemble != "langevin_nvt":\n        raise SystemExit', '    if False:\n        raise SystemExit'),
 ("큐 잠금", "        if alive:\n            raise k1.RefuseStart(f\"{p}: 다른 큐", "        if False:\n            raise k1.RefuseStart(f\"{p}: 다른 큐"),
 ("② 블록 순서", '    if args.k1_block == "2" and not k1.block1_complete(plan, k1.read_ledger(root)):', "    if False:"),
 ("Q14 캠페인 멈춤 (드라이버)", "        except k1.CampaignStopped as e:                  # 개정 3 Q14 (12-01 저녁)",
  "        except ZeroDivisionError as e:                   # 개정 3 Q14 (12-01 저녁)"),
 ("Q14 멈춤이 외부 잡보다 먼저", "        try:\n            spec = k1.resolve_run(plan, rid)\n        except k1.CampaignStopped as e:",
  '        if tmpl["kind"] == "external":\n            return "stop"\n        try:\n            spec = k1.resolve_run(plan, rid)\n        except k1.CampaignStopped as e:'),
 ("죽은 연장 잘라 내기", "        if prev:                                         # 지난 연장이 죽었다",
  "        if False:                                        # 지난 연장이 죽었다"),
 ("G-mode 세 온도 (드라이버 · k1 표)", "    src = dict(k1.GMODE_SOURCES)",
  '    src = {"nvt_T253.15": "gmode_nvt_T253.15", "nvt_T333.15": "gmode_nvt_T333.15", "pilot": "pilot_c1_T333.15"}'),
]


def problems(src: str, muts) -> list:
    """정적 검사 — 대상이 정확히 한 번 · 바꾼 소스가 문법상 맞음 → [(이름, 이유)]."""
    bad = []
    for name, old, new in muts:
        n = src.count(old)
        if n != 1:
            bad.append((name, f"대상 문자열 {n} 곳"))
            continue
        try:
            ast.parse(src.replace(old, new))
        except SyntaxError as e:
            bad.append((name, f"문법 오류 {e.msg} (줄 {e.lineno})"))
    return bad


def _selftest() -> int:
    src = TOOL.read_text(encoding="utf-8")
    dsrc = DRIVER.read_text(encoding="utf-8")
    ok = [0, 0]

    def chk(c, m):
        ok[0] += 1
        ok[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m)

    chk(problems(src, M) == [], f"[양성] 판독 변이 {len(M)} 개 — 대상이 정확히 한 번씩 · 바꾼 소스 문법 맞음 {problems(src, M)}")
    chk(problems(dsrc, M_DRIVER) == [], f"[양성] 드라이버 변이 {len(M_DRIVER)} 개 — 대상이 정확히 한 번씩 {problems(dsrc, M_DRIVER)}")
    chk(len({n for n, _, _ in M + M_DRIVER}) == len(M) + len(M_DRIVER), "[양성] 변이 이름이 겹치지 않는다")
    fake = [("없는 대상", "if 이런_줄은_없다:", "if False:")]
    chk(problems(src, fake) and "0 곳" in problems(src, fake)[0][1], "[음성] 도구에 없는 대상을 잡는다 (낡은 변이)")
    dup = [("두 번", "\n", "\n")]
    chk(problems(src, dup) and "곳" in problems(src, dup)[0][1], "[음성] 여러 번 있는 대상을 잡는다 (어느 줄을 끄는지 모름)")
    syn = [("문법", M[0][1], M[0][1] + " (")]
    chk(problems(src, syn) and "문법" in problems(src, syn)[0][1], "[음성] 문법이 깨지는 변이를 잡는다 (가짜 빨강)")
    print(f"selftest: {ok[1]}/{ok[0]}")
    return 0 if ok[0] == ok[1] else 1


def _env():
    e = dict(os.environ)
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        e[k] = "1"
    return e


def _run(path, rx, cwd):
    r = subprocess.run([sys.executable, str(path), "--selftest"], capture_output=True, text=True, timeout=1800,
                       env=_env(), cwd=cwd)
    m = re.search(rx, r.stdout)
    first = next((ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith(("✗", "⛔ K1", "⛔ "))
                  and not ln.strip().startswith("⛔ 상한")), "")
    return r, m, first


def main() -> int:
    if "--selftest" in sys.argv[1:]:
        return _selftest()
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    src = TOOL.read_text(encoding="utf-8")
    dsrc = DRIVER.read_text(encoding="utf-8")
    bad = problems(src, M) + problems(dsrc, M_DRIVER)
    if bad:
        print("⛔ 변이 목록이 도구와 맞지 않는다 — 돌리지 않는다:", bad)
        return 2
    cwd = str(HERE.parent.parent / ".k1tmp") if (HERE.parent.parent / ".k1tmp").is_dir() else None
    red = n = 0
    try:
        for name, old, new in M:
            if only and name not in only:
                continue
            n += 1
            MUT.write_text(src.replace(old, new), encoding="utf-8")
            r, m, first = _run(MUT, r"selftest: (\d+)/(\d+)", cwd)
            hit = (m is None) or (m.group(1) != m.group(2))
            red += hit
            print(f"  {'빨강' if hit else '⛔초록'} [판독] {name} ({m.group(0) if m else 'crash rc=%d' % r.returncode}) {first[:90]}",
                  flush=True)
        for name, old, new in M_DRIVER:
            if only and name not in only:
                continue
            n += 1
            MUT_DRIVER.write_text(dsrc.replace(old, new), encoding="utf-8")
            r, m, first = _run(MUT_DRIVER, r"selftest (\d+)/(\d+) 통과", cwd)
            hit = (m is None) or (m.group(1) != m.group(2))
            red += hit
            print(f"  {'빨강' if hit else '⛔초록'} [드라이버] {name} ({m.group(0) if m else 'crash rc=%d' % r.returncode}) {first[:90]}",
                  flush=True)
    finally:
        MUT.unlink(missing_ok=True)
        MUT_DRIVER.unlink(missing_ok=True)
    print(f"깨기 {red}/{n} 빨강 (판독 {len(M)} · 드라이버 {len(M_DRIVER)})")
    return 0 if red == n else 1


if __name__ == "__main__":
    sys.exit(main())
