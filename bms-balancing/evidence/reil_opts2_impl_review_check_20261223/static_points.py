"""REIL-COBYQA-OPTS-IMPL-v1 두 창 회신이 짚은 자리를 저장소 원문에서 다시 본다 (표준 라이브러리만 · 읽기만 · import 와 실행 0).

쓰는 법: python3 -I static_points.py <bms-balancing 폴더>
한 줄 = 지적 하나. "맞음" 은 회신의 말이 원문과 같다는 뜻이고, "아님" 은 원문과 다르다는 뜻이다. 하나라도 이 파일의 예상과 다르면 rc 1.
"""
import ast
import hashlib
import re
import sys
from pathlib import Path

B = Path(sys.argv[1]).resolve()
FILES = {
    "요청서": "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v1_20261223.md", "판정기": "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
    "h": "scripts/reil_c4_h.py", "hb": "scripts/reil_c4_hb.py", "run": "scripts/reil_c4a_run.py", "c6": "scripts/reil_c6_profile.py",
    "c5": "scripts/reil_c5_pilot.py", "게이트": "scripts/reil_c4a_env_gate.py", "계수기": "tests/c4a_callcount.py",
    "t_count": "tests/test_c4a_callcount.py", "t_a": "tests/test_reil_c4a.py", "t_c5": "tests/test_reil_c5_pilot.py",
    "t_0b2": "tests/test_reil_c4_0b2.py",
}
RAW = {k: (B / p).read_bytes() for k, p in FILES.items()}
T = {k: b.decode("utf-8") for k, b in RAW.items()}
L = {k: [""] + t.split("\n") for k, t in T.items()}      # L[k][n] = n 번째 줄
FAIL = []


def func(k, name):
    """이름이 name 인 함수 · 메서드의 원문 (모듈을 실행하지 않고 AST 로 자리만 찾는다)."""
    for n in ast.walk(ast.parse(T[k])):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return "\n".join(L[k][n.lineno:n.end_lineno + 1])
    raise SystemExit(f"{FILES[k]} 에 {name} 이 없다")


def section(head, nxt):
    return T["요청서"].split("\n" + head, 1)[1].split("\n" + nxt, 1)[0]


def point(who, what, got, expect=True):
    ok = bool(got) is expect
    if not ok:
        FAIL.append((who, what))
    print(f"{'맞음' if got else '아님'}{'' if ok else '  << 예상과 다름'} | {who} | {what}")


print("읽은 파일")
for k, p in FILES.items():
    print(f"  {p} · {len(RAW[k]):,} B · {hashlib.sha256(RAW[k]).hexdigest()}")
S4_5, S4_7, S5, S6_2 = section("### 4-5.", "### 4-6."), section("### 4-7.", "### 4-8."), section("## §5 ", "## §6 "), section("### 6-2.", "### 6-3.")
S8 = section("## §8 ", "## §9 ")

print("\n둘 다 짚은 것")
point("[C]CJ-IF1 · [A]CJ-IF1", "C5 시험의 가짜 util 이 계산 도중 os._exit(7) 로 끝난다 (:46)", "os._exit(7)" in L["t_c5"][46])
point("[C]CJ-IF1 · [A]CJ-IF1", "계수기는 끝 기록이 없는 자식을 음수 종료 코드일 때만 봐준다 (:963 · :974)",
      "code < 0" in L["계수기"][963] and "code < 0" in L["계수기"][974])
point("[C]CJ-IF1 · [A]CJ-IF1", "C5 의 감시는 종료 코드의 부호를 가리지 않는다 (:478–481) — 신호로 끝나도 같은 '비정상 종료'",
      "p.exitcode is not None" in L["c5"][478] and "비정상 종료" in L["c5"][481])
