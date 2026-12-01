#!/usr/bin/env python3
"""agc_li_mutations.py — agc_li.py (W_ad Ag–C|Li U 단계 · 덧붙임 2 B8a · 덧붙임 4 S0 창 옮기기) 의 깨기 (변이) 시험 — 검사 한 줄씩 끄고 그 도구의 selftest 가 빨개지는지 본다.

  python3 tools/wad/agc_li_mutations.py --selftest        # 정적 검사 (몇 초) — 변이 대상 문자열이 도구에 정확히 한 번씩 · 바꾼 소스 문법이 맞는지
                                                          #   + 음성 (없는 대상 · 두 번 있는 대상 · 문법이 깨지는 변이를 잡는지)
  python3 tools/wad/agc_li_mutations.py [-j 4] [--only 이름 …]   # 변이 전부 (사본마다 agc_li --selftest ≈ 40 s · CPU) → '깨기 N/N 빨강'

변이마다 도구를 고친 사본 tools/wad/_mut_agc_li_<번호>.py 를 만들어 '--selftest' 를 돌리고 지운다 (se_sym_slab · build_aprime_interfaces 를 같은
폴더에서 찾게). 빨강 = selftest 가 'N/N 통과' 가 아님 (crash 포함) · 줄마다 처음 ✗ 난 시험 이름을 같이 찍는다. 꼴은 tools/doping/b2o3_bo_dft_mutations.py 그대로.

범위 (CLAUDE.md 코드 규율 — 잠금 경로는 P2 라도 전수): 덧붙임 2 가 건드린 잠금 함수 전부 (prereg_version_ok · load_lattice · load_s0b_lattice ·
_plan_b8a · check_decisions · append_b8a · s0_inputs / s0b_inputs 가드 · b8a_structure_check) 의 조건마다 하나 + 새 검사 (규칙 (a) · 바탕 축 · 면 조성 ·
정합 판정 · bcc 이어짐 · S0b 집계 · 큐 순서 · 막힘 격리 · 파생 · 판독 · 대조) + 결속 (지문 · 결정 목록 · 문구 대조 · 상수 ↔ 덧붙임 문구) +
덧붙임 4 (2026-12-02 · P1 잠금 경로라 전수): check_addendum4 · ① 고르기 (경계 비교 · 반올림 · 계획 창 · 상수 창) · ② 가운데 (축척 · 한계 · 자르지 않기 ·
맞춤 실패 가지) · s0_recenter 거부 줄마다 · 모으기 (새 점만 · 'S0 FAIL' · 라벨 상) · s0_merge 결속 줄마다 · _check_merged · 두 읽는 곳 (합친 파일 · 다시 잰 판 ·
합치지 않은 첫 판 창 끝) · 합치기 CLI 종료 코드.

⛔ 이 도구가 못 하는 것
  · 검사 '모든' 경로를 덮는다고 보증하지 않는다 — 목록에 있는 줄만 바꾼다 (새 검사를 넣으면 목록에 더한다).
  · 방어용 줄 (규칙 (a) 를 지나면 일어날 수 없는 경우 — bcc110_period 의 면 간격 · 면 원자 수 검사, bcc_axes 의 Gram 직교 검사) 은 목록에 없다
    (그 줄만 끄면 어떤 입력으로도 빨강이 안 난다 — 바깥 검사가 먼저 막는다).
  · 덧붙임 4 의 같은 값 변이 둘도 목록에 없다 — s0_recenter 가 맞춤이 된 상에도 가장 낮은 점을 읽게 바꾸기 (_rc_center 가 그 값을 안 쓴다) ·
    _raw_recenter_needed 의 'PASS 상만' 거르기 빼기 (두 읽는 곳이 PASS 아닌 상을 먼저 거부한다). 계획 창 ↔ 상수 창 대조는 원형 바이트 대조 뒤라
    실제로는 못 갈라지는 방어 줄이지만 목록에 넣었다 (selftest 가 상수 창 함수를 바꿔 끼워 그 거부를 본다).
  · 빨강의 이유를 판정하지 않는다 — 처음 ✗ 이름을 보여 줄 뿐이다 (crash 는 ✗ 없이 끝날 수 있다).
  · 실제 UMA · QE 계산이 아니다 — 도구 selftest 의 LJ 모의 계산기 · 합성 원자료 위에서 돈다.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "agc_li.py"
NEW_SHA = "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59"
OLD_SHA = "14bd1d4e2cac474f7436a2200fe1bdd3ba622b316531cf42fe09b8398bafc551"
A4_SHA = "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b"     # 덧붙임 4 파일 (S0 창 옮겨 한 번 더)

M = [
    # ── 결속 (⑦: 지문 · 결정 목록 · 문구 대조 · 상수 ↔ 덧붙임 문구) ──
    ("결속 지문 = 덧붙임 2 판", f'PREREG_SHA256 = "{NEW_SHA}"', f'PREREG_SHA256 = "{OLD_SHA}"'),
    ("결정 목록에 덧붙임 2", '"D-2026-12-01-wad-agc-li-prereg-addendum1", "D-2026-12-01-wad-agc-li-prereg-addendum2")',
     '"D-2026-12-01-wad-agc-li-prereg-addendum1",)'),
    ("문구 대조 함수 (본문에 있나)", "return [phrase for ok, phrase in PREREG_TEXT_CHECKS if not (ok and phrase in txt)]",
     "return [phrase for ok, phrase in PREREG_TEXT_CHECKS if not ok]"),
    ("문구: 면 4 장", '(B8A_PLANES == 4, "Li₃Ag 판 = 바탕 (110) 면 4 장"),', '(B8A_PLANES == 4, "Li₃Ag 판 = 바탕 (110) 면 5 장"),'),
    ("상수: 바탕 (110) 면 4 장", "B8A_PLANES, B8A_LI_LAYERS = 4, 5 ", "B8A_PLANES, B8A_LI_LAYERS = 5, 5 "),
    ("상수: Li(110) 5 층", "B8A_PLANES, B8A_LI_LAYERS = 4, 5 ", "B8A_PLANES, B8A_LI_LAYERS = 4, 7 "),
    ("상수: d₀ 2.43", 'B8A_D0 = D0["Li-Li"]', "B8A_D0 = 2.5"),
    ("상수: bcc 자리 0.3 Å", "RULE_A_STRETCH_PCT, RULE_A_TOL_A = 1.0, 0.3 ", "RULE_A_STRETCH_PCT, RULE_A_TOL_A = 1.0, 0.4 "),
    ("상수: 늘림 1 %", "RULE_A_STRETCH_PCT, RULE_A_TOL_A = 1.0, 0.3 ", "RULE_A_STRETCH_PCT, RULE_A_TOL_A = 1.5, 0.3 "),
    ("상수: 정합 1 %", "COHERENT_PCT = 1.0 ", "COHERENT_PCT = 2.0 "),
    ("상수: S0b 폴더 이름", 'S0B_DIR = "s0b"', 'S0B_DIR = "s0"'),
    ("상수: mp-865875", 'B8A_MATERIAL_ID = "mp-865875"', 'B8A_MATERIAL_ID = "mp-976408"'),
    # ── 잠금: 사전등록 판 허용 목록 (prereg_version_ok) ──
    ("판: 지문 꼴", "    if not (isinstance(sha, str) and len(sha) == 64):", "    if False:"),
    ("판: 지금 판", '    if sha == cur:\n        return "지금 판"', '    if False:\n        return "지금 판"'),
    ("판: 목록 밖 거부", '    if ent is None:\n        raise SlabError(f"{kind} 기록의', '    if False:\n        raise SlabError(f"{kind} 기록의'),
    ("판: 기록 종류", '    if kind not in ent["kinds"]:', "    if False:"),
    ("판: 없는 키", '        if k not in d:\n            raise SlabError(f"허용 목록', '        if False:\n            raise SlabError(f"허용 목록'),
    ("판: 더한 키 빼기", "        d.pop(k)\n    again", "        pass\n    again"),
    ("판: 바이트 재현 대조", "    if again != sha:", "    if False:"),
    # ── 잠금: 격자 · S0b 격자 · 계획 ──
    ("load_lattice 판 검사 호출", 'why = prereg_version_ok(d.get("prereg_sha256"), "s0")', 'why = "지금 판"'),
    ("load_lattice schema", '    if d.get("schema") != SCHEMA_LAT:\n        raise SlabError(f"격자 파일 schema', '    if False:\n        raise SlabError(f"격자 파일 schema'),
    ("load_lattice PASS", 'if k not in ph or ph[k].get("gate") != "PASS":', "if k not in ph:"),
    ("load_lattice 유한 값", 'if k.startswith(("a_", "c_", "d_")) and not (isinstance(v, (int, float)) and np.isfinite(v) and 1.0 < v < 20.0):', "if False:"),
    ("결정 active 확인", '    if bad:\n        raise SlabError(f"결정이 원장에서 active 가 아니다', '    if False:\n        raise SlabError(f"결정이 원장에서 active 가 아니다'),
    ("계획이 결정을 본다", "    check_prereg(); check_decisions()\n    L = load_lattice(lattice_path, allow_provisional=allow_provisional)",
     "    check_prereg()\n    L = load_lattice(lattice_path, allow_provisional=allow_provisional)"),
    ("S0b 격자 schema", '    if d.get("schema") != SCHEMA_LAT_B:', "    if False:"),
    ("S0b 격자 판 검사 호출", 'why = prereg_version_ok(d.get("prereg_sha256"), "s0b")', 'why = "지금 판"'),
    ("S0b 격자 PASS", '    if ph.get("gate") != "PASS":\n        raise SlabError(f"S0b Li₃Ag 게이트', '    if False:\n        raise SlabError(f"S0b Li₃Ag 게이트'),
    ("S0b 격자 유한 값", "    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in (a, s)) or not (1.0 < a < 20.0 and 0.8 < s < 1.25):", "    if False:"),
    ("S0b 격자 구조", '    if li.get("material_id") != B8A_MATERIAL_ID or li.get("prim_sha256") != B8A_PRIM_SHA256:', "    if False:"),
    ("plan_b8a schema · 결속", '    if p.get("schema") != SCHEMA_PLAN_B8A or p.get("prereg_sha256") != PREREG_SHA256:', "    if False:"),
    ("plan_b8a ↔ plan.json", '    if p.get("plan_sha256") != _sha(os.path.join(run, "plan.json")):', "    if False:"),
    ("plan_b8a 원시 셀 글", '    if hashlib.sha256(p["lattice_b8a"]["li3ag_prim_poscar"].encode("utf-8")).hexdigest() != B8A_PRIM_SHA256:', "    if False:"),
    # ── 잠금: 덧붙이기 (append_b8a) ──
    ("덧붙이기가 결정을 본다", '    check_prereg(); check_decisions()\n    if not os.path.isfile(os.path.join(run, "plan.json")):',
     '    check_prereg()\n    if not os.path.isfile(os.path.join(run, "plan.json")):'),
    ("덧붙이기: 계획 먼저", '    if not os.path.isfile(os.path.join(run, "plan.json")):\n        raise SlabError(f"{run}/plan.json 이 없다',
     '    if False:\n        raise SlabError(f"{run}/plan.json 이 없다'),
    ("덧붙이기: S0 격자로만", '    if not (allow_provisional or str(plan["lattice"].get("source", "")).startswith("S0")):', "    if False:"),
    ("덧붙이기: 한 번만", "    if os.path.isfile(pbp) and not dry_run:", "    if False:"),
    ("덧붙이기: 미리 보기는 안 쓴다", "    if dry_run:\n        return pb\n    _jdump(pb, pbp)", "    _jdump(pb, pbp)"),
    # ── 잠금: S0 · S0b 입력 가드 · 덧붙임 2 구조 ──
    ("S0 에 Li₃Ag 거부", '    if li3ag_dir:\n        raise SlabError("Li₃Ag 는 S0 (53 점) 에 넣지 않는다', '    if False:\n        raise SlabError("Li₃Ag 는 S0 (53 점) 에 넣지 않는다'),
    ("S0b 가 결정을 본다", "    check_prereg(); check_decisions()\n    if os.path.basename(os.path.normpath(out)) != S0B_DIR:",
     "    check_prereg()\n    if os.path.basename(os.path.normpath(out)) != S0B_DIR:"),
    ("S0b 폴더 이름", "    if os.path.basename(os.path.normpath(out)) != S0B_DIR:", "    if False:"),
    ("S0b 덮지 않기", '    if os.path.isfile(os.path.join(out, "s0_plan.json")) or os.path.isfile(os.path.join(out, "s0b_plan.json")):', "    if False:"),
    ("S0b 구조 검사 호출", '    pv = load_li3ag(li3ag_dir)\n    b8a_structure_check(pv)\n    at = read(pv["prim_path"])', '    pv = load_li3ag(li3ag_dir)\n    at = read(pv["prim_path"])'),
    ("S0b 규칙 (a) 요구", '    if not ra["pass"]:\n        raise SlabError(f"Li₃Ag 규칙 (a) 불통과', '    if False:\n        raise SlabError(f"Li₃Ag 규칙 (a) 불통과'),
    ("S0b 바탕 a = (2V₀/N)^(1/3)", 'rec["a_bcc_A"] = float((2.0 * v0 / ph["n_atoms"]) ** (1 / 3))', 'rec["a_bcc_A"] = float((v0 / ph["n_atoms"]) ** (1 / 3))'),
    ("구조: mp id · prim sha", '    if pv["material_id"] != B8A_MATERIAL_ID or pv["prim_sha256"] != B8A_PRIM_SHA256:', "    if False:"),
    ("구조: 입방", '    if not pv["cubic"]:\n        raise SlabError("Li₃Ag 가 입방이 아니다', '    if False:\n        raise SlabError("Li₃Ag 가 입방이 아니다'),
    # ── 규칙 (a) · 바탕 축 · 면 조성 (덧붙임 2 ① ②) ──
    ("규칙 (a): 0.3 Å", "                        if dev > tol:\n                            continue", "                        if False:\n                            continue"),
    ("규칙 (a): 자리 하나 원자 하나", 'ok = [c for c in cands if c["one_to_one"] and 100 * c["bcc"] <= stretch_max_pct + 1e-9]',
     'ok = [c for c in cands if 100 * c["bcc"] <= stretch_max_pct + 1e-9]'),
    ("규칙 (a): 늘림 ≤ 1 %", 'ok = [c for c in cands if c["one_to_one"] and 100 * c["bcc"] <= stretch_max_pct + 1e-9]', 'ok = [c for c in cands if c["one_to_one"]]'),
    ("늘림 고윳값 대칭 꼴 (옛 eigvalsh 버그)", "                w = np.linalg.eigvalsh(0.5 * (M + M.T))", "                w = np.linalg.eigvalsh(np.linalg.solve(Bv @ Bv.T, G))"),
    ("바탕 축: 길이 a 벡터 6", "    if len(vs) != 6:", "    if False:"),
    ("바탕 축: e1 직교 4", "    if len(perp) != 4:", "    if False:"),
    ("면 조성 (주기)", '        if not _stoich_ok(cnt, formula):\n            raise SlabError(f"바탕 (110) 면 {k} 조성', '        if False:\n            raise SlabError(f"바탕 (110) 면 {k} 조성'),
    ("면 조성 (판)", '        if not _stoich_ok(cnt, formula):\n            raise SlabError(f"{what}: 면 {k} 조성', '        if False:\n            raise SlabError(f"{what}: 면 {k} 조성'),
    ("조성 비", "    return len(r) == 1 and abs(list(r)[0] - round(list(r)[0])) < 1e-9", "    return True"),
    ("조성 원소 집합", "    if set(cnt) != set(formula):\n        return False", "    if False:\n        return False"),
    ("B8a 원시 셀 글 대조", '    if not txt or hashlib.sha256(txt.encode("utf-8")).hexdigest() != B8A_PRIM_SHA256:', "    if not txt:"),
    ("B8a 규칙 (a) 요구", '        if not ra["pass"]:\n            raise SlabError(f"B8a: Li₃Ag 규칙 (a) 불통과', '        if False:\n            raise SlabError(f"B8a: Li₃Ag 규칙 (a) 불통과'),
    ("B8a a ↔ 배율 대조", '    if abs(ra["a_bcc_A"] - float(L["a_Li3Ag_bcc"])) > 1e-6:', "    if False:"),
    # ── 정합 판정 · bcc 이어짐 · 모형 (덧붙임 2 ③ ⑤) ──
    ("정합 ≤ 1 % (같음 포함)", "coh = abs(mis) <= COHERENT_PCT + 1e-12", "coh = abs(mis) < COHERENT_PCT - 1e-12"),
    ("정합 차 = a₃/a_Li − 1", "mis = 100.0 * (float(a3) / float(a_li) - 1.0)", "mis = 100.0 * (float(a_li) / float(a3) - 1.0)"),
    ("bcc 이어짐: 격자 사상", "    if np.abs(Z - np.rint(Z)).max() > 1e-6 or round(abs(np.linalg.det(Z))) != 1:", "    if False:"),
    ("bcc 이어짐: 쌓임 이동", '    if np.abs(q - np.rint(q)).max() > 1e-6:\n        raise SlabError("B8a 정합 쌍: F 로 옮긴', '    if False:\n        raise SlabError("B8a 정합 쌍: F 로 옮긴'),
    ("정합이면 덧점", 'elif pair == "B8a" and g["coherence"]["branch"] == "coherent":', "elif False:"),
    ("부정합은 덧점 없음", 'elif pair == "B8a" and g["coherence"]["branch"] == "coherent":', 'elif pair == "B8a":'),
    ("B8a 판 = 면 4 장", "        nu = n_units or B8A_PLANES", "        nu = n_units or 5"),
    ("B8a d₀ (PAIR_D0)", '"E1": D0_E1_OPEN, "E2": D0_E2_SCAN, "B8a": B8A_D0}', '"E1": D0_E1_OPEN, "E2": D0_E2_SCAN, "B8a": 2.6}'),
    # ── 큐 · 파생 · 판독 · 대조 (B8a 가 다른 쌍을 막지 않는다) ──
    ("큐 순서: B8a 뒤", 'ready.sort(key=lambda j: (_is_b8a(j["id"]), PHASES.index(j["phase"]), j["id"]))', 'ready.sort(key=lambda j: (PHASES.index(j["phase"]), j["id"]))'),
    ("막힘이면 B8a 잡을 안 낸다", '    if b8a != "active":\n        ready = [j for j in ready if not _is_b8a(j["id"])]', '    if False:\n        ready = [j for j in ready if not _is_b8a(j["id"])]'),
    ("막힘 격리 (B8a 예외 잡기)", '    except SlabError as e:\n        _jdump({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "why": str(e),',
     '    except ZeroDivisionError as e:\n        _jdump({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "why": str(e),'),
    ("막힘 파일을 본다", '    if os.path.isfile(os.path.join(run, B8A_BLOCKED)):\n        return "blocked"', '    if False:\n        return "blocked"'),
    ("B8a 단계 호출", "    b8a = _b8a_step(run)\n", '    b8a = "active"\n'),
    ("두께 대조 = 평균형 위치", '                reg = sel["pick_mean_type"]\n                g = pair_geometry("B8a", L8)', '                reg = sel["pick_max"]\n                g = pair_geometry("B8a", L8)'),
    ("B8a 포아송 = 잡 표", 'table = sp["meta"].get("poisson_table") or plan["poisson"]', 'table = plan["poisson"]'),
    ("P0 포아송 잡 종류 (옛 'sp' 버그)", 'write_model(run, "P0__poisson", "poisson", [_poisson_cell(', 'write_model(run, "P0__poisson", "sp", [_poisson_cell('),
    ("판독: 부정합 = 평균", "            Wrep = Wmx if coh else Wm", "            Wrep = Wmx"),
    ("판독: 덧점은 정합 B8a 만", '    return pair == "B8b" or (pair == "B8a" and _plan_b8a(run)["coherence"]["branch"] == "coherent")', '    return pair in ("B8b", "B8a")'),
    ("대조: B8a 다시 만들기", '    if os.path.isfile(os.path.join(run, "build_b8a.json")):      # 덧붙임 2', "    if False:      # 덧붙임 2"),
    # ── 덧붙임 4 (S0 창 옮겨 한 번 더) — 결속 · 문구 · ① 고르기 · ② 가운데 · 한계 · 같은 함수 · 거부 · 모으기 (새 점만) · 합치기 · 합친 격자 읽기 · 합치지 않은 첫 판 ──
    ("덧붙임 4: 지문 상수", f'ADDENDUM4_SHA256 = "{A4_SHA}"', f'ADDENDUM4_SHA256 = "{"0" * 64}"'),
    ("덧붙임 4: 결정 id", 'ADDENDUM4_DECISION = "D-2026-12-02-wad-agc-li-prereg-addendum4"', 'ADDENDUM4_DECISION = "D-2026-12-01-wad-agc-li-prereg-addendum3"'),
    ("덧붙임 4: 파일 sha256 대조", "    if s != ADDENDUM4_SHA256:", "    if False:"),
    ("덧붙임 4: 결정 active", '    if st != "active":\n        raise SlabError(f"결정 {ADDENDUM4_DECISION}', '    if False:\n        raise SlabError(f"결정 {ADDENDUM4_DECISION}'),
    ("덧붙임 4: 원장 지문 대조", '    if e.get("addendum_sha256") != ADDENDUM4_SHA256:', "    if False:"),
    ("다시 재기가 덧붙임 4 를 본다", "    check_prereg(); check_decisions(); check_addendum4()\n", "    check_prereg(); check_decisions()\n"),
    ("합치기가 덧붙임 4 를 본다", "    check_prereg(); check_addendum4()\n", "    check_prereg()\n"),
    ("합친 격자 읽기가 덧붙임 4 를 본다", '    check_addendum4()\n    m = d.get("merged") or {}', '    m = d.get("merged") or {}'),
    ("덧붙임 4 문구 대조 함수", "return [phrase for ok, phrase in ADDENDUM4_TEXT_CHECKS if not (ok and phrase in txt)]", "return [phrase for ok, phrase in ADDENDUM4_TEXT_CHECKS if not ok]"),
    ("상수: 끝 2 %", "RC_EDGE_V, RC_EDGE_LI3P = 0.02, 0.01 ", "RC_EDGE_V, RC_EDGE_LI3P = 0.03, 0.01 "),
    ("상수: Li₃P 끝 0.01", "RC_EDGE_V, RC_EDGE_LI3P = 0.02, 0.01 ", "RC_EDGE_V, RC_EDGE_LI3P = 0.02, 0.015 "),
    ("상수: 한 칸 2 %", "RC_STEP_V, RC_STEP_LI3P = 0.02, 0.01 ", "RC_STEP_V, RC_STEP_LI3P = 0.04, 0.01 "),
    ("상수: Li₃P 한 칸 1 %", "RC_STEP_V, RC_STEP_LI3P = 0.02, 0.01 ", "RC_STEP_V, RC_STEP_LI3P = 0.02, 0.02 "),
    ("상수: 한계 0.18", "RC_LIM_V, RC_LIM_LI3P = 0.18, 0.06 ", "RC_LIM_V, RC_LIM_LI3P = 0.2, 0.06 "),
    ("상수: Li₃P 한계 0.06", "RC_LIM_V, RC_LIM_LI3P = 0.18, 0.06 ", "RC_LIM_V, RC_LIM_LI3P = 0.18, 0.07 "),
    ("상수: 라벨 'S0 창 이동 한계'", 'RC_LABEL_LIMIT, RC_LABEL_FAIL = "S0 창 이동 한계", "S0 FAIL"', 'RC_LABEL_LIMIT, RC_LABEL_FAIL = "S0 창 한계", "S0 FAIL"'),
    ("상수: 라벨 'S0 FAIL'", 'RC_LABEL_LIMIT, RC_LABEL_FAIL = "S0 창 이동 한계", "S0 FAIL"', 'RC_LABEL_LIMIT, RC_LABEL_FAIL = "S0 창 이동 한계", "FAIL"'),
    ("상수: 폴더 s0br", 'RC_KIND = {"s0": "s0r", "s0b": "s0br"}', 'RC_KIND = {"s0": "s0r", "s0b": "s0r"}'),
    ("상수: 경계 반올림 자리", "RC_ROUND = 9 ", "RC_ROUND = 15 "),
    ("① 입방 아래 끝 < (같음 = 끝 아님)", "    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:", "    if _rc_r(d_lo) <= RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:"),
    ("① 입방 위 끝 < (같음 = 끝 아님)", "    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:", "    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) <= RC_EDGE_V:"),
    ("① 입방 위 끝 빠짐", "    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:", "    if _rc_r(d_lo) < RC_EDGE_V:"),
    ("① 입방 아래 끝 빠짐", "    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:", "    if _rc_r(d_hi) < RC_EDGE_V:"),
    ("① Li₃P a 끝 > (같음 = 끝 아님)", "        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:", "        if _rc_r(abs(x)) >= RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:"),
    ("① Li₃P c 끝 > (같음 = 끝 아님)", "        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:", "        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) >= RC_EDGE_LI3P:"),
    ("① Li₃P 음수 쪽 (abs)", "        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:", "        if _rc_r(x) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:"),
    ("① Li₃P c 빠짐", "        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:", "        if _rc_r(abs(x)) > RC_EDGE_LI3P:"),
    ("① 경계 반올림", "    return round(float(v), RC_ROUND)", "    return float(v)"),
    ("① (a) FAIL → 고름", '        return True, "①-(a) 게이트 FAIL"', '        return False, "①-(a) 게이트 FAIL"'),
    ("① INCOMPLETE 거부", '    if gate == "INCOMPLETE":\n        raise SlabError("첫 판에 INCOMPLETE', '    if False:\n        raise SlabError("첫 판에 INCOMPLETE'),
    ("① 모르는 게이트 거부", '    if gate != "PASS":\n        raise SlabError(f"첫 판 게이트', '    if False:\n        raise SlabError(f"첫 판 게이트'),
    ("① 계획 창 (점 부피 최소 · 최대)", '"V_min_A3": min(Vs), "V_max_A3": max(Vs)', '"V_min_A3": max(Vs), "V_max_A3": min(Vs)'),
    ("① 계획 창 ↔ 상수 창 (방어)", '        if pick != _rc_decide_lat(name, lat["phases"][name])[0]:', "        if False:"),
    ("① 상수 창: 배율³", '    v = float(rec["scale_vs_ref"]) ** 3', '    v = float(rec["scale_vs_ref"])'),
    ("① 상수 창: Li₃P a₀ · c₀", "            _LI3P_A0C0.extend([float(np.linalg.norm(C[0])), float(np.linalg.norm(C[2]))])",
     "            _LI3P_A0C0.extend([float(np.linalg.norm(C[2])), float(np.linalg.norm(C[0]))])"),
    ("② 입방 가운데 = 첫 판 V₀", '            r, br = float(f["V0_A3"]) / f["V_ref_A3"], "② 첫 판 BM3 V₀"', '            r, br = 1.0, "② 첫 판 BM3 V₀"'),
    ("② 축척 지수 1/3", '            at.set_cell(protos[name].cell.array * c["Vc_over_Vref"] ** (1.0 / 3.0), scale_atoms=True)',
     '            at.set_cell(protos[name].cell.array * c["Vc_over_Vref"] ** 0.5, scale_atoms=True)'),
    ("② 원자 분수 좌표 그대로 (scale_atoms)", '            at.set_cell(protos[name].cell.array * c["Vc_over_Vref"] ** (1.0 / 3.0), scale_atoms=True)',
     '            at.set_cell(protos[name].cell.array * c["Vc_over_Vref"] ** (1.0 / 3.0), scale_atoms=False)'),
    ("② Li₃P 가운데 a · c", '            at = li3p_ideal(c["a_over_a0"] * s["first"]["a0_A"], c["c_over_c0"] * s["first"]["c0_A"])',
     '            at = li3p_ideal(c["c_over_c0"] * s["first"]["a0_A"], c["a_over_a0"] * s["first"]["c0_A"])'),
    ("② 한계 ≤ (같음 = 됨)", "        ok = _rc_r(dev) <= RC_LIM_V\n", "        ok = _rc_r(dev) < RC_LIM_V\n"),
    ("② 한계 넘으면 라벨 (자르지 않는다)", "        dev = abs(r - 1.0)\n        ok = _rc_r(dev) <= RC_LIM_V",
     "        r = min(max(r, 1.0 - RC_LIM_V), 1.0 + RC_LIM_V); dev = abs(r - 1.0)\n        ok = _rc_r(dev) <= RC_LIM_V"),
    ("② Li₃P 한계 a ≤ (같음 = 됨)", "    ok = _rc_r(dev[0]) <= RC_LIM_LI3P and _rc_r(dev[1]) <= RC_LIM_LI3P", "    ok = _rc_r(dev[0]) < RC_LIM_LI3P and _rc_r(dev[1]) <= RC_LIM_LI3P"),
    ("② Li₃P 한계 c 빠짐", "    ok = _rc_r(dev[0]) <= RC_LIM_LI3P and _rc_r(dev[1]) <= RC_LIM_LI3P", "    ok = _rc_r(dev[0]) <= RC_LIM_LI3P"),
    ("② 라벨 상은 점을 안 만든다", '        if not s["selected"] or s["label"]:\n            continue', '        if not s["selected"]:\n            continue'),
    ("② 맞춤 실패: 끝 쪽으로 한 칸 더", "            r, br = 1.0 + x + math.copysign(RC_STEP_V, x), ", "            r, br = 1.0 + x, "),
    ("② 맞춤 실패: 창 안이면 규칙 밖", "            if x is None or _rc_r(abs(x)) != _rc_r(max(EOS_V_PTS)):", "            if x is None:"),
    ("② Li₃P 실패: 끝 성분만 한 칸", "        mv = [math.copysign(RC_STEP_LI3P, q) if _rc_r(abs(q)) == _rc_r(max(LI3P_PTS)) else 0.0 for q in (lowest or ())]",
     "        mv = [math.copysign(RC_STEP_LI3P, q) for q in (lowest or ())]"),
    ("② 맞춤 됨 (입방 V₀ 유한 · 양수)", "        return isinstance(v0, (int, float)) and np.isfinite(v0) and v0 > 0", "        return isinstance(v0, (int, float))"),
    ("② 맞춤 됨 (Li₃P 헤시안 양정치)", '    return bool(f.get("hessian_pos_def")) and all(', "    return all("),
    ("② 가장 낮은 점", '        if best is None or r["E_eV"] < best[0]:', '        if best is None or r["E_eV"] > best[0]:'),
    ("다시 재기: 다시 잰 판 폴더 거부 (한 번만)", "        if os.path.isfile(os.path.join(first_dir, nm)):", "        if False:"),
    ("다시 재기: 첫 판 계획 하나", "    if len(have) != 1:", "    if False:"),
    ("다시 재기: 첫 판 schema (이름 바꾼 다시 잰 판)", '    if fp.get("schema") != RC_FILES[kind][1] or "recenter_of" in fp:', "    if False:"),
    ("다시 재기: 폴더 이름", "    if os.path.basename(os.path.normpath(out)) != rkind:", "    if False:"),
    ("다시 재기: 덮지 않기", "    if any(os.path.isfile(os.path.join(out, v[0])) for v in RC_FILES.values()):", "    if False:"),
    ("다시 재기: 설정 · PP 같음", '    if fp.get("settings") != S0_SETTINGS or fp.get("pp_files") != list(S0_PP) or fp.get("pp_sha256") != {f: B3.PP_SHA[f] for f in S0_PP}:', "    if False:"),
    ("다시 재기: PP 폴더 같음", '    if pseudo_dir != fp.get("pseudo_dir"):', "    if False:"),
    ("다시 재기: 첫 판 격자 schema · 합친 파일 아님", '    if lat.get("schema") != RC_FILES[kind][2] or "merged" in lat:', "    if False:"),
    ("다시 재기: 격자 ↔ 첫 판 계획 묶임", '    if lat.get(f"{kind}_plan_sha256") != psha or lat.get("prereg_sha256") != fp.get("prereg_sha256"):', "    if False:"),
    ("다시 재기: 격자 = 지금 출력 (다시 집계)", '    if diff:\n        raise SlabError(f"첫 판 격자 파일이 지금', '    if False:\n        raise SlabError(f"첫 판 격자 파일이 지금'),
    ("다시 재기: 대조 칸 V₀", '_RC_SAME = ("gate", "n_points", "n_ok", "V0_A3", ', '_RC_SAME = ("gate", "n_points", "n_ok", '),
    ("다시 재기: 원형 셀 대조", '            if not np.allclose(protos[name].cell.array, np.array(ph["ref_cell_A"], float), rtol=0.0, atol=1e-9):', "            if False:"),
    ("다시 재기: 원형 점 바이트 대조", '            if [p["scf_in_sha256"] for p in q["points"]] != [p["scf_in_sha256"] for p in ph["points"]] or q["k"] != ph["k"]:', "            if False:"),
    ("다시 재기: 다시 잴 상 없음 거부", '    if not any(s["selected"] for s in sel.values()):', "    if False:"),
    ("다시 재기: 미리 보기는 안 쓴다", "    if dry_run:\n        return dict(plan, dry_run=True)", "    if False:\n        return dict(plan, dry_run=True)"),
    ("다시 재기: 만들 점 수 (미리 보기 화면)", '    n_new = sum(len(fp["phases"][n]["points"]) for n, s in sel.items() if s["selected"] and not s["label"])',
     '    n_new = sum(len(fp["phases"][n]["points"]) for n, s in sel.items() if s["selected"])'),
    ("다시 재기 (S0b): li3ag_dir 요구", '        if not li3ag_dir:\n            raise SlabError("S0b 다시 재기에는', '        if False:\n            raise SlabError("S0b 다시 재기에는'),
    ("다시 재기 (S0b): 구조 = 첫 판", '        if pv["prim_sha256"] != (fp.get("li3ag") or {}).get("prim_sha256"):', "        if False:"),
    ("다시 재기 (S0b): 규칙 (a)", '        if not rule_a_bcc(at)["pass"]:', "        if False:"),
    ("모으기: 덧붙임 4 지문 대조", '        if plan.get("addendum4_sha256") != ADDENDUM4_SHA256:', "        if False:"),
    ("모으기: 점 있는 상 = 고른 상", '        if set(plan["phases"]) != want:', "        if False:"),
    ("모으기: 새 점만 (첫 판 점 안 섞음)", '        for pt in ph["points"]:\n            if _sha(',
     '        for pt in ph["points"] + [dict(q, dir=os.path.relpath(os.path.join(plan["recenter_of"]["first_dir"], q["dir"]), run_dir)) for q in ph.get("first_points", [])]:\n            if _sha('),
    ("모으기: 다시 FAIL 이면 'S0 FAIL' 라벨", '        if rc and rec["gate"] == "FAIL":', "        if False:"),
    ("모으기: 라벨 상 기록 (게이트 = 라벨)", '                res["phases"][name] = {"n_points": 0, "n_ok": 0, "problems": [], "gate": s_["label"], "label": s_["label"]}', "                pass"),
    ("모으기: 첫 판 기준 배율", 'rec["scale_vs_first_ref"] = float((v0 / abs(np.linalg.det(np.array(ph["first_ref_cell_A"])))) ** (1.0 / 3.0)) if np.isfinite(v0) else float("nan")',
     'rec["scale_vs_first_ref"] = float(s)'),
    ("합치기: 첫 판 schema · 합친 파일 아님", '    if kind is None or "merged" in F:', "    if kind is None:"),
    ("합치기: 짝 schema", '    if R.get("schema") != RC_FILES[rkind][2]:', "    if False:"),
    ("합치기: 첫 판 격자 sha256 묶임", '    if ro.get("first_lattice_sha256") != fsha:', "    if False:"),
    ("합치기: 첫 판 기록 (종류 · 계획 · 사전등록)", '    if ro.get("kind") != kind or ro.get("first_plan_sha256") != F.get(f"{kind}_plan_sha256") or ro.get("first_prereg_sha256") != F.get("prereg_sha256"):', "    if False:"),
    ("합치기: 다시 잰 판 사전등록 = 지금 판", '    if R.get("addendum4_sha256") != ADDENDUM4_SHA256 or R.get("prereg_sha256") != PREREG_SHA256:', '    if R.get("addendum4_sha256") != ADDENDUM4_SHA256:'),
    ("합치기: 다시 잰 판 덧붙임 지문", '    if R.get("addendum4_sha256") != ADDENDUM4_SHA256 or R.get("prereg_sha256") != PREREG_SHA256:', '    if R.get("prereg_sha256") != PREREG_SHA256:'),
    ("합치기: 고르기 다시 냄", '        if _rc_decide_lat(name, F["phases"][name])[0] != bool(s.get("selected")):', "        if False:"),
    ("합치기: 고른 상 = 다시 잰 판 상", '    if set(R.get("phases") or {}) != picked:', "    if False:"),
    ("합치기: S0b 구조 기록", '    if kind == "s0b" and F.get("li3ag") != R.get("li3ag"):', "    if False:"),
    ("합치기: 다시 잰 상 = 다시 잰 판 값 (출처)", '        if name in picked:\n            rec = dict(R["phases"][name])', '        if False:\n            rec = dict(R["phases"][name])'),
    ("합치기: 배율을 첫 판 기준으로", '                rec["scale_vs_recenter_ref"], rec["scale_vs_ref"] = rec.get("scale_vs_ref"), rec["scale_vs_first_ref"]',
     '                rec["scale_vs_recenter_ref"] = rec.get("scale_vs_ref")'),
    ("합치기 CLI: 모두 PASS 일 때만 0", "        return 0 if ok else 1\n", "        return 0\n"),
    ("합친 읽기: 덧붙임 지문", '    if m.get("addendum4_sha256") != ADDENDUM4_SHA256:', "    if False:"),
    ("합친 읽기: sha256 다 적힘", "    if not all(isinstance(v, str) and len(v) == 64 for v in shas):", "    if False:"),
    ("합친 읽기: 묶임 (종류 · 첫 판 격자)", '    if ro.get("kind") != kind or ro.get("first_lattice_sha256") != m["first_lattice_sha256"] or not (', "    if not ("),
    ("합친 읽기: 묶임 (첫 판 계획 = 파일 칸)", '            ro.get("first_plan_sha256") == m["first_plan_sha256"] == d.get(f"{kind}_plan_sha256")):', "            True):"),
    ("합친 읽기: 출처 칸", '    if set(src) != set(ph) or not set(src.values()) <= {kind, rkind} or rkind not in src.values() or any(ph[n].get("source") != s for n, s in src.items()):', "    if False:"),
    ("합친 읽기: 출처 ↔ ①", '        if _rc_decide_lat(n, ph[n]["first_scan"] if s == rkind else ph[n])[0] != (s == rkind):', "        if False:"),
    ("합친 읽기: 첫 판 사전등록 판", '"first_prereg_accept": prereg_version_ok(m.get("first_prereg_sha256"), kind)}', '"first_prereg_accept": "지금 판"}'),
    ("load_lattice: 합친 파일 결속 호출", '    merged = _check_merged(d, "s0") if "merged" in d else None', '    merged = d.get("merged")'),
    ("load_s0b_lattice: 합친 파일 결속 호출", '    merged = _check_merged(d, "s0b") if "merged" in d else None', '    merged = d.get("merged")'),
    ("load_lattice: 다시 잰 판 격자 거부", '    if d.get("schema") in (SCHEMA_LAT_R, SCHEMA_LAT_BR):\n        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥)")',
     '    if False:\n        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥)")'),
    ("load_s0b_lattice: 다시 잰 판 격자 거부", '    if d.get("schema") in (SCHEMA_LAT_R, SCHEMA_LAT_BR):\n        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥ ⑦)")',
     '    if False:\n        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥ ⑦)")'),
    ("load_lattice: 합치지 않은 첫 판 창 끝 거부", '    if edge:\n        raise SlabError(f"S0 격자 {edge}', '    if False:\n        raise SlabError(f"S0 격자 {edge}'),
    ("load_s0b_lattice: 합치지 않은 S0b 창 끝 거부", "    if merged is None and _raw_recenter_needed(d):", "    if False:"),
]


def problems(src: str, muts) -> list:
    """정적 검사 — 대상이 정확히 한 번 · 바꾼 소스가 문법상 맞음 (ast) → [(이름, 이유)]."""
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
    ok = [0, 0]

    def chk(c, m):
        ok[0] += 1
        ok[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m)
    chk(problems(src, M) == [], f"[양성] 변이 {len(M)} 개 — 대상이 정확히 한 번씩 · 바꾼 소스 문법 맞음 {problems(src, M)[:3]}")
    chk(len({n for n, _, _ in M}) == len(M), "[양성] 변이 이름이 겹치지 않는다")
    chk(all(old != new for _, old, new in M), "[양성] 변이마다 실제로 바뀐다 (old ≠ new)")
    fake = [("없는 대상", "if 이런_줄은_없다:", "if False:")]
    chk(problems(src, fake) and "0 곳" in problems(src, fake)[0][1], "[음성] 도구에 없는 대상을 잡는다 (낡은 변이)")
    dup = [("두 번", "\n", "\n ")]
    chk(problems(src, dup) and "곳" in problems(src, dup)[0][1], "[음성] 여러 번 있는 대상을 잡는다 (어느 줄을 끄는지 모름)")
    syn = [("문법", M[0][1], M[0][1] + " (")]
    chk(problems(src, syn) and "문법" in problems(src, syn)[0][1], "[음성] 문법이 깨지는 변이를 잡는다 (가짜 빨강)")
    print(f"selftest: {ok[1]}/{ok[0]}")
    return 0 if ok[0] == ok[1] else 1


def _one(i, name, old, new, src):
    mut = HERE / f"_mut_agc_li_{i:03d}.py"
    try:
        mut.write_text(src.replace(old, new), encoding="utf-8")
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")      # -j 개 사본이 BLAS 스레드로 코어를 넘치게 나눠 갖지 않게
        r = subprocess.run([sys.executable, str(mut), "--selftest"], capture_output=True, text=True, timeout=1800, env=env)
        m = re.search(r"agc_li selftest (\d+)/(\d+) 통과", r.stdout)
        hit = (m is None) or (m.group(1) != m.group(2))
        first = next((ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("✗")), "")
        if not first and r.returncode != 0:
            first = (r.stderr.strip().splitlines() or [""])[-1]
        return name, hit, (m.group(0) if m else f"crash rc={r.returncode}"), first
    finally:
        mut.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("-j", type=int, default=4); ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    src = TOOL.read_text(encoding="utf-8")
    bad = problems(src, M)
    if bad:
        print("⛔ 변이 목록이 도구와 맞지 않는다 — 돌리지 않는다:", bad)
        return 2
    todo = [(i, n, o, w) for i, (n, o, w) in enumerate(M) if not a.only or n in a.only]
    red = 0
    with cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as ex:
        futs = [ex.submit(_one, i, n, o, w, src) for i, n, o, w in todo]
        for f in cf.as_completed(futs):
            name, hit, tag, first = f.result()
            red += hit
            print(f"  {'빨강' if hit else '⛔초록'} {name} ({tag}) {first[:110]}", flush=True)
    print(f"깨기 {red}/{len(todo)} 빨강 (agc_li.py · 덧붙임 2 잠금 · 새 검사 · 결속 · 덧붙임 4)")
    return 0 if red == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main())
