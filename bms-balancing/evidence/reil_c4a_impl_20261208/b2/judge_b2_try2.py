"""C4-A b2 (RED) 판정 2 차 — 1 차 판정 도구 (`judge_b2_try1.py` → `judge_try1_fnmatch_bug.json`) 의 결함을 고친 판.
b2 실행은 다시 하지 않는다 (재시도 0) — 이미 남은 기록만 다시 읽는다.

1 차의 결함 (판정 도구 쪽 · b2 결과 아님): 자체 검증의 매개 꼴 `…fail_closed[*]` 를 fnmatch 로 맞췄다. fnmatch 는 `[*]` 를 '문자 * 하나' 의 집합으로
읽어 매개 nodeid 21 개를 하나도 찾지 못했다 (ok false · 문제 2: '결과에 없음' · '133 ≠ 21 + 91'). 기대표의 매개 항목은 명시 목록 `nodeids` (21) 와
nodeid 마다의 계수 `counts_each` 를 따로 갖는다 (exact 항목은 `counts`) — 1 차는 이 둘을 보지 않았다.

2 차 (기대표 `b0/EXPECT_A.json` 의 규칙 그대로):
- 자체 검증 42: exact = 그 nodeid · param = `nodeids` 목록 (= base + `params` · 결과에서 `<base>[` 로 시작하는 nodeid 가 목록과 같은 순서로 정확히 같다) ·
  setup · call · teardown 모두 passed · 계수 (reserved · blocked · unfinished × K1–K7) = `counts` (exact) / `counts_each` (param).
- 대상 91: call failed · 예외 형 정확히 NotImplementedError · 메시지 (stdout 의 그 실패 단락) = 기대 `<file>:<qualname>` · 실제 호출 0 · setup · teardown passed ·
  일어난 곳 = 기대표 `match.raised_in` (traceback 마지막 frame 의 파일이 bms-balancing/<file> 로 끝나고 co_qualname == qualname). 계수기 기록은
  `path:line:co_name` 만 남기므로, b0 봉인 바이트 (BOOTSTRAP_A 의 sha 와 같은지 먼저 본다) 의 AST 로 그 줄을 품은 가장 안쪽 함수의 qualname 을 구해 비교하고,
  그 줄의 문장이 `raise NotImplementedError("<기대 메시지>")` 인지 본다 (1 차는 co_name == qualname 의 끝만 봤다 — 2 차가 더 엄격하다).
- 전체: 입력 묶음 (EXPECT_A sha = BOOTSTRAP_A · stdout · CALLS sha = run.json) · run rc 1 · 시간 초과 없음 · 계수기 머리 (RED · run · ALLOW_A sha · 계수기 sha) ·
  계수기 ok · 문제 · not_run · 별칭 감사 · configure 전 차단 · 수집 오류 · 건너뜀 0 · 멈춤 없음 · 결과 nodeid = 자체 검증 42 + 대상 91 (중복 없음) ·
  순서 = NODEIDS_A 를 두 파일로 거른 순서 · 자체 검증이 먼저 · stdout 끝줄 = `91 failed, 42 passed in …`.
판정 본체 judge() 는 입력만 보는 순수 함수다 — 변이 검사 `mutation_judge_try2.py` 가 같은 함수를 고친 입력으로 부른다.
기록은 이 파일 옆 judge_try2.json (x 모드). usage: /usr/bin/python3.11 -I -B judge_b2_try2.py
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = HERE.parents[2]                                         # bms-balancing
EV = B / "evidence/reil_c4a_impl_20261208"
KS = [f"K{i}" for i in range(1, 8)]
PHASES = ("setup", "call", "teardown")
FIELDS = ("reserved", "blocked", "unfinished")
RUN_FILES = ("tests/test_c4a_callcount.py", "tests/test_reil_c4a.py")


def sha_b(b):
    return hashlib.sha256(b).hexdigest()


def load_inputs():
    raw = {"EXPECT_A.json": (EV / "b0/EXPECT_A.json").read_bytes(), "BOOTSTRAP_A.json": (EV / "b0/BOOTSTRAP_A.json").read_bytes(),
           "B1_RECORD_A.json": (EV / "b1/calls/B1_RECORD_A.json").read_bytes(), "NODEIDS_A.txt": (EV / "b1/calls/NODEIDS_A.txt").read_bytes(),
           "CALLS_RED_A.json": (HERE / "calls/CALLS_RED_A.json").read_bytes(), "stdout.log": (HERE / "stdout.log").read_bytes(),
           "run.json": (HERE / "run.json").read_bytes()}
    exp = json.loads(raw["EXPECT_A.json"])
    files = sorted({e["skeleton"]["file"] for e in exp["targets"]["entries"]})
    return {"exp": exp, "boot": json.loads(raw["BOOTSTRAP_A.json"]), "b1": json.loads(raw["B1_RECORD_A.json"]),
            "nodeids_a": raw["NODEIDS_A.txt"].decode("utf-8").splitlines(), "calls": json.loads(raw["CALLS_RED_A.json"]),
            "out_txt": raw["stdout.log"].decode("utf-8"), "run": json.loads(raw["run.json"]),
            "sources": {f: (B / f).read_bytes() for f in files}, "shas": {k: sha_b(v) for k, v in raw.items()}}


def section_messages(text):
    """실패 단락 머리 `____ <이름> ____` → 그 단락의 `E … NotImplementedError: <msg>` 줄들 (1 차와 같다)."""
    out, cur = {}, None
    for ln in text.splitlines():
        m = re.fullmatch(r"_+ (\S.*\S) _+", ln)
        if m and set(m.group(1)) - {"_", " "}:            # traceback 안의 `_ _ _ _` 구분선은 머리가 아니다
            cur = m.group(1)
            out.setdefault(cur, [])
            continue
        if ln.startswith("=") and "short test summary" in ln:
            cur = None
        if cur is not None and ln.startswith("E ") and "NotImplementedError: " in ln:
            out[cur].append(ln.split("NotImplementedError: ", 1)[1].strip())
    return out


def bucket_counts(calls, nodeid):
    b = calls.get("buckets", {}).get(nodeid)
    z = {f: {k: 0 for k in KS} for f in FIELDS}
    attempts = 0
    if b:
        for k in KS:
            kk = b.get("kinds", {}).get(k, {})
            for f in FIELDS:
                z[f][k] = kk.get(f, 0)
            attempts += kk.get("attempts", 0)
    return z, attempts


def qualname_at(tree, lineno):
    """그 줄을 품은 가장 안쪽 함수의 qualname — CPython co_qualname 의 규칙 (클래스 안 = `C.f` · 함수 안 = `f.<locals>.g`)."""
    best = None

    def walk(node, prefix):
        nonlocal best
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.ClassDef):
                walk(ch, prefix + ch.name + ".")
            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if ch.lineno <= lineno <= ch.end_lineno:
                    best = prefix + ch.name                 # 바깥 → 안쪽 순으로 덮어쓴다
                walk(ch, prefix + ch.name + ".<locals>.")
            else:
                walk(ch, prefix)
    walk(tree, "")
    return best


def raise_at(tree, lineno):
    """그 줄에서 시작하는 `raise NotImplementedError("<상수>")` 의 상수 (아니면 None)."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and n.lineno == lineno:
            c = n.exc
            if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "NotImplementedError" and len(c.args) == 1
                    and not c.keywords and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str)):
                return c.args[0].value
    return None