t17 = func("t_a", "test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error")
point("[C]CJ-B6 · [A]CJ-IF2", "T17 은 평가 10 회 행의 n_eval 만 0 으로 바꾼다 — 실제 줄 1462", "n_eval=0" in L["t_a"][1462] and "x_first" not in t17)
point("[A]CJ-IF2", "그 줄이 1466 이라는 표기", "n_eval=0" in L["t_a"][1466], expect=False)
point("[C]CJ-B6 · [A]CJ-IF2", "요청서 §6-2 의 표에 T17 의 그 줄이 없다", "1462" not in S6_2 and "t17" not in S6_2.lower())
point("[C]CJ-B3 · [A]CJ-IF3", "판정기 v3 도 자기 이름 목록 둘에 v3 파일 이름을 담는다 (:94–98)",
      L["판정기"][94].startswith("FRAME_RELPATHS") and L["판정기"][97].startswith("FRAME_COPIES") and "\n".join(L["판정기"][94:100]).count("DRAFT_v3_") == 6)
point("[C]CJ-B3 · [A]CJ-IF3", "요청서 §4-7 · §5 는 판정기의 그 두 목록을 말하지 않는다", "FRAME_" not in S4_7 and "FRAME_" not in S5)
point("[C]CJ-B1 · [A]CJ-IF3", "요청서 §4-7 은 봉인 안쪽 파일을 MANIFEST 항목과 맞춘다고 적지 않았다 (npy 넷과 MANIFEST 자체만)",
      "MANIFEST 항목" not in S4_7 and "npy 넷 = 봉인 `SOBOL_PHASE_A.json` 의 값" in S4_7)
point("[C]CJ-B2 · [A]CJ-IF3", "부분 기록의 관측 의무는 §4-5 에만 있고 §4-7 의 start_match 에는 없다",
      "structural_partial" in S4_5 and "부분 기록" not in S4_7.split("**`phase_a.start_match`**")[1])
point("[C]CJ-B6 · [A]CJ-IF3", "§4-7 의 start_match 는 평가 0 인 행을 따로 말하지 않는다", "평가 수 0" not in S4_7)

print("\n[Codex] 만 짚은 것")
point("[C]CJ-B1", "§4-7 의 start_match 는 시작점을 그 행의 run_id 로 찾는다 (작업 번호 대조 없음)",
      "`run_id` (seed × 64 + 번호) 로 배열에서" in S4_7 and "task_id" not in S4_7)
point("[C]CJ-B1", "감시 기록에는 작업별 unit 과 (번호 · 시작점) 이 따로 남는다", '"task_unit"' in T["run"] and '"task_run_x0"' in T["run"])
point("[C]CJ-B3", "게시 함수는 키를 이름순으로 적고 (:243–), ROWS_A 는 실행 순으로 모은다 (_finish_a)",
      "sort_keys=True" in func("run", "_dumpb") and 'for u in store["phase_a"] for r in' in func("run", "_finish_a"))
fm = func("t_0b2", "_fake_minimize")
point("[C]CJ-B4", "기존 가짜 minimize 는 같은 x0 만 되풀이해 부른다", "fun(np.asarray(x0, dtype=float))" in fm and fm.count("fun(") == 1)
co = func("c6", "cobyqa_options")
rec = co.split('"synthetic_call": {', 1)[1].split("}", 1)[0]
point("[C]CJ-B5", "C6 의 합성 호출 기록에는 실제로 넘긴 옵션이 없다", "options=dict(COBYQA_OPTIONS)" in co and "options" not in rec and "tr_radius" not in rec)
point("[C]CJ-B5", "건조 진입점 둘이 e3a.identity 를 부르고, §6-1 의 세대 전달 시험은 prepare_a 만 이름을 적었다",
      "e3a.identity(" in func("h", "dryrun") and "e3a.identity(" in func("hb", "dryrun_b") and "prepare_a_passes_the_generation" in T["요청서"]
      and "dryrun_passes" not in T["요청서"])
NAMES = ("c4a_callcount", "reil_c4a", "reil_c4_0a", "reil_c4_0a_fix", "reil_c4_0b1", "reil_c4_0b1_fix", "reil_c4_0b1_fix2", "reil_c4_0b2", "reil_c4_0b2_fix",
         "reil_c4e", "reil_c4e_fix", "reil_c4e1_launch", "reil_c4e1_runner", "reil_c5_pilot", "reil_c6_profile")      # 실행 목록 16 가운데 지금 있는 15
iso = {n: [i for i, s in enumerate((B / f"tests/test_{n}.py").read_text(encoding="utf-8").split("\n"), 1)
           if re.search(r"""['"]-I['"]""", s) and not re.search(r"""['"]-B['"]""", s)] for n in NAMES}
