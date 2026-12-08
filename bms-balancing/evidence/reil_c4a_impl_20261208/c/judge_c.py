"""C4-A c (GREEN) 판정 — 요청서 v4 §7 c 의 판정을 따로: 계수기 기록 `c/calls/CALLS_GREEN_A.json` · c stdout · run.json 을
b1 의 NODEIDS_A · 실행용 표 ALLOW_A · B1_RECORD_A · b0 의 BOOTSTRAP_A · 기대표 EXPECT_A 와 대조한다. GREEN 은 다시 돌리지 않는다 — 기록만 읽는다.

- 입력 묶음: EXPECT_A sha = BOOTSTRAP_A · stdout · CALLS sha = run.json · sha 사슬 (BOOTSTRAP_A ⑤ · ⑦ = B1_RECORD_A 입력 sha · B1 결과 sha = c 의 인자 sha =
  CALLS_GREEN_A 머리의 값 = run.json · CALLS_RED_A 머리의 값 — v4 §7 d).
- 실행: rc 0 · 시간 초과 · 정리 없음. 계수기 머리: stage GREEN · mode run · exitstatus 0 · 실행용 표 kind C4A_ALLOW_RUN · 계수기 sha = BOOTSTRAP_A.
- 계수기 전체: ok · 문제 · not_run · 별칭 감사 · configure 전 차단 0 · 멈춤 없음 · 수집 오류 0 · 수집 건너뜀 = B1 의 허용 건너뜀 (runner 모듈) 만.
- nodeid: 결과 items = NODEIDS_A (352 · 같은 순서) · 모든 nodeid 의 setup · call · teardown passed (건너뜀 · 실패 0 — v4 c "건너뜀은 runner 모듈만") ·
  단계마다 계수기 사유 0.
- 계수: 버킷마다 K 별 차단 0 · 예약 ≤ ALLOW_A 상한 (nodeid 행 · collect · session) · 자체 검증 nodeid 의 계수 = 기대표 (b2 와 같은 규칙 —
  EXPECT_A rules "c (GREEN)": 같음). 미종료는 계수기의 세션 끝 대조 (ok) 에 맡기고 값만 기록한다.
- stdout 끝줄 = `<N> passed, <건너뜀 수> skipped in …` · 회귀 시험의 기록 (`fix_outcome/c4a_green.nsga2_synthetic_outcome.json`) 하나.
판정 본체 judge() 는 입력만 보는 순수 함수다. 기록은 이 파일 옆 judge.json (x 모드). usage: /usr/bin/python3.11 -I -B judge_c.py
"""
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
FIX_FILE = "c4a_green.nsga2_synthetic_outcome.json"


def sha_b(b):
    return hashlib.sha256(b).hexdigest()


def load_inputs(stage_dir=HERE, calls_name="CALLS_GREEN_A.json"):
    raw = {"EXPECT_A.json": (EV / "b0/EXPECT_A.json").read_bytes(), "BOOTSTRAP_A.json": (EV / "b0/BOOTSTRAP_A.json").read_bytes(),
           "B1_RECORD_A.json": (EV / "b1/calls/B1_RECORD_A.json").read_bytes(), "NODEIDS_A.txt": (EV / "b1/calls/NODEIDS_A.txt").read_bytes(),
           "ALLOW_A.json": (EV / "b1/calls/ALLOW_A.json").read_bytes(), "CALLS_RED_A.json": (EV / "b2/calls/CALLS_RED_A.json").read_bytes(),
           "CALLS": (Path(stage_dir) / "calls" / calls_name).read_bytes(), "stdout.log": (Path(stage_dir) / "stdout.log").read_bytes(),
           "run.json": (Path(stage_dir) / "run.json").read_bytes()}
    return {"exp": json.loads(raw["EXPECT_A.json"]), "boot": json.loads(raw["BOOTSTRAP_A.json"]), "b1": json.loads(raw["B1_RECORD_A.json"]),
            "nodeids_a": raw["NODEIDS_A.txt"].decode("utf-8").splitlines(), "allow": json.loads(raw["ALLOW_A.json"]),
            "red": json.loads(raw["CALLS_RED_A.json"]), "calls": json.loads(raw["CALLS"]), "out_txt": raw["stdout.log"].decode("utf-8"),
            "run": json.loads(raw["run.json"]), "calls_name": calls_name, "shas": {k: sha_b(v) for k, v in raw.items()}}


def bucket_counts(calls, nodeid):
    b = calls.get("buckets", {}).get(nodeid)
    z = {f: {k: 0 for k in KS} for f in FIELDS}
    if b:
        for k in KS:
            kk = b.get("kinds", {}).get(k, {})
            for f in FIELDS:
                z[f][k] = kk.get(f, 0)
    return z


