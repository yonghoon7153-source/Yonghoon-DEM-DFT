"""C4-A d ② — 끝 기록 `END_RECORD_A.json` (요청서 v4 §7 d): 세 실행 (b1 수집 · b2 RED · c GREEN) 의 기록 · 계수기 산출 · 확인 기록 · 판정과
sha 사슬 대조 (BOOTSTRAP_A 의 ⑤ · ⑦ = B1_RECORD_A 의 입력 sha · B1_RECORD_A 의 결과 sha = b2 · c 의 인자 sha = CALLS_RED_A · CALLS_GREEN_A 머리의 값 —
어긋나면 실행 유효성 false) · 구현 결과 봉인 (SOURCES_A · FRAME) 과 구현 확정 (IMPL_FINAL) 의 대조. 기록만 읽는다 · 이 파일 옆에 x 모드로 쓴다.
usage: /usr/bin/python3.11 -I -B end_record.py
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE.parent
B = EV.parents[1]                                           # bms-balancing


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def j(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    out = HERE / "END_RECORD_A.json"
    if out.exists():
        print("이미 있음 — 하지 않는다", file=sys.stderr)
        return 2
    boot, b1 = j(EV / "b0/BOOTSTRAP_A.json"), j(EV / "b1/calls/B1_RECORD_A.json")
    red, green = j(EV / "b2/calls/CALLS_RED_A.json"), j(EV / "c/calls/CALLS_GREEN_A.json")
    runs = {"b1": j(EV / "b1/run.json"), "b2": j(EV / "b2/run.json"), "c": j(EV / "c/run.json")}
    allow_sha = sha(EV / "b1/calls/ALLOW_A.json")
    chain = {"bootstrap_⑤_table": boot["allow_table_sha256"], "bootstrap_⑦_collect": boot["allow_collect_sha256"],
             "b1_input_table": b1["inputs"]["table"]["sha256"], "b1_input_collect": b1["inputs"]["allow_collect"]["sha256"],
             "b1_result_table": b1["result_table"]["sha256"], "allow_a_file": allow_sha,
             "b2_arg": runs["b2"]["allow_a_sha256"], "c_arg": runs["c"]["allow_a_sha256"],
             "calls_red_head": red["head"]["allow"]["sha256"], "calls_green_head": green["head"]["allow"]["sha256"]}
    probs = []
    if not (chain["bootstrap_⑤_table"] == chain["b1_input_table"] and chain["bootstrap_⑦_collect"] == chain["b1_input_collect"]):
        probs.append("BOOTSTRAP_A ⑤ · ⑦ ≠ B1_RECORD_A 의 입력 sha")
    if len({chain[k] for k in ("b1_result_table", "allow_a_file", "b2_arg", "c_arg", "calls_red_head", "calls_green_head")}) != 1:
        probs.append("B1 결과 sha · 표 파일 · b2 · c 인자 · CALLS_RED · CALLS_GREEN 머리가 같지 않다")
    stages = {"b1": ("COLLECT", None), "b2": ("RED", red), "c": ("GREEN", green)}
    judges = {"b2": j(EV / "b2/judge_try2.json"), "c": j(EV / "c/judge.json")}
    for k in ("b2", "c"):
        if judges[k].get("ok") is not True:
            probs.append(f"{k} 판정이 ok 가 아니다")
    if red["head"]["stage"] != "RED" or red.get("ok") is not True or green["head"]["stage"] != "GREEN" or green.get("ok") is not True:
        probs.append("계수기 산출의 stage · ok 가 RED ok · GREEN ok 가 아니다")
    if b1.get("ok") is not True:
        probs.append("B1_RECORD_A ok 가 아니다")
    gates = {}
    for g in ("pre_b1", "pre_b2", "pre_c", "post_d"):
        d = j(EV / f"gates/{g}.json")
        gates[g] = {"path": f"gates/{g}.json", "sha256": sha(EV / f"gates/{g}.json"), "ok": d.get("ok"), "started_utc": d.get("started_utc"),
                    "boot_utc": (d.get("observed") or {}).get("boot_utc")}
        if d.get("ok") is not True:
            probs.append(f"RES-IF1 확인 {g} 가 ok 가 아니다")
    final = j(EV / "c/IMPL_FINAL.json")
    seal = j(HERE / "run.json")
    lists = {}
    for name in ("SOURCES_A.json", "SOURCES_A_FRAME.json"):
        doc = j(HERE / "sources" / name)
        lists[name] = {"sha256": sha(HERE / "sources" / name), "bytes": (HERE / "sources" / name).stat().st_size, "files": doc["files"]}
        for rel, ent in doc["files"].items():
            if rel in final["files"] and final["files"][rel]["sha256"] != ent["sha256"]:
                probs.append(f"봉인 목록 {name} 의 {rel} sha ≠ IMPL_FINAL (GREEN 이 시험한 바이트)")
            if sha(B / rel) != ent["sha256"]:
                probs.append(f"봉인 목록 {name} 의 {rel} sha ≠ 지금 바이트")
    impl_in_lists = {rel for lst in lists.values() for rel in lst["files"]}
    missing = sorted(set(final["files"]) - impl_in_lists)
    if missing:
        probs.append(f"구현 파일 중 봉인 목록에 없는 것: {missing}")
    if seal.get("rc") != 0:
        probs.append("seal-sources-a rc 가 0 이 아니다")
    rec = {"kind": "C4A_END_RECORD", "basis": "요청서 v4 §7 d", "validity": {"valid": not probs, "reasons": probs}, "sha_chain": chain,
           "runs": {k: {"path": f"{k}/run.json", "sha256": sha(EV / f"{k}/run.json"), "rc": r.get("rc"), "elapsed_s": r.get("elapsed_s"),
                        "start_utc": r.get("start_utc"), "timed_out": r.get("timed_out"), "stage": stages[k][0]} for k, r in runs.items()},
           "counter_outputs": {"b1": {"B1_RECORD_A.json": sha(EV / "b1/calls/B1_RECORD_A.json"), "NODEIDS_A.txt": sha(EV / "b1/calls/NODEIDS_A.txt"),
                                      "ALLOW_A.json": allow_sha, "CALLS_COLLECT_A.json": sha(EV / "b1/calls/CALLS_COLLECT_A.json")},
                               "b2": {"CALLS_RED_A.json": sha(EV / "b2/calls/CALLS_RED_A.json")},
                               "c": {"CALLS_GREEN_A.json": sha(EV / "c/calls/CALLS_GREEN_A.json")}},
           "judges": {"b2": {"path": "b2/judge_try2.json", "sha256": sha(EV / "b2/judge_try2.json"), "ok": judges["b2"]["ok"],
                             "note": "1 차 (judge_try1_fnmatch_bug.json) 는 판정 도구 결함 — 원장 §156"},
                      "c": {"path": "c/judge.json", "sha256": sha(EV / "c/judge.json"), "ok": judges["c"]["ok"]},
                      "mutation": {"b2": sha(EV / "b2/mutation_judge_try2.json"), "c": sha(EV / "c/mutation_judge_c.json")}},
           "gates": gates, "impl_final": {"path": "c/IMPL_FINAL.json", "sha256": sha(EV / "c/IMPL_FINAL.json"), "commit": final["commit"]},
           "sealed_lists": lists, "seal_run": {"path": "d/run.json", "sha256": sha(HERE / "run.json"), "rc": seal.get("rc")},
           "tool_sha256": sha(__file__)}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    print(json.dumps({"valid": rec["validity"]["valid"], "reasons": probs, "SOURCES_A": lists["SOURCES_A.json"]["sha256"],
                      "FRAME": lists["SOURCES_A_FRAME.json"]["sha256"]}, ensure_ascii=False))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main())
