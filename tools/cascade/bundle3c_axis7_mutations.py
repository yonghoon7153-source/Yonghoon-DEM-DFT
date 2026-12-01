#!/usr/bin/env python3
"""bundle3c_axis7_mutations.py — 묶음 3C 축 ⑦ 도구의 깨기 (변이) 시험 (카드 §4 G0 '일부러 깨기' · CLAUDE.md 변이 규칙 P0 · P1).

검사 · 판정 한 줄씩 뒤집거나 끄고 그 도구의 selftest 가 빨개지는지 본다:
  runner  tools/cascade/product_bvse_bvlain.py          → 사본 tools/cascade/_mut_runner_<i>.py  · lock venv 로 '--selftest'
  reader  tools/cascade/analyze_cathode_reactivity.py   → 사본 tools/cascade/_mut_reader_<i>.py  · pymatgen 해석기로 '--selftest_bundle3c'
  fetch   tools/oxidation/interface_reactivity_v2.py    → 사본 tools/oxidation/_mut_fetch_<i>.py · pymatgen 해석기로 '--selftest_fetch3c'

  python3 tools/cascade/bundle3c_axis7_mutations.py --selftest                    # 정적 검사 (대상 문자열이 정확히 한 번 · 바꾼 소스 문법) + 음성
  python3 tools/cascade/bundle3c_axis7_mutations.py --py_lock <lock venv python> --py_pm <pymatgen python> [-j 3] [--only runner|reader|fetch]
                                                                                  # 변이 전부 → '깨기 N/N 빨강' (빨강 = selftest rc ≠ 0 · crash 포함)

⛔ 이 도구가 못 하는 것
  · '모든' 경로를 덮는다고 보증하지 않는다 — 목록에 있는 검사 줄만 바꾼다 (새 검사를 넣으면 목록에 더한다).
  · 빨강의 이유를 판정하지 않는다 — 처음 ⛔ / ✗ 줄을 보여 줄 뿐이다 (crash 는 그 줄 없이 끝날 수 있다).
  · 실제 MP 구조 · bvlain 의 실제 물질 실행이 아니다 — 도구 selftest 의 토이 구조 · 가짜 실행 함수 · 가상 원자료 위에서 돈다.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = {"runner": (ROOT / "tools" / "cascade" / "product_bvse_bvlain.py", "--selftest"),
         "reader": (ROOT / "tools" / "cascade" / "analyze_cathode_reactivity.py", "--selftest_bundle3c"),
         "fetch": (ROOT / "tools" / "oxidation" / "interface_reactivity_v2.py", "--selftest_fetch3c")}

M = [
    # ── 러너: G6 수치 설정 ──
    ("runner", "실제 간격 = L/(N−1) (양 끝 포함)", "    return L / (n - 1) if n >= 2 else math.inf", "    return L / n if n >= 2 else math.inf"),
    ("runner", "간격 문턱 0.10", "    return all(s <= vmax for s in sp), sp", "    return all(s <= vmax + 0.01 for s in sp), sp"),
    ("runner", "초셀 덮음 = (배수 − 1)/2 × d", "    cov = [((s - 1) // 2) * di for s, di in zip(sc, d)]", "    cov = [((s + 1) // 2) * di for s, di in zip(sc, d)]"),
    ("runner", "bvlain _scale_cell 그대로 (c 축 β 두 번)", "    sc = 2 * math.ceil(r_cut / min(c * math.sin(be), c * math.sin(be))) + 1",
     "    sc = 2 * math.ceil(r_cut / min(c * math.sin(al), c * math.sin(be))) + 1"),
    ("runner", "셀 규칙 (못 덮으면 관용)", '    if cands["niggli"][1]["ok"]:\n        return "niggli", None', '    if True:\n        return "niggli", None'),
    ("runner", "k 번째 이웃 ≥ 6 Å", "    if kmin_first >= kmin_A:", "    if kmin_first >= kmin_A - 1.0:"),
    ("runner", "k 200 대체 뒤 판정", "    if kmin_fallback >= kmin_A:", "    if False:"),
    ("runner", "자식 k 번째 이웃 짧음", '                elif math.isfinite(calc._kth_min) and calc._kth_min < S["kth_min_A"]:', "                elif False:"),
    ("runner", "덮음 부족 거부", '    if not cov["ok"]:\n        return {**rec, "status": "G6-coverage"', '    if False:\n        return {**rec, "status": "G6-coverage"'),
    ("runner", "bvlain 초셀 배수 대조", '    elif res["status"] == "ok" and res.get("scale_used") != cov["scale"]:', "    elif False:"),
    ("runner", "stdout 오류 줄 기록", '    out["bvlain_stdout"] = [ln for ln in buf.getvalue().splitlines() if ln.strip()]', '    out["bvlain_stdout"] = []'),
    ("runner", "메모리: 남은 것 부족 → 멈춤", "    if n_bytes > avail:", "    if False:"),
    # ── 러너: 류 (⑤–⑧) · 산화수 ──
    ("runner", "X 판정 (음이온 · 전하)", "    return sorted((el, int(q)) for el, q in oxi.items() if q < 0 and (el, int(q)) not in table)",
     "    return sorted((el, int(q)) for el, q in oxi.items() if q < 0 and el not in {a for a, _ in table})"),
    ("runner", "원소당 원자가 하나", "    if multi:\n        return None, f\"한 원소에 원자가 둘 이상", "    if False:\n        return None, f\"한 원소에 원자가 둘 이상"),
    ("runner", "Li +1", '    if oxi.get("Li") != 1:', "    if False:"),
    ("runner", "두 판정 교차", "    if set(guess_first) != set(oxi) or any(abs(float(guess_first[el]) - oxi[el]) > 1e-9 for el in oxi):", "    if False:"),
    ("runner", "류 순서: U-struct 먼저", '    if fetch_verdict != "ok":\n        return "U-struct"', '    if False:\n        return "U-struct"'),
    ("runner", "류 순서: U-disorder", '    if not is_ordered:\n        return "U-disorder"', '    if False:\n        return "U-disorder"'),
    ("runner", "류: X 는 지도 안 그림", '    if out:\n        return "X", f"bvlain Li⁺ 표 밖 음이온 {out}"', '    if False:\n        return "X", f"bvlain Li⁺ 표 밖 음이온 {out}"'),
    # ── 러너: G3 · τ ──
    ("runner", "G3 간격 0.10 (옛 0.05 아님)", "    if gap < G3_GAP_EV:", '    if gap < decimal.Decimal("0.05"):'),
    ("runner", "G3 다섯 모두 유한", "    bad = [n for n, v in vals.items() if v is None or not math.isfinite(float(v))]", "    bad = [n for n, v in vals.items() if v is None]"),
    ("runner", "τ 반올림 (반값 위로)", "    tau = ((mF + mP) / 2).quantize(TAU_QUANT, rounding=TAU_ROUNDING)",
     "    tau = ((mF + mP) / 2).quantize(TAU_QUANT, rounding=decimal.ROUND_HALF_EVEN)"),
    ("runner", "τ = 중간점", "    tau = ((mF + mP) / 2).quantize(TAU_QUANT, rounding=TAU_ROUNDING)",
     "    tau = ((mF + mP) / 2 + decimal.Decimal(\"0.01\")).quantize(TAU_QUANT, rounding=TAU_ROUNDING)"),
    ("runner", "s = 간격 / 4", "    s = gap / 4", "    s = gap / 5"),
    ("runner", "C = E_3D ≤ τ (같으면 C)", '    return "C" if (math.isfinite(v) and dec(v) <= t) else "N"', '    return "C" if (math.isfinite(v) and dec(v) < t) else "N"'),
    ("runner", "두 셀 대조 0.02 eV", '    return d <= SETTINGS["ref_cell_check_dE3D_eV"] + 1e-12, d', "    return True, d"),
    ("runner", "결정론 (첫 기준 물질 두 번)", '            if not same:\n                g6["problems"]', '            if False:\n                g6["problems"]'),
    # ── 러너: 봉인 · lock · 순서 ──
    ("runner", "원장 비준 칸 봉인 해시 (정확한 자리)", '    if (x.get("ratification") or {}).get(LEDGER_SEAL_FIELD) != seal_sha:',
     '    if seal_sha not in json.dumps(x.get("ratification") or {}, ensure_ascii=False):'),
    ("runner", "원장 비준 칸 봉인 해시 (있어야)", '    if (x.get("ratification") or {}).get(LEDGER_SEAL_FIELD) != seal_sha:', "    if False:"),
    ("runner", "러너 sha = 봉인", '    if (seal.get("tools_sha256") or {}).get(SELF_REL) != want:', "    if False:"),
    ("runner", "설정 = 봉인", '    if seal.get("settings") != SETTINGS:', "    if False:"),
    ("runner", "pip freeze = lock", "    if fz != LOCK_SHA256:", "    if False:"),
    ("runner", "bvlain 파일 해시", "    bad = sorted(k for k in BVLAIN_FILES if got[k] != BVLAIN_FILES[k])", "    bad = []"),
    ("runner", "fetch_log 통과", '        if fl.get("ok") is not True or fl.get("same_mp_version") is not True:', "        if False:"),
    ("runner", "류는 한 번 (classify 순서)", '    for nm in ("classes", "refs", "tau", "products"):', "    for nm in ():"),
    ("runner", "τ 는 한 번 (τ 있으면 거부)", '    if (run_dir / FILES["tau"]).exists():\n        raise Refuse("tau_record.json 이 이미 있다', '    if False:\n        raise Refuse("tau_record.json 이 이미 있다'),
    ("runner", "산물이 있으면 기준 물질 안 돌림", '    if (run_dir / FILES["products"]).exists():\n        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 다시 봉인',
     '    if False:\n        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 다시 봉인'),
    # ── 덧붙임 2 (G6 해당 없음 · refs_judge) ──
    ("runner", "해당 없음 = Niggli 덮음 실패일 때만", '        if rule_mode == "conventional" and nig_short:', '        if rule_mode == "conventional":'),
    ("runner", "Niggli 덮음 실패 = status + 덮음 기록", '        nig_short = nig.get("status") == "G6-coverage" and (nig.get("coverage") or {}).get("ok") is False',
     '        nig_short = nig.get("status") == "G6-coverage"'),
    ("runner", "해당 없음: 실제로 쓴 셀 덮음", '            if used.get("status") != "ok" or (used.get("coverage") or {}).get("ok") is not True:', '            if used.get("status") != "ok":'),
    ("runner", "해당 없음: 실제로 쓴 셀 검사", '            if used.get("status") != "ok" or (used.get("coverage") or {}).get("ok") is not True:', "            if False:"),
    ("runner", "대조할 기준 물질 0 → 멈춤", "    if refs and not app:", "    if False:"),
    ("runner", "규칙 셀 · 덮음 기록 맞음", '            if rule_mode == "conventional" or nig_short:\n                g6["problems"].append(f"{n}: Niggli 덮음 기록',
     '            if False:\n                g6["problems"].append(f"{n}: Niggli 덮음 기록'),
    ("runner", "두 행 규칙 셀 같음", '        if rule_mode not in ("niggli", "conventional") or rr["conventional"].get("rule_cell") != rule_mode:',
     '        if rule_mode not in ("niggli", "conventional"):'),
    ("runner", "τ 는 규칙 셀 값", "        rule = rr[rule_mode]", '        rule = rr["niggli"]'),
    ("runner", "한계 문장 (대조 수)", '        "limit": f"상자 (셀 선택) 독립은 기준 물질 {len(refs)} 중 {len(app)} 에서만 보였다',
     '        "limit": f"상자 (셀 선택) 독립은 기준 물질 {len(refs)} 중 {len(refs)} 에서만 보였다'),
    # ── 보관 (--archive_attempt) · 다시 정한 류 ──
    ("runner", "보관 이름 꼴", '    if not re.fullmatch(r"attempt\\d+_[a-z0-9_]+", str(name or "")):', "    if False:"),
    ("runner", "보관 덮어쓰기 금지", "    if dest.exists():\n        raise Refuse(f\"{name} 이 이미 있다", "    if False:\n        raise Refuse(f\"{name} 이 이미 있다"),
    ("runner", "보관: 산물이 돈 뒤 금지", '    if (run_dir / FILES["products"]).exists():\n        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 보관',
     '    if False:\n        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 보관'),
    ("runner", "보관: G6 로 멈춘 τ 만", '    if (tau.get("g6") or {}).get("ok") is not False or tau.get("ok_for_products") is not False:\n        raise Refuse("τ 기록이 G6 불통과',
     '    if False:\n        raise Refuse("τ 기록이 G6 불통과'),
    ("runner", "보관: 파일 옮김", "        (run_dir / f).rename(dest / f)", "        pass"),
    ("runner", "보관: manifest 기록", '    manifest_add(run_dir, {"step": "archive_attempt", "name": name,', '    (lambda *a: None)(run_dir, {"step": "archive_attempt", "name": name,'),
    ("runner", "보관: 실행 번호 묶음", '    idx = [i for i, x in enumerate(invs) if x.get("step") != "archive_attempt" and i not in done]', "    idx = []"),
    ("runner", "보관: SHA256SUMS", "    n = write_sums(run_dir)\n    print(f\"보관", "    n = 0\n    print(f\"보관"),
    ("runner", "다시 정한 류 = 보관 류", '            if class_view(json.loads(pc.read_text(encoding="utf-8"))) != class_view({"items": items, "products": prods}):', "            if False:"),
    ("runner", "류 비교에 산화수 포함", '    v = {"items": {k: [c.get("class"), c.get("oxidation_states"), c.get("anions_outside_table")] for k, c in (cl.get("items") or {}).items()},',
     '    v = {"items": {k: [c.get("class")] for k, c in (cl.get("items") or {}).items()},'),
    # ── 덧붙임 결속 (seal_check) ──
    ("runner", "봉인이 덧붙임을 묶는다", "        prob += addenda_problems(seal, addenda_root)", "        prob += []"),
    ("runner", "덧붙임 빠짐", '        if a is None:\n            prob.append(f"봉인에 덧붙임', '        if False:\n            prob.append(f"봉인에 덧붙임'),
    ("runner", "덧붙임 파일 해시", '        elif not (root / rel).is_file() or sha256_file(root / rel) != a.get("sha256"):', "        elif False:"),
    ("runner", "산물: τ 해시", "    if sha256_file(tp) != tau_sha:", "    if False:"),
    ("runner", "산물: G3 · G6 가 열었나", '    if tau.get("ok_for_products") is not True:', "    if False:"),
    ("runner", "τ 기록 전 행 버리기", '        ok = (r.get("tau_record_sha256") == tau_sha and str(r.get("started_utc", "")) >= tau_created',
     '        ok = (r.get("tau_record_sha256") == tau_sha and True'),
    ("runner", "카드 조각 대조", '    return [f for f in fragments if f not in (card_text or "")]', "    return []"),
    # ── 판독기: 류 ①–④ ──
    ("reader", "4f 하한 ≥ 0.1 이면 비금속", '                and math.isfinite(gp) and gp >= AX["metal_eV"])', '                and math.isfinite(gp) and gp >= AX["wide_eV"])'),
    ("reader", "금속성 = M (X 보다 앞)", '    if g == "metallic":\n        return "M", basis', '    if False:\n        return "M", basis'),
    ("reader", "Li 없는 비금속 = B0", '    if "Li" not in els:\n        return "B0"', '    if False:\n        return "B0"'),
    # ── 판독기: 문 · 1등 · G4 · G7 ──
    ("reader", "문 방향 (묶음 2 방향 표)", '        m = (x - (h - B2_W[a])) if B2_DIR[a] == "larger" else ((h + B2_W[a]) - x)',
     '        m = ((h + B2_W[a]) - x) if B2_DIR[a] == "larger" else (x - (h - B2_W[a]))'),
    ("reader", "④ 호스트 = 1 규약", 'B3C_GATES = {"d_ncm": (0.0, "①"), "d_li": (0.0, "③"), "f_ins": (1.0, "④")',
     'B3C_GATES = {"d_ncm": (0.0, "①"), "d_li": (0.0, "③"), "f_ins": (0.0, "④")'),
    ("reader", "모름 = 탈락", '            out[a] = {"pass": None, "margin": None, "value": None}', '            out[a] = {"pass": True, "margin": None, "value": None}'),
    ("reader", "공동 1등 = 최대와 w 안", "        per[bk] = sorted(u for u in cands if vals[u][bk] >= m - B3C_W and vals[u][bk] >= B3C_W)",
     "        per[bk] = sorted(u for u in cands if vals[u][bk] >= m and vals[u][bk] >= B3C_W)"),
    ("reader", "+w (호스트보다 동률 폭 넘게)", "        per[bk] = sorted(u for u in cands if vals[u][bk] >= m - B3C_W and vals[u][bk] >= B3C_W)",
     "        per[bk] = sorted(u for u in cands if vals[u][bk] >= m - B3C_W)"),
    ("reader", "네 판 교집합", "    fin = sorted(set.intersection(*(set(v) for v in per.values()))) if per else []",
     "    fin = sorted(set.union(*(set(v) for v in per.values()))) if per else []"),
    ("reader", "G4 아는 조성 9 개", "    if len(v) < B3C_G4_MIN_N:", "    if False:"),
    ("reader", "G4 IQR ≥ w", "    if iq is None or iq < B3C_W:", "    if iq is None:"),
    ("reader", "G7 |ρ| (음수도)", "    return any(r is None or abs(r) >= B3C_RHO for r in (rho_line_a, rho_91))",
     "    return any(r is None or r >= B3C_RHO for r in (rho_line_a, rho_91))"),
    ("reader", "τ± 표지 (둘 다)", '    return {u: ("τ 강건" if (u in fin_minus and u in fin_plus) else "τ 민감") for u in final}',
     '    return {u: ("τ 강건" if (u in fin_minus or u in fin_plus) else "τ 민감") for u in final}'),
    # ── 판독기: ⑦ 회계 · 판 ──
    ("reader", "lo 판은 X 닫힘", "        f = V[\"C\"] / tot + (fx if x_open else 0.0)", "        f = V[\"C\"] / tot + fx"),
    ("reader", "암염 판 (할라이드)", '        if poly == "rs" and rf in hal:\n            return item_label(hal[rf]["key"], e)', '        if False:\n            return item_label(hal[rf]["key"], e)'),
    ("reader", "φ_U > 0.01 → 모름", '        if b["phi_U"] > B3C_PHI_U:', '        if b["phi_U"] > 0.5:'),
    ("reader", "거의 겹치는 kink 차 > w", "                if sp > B3C_W:", "                if False:"),
    ("reader", "G5 장부 합", "                if fr is not None and abs(1.0 - fr[\"ledger_sum\"]) > B3C_LEDGER_TOL:", "                if False:"),
    ("reader", "G5 Li2S ⑦ = 0", "            if v is None or abs(v) > B3C_EQ_TOL:", "            if False:"),
    ("reader", "G5 같은 조성", "                    if (x is None) != (y is None) or (x is not None and abs(x - y) > B3C_EQ_TOL):", "                    if False:"),
    ("reader", "G5 호스트 정의", '        if P0["host"][bk]["value"] is None:\n            g5.append', '        if False:\n            g5.append'),
    ("reader", "할라이드 두 판 표시", '    hsplit = [h for h in B3C_HALIDES if h in (cl.get("products") or {}) and cls0(h, "hull") != cls0(h, "rs")]',
     '    hsplit = [h for h in B3C_HALIDES if h in (cl.get("products") or {}) and cls0(h, "hull") == cls0(h, "rs")]'),
    # ── 판독기: 막는 게이트 ──
    ("reader", "G1 묶음 2 재현", '        G["G1"] = {"ok": not rep.get("blocking") and not dif,', '        G["G1"] = {"ok": True,'),
    ("reader", "G0 lock", '        if lk.get("freeze_sha256") != B.LOCK_SHA256 or not str(lk.get("python", "")).startswith("3.13."):', "        if False:"),
    ("reader", "판독기 B3C 구역 해시", '    if seal is not None and (seal.get("tools_sha256") or {}).get("tools/cascade/analyze_cathode_reactivity.py#B3C") != b3c_section_sha():',
     "    if False:"),
    ("reader", "τ 기록 판정 다시 내기", '        if json.loads(json.dumps(judge)) != {k: tau.get(k) for k in ("g6", "g3", "ok_for_products")}:', "        if False:"),
    ("reader", "G3 불통과 → 닫힘", '    if not G["G3"].get("pass"):', "    if False:"),
    ("reader", "classes.json 해시 (지도 전)", '        if cl.get("seal_sha256") != seal_sha or _b3c_sha(Path(run_dir) / B.FILES["classes"]) != tau.get("classes_sha256"):', "        if False:"),
    ("reader", "τ 기록 전 산물 행 버리기", '    keep, drop = B.stale_product_rows(pr_all, _b3c_sha(Path(run_dir) / B.FILES["tau"]), tau.get("created_utc", ""), rsh, seal_sha)',
     "    keep, drop = pr_all, []"),
    ("reader", "G6 실제 간격 다시 보기", '            if not (r.get("coverage") or {}).get("ok") or any(s > B.SETTINGS["max_spacing_A"] for s in r.get("spacing_A") or [1e9]):',
     "            if False:"),
    ("reader", "G6 k 번째 이웃 다시 보기", '            if km is None or km < B.SETTINGS["kth_min_A"] or r.get("k") not in (B.SETTINGS["k"], B.SETTINGS["k_fallback"]):', "            if False:"),
    ("reader", "문 통과 목록 = 봉인", '    G["gate_pass_list"] = {"ok": gp_now["sha256"] == (seal.get("gate_pass") or {}).get("sha256"),', '    G["gate_pass_list"] = {"ok": True,'),
    # ── 판독기: 보관 반영 G0 · 해당 없음 · 덧붙임 결속 ──
    ("reader", "G0 보관 반영 실행만", "    invs, archived, aprob = b3c_g0_invocations(invs_all, run_dir)", "    invs, archived, aprob = invs_all, set(), []"),
    ("reader", "G0 보관 문제 싣기", "    g0 += aprob", "    g0 += []"),
    ("reader", "보관: 실행 번호 검사", '        if not isinstance(idx, list) or any((not isinstance(j, int)) or j >= i or j < 0 or j in archived or invs[j].get("step") == "archive_attempt" for j in idx):',
     "        if not isinstance(idx, list):"),
    ("reader", "보관: 기록 파일 해시", '        if not ar.is_file() or _b3c_sha(ar) != x.get("archive_record_sha256"):', "        if not ar.is_file():"),
    ("reader", "보관: 옮긴 파일 해시", '        if files != x.get("files_sha256") or any(not (d / f).is_file() or _b3c_sha(d / f) != h for f, h in files.items()):', "        if False:"),
    ("reader", "보관: G6 로 멈춘 시도만", '        if tg.get("g6_ok") is not False or tg.get("ok_for_products") is not False:', "        if False:"),
    ("reader", "보관: 보관된 τ 도 G6 불통과", '            if (t.get("g6") or {}).get("ok") is not False or t.get("ok_for_products") is not False:', "            if False:"),
    ("reader", "보관: 묶은 실행 빼기", "        archived |= set(idx)", "        pass"),
    ("reader", "해당 없음 요약을 판독에", '    G["G6_refs"] = {"ok": not g6r, "problems": g6r[:10], "cell_check_summary": (tau.get("g6") or {}).get("cell_check_summary") if tau else None}',
     '    G["G6_refs"] = {"ok": not g6r, "problems": g6r[:10], "cell_check_summary": None}'),
    ("reader", "한계 문장을 결론에", '    res["limits"] = [x for x in [((tau.get("g6") or {}).get("cell_check_summary") or {}).get("limit")] if x]', '    res["limits"] = []'),
    ("reader", "덧붙임 빠짐 (봉인)", '    miss = sorted(set(B.ADDENDA_REL) - {a["path"] for a in out})', "    miss = []"),
    ("reader", "덧붙임 카드 sha256", '        if j.get("card") != "db/properties/" + B3C_CARD.name or j.get("card_sha256_at_addendum") != card_sha:', "        if False:"),
    ("reader", "대체 봉인 = 같은 1 단계 최종", '        if old.get("stage") != "final" or old.get("stage1_sha256") != stage1_sha:', "        if False:"),
    # ── 구조 받기 ──
    ("fetch", "한 실행 (이어 받기 없음)", '    if (out_dir / "fetch_log.json").exists():', "    if False:"),
    ("fetch", "봉인 sha256", "    if B.sha256_bytes(raw) != seal_sha:", "    if False:"),
    ("fetch", "1 단계 봉인", '    if seal.get("stage") != "stage1":', "    if False:"),
    ("fetch", "카드 sha256", '    if log["card_sha256"] != (seal.get("card") or {}).get("sha256"):', "    if False:"),
    ("fetch", "봉인 기준 물질 = 카드", '    if seal_refs != [(r["name"], r["group"], r["mp_id"], r["spacegroup"], r.get("nsites_card")) for r in card_refs]:', "    if False:"),
    ("fetch", "결정 active", '        if not (len(x) == 1 and x[0].get("decision_state") == "active" and x[0].get("card") == B.CARD_REL):', "        if False:"),
    ("fetch", "암염 판 = 공간군 225", "                    if num == 225:", "                    if True:"),
    ("fetch", "암염 판 = 에너지 최저", "                cand.sort(key=lambda t: (t[0], t[1]))", "                cand.sort(key=lambda t: (-t[0], t[1]))"),
    ("fetch", "원자 부피 0.5 %", "                           volume_rel_diff=rel, volume=rel <= B3C_VOL_RTOL + 1e-12)", "                           volume_rel_diff=rel, volume=rel <= 0.02)"),
    ("fetch", "화학식 대조", '            chk = {"formula": vr["phase"] == f}', '            chk = {"formula": True}'),
    ("fetch", "기준 물질 공간군 = 카드", '                chk.update(card_mp_id=(it["request"] or {}).get("material_id") == cr.get("mp_id"), card_spacegroup=vr["spacegroup"] == cr.get("spacegroup"),',
     '                chk.update(card_mp_id=(it["request"] or {}).get("material_id") == cr.get("mp_id"), card_spacegroup=True,'),
    ("fetch", "기준 물질 · 암염 판 불일치 = 거부", '            if bad and ("ref" in roles or "halide_rocksalt" in roles):', "            if False:"),
    ("fetch", "MP 판 앞뒤 같음", '    if not log["same_mp_version"] and "mp_db_version_after" in log:', "    if False:"),
    ("fetch", "id 이동 (옛 → 새)", '                    if new and new != rq["material_id"]:', "                    if False:"),
]


def mutate_src(src, old, new):
    """(바꾼 소스, 문제) — 대상이 정확히 한 번 있어야 하고 바꾼 소스가 문법상 맞아야 한다."""
    n = src.count(old)
    if n != 1:
        return None, f"대상 문자열이 {n} 번 있다 (정확히 한 번이어야 한다)"
    out = src.replace(old, new)
    try:
        ast.parse(out)
    except SyntaxError as ex:
        return None, f"바꾼 소스 문법 오류 ({ex.msg} · {ex.lineno} 줄)"
    return out, None


def selftest():
    n = [0, 0]

    def chk(c, m):
        n[0 if c else 1] += 1
        print(("  ✓ " if c else "  ✗ ") + m)
    src = {k: p.read_text(encoding="utf-8") for k, (p, _) in TOOLS.items()}
    bad = [(t, nm, mutate_src(src[t], o, w)[1]) for t, nm, o, w in M if mutate_src(src[t], o, w)[1]]
    chk(not bad, f"[양성] 변이 {len(M)} 개 — 대상이 도구에 정확히 한 번씩 있고 바꾼 소스가 문법상 맞다 ({bad[:3]})")
    chk(len({(t, nm) for t, nm, _, _ in M}) == len(M), "[양성] 변이 이름이 겹치지 않는다")
    chk(mutate_src("a = 1\n", "b = 2", "b = 3")[1] is not None, "[음성] 없는 대상은 잡는다")
    chk(mutate_src("a = 1\na = 1\n", "a = 1", "a = 2")[1] is not None, "[음성] 두 번 있는 대상은 잡는다")
    chk(mutate_src("if x:\n    y = 1\n", "if x:", "if x")[1] is not None, "[음성] 문법을 깨는 변이는 잡는다")
    print(f"mutations selftest: ✓ {n[0]} · ✗ {n[1]}")
    return 0 if n[1] == 0 else 1


def run_one(i, t, name, old, new, py):
    path, flag = TOOLS[t]
    out, why = mutate_src(path.read_text(encoding="utf-8"), old, new)
    if out is None:
        return i, t, name, None, why
    mp = path.with_name(f"_mut_{t}_{i}.py")
    try:
        mp.write_text(out, encoding="utf-8")
        cmd = [py, "-I", str(mp), flag] if t == "runner" else [py, str(mp), flag]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800, cwd=str(ROOT))
        first = next((ln.strip() for ln in (p.stdout + p.stderr).splitlines() if ln.strip().startswith(("⛔", "✗"))), None)
        if first is None and p.returncode != 0:
            first = ((p.stdout + p.stderr).strip().splitlines() or ["(출력 없음)"])[-1]
        return i, t, name, p.returncode, first
    except subprocess.TimeoutExpired:
        return i, t, name, -9, "시간 초과 (빨강으로 센다)"
    finally:
        if mp.exists():
            mp.unlink()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--py_lock", help="bvlain lock venv python (러너 변이)")
    ap.add_argument("--py_pm", help="pymatgen python (판독기 · 구조 받기 변이 — gabia uma env 또는 같은 판)")
    ap.add_argument("--only", choices=sorted(TOOLS))
    ap.add_argument("-j", type=int, default=1)
    ap.add_argument("--match", help="이름에 이 글자 (쉼표로 여럿) 가 든 변이만 — 시험을 고친 뒤 그 가족만 다시 돌릴 때")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    pats = [x for x in (a.match or "").split(",") if x]
    jobs = [(i, *m) for i, m in enumerate(M) if a.only in (None, m[0]) and (not pats or any(x in m[1] for x in pats))]
    need = {t for _, t, *_ in jobs}
    if "runner" in need and not a.py_lock or (need & {"reader", "fetch"}) and not a.py_pm:
        print("⛔ --py_lock (러너) · --py_pm (판독기 · 구조 받기) 해석기를 준다")
        return 2
    red = 0
    res = []
    with cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as ex:
        futs = [ex.submit(run_one, i, t, nm, o, w, a.py_lock if t == "runner" else a.py_pm) for i, t, nm, o, w in jobs]
        for f in cf.as_completed(futs):
            i, t, nm, rc, first = f.result()
            res.append((i, t, nm, rc, first))
            ok = rc not in (None, 0)
            red += ok
            print(f"  {'빨강' if ok else '초록 ⚠'} [{t}] {nm} — rc {rc} · {str(first)[:110]}", flush=True)
    green = sorted((i, t, nm) for i, t, nm, rc, _ in res if rc in (None, 0))
    print(f"깨기 {red}/{len(jobs)} 빨강" + (f" · 초록으로 남은 변이 {green}" if green else ""))
    return 0 if red == len(jobs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