def judge(inp):
    exp, boot, b1, allow, calls, run, red, sh = (inp["exp"], inp["boot"], inp["b1"], inp["allow"], inp["calls"], inp["run"], inp["red"],
                                                 inp["shas"])
    probs = []
    P = probs.append
    ids = inp["nodeids_a"]
    # ── 입력 묶음 · sha 사슬 (v4 §7 d)
    if sh["EXPECT_A.json"] != boot.get("expect_sha256"):
        P("EXPECT_A.json sha ≠ BOOTSTRAP_A.expect_sha256")
    if sh["stdout.log"] != run.get("stdout_sha256"):
        P("stdout.log sha ≠ run.json stdout_sha256")
    produced = {x.get("path"): x.get("sha256") for x in run.get("produced", [])}
    if produced.get(inp["calls_name"]) != sh["CALLS"]:
        P(f"{inp['calls_name']} sha ≠ run.json produced")
    ins = b1.get("inputs", {})
    chain = {"bootstrap_⑤_table": boot.get("allow_table_sha256"), "bootstrap_⑦_collect": boot.get("allow_collect_sha256"),
             "b1_input_table": (ins.get("table") or {}).get("sha256"), "b1_input_collect": (ins.get("allow_collect") or {}).get("sha256"),
             "b1_result": (b1.get("result_table") or {}).get("sha256"), "allow_file": sh["ALLOW_A.json"], "run_arg": run.get("allow_a_sha256"),
             "calls_head": (calls.get("head", {}).get("allow") or {}).get("sha256"), "red_head": (red.get("head", {}).get("allow") or {}).get("sha256")}
    if not (chain["bootstrap_⑤_table"] == chain["b1_input_table"] and chain["bootstrap_⑦_collect"] == chain["b1_input_collect"]):
        P(f"sha 사슬: BOOTSTRAP_A ⑤ · ⑦ ≠ B1_RECORD_A 입력 sha ({chain})")
    if len({chain[k] for k in ("b1_result", "allow_file", "run_arg", "calls_head", "red_head")}) != 1 or chain["b1_result"] is None:
        P(f"sha 사슬: B1 결과 sha · 표 파일 · c 인자 · CALLS 머리 · CALLS_RED 머리가 같지 않다 ({chain})")
    # ── 실행 · 머리
    if run.get("rc") != 0 or run.get("timed_out") is not False or run.get("kill"):
        P(f"run.json rc {run.get('rc')} · timed_out {run.get('timed_out')} · kill {run.get('kill')} (기대 0 · False · 없음)")
    head = calls.get("head", {})
    if head.get("stage") != "GREEN" or head.get("mode") != "run" or head.get("exitstatus") != 0:
        P(f"계수기 머리 stage {head.get('stage')} · mode {head.get('mode')} · exitstatus {head.get('exitstatus')} (기대 GREEN · run · 0)")
    if (head.get("allow") or {}).get("kind") != "C4A_ALLOW_RUN":
        P("계수기 머리의 실행용 표 kind ≠ C4A_ALLOW_RUN")
    if (head.get("plugin") or {}).get("sha256") != boot["files"]["tests/c4a_callcount.py"]["sha256"]:
        P("계수기 머리의 계수기 sha ≠ BOOTSTRAP_A (b0 봉인)")
    # ── 계수기 전체
    if calls.get("ok") is not True:
        P(f"계수기 ok = {calls.get('ok')}")
    for k in ("problems", "not_run", "alias_audit", "pre_configure_blocks"):
        if calls.get(k):
            P(f"계수기 {k} 가 비어 있지 않다: {str(calls.get(k))[:300]}")
    if calls.get("stopped") is not None:
        P(f"계수기 stopped = {calls.get('stopped')}")
    col = calls.get("collect", {})
    if col.get("errors"):
        P(f"수집 오류: {str(col.get('errors'))[:300]}")
    skips, allowed = list(col.get("skips") or []), list(b1.get("allowed_skips") or [])
    skip_names = [s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, sort_keys=True) for s in skips]
    if len(skips) != len(b1.get("skipped") or []) or not all(any(a in s for a in allowed) for s in skip_names):
        P(f"수집 건너뜀 {skip_names} ≠ B1 의 허용 건너뜀 {allowed} (runner 모듈만)")
    # ── nodeid
    res, order = calls.get("results", {}), calls.get("items", [])
    if order != ids:
        P(f"결과 items ({len(order)}) ≠ NODEIDS_A ({len(ids)}) — 같은 집합 · 같은 순서가 아니다")
    if set(res) != set(order):
        P(f"results 키 ({len(res)}) ≠ items ({len(order)})")
    bad = []
    for n in order:
        r = res.get(n) or {}
        outs = {ph: (r.get(ph) or {}).get("outcome") for ph in PHASES}
        reasons = {ph: (r.get(ph) or {}).get("c4a") for ph in PHASES if (r.get(ph) or {}).get("c4a")}
        if any(v != "passed" for v in outs.values()) or reasons:
            bad.append({"nodeid": n, "outcomes": outs, "c4a": reasons, "exc": {ph: (r.get(ph) or {}).get("exc_type") for ph in PHASES}})
    for x in bad[:20]:
        P(f"nodeid {x['nodeid']}: {x['outcomes']} · 계수기 사유 {x['c4a']} · 예외 {x['exc']}")
    if len(bad) > 20:
        P(f"… 그 밖 {len(bad) - 20} 개 nodeid 가 passed 가 아니다")
    # ── 계수 (차단 0 · 예약 ≤ 상한 · 자체 검증 = 기대표)
    over = []
    for bn, b in sorted(calls.get("buckets", {}).items()):
        lim = (allow.get("allow", {}).get(bn) or {}).get("limits") if bn in allow.get("allow", {}) else allow.get("buckets", {}).get(bn)
        if lim is None:
            over.append(f"버킷 {bn}: 실행용 표에 없는 버킷")
            continue
        for k in KS:
            kk = (b.get("kinds") or {}).get(k, {})
            if kk.get("blocked", 0) != 0:
                over.append(f"버킷 {bn} {k}: 차단 {kk.get('blocked')}")
            if kk.get("reserved", 0) > lim.get(k, 0):
                over.append(f"버킷 {bn} {k}: 예약 {kk.get('reserved')} > 상한 {lim.get(k, 0)}")
    for x in over[:20]:
        P(x)
    sc_rows = []
    for pat in exp["selfcheck"]["patterns"]:
        want = [pat["pattern"]] if pat.get("match") == "exact" else list(pat.get("nodeids") or [])
        cexp = pat.get("counts") if pat.get("match") == "exact" else pat.get("counts_each")
        for n in want:
            cnt = bucket_counts(calls, n)
            ok = n in res and cnt == cexp
            sc_rows.append({"nodeid": n, "ok": ok, "counts": cnt})
            if not ok:
                P(f"자체 검증 {n}: 계수 {cnt} ≠ 기대 {cexp}")
    if len(sc_rows) != exp["selfcheck"]["n_nodeids"]:
        P(f"자체 검증 {len(sc_rows)} 개 ≠ 기대표 n_nodeids {exp['selfcheck']['n_nodeids']}")
    # ── stdout 끝줄 · 회귀 기록
    lines = [ln for ln in inp["out_txt"].splitlines() if ln.strip()]
    want_sum = f"{len(ids)} passed, {len(b1.get('skipped') or [])} skipped"
    m = re.fullmatch(r"=+ (.+?) in [0-9.]+s(?: \([0-9:]+\))? =+", lines[-1] if lines else "")
    if not m or m.group(1) != want_sum:
        P(f"stdout 끝줄 {(lines[-1] if lines else '')!r} ≠ '{want_sum} in …'")
    fix = [x.get("path") for x in run.get("fix_outcome", [])]
    if fix != [FIX_FILE]:
        P(f"회귀 기록 fix_outcome = {fix} (기대 [{FIX_FILE}])")
    unfinished = {bn: {k: (b.get("kinds") or {}).get(k, {}).get("unfinished", 0) for k in KS if (b.get("kinds") or {}).get(k, {}).get("unfinished")}
                  for bn, b in calls.get("buckets", {}).items()}
    summary = {"n_nodeids": len(order), "n_passed_all_phases": len(order) - len(bad), "n_bad": len(bad), "n_buckets": len(calls.get("buckets", {})),
               "selfcheck_ok": sum(1 for x in sc_rows if x["ok"]), "unfinished_recorded": {k: v for k, v in unfinished.items() if v},
               "sha_chain": chain, "skips": skip_names}
    return probs, summary


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    out = HERE / "judge.json"
    if out.exists():
        print(f"이미 있음 — 하지 않는다: {out.name}", file=sys.stderr)
        return 2
    inp = load_inputs()
    probs, summary = judge(inp)
    rep = {"kind": "C4A_C_JUDGE", "basis": "요청서 v4 §7 c · d (sha 사슬) · EXPECT_A.json", "ok": not probs, "problems": probs, "summary": summary,
           "inputs_sha256": inp["shas"], "tool_sha256": sha_b(Path(__file__).read_bytes())}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"ok": rep["ok"], "n_problems": len(probs), **{k: summary[k] for k in ("n_nodeids", "n_passed_all_phases", "selfcheck_ok")}},
                     ensure_ascii=False))
    for p in probs[:25]:
        print(" -", p)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
