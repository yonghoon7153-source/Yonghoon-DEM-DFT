"""REIL-COBYQA-OPTS-IMPL-v3 두 창 회신이 짚은 자리와 숫자를 저장소 원문에서 다시 본다 (표준 라이브러리만 · 읽기와 산술만).

쓰는 법: python3 -I -B static_points.py [bms-balancing 폴더]
한 줄 = 확인 하나. "맞음" 은 그 말이 원문과 같다는 뜻이고 "아님" 은 다르다는 뜻이다. 하나라도 이 파일의 예상과 다르면 rc 1."""
import ast
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

B = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
RUN, V3 = "evidence/reil_c4a_20261208/run/", "evidence/reil_opts2_impl_request_v3_20261223/"
FILES = {"요청서": "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md", "판정기 v3": "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
         "원장": "docs/REIL_PREREQUISITES_STATUS_20261004.md", "h": "scripts/reil_c4_h.py", "hb": "scripts/reil_c4_hb.py", "감시": "scripts/reil_c4_monitor.py",
         "run": "scripts/reil_c4a_run.py", "launcher": "scripts/reil_c4a_launch.py", "c5": "scripts/reil_c5_pilot.py", "t_c5": "tests/test_reil_c5_pilot.py",
         "모형": V3 + "judge_model_v3.py", "모형 출력": V3 + "judge_model_v3.out.txt", "칸 표": V3 + "FIELD_TABLE_v3.json", "칸 출력": V3 + "field_table_v3.out.txt"}
RAW = {k: (B / p).read_bytes() for k, p in FILES.items()}
T = {k: b.decode("utf-8") for k, b in RAW.items()}
L = {k: [""] + t.split("\n") for k, t in T.items()}      # L[k][n] = n 번째 줄
FAIL = []


def func(k, name):
    """이름이 name 인 함수 · 메서드의 원문 (모듈을 실행하지 않고 구문 나무로 자리만 찾는다)."""
    for n in ast.walk(ast.parse(T[k])):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n, "\n".join(L[k][n.lineno:n.end_lineno + 1])
    raise SystemExit(f"{FILES[k]} 에 {name} 이 없다")


def ledger(no):
    return T["원장"].split(f"\n## §{no} ", 1)[1].split("\n## §", 1)[0]


def between(a, b):
    return T["요청서"].split("\n" + a, 1)[1].split("\n" + b, 1)[0]


def point(who, what, got, expect=True):
    ok = bool(got) is expect
    if not ok:
        FAIL.append((who, what))
    print(f"{'맞음' if got else '아님'}{'' if ok else '  << 예상과 다름'} | {who} | {what}")


print("읽은 파일")
for k, p in FILES.items():
    if k != "원장":                                       # 원장은 뒤에 덧붙는다 — 여기 쓰는 것은 옛 절의 글뿐이다
        print(f"  {p} · {len(RAW[k]):,} B · {hashlib.sha256(RAW[k]).hexdigest()}")