point("[C]CJ-B7", f"-I 만 있고 -B 가 없는 자식: test_c4a_callcount.py 의 줄 {iso['c4a_callcount']} · 나머지 시험 {len(NAMES) - 1} 파일에는 "
      f"{sum(len(v) for k, v in iso.items() if k != 'c4a_callcount')}", len(iso["c4a_callcount"]) == 10 and sum(map(len, iso.values())) == 10)
sd = re.search(r"SCRIPT_D = '''(.*?)'''", T["t_count"], re.S).group(1).encode("utf-8")
point("[C]CJ-B7", f"SCRIPT_D = {len(sd)} B · {hashlib.sha256(sd).hexdigest()[:8]}…", len(sd) == 198 and hashlib.sha256(sd).hexdigest().startswith("ae276e0e"))
point("우리", "계수기는 -B 를 인자 없는 옵션으로 알아본다 — 붙여도 프로그램 종류와 코드 해시는 그대로다", '_PY_FLAGS = frozenset("bB' in T["계수기"])
point("[C]CJ-B7", "게이트는 대조기와 NS 는 고정해 보지만 자기 sha256 은 보고만 하고 env_profile.py 는 보지 않는다",
      '"checker"' in T["게이트"] and '"manifest"' in T["게이트"] and '"tool_sha256"' in T["게이트"] and "env_profile" not in T["게이트"])
point("[C]CJ-B8", "계수기는 순서를 지킨 부분집합을 RED 단계로 받아들이고, §8 에는 M2 의 전체 목록과 M8 을 견주는 조건이 없다",
      "_is_subsequence(items, ids)" in func("계수기", "_finish_run") and "M2" not in S8 and "전체" not in S8)
cl = func("h", "classify")
point("[C]CJ-IF2", "오류의 출처는 오류가 난 파일로 정해진다 (h.classify) — 시험 파일에서 난 오류는 '우리 코드' 다", '"ours"' in cl and "Structural" not in cl)

print("\n[agy] 만 짚은 것 [대조 중]")
fa = func("run", "_finish_a")
point("[A]CJ-IF4", "끝 식별 재해시는 예외를 잡아 적지만, §5 의 표에 _finish_a 의 그 자리 (:1828–1845) 가 없다",
      "except Exception as e" in fa and 'prep["rehash"]()' in fa and "1828" not in S5 and "1834" not in S5)
rl = func("h", "_run_local")
point("[A]CJ-IF4", "_run_local 은 행을 먼저 만들고 (acc[\"row\"] = row) 그 뒤에 옵션을 읽는다 — 예측을 적으려면 옵션을 먼저 읽어야 한다",
      rl.index('acc["row"] = row') < rl.index('opts = dict(ctx["options"])'))
point("[A]CJ-IF4", "예측 함수의 예외를 구조 오류로 감싸는 일은 바깥 run_local 이 이미 한다 (새 코드 0)",
      'classify(e, "ours"' in func("h", "run_local") and "mon.Structural(info, partial=" in func("h", "run_local"))
point("[A]CJ-IF4", "지금의 옵션 대조는 봉인 표의 accepted · all_documented 를 보지 않는다", "accepted" not in func("c5", "check_options") + func("c5", "env_identity"))
rx = re.compile(re.search(r'_TARGET = re\.compile\(r"(.*?)"\)', T["계수기"]).group(1))
point("[A]CJ-N2", "계수기의 별칭 검사 대상에 C5 · C6 시험 모듈이 들지 않는다 (C4 시험은 든다)",
      not rx.match("tests.test_reil_c5_pilot") and not rx.match("tests.test_reil_c6_profile") and rx.match("tests.test_reil_c4a"))
point("[A]CJ-N4", 'HEADER.implementation_basis 는 지금 {"path", "note"} 꼴이다', '"implementation_basis": {"path": IMPL_REQUEST, "note":' in T["run"])
point("[A] 표기", "NS 폴더 이름이 reil_c6_rebuild_20261222 라는 표기", (B / "reil_c6_rebuild_20261222").exists(), expect=False)

print(f"\n예상과 다른 것 {len(FAIL)}")
sys.exit(1 if FAIL else 0)
