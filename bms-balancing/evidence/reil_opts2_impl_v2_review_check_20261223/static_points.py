"""REIL-COBYQA-OPTS-IMPL-v2 두 창 회신이 짚은 자리와 숫자를 저장소 원문에서 다시 본다 (표준 라이브러리만 · 읽기만 · import 와 실행 0).

쓰는 법: python3 -I -B static_points.py <bms-balancing 폴더>
한 줄 = 지적 하나. "맞음" 은 회신의 말이 원문과 같다는 뜻이고, "아님" 은 원문과 다르다는 뜻이다. 하나라도 이 파일의 예상과 다르면 rc 1.
"""
import ast
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

B = Path(sys.argv[1]).resolve()
REC = "evidence/reil_c4a_20261208/run/"
FILES = {
    "요청서": "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md", "판정기": "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
    "원장": "docs/REIL_PREREQUISITES_STATUS_20261004.md", "h": "scripts/reil_c4_h.py", "hb": "scripts/reil_c4_hb.py", "감시": "scripts/reil_c4_monitor.py",
    "run": "scripts/reil_c4a_run.py", "e3a": "scripts/reil_c4_e3a.py", "c5": "scripts/reil_c5_pilot.py", "launcher": "scripts/reil_c4a_launch.py",
    "게이트": "scripts/reil_c4a_env_gate.py", "계수기": "tests/c4a_callcount.py", "t_a": "tests/test_reil_c4a.py", "t_c5": "tests/test_reil_c5_pilot.py",
    "HEADER": REC + "HEADER.json", "STORE_A": REC + "STORE_A.json", "SUPERVISOR_A": REC + "SUPERVISOR_A.jsonl", "END_RECORD": REC + "END_RECORD.json", "RULE_A": REC + "RULE_A.json",
    "GREEN": "evidence/reil_c4a_impl_20261208/c/calls/CALLS_GREEN_A.json",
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
    if k != "원장":                                       # 원장은 뒤에 덧붙는다 — 여기 쓰는 것은 옛 절의 글 두 곳뿐이다
        print(f"  {p} · {len(RAW[k]):,} B · {hashlib.sha256(RAW[k]).hexdigest()}")
S45, S47, S61, S62 = section("### 4-5.", "### 4-6."), section("### 4-7.", "### 4-8."), section("### 6-1.", "### 6-2."), section("### 6-2.", "### 6-3.")
S71, S72, S73, S9 = section("### 7-1.", "### 7-2."), section("### 7-2.", "### 7-3."), section("### 7-3.", "### 7-4."), section("## §9 ", "## §10 ")
RULE = {int(m.group(1)): m.group(2) for m in re.finditer(r"(?ms)^([1-8])\. \*\*(.*?)(?=^[1-8]\. \*\*|^여덟은)", S47.split("**`phase_a.options_binding`**")[0])}
store, header, end, rules = (json.loads(T[k]) for k in ("STORE_A", "HEADER", "END_RECORD", "RULE_A"))
lines = [json.loads(x) for x in T["SUPERVISOR_A"].splitlines()]
rows = {r["task_id"]: r for rs in store["phase_a"].values() for r in rs}

print("\n시험 목록의 수 ([C] Q5 · [A] Q5)")
fails, n_new, k1 = collections.Counter(), 0, 0
for ln in S61.split("\n"):
    c = [x.strip() for x in ln.strip().strip("|").split(" | ")]
    if len(c) != 5 or not c[0].startswith("`test_"):
        continue
    n = 1
    for v in re.findall(r"\d+", c[1]):
        n *= int(v)
    n_new, k1 = n_new + n, k1 + n * int(c[3])
    many = re.findall(r"(\d+) (KeyError|AssertionError)", c[4])
    if many:
        for m, e in many:
            fails[e] += int(m)
        print(f"  {c[0]} {n} → {c[4]}")
    else:
        fails[c[4].split()[0]] += n
new = dict(fails)
fails["AssertionError"] += 1                              # §6-2 의 test_b0_1
fails["TypeError"] += 2                                   # §6-2 의 tests/test_reil_c4a.py 두 시험
print(f"  새 시험 {n_new} · K1 합 {k1} · 새 시험의 실패 예상 {new} · §6-2 까지 더한 것 {dict(fails)} = {sum(fails.values())} · 통과 예상 {390 - sum(fails.values())}")
point("[C] Q5", "RED 390 가운데 실패 예상 153 = FileNotFoundError 55 · AttributeError 39 · AssertionError 32 · KeyError 23 · TypeError 4",
      fails == {"FileNotFoundError": 55, "AttributeError": 39, "AssertionError": 32, "KeyError": 23, "TypeError": 4} and "AssertionError" in S62 and "TypeError (그 두 시험)" in S62)
point("둘 다", "새 이름 151 · K1 합 371", (n_new, k1) == (151, 371))

print("\n둘 다 짚은 것")
point("[C]CJ-B3 · [A]CK-IF1", "바꾸는 파일을 적은 거부 경우는 pair_swap 하나뿐이다 ('두 파일에서 함께')", S61.count("두 파일에서 함께") == 1 and "pair_swap` (두 작업의 번호와 시작점을 두 파일에서 함께" in S61)
point("[C]CJ-B3 · [A]CK-IF1", "규칙 7 안에 '사본의 짝' 과 '부분 기록의 시작점' 이 같은 번호로 묶여 있다", "양쪽에서 맞춰 본다" in RULE[7] and "부분 기록에도 6 의 규칙을 쓴다" in RULE[7])
point("[C]CJ-B2 · [A]CK-IF2", "규칙 5 의 신원 대조는 완료 행만 말하고, 규칙 7 은 부분 기록 속의 신원을 말하지 않는다",
      "완료 행의 `run_id`" in RULE[5] and not any(k in RULE[7] for k in ("run_id", "신원", "unit", "작업자")))
point("[C]CK-B5 · [A]CK-N1", "옵션 항목 3 은 HEADER.options 의 maxfev 를 빼고 견주고, 그 값이 2000 인지 보는 곳은 없다",
      "(`maxfev` 2000 을 뺀 것)" in S47 and S47.count("maxfev") == 1)
fi = func("e3a", "identity").split("\n")[0]
point("[C]CJ-IF2 · [A]CK-N2", f"지금의 e3a.identity 에는 gen 인자가 없다 ({fi.strip()}) — 글자로 넘기면 AttributeError 가 아니라 TypeError 다", "gen" not in fi and "**" not in fi)
point("[C]CJ-B8 · [A]CK-N3", "§7-3 의 다시 세기는 색인과 폴더만 견주고 gates/ 의 원문을 말하지 않는다", "색인의 번호와 폴더가" in S73 and "gates" not in S73)

print("\n[Codex] 만 짚은 것")
a, b = rows[0], rows[384]
same = [k for k in ("run_id", "seed", "region", "row", "worker", "x0") if a[k] == b[k]]
point("[C]CJ-B2", f"작업 0 과 384 는 {a['unit']} · {b['unit']} 이고 여섯 칸 ({' · '.join(same)}) 이 같다", len(same) == 6 and a["unit"] != b["unit"])
g = collections.Counter((r["region"], r["row"], r["run_id"], r["worker"], tuple(r["x0"])) for r in rows.values())
point("[C]CJ-B2", f"그렇게 시작점까지 같은 짝이 있는 행이 {sum(v for v in g.values() if v > 1):,} / {len(rows):,}", sum(v for v in g.values() if v > 1) == 4224 and len(rows) == 7040)
point("[C]CJ-B2", "규칙 7 은 평가 수가 없으면 0 으로 보고, 감시가 따로 적은 하한 (n_eval_observed) 과 견주지 않는다",
      "평가 수가 없으면 0 으로 보고" in RULE[7] and "n_eval_observed" not in S47 and "미확인" in func("감시", "_states"))
hfun = T["h"]
i = hfun.index('count["n"] += 1')
point("[C]CJ-B2", "평가 수는 진행 통지보다 먼저 늘어난다 — 정상이면 평가 수 ≥ 감시 하한 (같을 필요는 없다)", 0 < hfun.index("progress(", i) - i < 400)
point("[C]CK-B1", "규칙 8 의 끝 문장은 관측 일치가 하나도 없으면 거짓인데, §9 의 6 ② 는 '완료 행도 돌려받은 부분 기록도 하나도 없는 실행' 만 밝힌다",
      "관측 일치가 하나도 없으면 거짓" in RULE[8] and "완료 행도 돌려받은 부분 기록도 하나도 없는 실행" in S9)
point("[C]CK-B2", "규칙 2 는 돌지 않은 ρ 의 까닭만 본다 — 돈 ρ 의 선행 조건과 분모 (rho_denominators) 를 말하지 않는다", "ρ 의 미실행은" in RULE[2] and "rho_denominators" not in S47)
point("[C]CK-B2", "C4-B 의 코드는 STORE_A 에 적힌 분모를 그대로 읽는다 (hb :959 · :1217)", 'store["rho_denominators"]' in L["hb"][959] and 'store["rho_denominators"]' in L["hb"][1217])
point("[C]CK-B2", "판정기 v3 도 분모를 보지 않는다", "rho_denominators" not in T["판정기"])


def j0(u):
    v = [r["value"] for r in store["phase_a"][u] if r["witness"] == "valid"]
    return min(v)


print("  2026-12-08 기록의 분모:", {u: d == [j0(u.replace("rho", "J_V")), j0(u.replace("rho", "J_D"))] for u, d in store["rho_denominators"].items()})
point("[C]CK-B2", "그 기록에 적힌 분모 열하나는 행에서 다시 구한 값과 모두 같다 (지난 실행의 문제가 아니라 규칙의 빈칸이다)",
      len(store["rho_denominators"]) == 11 and all(d == [j0(u.replace("rho", "J_V")), j0(u.replace("rho", "J_D"))] for u, d in store["rho_denominators"].items()))
rho = [(r, d) for u, d in store["rho_denominators"].items() for r in store["phase_a"][u] if r["witness"] == "valid"]
point("[우리]", f"ρ 행의 값은 max(J_V ÷ 분모, J_D ÷ 분모) 와 정확히 같다 ({len(rho):,} 행) — 적힌 분모가 실제로 쓰인 것인지까지 행에서 볼 수 있다",
      len(rho) == 1408 and all(r["value"] == max(r["components"]["J_V"] / d[0], r["components"]["J_D"] / d[1]) for r, d in rho))
point("[C]CK-B3", "규칙 4 의 일곱 칸에 supervise_called 가 없다", "supervise_called" not in S47)
point("[C]CK-B3", "판정기 v3 의 cleanup 은 supervise_called 가 참인 줄만 골라 본다 (:527)", 'x.get("supervise_called") is True' in L["판정기"][527])
called = [x["supervise_called"] for x in lines]
point("[C]CK-B3", f"지난 기록은 줄 {len(lines)} · 모두 부름 · 끝 기록의 부른 횟수 {end['runner']['supervise_calls']} · 첫 wave 의 완료 행 {len(lines[0]['task_ids']) and lines[0]['n_tasks']:,}",
      all(called) and len(lines) == end["runner"]["supervise_calls"] == 12 and lines[0]["n_tasks"] == 5632)
small = re.findall(r"`((?:J_V|J_D|rho|J_Vs)\|A\d\|\d+)`", S61.split("불러온 판정기 모듈의 unit 표만 열하나로 줄인다")[1].split("\n")[0])
reg = collections.Counter(r["region"] for r in rows.values())
cell = collections.Counter(r["row"] for r in rows.values())
point("[C]CK-B4", f"작은 unit 표 {len(small)} 의 영역 {sorted({u.split('|')[1] for u in small})} · 행 번호 {sorted({int(u.split('|')[2]) for u in small})} — 전체에는 A2 {reg['A2']:,} 행 · 10 번 행 {cell[10]} 이 있다",
      len(small) == 11 and {u.split("|")[1] for u in small} == {"A0", "A1"} and {u.split("|")[2] for u in small} == {"0", "1", "2"} and (reg["A0"], reg["A1"], reg["A2"], cell[10]) == (4224, 1408, 1408, 640))
f8 = next(x for x in S61.split("\n") if x.startswith("| `test_f8_"))
point("[C]CK-B4", "줄이지 않은 표를 보는 test_f8 은 unit 이름 77 과 순서만 견준다", "unit 이름 77 = `h.units()` (순서까지)" in f8)
par = [r["params"]["maxfev"] for r in rules["rules"]]
point("[C]CK-B5", f"비용 규칙의 maxfev 는 따로 적힌다 — 지난 기록은 HEADER {header['maxfev']} · HEADER.options {header['options']['maxfev']} · 규칙 {len(par)} 줄 모두 {set(par)}",
      header["maxfev"] == header["options"]["maxfev"] == 2000 and par == [2000] * 12)
point("[C]CK-B5", f"100 행 × 0.02 s ÷ 작업자 4 의 예상: maxfev 2000 이면 {100 * 2000 * 0.02 / 4:g} s (상한 900 s 초과) · 1024 면 {100 * 1024 * 0.02 / 4:g} s (이내)",
      100 * 2000 * 0.02 / 4 == 1000 and 100 * 1024 * 0.02 / 4 == 512)
ln = next(i for i, x in enumerate(L["launcher"]) if "approval_problems(ledger=ledger" in x)
q = next(i for i, x in enumerate(L["launcher"]) if "(bms / IMPL_REQUEST).resolve()" in x)
point("[C]CK-B6", f"launcher 는 승인 문제를 모은 뒤 (:{ln}) 구현 요청서의 경로를 따로 본다 (:{q}) — 승인 블록이 없으면 경로 확인이 없어도 거부된다", 0 < q - ln < 12)
use = [i for i, x in enumerate(L["t_a"]) if "IMPL_REQUEST" in x]
point("[C]CK-B6", f"기존 시험이 그 이름을 쓰는 줄 {use} (1 은 머리 글 · 44 는 이름) 가운데 단언 둘은 argv 에 없다는 것만 본다",
      use == [1, 44, 971, 1196] and all("not any(IMPL_REQUEST in a" in L["t_a"][i] for i in use[2:]))
cnt = T["계수기"]
point("[C]CJ-B8", "계수기는 결과를 시험 이름 아래 단계마다 적고, 돌지 않은 것은 '기록이 하나도 없는 이름' 으로 센다 (:1553 · :1632)",
      "_RESULTS.setdefault(item.nodeid, {})[call.when]" in L["계수기"][1553] and "for n in items if n not in _RESULTS" in L["계수기"][1632])
point("[C]CJ-B8", "끝까지 못 돈 까닭 (stopped) 은 ok 와 따로 적힌다 (:1631)", '"ok": not probs' in L["계수기"][1631] and '"stopped": _STATE["stopped"]' in L["계수기"][1631])
gr = json.loads(T["GREEN"])
ph = collections.Counter(tuple(sorted(v)) for v in gr["results"].values())
point("[C]CJ-B8", f"지난 GREEN 은 세 단계를 모두 가진 이름 {ph[('call', 'setup', 'teardown')]} / {len(gr['items'])} · stopped {gr['stopped']} · exit {gr['head']['exitstatus']} (지난 실행은 온전했다)",
      ph == {("call", "setup", "teardown"): 352} and gr["stopped"] is None and gr["head"]["exitstatus"] == 0)
where = next(x for x in L["계수기"] if "where = " in x and "lineno" in x) if any("where = " in x and "lineno" in x for x in L["계수기"]) else ""
point("[C]CJ-IF2", f"계수기는 난 자리에 줄 번호까지 적는데 요청서 M1 은 파일과 함수만 견준다고 적었다 ({where.strip()[:90]})", where and "마지막 프레임의 파일과 함수" in S71)
pa = func("run", "prepare_a")
k = pa.index("e3a.identity(")
point("[C]CJ-IF2", "prepare_a 는 식별에서 난 예외를 모두 잡아 C4AStop 으로 바꾼다 — 가짜 함수 안의 단언이 그 안에 묻힌다", re.search(r"except Exception as e[^\n]*\n\s+raise C4AStop", pa[k:k + 700]))
point("[C]CK-IF1", "계수기는 fork 자식마다 시작 기록이 정확히 하나여야 한다 (:959)", "len(st) != 1" in L["계수기"][959])
orc = func("c5", "orchestrate")
point("[C]CK-IF1", "C5 는 작업자를 띄운 바로 다음 바퀴부터 멈출 수 있다 — 두 자식이 시작 기록을 남겼는지 기다리지 않는다", orc.index("p.start()") < orc.index("while reason is None") and "child_start" not in orc)
led = T["원장"]
point("[C]CK-IF2", "matplotlib 캐시가 비면 가짜 util 을 부르는 시험이 fc-list 를 띄우고 계수기가 막는다 (원장 §153 – §154)",
      "fc-list" in led[led.index("\n## §153 "):led.index("\n## §155 ")])
point("[C]CK-IF2", "§7-3 은 개발 실행의 MPLCONFIGDIR 를 다른 폴더로 나누면서, 거기에 글꼴 캐시를 어떻게 두는지는 말하지 않는다", "`MPLCONFIGDIR` 도 기록 실행과 다른 폴더" in S73 and "캐시" not in S73 and "글꼴" not in S73)

print("\n[agy] 만 짚은 것 [대조 중]")
point("[A]CK-IF2", "요청서는 두 사본이 '같은 내용' 이어야 한다고만 적고 견주는 방법을 정하지 않았다", "같은 내용이어야 한다" in S45)
h = func("h", "_run_local")
point("[A]CK-IF2", "정상 반환의 fun 은 구조 중지 (알 수 없는 옵션 · 미분류 종료) 보다 먼저 적힌다 — 부분 기록에 비유한 값이 들 수 있다",
      h.index("fun=float(res.fun)") < h.index("if box.unknown_option") < h.index('"unclassified"'))
st = func("감시", "_states")
point("[우리]", "감시가 돌려주는 두 사본은 같은 객체다 (한 dict 를 두 곳에 둔다) — dict 째 == 로는 NaN 이 있어도 같다고 나온다 (rule_model.py 의 A)",
      'row["structural_partial"] = partial[tid]' in st and 's["partial"] for s in ev.get("structural"' in st)
ns = func("run", "_not_started")
point("[A]CK-IF2 · [C]CK-B3", "부르지 않은 wave 의 줄에는 structural 칸이 없고 행은 모두 NOT_STARTED · unit 은 INCOMPLETE 다",
      '"supervise_called": False' in ns and "structural" not in ns and '"NOT_STARTED"' in ns and '"INCOMPLETE"' in ns)
point("[A]CK-N1", "규칙 8 의 wave 0 예외는 not_run 과 prep_exceeded 를 말하지 않는다", "`waves` 0" in RULE[8] and "not_run" not in RULE[8] and "prep_exceeded" not in RULE[8])
point("[A]CK-N3", "게이트 보고서에는 종류 칸 (C4A_ENV_GATE) 이 있는데 §7-2 의 '통과의 뜻' 은 그 칸을 말하지 않는다", "C4A_ENV_GATE" in T["게이트"] and "C4A_ENV_GATE" not in S72 and "`kind`" not in S72)

print("\n[agy] 회신의 줄 번호 (내용은 맞고 자리만 다르다)")
for k, name, said in (("감시", "_jsonable", 129), ("감시", "worker_loop", 157), ("감시", "_states", 165), ("run", "_plain", 197), ("run", "_canon", 216)):
    real = next(i for i, x in enumerate(L[k]) if re.match(rf"\s*def {name}\(", x))
    point("[A] 표기", f"{FILES[k]} · {name} 을 {said} 줄로 적음 (실제 {real})", real == said, expect=False)

print(f"\n예상과 다른 것 {len(FAIL)}")
sys.exit(1 if FAIL else 0)