S45, S61, S62, S9 = between("### 4-5.", "### 4-6."), between("### 6-1.", "### 6-2."), between("### 6-2.", "### 6-3."), between("## §9 ", "## §10 ")
store, header, end, rule = (json.loads((B / RUN / f"{n}.json").read_bytes()) for n in ("STORE_A", "HEADER", "END_RECORD", "RULE_A"))
lines = [json.loads(x) for x in (B / RUN / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines()]
rows = {r["task_id"]: r for rs in store["phase_a"].values() for r in rs}
spec = importlib.util.spec_from_file_location("judge_model_v3", B / FILES["모형"])
M = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(M)

print("\nCJ-B2 — 번호 없는 사건")
sup, wl, ar = func("감시", "supervise")[1], func("감시", "worker_loop")[1], func("감시", "apply_rule")[1]
point("[C]", "감시가 사건을 만드는 곳은 셋이다 — 번호 있는 것 하나 · 작업자 자체의 예외 · 규칙의 예외 (뒤의 둘은 번호가 없고 partial 도 없다)",
      T["감시"].count('q.put(("structural", ') == 2 and T["감시"].count('ev["structural"].append(') == 2 and wl.count('q.put(("structural", None, {"kind": "structural", "origin": "worker"') == 1
      and '{"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule"' in ar and '"partial"' not in ar and '"partial"' not in wl.split('("structural", None', 1)[1])
point("[C]", "요청서의 P3 `partial_entry` 와 판정 7 은 번호 없는 항목에서 `partial` 이 없는지만 본다 (출처와 단계를 보지 않는다)",
      "번호가 `null` 인데 `partial` 이 있음 |" in S45 and "origin" not in S45 and "stop_rule" not in S45.split("`partial_entry`", 1)[1].split("\n", 1)[0])
point("[C]", "등록한 거부 가운데 번호 없는 사건의 꼴은 둘뿐이다 (번호만 지움 · 사건까지 비움)",
      all(x in S61 for x in ("`returned_partial_without_a_number`", "`returned_partial_erased_everywhere`")))
point("[우리]", "'구조 오류' 로 시작하는 중지 까닭의 글은 늘 첫 사건의 type · origin · stage 로 만들어진다 (감시의 두 곳)",
      'reason = f"구조 오류: {s.get(\'type\')} ({s.get(\'origin\')} · {s.get(\'stage\')}) {s.get(\'message\')}"[:400]' in sup and 's = ev["structural"][0]' in sup
      and 'return f"구조 오류: {type(e).__name__} (ours · stop_rule) {e}"[:400]' in ar and T["감시"].count('"구조 오류: ') == 2)
point("[우리]", "끝나지 않은 행의 `interrupt_reason` 은 감시가 돌려주는 `global_stop` 과 같은 값이다 (`_states` 에 같은 `reason` 을 넘긴다)",
      '"states": _states(tasks, ev, prog, reason, t_stop, t0), "global_stop": reason' in sup and func("감시", "_states")[1].count('"interrupt_reason": reason') == 2)

print("\nCL-B1 — M4 의 판정기 단독 실행")
alone = next(x for x in L["요청서"] if x.startswith("- **판정기만 따로 돌려 보기"))
point("[C]", "요청서 §7-3 의 마지막 줄은 판정기 단독 실행에서 게이트를 부르지 않고 개발 실행의 수에 넣지 않는다고 적었다",
      "게이트를 부르지 않고 개발 실행의 수에 넣지 않는다" in alone and "이 판에서 새로 더한 것" in alone)
point("[C]", "§208 은 '2b 의 각 실행 직전마다' 확인을, §212 AE4 는 횟수 (20) 와 시간 (60 분) 의 거부를 정했다",
      "2b 의 각 실행 직전마다" in ledger(208) and "횟수 (20) 와 시간 (60 분) 을 기록에서 다시 세어 넘으면 거부한다" in ledger(212))
point("[C]", "요청서 §7-2 스스로도 범위를 '2b 의 모든 실행' 으로 넓혀 적었다", "**2b 의 모든 실행** (위의 기록 실행 일곱과 §7-3 의 개발 실행) 으로 넓힌다" in T["요청서"])

print("\nCL-B2 — A2 의 예측 상자")
f8 = next(x for x in L["요청서"] if x.startswith("| `test_f8"))
point("[C]", "`test_f8` 은 줄이지 않은 계획만 견준다 (시작점의 확인은 거치지 않는다)", "계획" in f8 and "start_match" not in f8 and "x_base" not in f8)
point("[C]", "줄인 unit 표에는 영역 A2 가 없다. 행 번호도 0 · 1 · 2 뿐이다", {u.split("|")[1] for u in M.SMALL} == {"A0", "A1"} and {u.split("|")[2] for u in M.SMALL} == {"0", "1", "2"})
a2, good, bad = [r for r in rows.values() if r["region"] == "A2"], M.box_of("A2"), M.box_of("A0")
diff = {k: sum(M.predict(r["x0"], *good)[k] != M.predict(r["x0"], *bad)[k] for r in a2) for k in ("x_base", "start_projected", "start_moved")}
point("[C]", f"A2 행 {len(a2):,} 가운데 A0 상자로 계산하면 `x_base` {diff['x_base']:,} · `start_projected` {diff['start_projected']:,} 이 달라진다 (회신의 1,408 · 1,397 · 1,353)",
      (len(a2), diff["x_base"], diff["start_projected"]) == (1408, 1397, 1353))
p, q = (M.predict(rows[256]["x0"], *b) for b in (good, bad))
point("[C]", f"작업 256 ({rows[256]['unit']}) — 옳은 상자 {p['x_base']} · {p['start_projected']} / A0 상자 {q['x_base']} · {q['start_projected']}",
      p["x_base"] == [0.7919395063072443, 1.44, 1.215309750288725, 0.8275258932262659] and (p["start_projected"], q["start_projected"]) == ([], [1, 2]) and q["x_base"][1:3] == [1.1, 0.5])

print("\nCL-B3 — 900 s 판정과 인계")
point("[C]", "판정기 v3 의 `phase_a.handoff` 는 P4 를 `post_checks` 에서, P5 를 `units` 에서 읽는다 — 둘을 견주지 않는다",
      'if isinstance(q, dict) and q.get("check") == "P4"' in T["판정기 v3"] and 'p5[u] = v.get("p5") if isinstance(v, dict) else v' in T["판정기 v3"] and '"check") == "P5"' not in T["판정기 v3"])
point("[C]", "끝 기록이 해시를 적는 열 파일에 `SUPERVISOR_A.jsonl` 과 `END_RECORD.json` 은 없다",
      len(end["records_before_end"]["files"]) == 10 and not {"SUPERVISOR_A.jsonl", "END_RECORD.json"} & set(end["records_before_end"]["files"]))
same = n = 0
for ln, w in zip(lines, rule["waves"]):
    for u in ln["units"]:
        rs, b = store["phase_a"][u], w["p5_units"][u]["basis"]
        first, last = min(r["t_start_rel"] for r in rs), max(r["t_end"] - ln["t0"] for r in rs)
        n += 1
        same += (first, last, last - first) == (b["first_start_rel"], b["last_end_rel"], b["span_s"]) and ("EXCEEDED_900" if last - first > 900 else "WITHIN_900") == ln["units"][u]["p5"]
point("[우리]", f"2026-12-08 기록의 900 s 판정은 행의 시각에서 그대로 다시 나온다 ({same} / {n} unit — 첫 시작 · 마지막 끝 · 폭 · 판정이 모두 정확히 같다). 회신은 시각까지 다시 셀 필요는 없다고 했다", same == n == 55)
point("[우리]", "같은 기록에서 `RULE_A` 의 사본 (unit 판정 · wave 마다의 판정 · 사후 검사) 은 감시 줄과 모두 같다 — 대조를 더해도 이 정상 기록을 거부하지 않는다",
      rule["units"] == {u: v for ln in lines for u, v in ln["units"].items()} and rule["post_checks"] == [f for ln in lines for f in ln["post_checks"]]
      and all({u: v["verdict"] for u, v in w["p5_units"].items()} == {u: v["p5"] for u, v in ln["units"].items()} for w, ln in zip(rule["waves"], lines)))

print("\nCK-B5 — 비용 규칙의 wave")
point("[C]", "2026-12-08 기록에는 규칙마다 `params.wave_id` 가 있고, 부른 wave · `waves[].stop_rule` 과 하나씩 맞는다 (12)",
      [r["params"]["wave_id"] for r in rule["rules"]] == [w["wave"] for w in rule["waves"]] == list(range(1, 13)) and rule["rules"] == [w["stop_rule"] for w in rule["waves"]])
point("[C]", "요청서의 옵션 3 은 규칙의 수와 값 2000 만 보고 wave 의 번호는 말하지 않는다", "wave_id" not in between("### 4-7.", "### 4-8."))

print("\n[C]CL-IF1 — 유효한 ρ 의 둘째 성분")
r, den = rows[5632], store["rho_denominators"]["rho|A0|0"]
x, y = r["components"]["J_V"] / den[0], r["components"]["J_D"] / den[1]
point("[C]", f"작업 5632 ({r['unit']}) — 두 비 {x!r} · {y!r} · 값은 첫째다. 둘째만 NaN 이어도 max 는 첫째다 (첫째가 NaN 이면 다르다)",
      (x, y) == (1.5428016760672878, 1.5427987693415313) and r["value"] == x == max(x, float("nan")) and max(float("nan"), y) != y)
valid = [r for r in rows.values() if r["witness"] == "valid"]
fin = lambda v: isinstance(v, float) and abs(v) < float("inf")
point("[우리]", f"유효한 행 {len(valid):,} 의 `value` 와 유효한 ρ 의 두 성분은 모두 유한하다", all(fin(r["value"]) for r in valid) and all(fin(r["components"][k]) for r in valid if r["objective"] == "rho" for k in ("J_V", "J_D")))
point("[우리]", f"오류로 끝난 행 {sum(r['termination'] == 'solver_error' for r in rows.values()):,} 은 증인이 `invalid:SOLVER_ERROR` 이고 결과 칸 넷이 비었고, 나머지 행은 그렇지 않다 (7,040 모두)",
      all(((r["witness"] == "invalid:SOLVER_ERROR") == (r["termination"] == "solver_error") and all((r[k] is None) == (r["termination"] == "solver_error") for k in ("x", "fun", "nfev", "value"))) for r in rows.values()))

print("\n[C]CL-IF2 — 깨진 JSON")
point("[C]", "§9 의 15 는 '깨진 JSON' 도 폴더 시험이 본다고 적었는데, §6-1 의 시험과 경우 목록에는 그런 경우가 없다 (없는 파일과 빈 폴더만 있다)",
      "없는 파일 · 깨진 JSON" in S9 and "깨진 JSON" not in S61 and "JSON 이 아닌" not in S61 and "unreadable" in S61)

print("\nAF3 ① — 두 자식의 시작 표지 ([A]CL-IF1 · [C] 의 비고)")
orch = func("c5", "orchestrate")[1]
point("[A][C]", "C5 의 감시는 표본 함수의 예외를 '감시 실패 (메모리 표본)' · '감시 실패 (디스크 표본)' 이라는 중지 까닭으로 바꾼다",
      orch.count("감시 실패 (메모리 표본)") == 1 and orch.count("감시 실패 (디스크 표본)") == 1)
names = json.loads(re.search(r'parametrize\("case", (\["worker_exit".*?\])\)', T["t_c5"]).group(1))
want = dict(zip(names, (re.findall(r'"([^"]+)"', x)[-1] for x in func("t_c5", "test_05_global_stops_end_only_owned_workers")[1].split("\n") if re.search(r"\bwant = ", x))))
text = "감시 실패 (메모리 표본): TimeoutError", "감시 실패 (디스크 표본): TimeoutError"
hit = sorted(k for k, v in want.items() if any(v in x for x in text))
print(f"     시험의 기대 글자: {want}")
point("[A]", f"그 까닭에 기대 글자가 들어 있어 거짓 통과하는 경우는 넷이다: {' · '.join(hit)}", len(want) == 7 and hit == ["disk_free", "disk_new", "monitor_fail", "rss_over"])
point("[A]", "요청서 §6-2 는 모이지 않을 때의 실패를 어디서 단언하는지 적지 않았다 (가짜 함수 안에서 단언하지 않는다는 원칙은 §6-1 에만 있다)",
      "'두 자식의 시작을 확인하지 못함'" in S62 and "바깥" not in next(x for x in S62.split("\n") if "두 자식의 시작을 확인한 뒤에" in x) and "단언하지 않는다" in S61)

print("\n[A]CL-N1 · [A]CL-N2")
node, body = func("run", "_supervised")
p3 = body.split("# P3 반환 행 신원", 1)[1].split("# P4 최종 반환 재검증", 1)[0]
point("[A]", "실행기의 P3 확인은 try 로 싸여 있지 않다 — 새 확인이 예외를 내면 실행이 멈추고 그 wave 의 감시 줄이 남지 않는다", "try" not in p3 and "except BaseException" in func("run", "execute_a")[1])
point("[A]", "§4-7 의 8 은 뺀 unit 을 '계획한 unit 가운데 나머지' 라고 적었고, 실행기와 모형은 미실행을 뺀 unit 에서 센다",
      "`handoff.excluded` 의 이름은 계획한 unit 가운데 나머지다" in T["요청서"] and "run_units = [u for u in phase_a if u not in not_run]" in func("run", "handoff_a")[1])

print("\n[C]CL-N1 · [C]CL-N2")
cases = {c[0]: c for c in M.FOLDER_REFUSE + M.DIRECT_REFUSE}
point("[C]", "`missing_row` 는 J_V|A1|0 에서 행을 빼고, `partial_no_call_with_value` 의 바탕은 평가 수 0 인 중지 기록이다 — 요청서 표에는 둘 다 적혀 있지 않다",
      "J_V|A1|0" in re.search(r'"missing_row".{0,220}', T["모형"], re.S).group(0) and "stopped_no_call_partial" in re.search(r'"partial_no_call_with_value".{0,220}', T["모형"], re.S).group(0)
      and "`missing_row` |" in S61)
point("[C]", "두 항목이 함께 거짓인 거부 경우는 89 가운데 셋이다 (seal_manifest · record_file_changed_later · call_count_only)",
      sorted(k for k, c in cases.items() if len(c[1]) == 2) == ["call_count_only", "record_file_changed_later", "seal_manifest"] and len(M.FOLDER_REFUSE + M.DIRECT_REFUSE) == 89)
why = re.findall(r"(?m)^ {3}(\S.*?) \((\d+)\): ", T["칸 출력"].split("3. 보지 않는 칸", 1)[1].split("\n4. ", 1)[0])
point("[C]", f"까닭 {len(why)} 가운데 보지 않는 칸 {sum(int(n) for _, n in why)} 에 쓰인 것은 {sum(n != '0' for _, n in why)} 이고, 나머지 {sum(n == '0' for _, n in why)} 은 일부만 보는 칸에만 쓰인다",
      (len(why), sum(int(n) for _, n in why), sum(n == "0" for _, n in why)) == (33, 662, 3))
cnt = M.judge(M.NORMAL["stopped"]())["start_match"][4]
point("[C]", f"구조 중지 기록에서 대조 {cnt['checked']:,} = 완료 {cnt['checked'] - cnt['partials']:,} + 부분 기록 {cnt['partials']}", (cnt["checked"], cnt["partials"], cnt["observed"]) == (1030, 1, 1029))

print("\n두 창 어느 쪽도 말하지 않은 것 — 빈칸이 아니라고 본 것 [우리]")
j3 = T["판정기 v3"]
point("[우리]", "무효인 실행을 유효로 고쳐 적은 기록은 판정기 v3 의 다른 항목이 launcher 의 기록으로 본다 (종료 코드 0 · 단계 판정 · 인계 허락). 실행기는 무효이면 2 로 끝난다",
      'item("meta.child_rc", child.get("rc") == 0' in j3 and 'item("meta.stage", stage.get("complete") is True' in j3 and 'm.get("handoff_allowed") is True' in j3 and 'return 0 if summary.get("ok") else 2' in T["run"])

print(f"\n예상과 다른 것 {len(FAIL)}")
for f in FAIL:
    print("  ", f)
sys.exit(1 if FAIL else 0)
