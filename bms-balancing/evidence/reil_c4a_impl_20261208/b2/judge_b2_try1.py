"""C4-A b2 (RED) 판정 — 요청서 v4 §7 b2 의 판정을 따로 · 기대표 `b0/EXPECT_A.json` 과 계수기 기록 `b2/calls/CALLS_RED_A.json` · b2 stdout 을 대조한다.

- 자체 검증 (42): setup · call · teardown 모두 passed · 계수 (reserved · blocked · unfinished · K1–K7) = 기대표.
- 대상 (91): call 이 failed · 예외 형 정확히 NotImplementedError · 일어난 frame 의 파일 = 골격 파일 · 이름 = qualname 의 끝 ·
  메시지 (stdout 의 그 실패 단락의 `E … NotImplementedError: <msg>`) = 기대 메시지 · 실제 호출 0 (버킷 없음 또는 모든 K 의 attempts 0) · setup · teardown passed.
- 전체: 계수기 ok · 문제 0 · 멈춤 없음 · 별칭 감사 0 · 결과 nodeid 집합 = 자체 검증 + 대상 · 자체 검증이 먼저.
기록은 이 파일 옆 judge.json (x 모드). usage: /usr/bin/python3.11 -I -B judge_b2.py
"""
import fnmatch
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = HERE.parents[2]
EXP = json.loads((B / "evidence/reil_c4a_impl_20261208/b0/EXPECT_A.json").read_text(encoding="utf-8"))
CALLS = json.loads((HERE / "calls/CALLS_RED_A.json").read_text(encoding="utf-8"))
OUT_TXT = (HERE / "stdout.log").read_text(encoding="utf-8")
KS = [f"K{i}" for i in range(1, 8)]
TARGET_FILE = "tests/test_reil_c4a.py"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def section_messages(text):
    """실패 단락 머리 `____ <이름> ____` → 그 단락의 마지막 `E … NotImplementedError: <msg>` 줄."""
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


def bucket_counts(nodeid):
    b = CALLS["buckets"].get(nodeid)
    z = {f: {k: 0 for k in KS} for f in ("reserved", "blocked", "unfinished")}
    attempts = 0
    if b:
        for k in KS:
            kk = b["kinds"].get(k, {})
            for f in z:
                z[f][k] = kk.get(f, 0)
            attempts += kk.get("attempts", 0)
    return z, attempts


def main():
    probs, rows = [], []
    res = CALLS["results"]
    order = CALLS["items"]
    for k in ("ok",):
        if CALLS.get(k) is not True:
            probs.append(f"계수기 {k} = {CALLS.get(k)}")
    for k in ("problems", "not_run", "alias_audit", "pre_configure_blocks"):
        if CALLS.get(k):
            probs.append(f"계수기 {k} 가 비어 있지 않다: {str(CALLS.get(k))[:200]}")
    if CALLS.get("stopped") is not None:
        probs.append(f"계수기 stopped = {CALLS.get('stopped')}")
    msgs = section_messages(OUT_TXT)
    # 자체 검증
    sc_ids = []
    for pat in EXP["selfcheck"]["patterns"]:
        hit = [n for n in order if (n == pat["pattern"] if pat["match"] == "exact" else fnmatch.fnmatchcase(n, pat["pattern"]))]
        if not hit:
            probs.append(f"자체 검증 {pat['id']} {pat['pattern']}: 결과에 없음")
        for n in hit:
            sc_ids.append(n)
            r = res[n]
            outs = {ph: r[ph]["outcome"] for ph in ("setup", "call", "teardown")}
            cnt, _ = bucket_counts(n)
            ok = all(v == "passed" for v in outs.values()) and pat["expect"] == "passed" and all(cnt[f] == pat["counts"][f] for f in cnt)
            rows.append({"nodeid": n, "kind": "selfcheck", "id": pat["id"], "ok": ok, "outcomes": outs, "counts": cnt})
            if not ok:
                probs.append(f"자체 검증 {n}: {outs} · 계수 {cnt} ≠ 기대 {pat['counts']}")
    # 대상
    tg_ids = []
    for e in EXP["targets"]["entries"]:
        n = e["nodeid"]
        tg_ids.append(n)
        r = res.get(n)
        if r is None:
            probs.append(f"대상 {n}: 결과에 없음")
            continue
        name = n.split("::", 1)[1]
        got_msgs = msgs.get(name, [])
        where = r["call"]["exc_where"] or ""
        wpath, _, wname = where.rpartition(":")
        wfile = wpath.rsplit(":", 1)[0]
        cnt, attempts = bucket_counts(n)
        checks = {
            "setup_teardown_passed": r["setup"]["outcome"] == "passed" and r["teardown"]["outcome"] == "passed",
            "call_failed": r["call"]["outcome"] == "failed",
            "exc_type": r["call"]["exc_type"] == e["exception"] == "NotImplementedError",
            "raised_file": wfile.endswith("bms-balancing/" + e["skeleton"]["file"]),
            "raised_name": wname == e["skeleton"]["qualname"].split(".")[-1],
            "message": bool(got_msgs) and got_msgs[-1] == e["message"],
            "no_calls": attempts == 0 and all(v == 0 for f in cnt for v in cnt[f].values()) and not r["call"]["c4a"],
        }
        ok = all(checks.values())
        rows.append({"nodeid": n, "kind": "target", "id": e["id"], "ok": ok, "checks": checks, "exc_where": where,
                     "message_seen": got_msgs[-1] if got_msgs else None, "message_expected": e["message"]})
        if not ok:
            probs.append(f"대상 {n}: {[k for k, v in checks.items() if not v]}")
    if set(order) != set(sc_ids) | set(tg_ids) or len(order) != len(sc_ids) + len(tg_ids):
        probs.append(f"결과 nodeid 집합 {len(order)} ≠ 자체 검증 {len(sc_ids)} + 대상 {len(tg_ids)}")
    if order[:len(sc_ids)] != [n for n in order if n in set(sc_ids)]:
        probs.append("자체 검증이 먼저가 아니다")
    rep = {"kind": "C4A_B2_JUDGE", "basis": "요청서 v4 §7 b2 · EXPECT_A.json", "ok": not probs, "problems": probs,
           "selfcheck": {"n": len(sc_ids), "ok": sum(1 for x in rows if x["kind"] == "selfcheck" and x["ok"])},
           "targets": {"n": len(tg_ids), "ok": sum(1 for x in rows if x["kind"] == "target" and x["ok"])},
           "inputs": {"expect_sha256": sha(B / "evidence/reil_c4a_impl_20261208/b0/EXPECT_A.json"), "calls_sha256": sha(HERE / "calls/CALLS_RED_A.json"),
                      "stdout_sha256": sha(HERE / "stdout.log")},
           "tool_sha256": sha(__file__), "rows": rows}
    with open(HERE / "judge.json", "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({k: rep[k] for k in ("ok", "selfcheck", "targets")}, ensure_ascii=False), "· 문제", len(probs))
    for p in probs[:20]:
        print(" -", p)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