def judge(inp):
    exp, calls, run, boot, sh = inp["exp"], inp["calls"], inp["run"], inp["boot"], inp["shas"]
    probs, rows = [], []
    P = probs.append
    n_sc_want, n_tg_want = exp["selfcheck"]["n_nodeids"], len(exp["targets"]["entries"])
    # ── 입력 묶음
    if sh["EXPECT_A.json"] != boot.get("expect_sha256"):
        P("EXPECT_A.json sha ≠ BOOTSTRAP_A.expect_sha256")
    if sh["stdout.log"] != run.get("stdout_sha256"):
        P("stdout.log sha ≠ run.json stdout_sha256")
    produced = {x.get("path"): x.get("sha256") for x in run.get("produced", [])}
    if produced.get("CALLS_RED_A.json") != sh["CALLS_RED_A.json"]:
        P("CALLS_RED_A.json sha ≠ run.json produced")
    if run.get("rc") != 1 or run.get("timed_out") is not False or run.get("kill"):
        P(f"run.json rc {run.get('rc')} · timed_out {run.get('timed_out')} · kill {run.get('kill')} (기대 1 · False · 없음)")
    head = calls.get("head", {})
    allow_sha = inp["b1"].get("result_table", {}).get("sha256")
    if head.get("stage") != "RED" or head.get("mode") != "run" or head.get("exitstatus") != run.get("rc"):
        P(f"계수기 머리 stage {head.get('stage')} · mode {head.get('mode')} · exitstatus {head.get('exitstatus')} (기대 RED · run · run rc)")
    if head.get("allow", {}).get("kind") != "C4A_ALLOW_RUN" or head.get("allow", {}).get("sha256") != allow_sha or run.get("allow_a_sha256") != allow_sha:
        P("계수기 머리의 실행용 표 ≠ B1_RECORD_A 의 결과 표 (C4A_ALLOW_RUN · sha)")
    if head.get("plugin", {}).get("sha256") != boot["files"]["tests/c4a_callcount.py"]["sha256"]:
        P("계수기 머리의 계수기 sha ≠ BOOTSTRAP_A (b0 봉인)")
    # ── 계수기 전체
    if calls.get("ok") is not True:
        P(f"계수기 ok = {calls.get('ok')}")
    for k in ("problems", "not_run", "alias_audit", "pre_configure_blocks"):
        if calls.get(k):
            P(f"계수기 {k} 가 비어 있지 않다: {str(calls.get(k))[:200]}")
    if calls.get("stopped") is not None:
        P(f"계수기 stopped = {calls.get('stopped')}")
    if calls.get("collect", {}).get("errors") or calls.get("collect", {}).get("skips"):
        P(f"수집 오류 · 건너뜀: {str(calls.get('collect'))[:200]}")
    lines = [ln for ln in inp["out_txt"].splitlines() if ln.strip()]
    want_sum = f"{n_tg_want} failed, {n_sc_want} passed"
    m = re.fullmatch(r"=+ (.+?) in [0-9.]+s(?: \([0-9:]+\))? =+", lines[-1] if lines else "")
    if not m or m.group(1) != want_sum:
        P(f"stdout 끝줄 {(lines[-1] if lines else '')!r} ≠ '{want_sum} in …'")
    res, order = calls.get("results", {}), calls.get("items", [])
    # ── 자체 검증
    sc_ids = []
    for pat in exp["selfcheck"]["patterns"]:
        kind = pat.get("match")
        if kind == "exact":
            want, cexp = [pat["pattern"]], pat.get("counts")
        elif kind == "param" and pat["pattern"].endswith("[*]"):
            base = pat["pattern"][:-3]
            want, cexp = list(pat.get("nodeids") or []), pat.get("counts_each")
            if not want or want != [f"{base}[{p}]" for p in (pat.get("params") or [])]:
                P(f"자체 검증 {pat['id']}: 기대표의 nodeids ≠ base + params")
            got = [n for n in order if n.startswith(base + "[")]
            if got != want:
                P(f"자체 검증 {pat['id']} {pat['pattern']}: 결과의 매개 nodeid {len(got)} 개 ≠ 기대 {len(want)} 개 (순서 포함 · 더도 덜도 없음)")
        else:
            P(f"자체 검증 {pat.get('id')}: 모르는 match {kind!r}")
            continue
        for n in want:
            r = res.get(n)
            if r is None or n not in order:
                P(f"자체 검증 {pat['id']} {n}: 결과에 없음")
                continue
            sc_ids.append(n)
            outs = {ph: (r.get(ph) or {}).get("outcome") for ph in PHASES}
            cnt, _ = bucket_counts(calls, n)
            ok = pat.get("expect") == "passed" and all(v == "passed" for v in outs.values()) and cnt == cexp
            rows.append({"nodeid": n, "kind": "selfcheck", "id": pat["id"], "match": kind, "ok": ok, "outcomes": outs, "counts": cnt})
            if not ok:
                P(f"자체 검증 {n}: {outs} · 계수 {cnt} ≠ 기대 {cexp}")
    if len(sc_ids) != n_sc_want:
        P(f"자체 검증 {len(sc_ids)} 개 ≠ 기대표 n_nodeids {n_sc_want}")
    # ── 대상
    trees = {}
    for f, b in sorted(inp["sources"].items()):
        if sha_b(b) != (boot["files"].get(f) or {}).get("sha256"):
            P(f"골격 파일 {f} 의 바이트 sha ≠ BOOTSTRAP_A (b0 봉인) — 일어난 곳을 볼 수 없다")
            continue
        trees[f] = ast.parse(b.decode("utf-8"), filename=f)
    msgs = section_messages(inp["out_txt"])
    tg_ids = []
    for e in exp["targets"]["entries"]:
        n, sk = e["nodeid"], e["skeleton"]
        tg_ids.append(n)
        r = res.get(n)
        if r is None:
            P(f"대상 {n}: 결과에 없음")
            continue
        call = r.get("call") or {}
        where = call.get("exc_where") or ""
        mw = re.fullmatch(r"(.+):(\d+):([^:]+)", where)
        wfile, wline, wname = (mw.group(1), int(mw.group(2)), mw.group(3)) if mw else ("", 0, "")
        tree = trees.get(sk["file"])
        q_at = qualname_at(tree, wline) if tree is not None else None
        rz = raise_at(tree, wline) if tree is not None else None
        got_msgs = msgs.get(n.split("::", 1)[1], [])
        cnt, attempts = bucket_counts(calls, n)
        checks = {
            "setup_teardown_passed": (r.get("setup") or {}).get("outcome") == "passed" and (r.get("teardown") or {}).get("outcome") == "passed",
            "call_failed": call.get("outcome") == "failed",
            "exc_type": call.get("exc_type") == e["exception"] == "NotImplementedError",
            "message": bool(got_msgs) and got_msgs[-1] == e["message"],
            "raised_file": wfile.endswith("/bms-balancing/" + sk["file"]),
            "raised_co_name": wname == sk["qualname"].split(".")[-1],
            "raised_qualname": q_at == sk["qualname"],
            "raised_stmt": rz is not None and rz == e["message"],
            "no_calls": attempts == 0 and all(v == 0 for f in cnt for v in cnt[f].values()) and not call.get("c4a"),
        }
        ok = all(checks.values())
        rows.append({"nodeid": n, "kind": "target", "id": e["id"], "ok": ok, "checks": checks, "exc_where": where, "qualname_at_line": q_at,
                     "message_seen": got_msgs[-1] if got_msgs else None, "message_expected": e["message"]})
        if not ok:
            P(f"대상 {n}: {[k for k, v in checks.items() if not v]}")
    # ── 집합 · 순서
    allids = sc_ids + tg_ids
    if len(order) != len(set(order)) or len(allids) != len(set(allids)):
        P("결과 items 또는 기대 nodeid 에 중복")
    if set(order) != set(allids) or len(order) != len(allids) or set(res) != set(order):
        P(f"결과 nodeid 집합 {len(order)} (results {len(res)}) ≠ 자체 검증 {len(sc_ids)} + 대상 {len(tg_ids)}")
    want_order = [n for n in inp["nodeids_a"] if n.split("::", 1)[0] in RUN_FILES]
    if order != want_order:
        P(f"결과 순서 ≠ NODEIDS_A 를 두 파일로 거른 순서 ({len(want_order)})")
    if order[:len(sc_ids)] != [n for n in order if n in set(sc_ids)]:
        P("자체 검증이 먼저가 아니다")
    return probs, rows


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    out = HERE / "judge_try2.json"
    if out.exists():
        print(f"이미 있음 — 하지 않는다: {out.name}", file=sys.stderr)
        return 2
    inp = load_inputs()
    probs, rows = judge(inp)
    sc = [x for x in rows if x["kind"] == "selfcheck"]
    tg = [x for x in rows if x["kind"] == "target"]
    rep = {"kind": "C4A_B2_JUDGE", "try": 2, "basis": "요청서 v4 §7 b2 · EXPECT_A.json (규칙 그대로) · 1 차 판정 도구 결함의 정정",
           "ok": not probs, "problems": probs,
           "selfcheck": {"n": len(sc), "ok": sum(1 for x in sc if x["ok"]), "exact": sum(1 for x in sc if x["match"] == "exact"),
                         "param": sum(1 for x in sc if x["match"] == "param")},
           "targets": {"n": len(tg), "ok": sum(1 for x in tg if x["ok"]),
                       "by_file": {f: sum(1 for x, e in zip(tg, inp["exp"]["targets"]["entries"]) if e["skeleton"]["file"] == f)
                                   for f in sorted(inp["sources"])}},
           "inputs_sha256": inp["shas"], "sources_sha256": {f: sha_b(b) for f, b in sorted(inp["sources"].items())},
           "try1": {"tool": "judge_b2_try1.py", "record": "judge_try1_fnmatch_bug.json"},
           "tool_sha256": sha_b(Path(__file__).read_bytes()), "rows": rows}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({k: rep[k] for k in ("ok", "selfcheck", "targets")}, ensure_ascii=False), "· 문제", len(probs))
    for p in probs[:20]:
        print(" -", p)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
