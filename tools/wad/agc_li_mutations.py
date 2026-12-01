#!/usr/bin/env python3
"""agc_li_mutations.py — agc_li.py (W_ad Ag–C|Li U 단계 · 덧붙임 2 B8a) 의 깨기 (변이) 시험 — 검사 한 줄씩 끄고 그 도구의 selftest 가 빨개지는지 본다.

  python3 tools/wad/agc_li_mutations.py --selftest        # 정적 검사 (몇 초) — 변이 대상 문자열이 도구에 정확히 한 번씩 · 바꾼 소스 문법이 맞는지
                                                          #   + 음성 (없는 대상 · 두 번 있는 대상 · 문법이 깨지는 변이를 잡는지)
  python3 tools/wad/agc_li_mutations.py [-j 4] [--only 이름 …]   # 변이 전부 (사본마다 agc_li --selftest ≈ 35 s · CPU) → '깨기 N/N 빨강'

변이마다 도구를 고친 사본 tools/wad/_mut_agc_li_<번호>.py 를 만들어 '--selftest' 를 돌리고 지운다 (se_sym_slab · build_aprime_interfaces 를 같은
폴더에서 찾게). 빨강 = selftest 가 'N/N 통과' 가 아님 (crash 포함) · 줄마다 처음 ✗ 난 시험 이름을 같이 찍는다. 꼴은 tools/doping/b2o3_bo_dft_mutations.py 그대로.

범위 (CLAUDE.md 코드 규율 — 잠금 경로는 P2 라도 전수): 덧붙임 2 가 건드린 잠금 함수 전부 (prereg_version_ok · load_lattice · load_s0b_lattice ·
_plan_b8a · check_decisions · append_b8a · s0_inputs / s0b_inputs 가드 · b8a_structure_check) 의 조건마다 하나 + 새 검사 (규칙 (a) · 바탕 축 · 면 조성 ·
정합 판정 · bcc 이어짐 · S0b 집계 · 큐 순서 · 막힘 격리 · 파생 · 판독 · 대조) + 결속 (지문 · 결정 목록 · 문구 대조 · 상수 ↔ 덧붙임 문구).

⛔ 이 도구가 못 하는 것
  · 검사 '모든' 경로를 덮는다고 보증하지 않는다 — 목록에 있는 줄만 바꾼다 (새 검사를 넣으면 목록에 더한다).
  · 방어용 줄 (규칙 (a) 를 지나면 일어날 수 없는 경우 — bcc110_period 의 면 간격 · 면 원자 수 검사, bcc_axes 의 Gram 직교 검사) 은 목록에 없다
    (그 줄만 끄면 어떤 입력으로도 빨강이 안 난다 — 바깥 검사가 먼저 막는다).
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
    print(f"깨기 {red}/{len(todo)} 빨강 (agc_li.py · 덧붙임 2 잠금 · 새 검사 · 결속)")
    return 0 if red == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main())
