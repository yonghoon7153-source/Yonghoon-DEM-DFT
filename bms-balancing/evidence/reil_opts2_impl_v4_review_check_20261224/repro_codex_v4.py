"""REIL-COBYQA-OPTS-IMPL-v4 에 대한 Codex 의 지적과 반례 11 개를 우리 판정 모형으로 다시 해 본 것. 구현이 아니다.

저장소에 커밋된 도구 (bms-balancing/evidence/reil_opts2_impl_request_v4_20261224) 만 불러 쓴다. 저장소의 자리는 이 파일에서 셋 위의 폴더이고, 환경 변수 REPO 로 바꿀 수 있다.
생산 코드 · 시험 · 옛 판정기 초안은 글로만 읽는다 (import 0 · 실행 0). 파일을 쓰지 않는다. 고친 모형은 글을 읽어 기억 장치 안에서만 바꾼다.

usage: /usr/bin/python3 -I -B repro_codex_v4.py [절 …]      없으면 0–12 를 차례로 (절 하나가 1 분 안팎)
  0 불러 쓴 도구의 해시 · 바탕 기록            1 반례를 모형에 넣기 (CJ-B2 · CM-B1 – CM-B5)      2 정상 기록이 생산 코드의 관계를 지키는가 (CM-B2 d · CM-B5)
  3 늦게 읽힌 시작 통지 (CM-IF1)                  4 C5 의 표지 (CM-B6) · 시간 추정 (CM-N1)          5 인용한 줄이 그 자리에 있는가
  6 검사 시험 — 판정만 고침 (반례 · 정상 · 거부)    7 같은 것 (무작위)                                8 같은 것 (사실 짝)
  9 검사 시험 — 생성기까지 고침 (정상 · 반례 · 거부)   10 같은 것 (무작위 · 늦은 통지)                11 같은 것 (사실 짝)
  12 반례 11 개를 '무엇이 어긋나는가' 로 나눔"""
import gc
import hashlib
import importlib.util
import json
import os
import random
import re
import sys
import time
import types
from collections import Counter
from pathlib import Path

NAME = "bms-balancing/evidence/reil_opts2_impl_request_v4_20261224"
REPO = Path(os.environ.get("REPO") or Path(__file__).resolve().parents[3])
TOOLS = REPO / NAME
SRC = (TOOLS / "judge_model_v4.py").read_text(encoding="utf-8")
GEN_MARK = "# ================================================================ 4. "
N_RANDOM = 60


# ================================================================ 모형을 부르는 법
def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def edited(text, edits):
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    return text


def module(text, name="judge_model_v4"):
    m = types.ModuleType(name)
    m.__file__ = str(TOOLS / "judge_model_v4.py")
    exec(compile(text, name, "exec"), m.__dict__)
    return m


def judge_with(*edits):
    """모형의 판정 쪽 (1–3 절) 만 고친 판정 함수 — 기록을 짓는 쪽은 건드리지 않는다."""
    return module(edited(SRC.split(GEN_MARK)[0], edits), "judge_only").judge


def facts_on(model):
    """그 모형의 기록을 쓰는 facts_v4 (사실 짝)."""
    sys.modules["judge_model_v4"] = model
    sys.modules.pop("field_table_v4", None)
    return load("facts_v4")


J = load("judge_model_v4")
F = facts_on(J)


def every(rec, pin=J.PIN_SMALL, judge=J.judge):
    """거짓이 되는 확인을 모두 — 첫 거짓을 건너뛰며 끝까지 다시 판정한다."""
    out = []
    for item in J.READS:
        skip = set()
        while True:
            ok, n, name, where, _ = judge(rec, pin, frozenset(skip), items=(item,))[item]
            if ok:
                break
            out.append(f"{item} {n} {name}" + (f" ({where})" if where else ""))
            if name == "unreadable":
                break
            skip.add((item, n, name, where))
    return out


def first(got):
    return " · ".join(f"{k} {v[1]} {v[2]}" + (f" ({v[3]})" if v[3] else "") for k, v in got.items() if not v[0]) or "두 항목 모두 참"


def rehashed(rec, base):
    """바뀐 파일의 대체 해시 · STORE_A 게시의 두 사본 · 끝 기록의 해시까지 새로 맞춘다 (검토문이 적은 차례 — 실제 파일로 만들 때와 같다)."""
    names = [n for n in J.RECORDED if not J.eq(rec[n[:-5]], base[n[:-5]])]
    for n in names:
        v = J.HASHES[n] + "′"
        rec["mat"]["rec_sha"][n] = rec["END_RECORD"]["records_before_end"]["files"][n] = rec["RUN_A"]["record"]["files"][n] = v
        if n == "STORE_A.json":
            rec["mat"]["store_bytes"] += 1
            for f in ("END_RECORD", "RUN_A"):
                rec[f]["store_publish"].update(sha256=v, bytes=rec[f]["store_publish"]["bytes"] + 1)
    if not J.eq(rec["END_RECORD"], base["END_RECORD"]):
        v = J.HASHES["END_RECORD.json"] + "′"
        rec["mat"]["rec_sha"]["END_RECORD.json"] = rec["RUN_A"]["record"]["files"]["END_RECORD.json"] = v
        names.append("END_RECORD.json")
    return names


def cells(base, rec):
    return F.diff({k: v for k, v in base.items() if k != "mat"}, {k: v for k, v in rec.items() if k != "mat"})


# ================================================================ 반례 — (이름, 지적, 바탕을 짓는 함수, 바꾸는 함수). 바탕은 모형 m 의 것
def rules_of(rec, k):
    """그 wave 의 규칙 기록 두 사본 (RULE_A.rules · RULE_A.waves[].stop_rule)."""
    return rec["RULE_A"]["rules"][k], rec["RULE_A"]["waves"][k]["stop_rule"]


def event_appended(rec):
    rec["SUPERVISOR_A"][-1]["structural"].append(dict(J.RULE_EVENT))


def partial_replaced(rec, tid=1030):
    """둘째 부분 기록 (작업 1030) 의 자리에 규칙 사건을 넣고, 그 행을 '돌려받지 못함' 으로 적는다."""
    st = rec["SUPERVISOR_A"][-1]["structural"]
    i = next(i for i, e in enumerate(st) if e["task_id"] == tid)
    st[i] = dict(J.RULE_EVENT)
    J.on_row(rec, tid, lambda r: r.pop("structural_partial"))
    for ri in (rec["STORE_A"]["row_integrity"], rec["ROW_INTEGRITY_A"]):
        s = ri["units"]["rho|A0|1"]["start"]
        s.update(partials=s["partials"] - 1, not_returned=s["not_returned"] + 1)


LATE_U = "rho|A0|1"
LOWER = "unit rho|A0|1 900 s 초과 (완료 하한) — max(started + wall) 900.250 − 첫 시작 0.000 = 900.250 s (wave 3)"
SPLIT = "루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)"


def stop_retold(rec):
    old = rec["SUPERVISOR_A"][2]["global_stop"]
    assert old.startswith("unit rho|A0|1 900 s 미확인 (완료 관측 지연)")
    J.reword(old, LOWER)(rec)


def p5_split(rec):
    stop_retold(rec)
    p = rec["RULE_A"]["waves"][2]["p5_units"][LATE_U]
    p["verdict"] = "UNDETERMINED"
    p["basis"]["why"] = SPLIT


def tick_cell(k, i, j, v):
    def f(rec):
        for one in rules_of(rec, k):
            one["ticks"][i][j] = v if not callable(v) else v(one["ticks"][i][j])
    return f


def min_samples(rec):
    for one in rules_of(rec, 0):
        one["params"]["min_samples"] = 9


ZERO64, OLD_SEAL = "0" * 64, "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"


def nested_request(rec):
    for f in ("HEADER", "PRECHECK"):
        rec[f]["approval"]["approval"]["execution_request"]["sha256"] = ZERO64


def second_seal(rec):
    rec["META"]["argv"] += ["--seal-manifest-sha256", OLD_SEAL]


def second_seal_both(rec):
    second_seal(rec)
    rec["HEADER"]["argv"] += ["--seal-manifest-sha256", OLD_SEAL]


def second_seal_equals(rec):
    rec["META"]["argv"].append("--seal-manifest-sha256=" + OLD_SEAL)


def worker_four(rec):
    e = rec["SUPERVISOR_A"][0]["worker_end"]
    e["4"] = e.pop("0")


def deadline_on_a_finished_task(rec):
    rec["SUPERVISOR_A"][0]["worker_deadline"] = {"0": {"t": 26400.0, "next_task": 0}}


def somebody_elses_task(rec):
    """마감을 본 작업자 0 의 다음 작업을 작업자 1 의 것으로."""
    d = rec["SUPERVISOR_A"][-1]["worker_deadline"]
    d["0"]["next_task"] = d["1"]["next_task"] if d["0"]["next_task"] != d["1"]["next_task"] else 1029


def observation_late(m):
    return lambda: facts_of[id(m)].stop2(facts_of[id(m)].unit_late("미확인 (완료 관측 지연)"), (), (), 128, slow_unit=None)


facts_of = {id(J): F}
COUNTER = [
    ("CJ-B2 ① 뒤에 규칙 사건을 추가", "K1", lambda m: m.NORMAL["stopped"], event_appended),
    ("CJ-B2 ② 둘째 부분 기록을 규칙 사건으로 치환", "K1", lambda m: m.NORMAL["two_partials"], partial_replaced),
    ("CM-B1 감시 줄 WITHIN_900 · waves.p5_units UNDETERMINED", "K2", observation_late, p5_split),
    ("CM-B2 a 완료 0 인 tick 에 형식 오류 1", "K3", lambda m: m.NORMAL["complete"], tick_cell(1, 0, 4, 1)),
    ("CM-B2 b min_samples 8 → 9", "K3", lambda m: m.NORMAL["complete"], min_samples),
    ("CM-B2 c 마지막 tick 의 시각 900.5 → 900.625", "K3", lambda m: m.NORMAL["unit_over_900_s"], tick_cell(2, -1, 0, lambda v: v + 0.125)),
    ("CM-B3 중첩된 요청서 sha256 두 곳만 0×64", "K4", lambda m: m.NORMAL["complete"], nested_request),
    ("CM-B4 META.argv 끝에 옛 봉인 인자", "K5", lambda m: m.NORMAL["complete"], second_seal),
    ("CM-B5 ① worker_end 의 '0' → '4'", "K6", lambda m: m.NORMAL["complete"], worker_four),
    ("CM-B5 ② 끝난 작업 0 앞에서 마감을 보았다고 적음", "K6", lambda m: m.NORMAL["complete"], deadline_on_a_finished_task),
]
MORE = [                                                               # 검토문의 '확인 방법' 과 그 이웃 — 우리가 더한 변형
    ("CM-B4 HEADER.argv 에도 같이 덧붙임", "K5", lambda m: m.NORMAL["complete"], second_seal_both),
    ("CM-B4 등호형 (--seal-manifest-sha256=옛 값)", "K5", lambda m: m.NORMAL["complete"], second_seal_equals),
    ("CM-B3 HEADER.argv 의 요청서 sha256 만", "K4", lambda m: m.NORMAL["complete"], lambda r: r["HEADER"]["argv"].__setitem__(21, ZERO64)),
    ("CM-B3 META.argv 의 요청서 sha256 만", "K4", lambda m: m.NORMAL["complete"], lambda r: r["META"]["argv"].__setitem__(26, ZERO64)),
    ("CM-B3 HEADER.execution_request.sha256 만", "K4", lambda m: m.NORMAL["complete"], lambda r: r["HEADER"]["execution_request"].update(sha256=ZERO64)),
    ("CM-B3 의 이웃 — HEADER.sources.sha256 만", "K4", lambda m: m.NORMAL["complete"], lambda r: r["HEADER"]["sources"].update(sha256=ZERO64)),
]


def told(title, make, fn, pin=J.PIN_SMALL, show=6):
    base, rec = make(), make()
    start = every(base, pin)
    fn(rec)
    print(f"· {title}")
    print("    바탕의 판정:", " / ".join(start) or "두 항목 모두 참")
    by = {}
    for path, a, b in cells(base, rec):
        by.setdefault(path[0], []).append((".".join(map(str, path[1:])), a, b))
    for f, xs in by.items():
        for name, a, b in xs[:show]:
            a, b = ("(없음)" if v is F.GONE else json.dumps(v, ensure_ascii=False) for v in (a, b))
            print(f"    {f}.{name}: {a[:120]} → {b[:150]}")
        if len(xs) > show:
            print(f"    {f}: 모두 {len(xs)} 칸")
    plain = every(rec, pin)
    names = rehashed(rec, base)
    after = every(rec, pin)
    ho = rec["END_RECORD"]["handoff"]["units"]
    print("    거짓이 된 확인 — 대체 해시 그대로:", " / ".join(plain) or "없음 (받아들임)")
    print(f"    거짓이 된 확인 — 해시를 새로 맞춤 ({' · '.join(names) or '해시 목록에 드는 파일의 변경 없음'}):", " / ".join(after) or "없음 (받아들임)")
    print(f"    유효성 {rec['END_RECORD']['validity']['valid']} · 인계 {len(ho)}")
    return rec


# ================================================================ 절 0 · 1
def section_0():
    mine = {n: hashlib.sha256((TOOLS / n).read_bytes()).hexdigest() for n in ("judge_model_v4.py", "facts_v4.py", "random_runs_v4.py", "cases_v4.py")}
    print("불러 쓴 도구 —", " · ".join(f"{n} {h[:16]}…" for n, h in mine.items()))
    small = {k: J.judge(m()) for k, m in J.NORMAL.items()}
    full = {k: J.judge(m(), J.PIN) for k, m in J.FULL.items()}
    print(f"정상 {len(small)} — 두 항목 모두 참 {sum(all(v[0] for v in g.values()) for g in small.values())} · 전체 크기 {len(full)} — 참 {sum(all(v[0] for v in g.values()) for g in full.values())}")


def section_1():
    for name, _, base, fn in COUNTER + MORE:
        rec = told(name, base(J), fn)
        if name.startswith("CJ-B2 ②"):
            r = next(r for r in rec["ROWS_A"]["rows"] if r["task_id"] == 1030)
            print(f"    작업 1030 의 행: {r['state']} · 부분 기록 {'있음' if 'structural_partial' in r else '없음'} · {r['n_eval_observed']} — 시작점 · 첫 인자 · 옵션을 견줄 것이 없어진다")
        if name.startswith("CM-B1"):
            ln, w = rec["SUPERVISOR_A"][2], rec["RULE_A"]["waves"][2]
            print(f"    같은 unit {LATE_U}: 감시 줄 {ln['units'][LATE_U]['p5']} · RULE_A.units {rec['RULE_A']['units'][LATE_U]['p5']} · unit_verdicts {rec['END_RECORD']['experiment']['unit_verdicts'][LATE_U]}"
                  f" · waves.p5_units {w['p5_units'][LATE_U]['verdict']} · 사후 검사 {ln['post_checks']} · 인계에 있음 {LATE_U in rec['END_RECORD']['handoff']['units']}")
        if name.startswith("CM-B3 중첩"):
            old = J.NORMAL["complete"]()["HEADER"]["approval"]["request_sha256"]
            print("    원래 값이 남은 자리:", " · ".join(".".join(map(str, p)) for p, _ in F.where(rec, lambda v: v == old)))
    # 해악 — 숨긴 부분 기록이 틀린 시작점 · 옛 반경의 것이면
    print("· CJ-B2 ② 의 해악 — 작업 1030 의 부분 기록이 틀린 것일 때, 그대로 두면 / 규칙 사건으로 바꿔 숨기면")
    for title, wrong in WRONG_PART:
        bad = J.NORMAL["two_partials"]()
        J.on_part(bad, 1030, wrong)
        shown = every(bad)
        partial_replaced(bad)
        print(f"    {title}: {' / '.join(shown) or '없음 (받아들임)'}  /  {' / '.join(every(bad)) or '없음 (받아들임)'}")
    print("· CM-B1 의 반대 방향 · 한 조각만")
    for title, fn in (("감시 줄과 그 사본 · 사후 검사만 UNDETERMINED", other_way), ("p5_units 만 UNDETERMINED (글은 그대로)", only_p5_units), ("글만 바꿈", stop_retold)):
        rec = observation_late(J)()
        fn(rec)
        print(f"    {title}:", " / ".join(every(rec)) or "없음 (받아들임)")


WRONG_PART = (("시작점만 0.01 옮김", lambda q: q.update(x_base=[v + 0.01 for v in q["x_base"]], x_first=[v + 0.01 for v in q["x_first"]])),
              ("옵션만 옛 반경 1.0", lambda q: q.update(options_received=dict(J.OPT, initial_tr_radius="1.0"))))


def only_p5_units(rec):
    p = rec["RULE_A"]["waves"][2]["p5_units"][LATE_U]
    p["verdict"], p["basis"]["why"] = "UNDETERMINED", SPLIT


def other_way(rec):
    """감시 줄 · 두 사본 · 사후 검사 · 문제 글은 UNDETERMINED, waves.p5_units 는 WITHIN_900."""
    ln = rec["SUPERVISOR_A"][2]
    f = {"wave": 3, "check": "P5", "task_id": None, "unit": LATE_U, "value": {"item": "UNDETERMINED", **rec["RULE_A"]["waves"][2]["p5_units"][LATE_U]["basis"]}}
    ln["units"][LATE_U]["p5"] = rec["RULE_A"]["units"][LATE_U]["p5"] = rec["END_RECORD"]["experiment"]["unit_verdicts"][LATE_U] = "UNDETERMINED"
    ln["post_checks"], rec["RULE_A"]["post_checks"] = [f], [dict(f)]
    rec["OPERATION"]["waves"][2]["n_post_checks"] = rec["END_RECORD"]["experiment"]["post_checks"] = 1


# ================================================================ 절 2 — 정상 기록의 감사
RULES = (
    ("완료 = 적격 + 제외 + 형식 오류", "reil_c4a_run.py:856–863 · :885"), ("계획 = 완료 + 잔여", ":871 · :885"), ("tick 의 완료 ≤ 최종 완료", "reil_c4_monitor.py:200 · :259–260"),
    ("tick 의 시각 ≤ t_stop · 차례", "reil_c4_monitor.py:316 · :343"), ("적격 8 부터 투영 · 투영의 산술", "reil_c4a_run.py:873–876"), ("중지 종류의 차례", ":864–885"), ("min_samples = 8", ":59 · :895"),
    ("닫힌 시각 = 어느 tick 의 시각", ":805–806"), ("닫은 unit 에 까닭이 없음", ":798–807"), ("글의 now · 미완 = 마지막 tick", ":812–824"), ("중지 없이 끝남 → 마지막 tick 의 잔여 0", "reil_c4_monitor.py:315–342"),
    ("중지 없이 끝남 → 모든 unit 이 닫힘", "reil_c4a_run.py:805–830"), ("중지 없이 끝남 → worker_end 넷 · worker_deadline 빔", "reil_c4_monitor.py:169–187 · :336–339"), ("작업자 번호 0–3", ":273"),
    ("next_task = 그 작업자의 첫 미착수", ":166–171"), ("중지 없이 끝남 → 마지막 완료 ≤ t_stop", ":336–343"), ("작업자의 시각이 wave 안", ":165 · :187"),
    ("규칙 호출 수 ≤ RSS 표본 수 ≤ 그 수 + 1", ":304–316"), ("하던 작업이 있는 작업자는 worker_end 를 보내지 않음", ":181–187"), ("같은 작업자의 행이 겹치지 않음", ":166–186"),
    ("멈출 때 마지막 유효 RSS 표본이 6.5 s 안 (공백 한도 5 s + 한 바퀴)", ":281–314"),
)


def audit(rec):
    """생산 코드의 글에서 읽은 관계 가운데 이 기록이 어기는 것 → {관계의 번호: [wave]}."""
    out = {}

    def no(i, k):
        out.setdefault(i, []).append(k)
    pa = rec["STORE_A"]["phase_a"]
    for w, ln in zip(rec["RULE_A"]["waves"], rec["SUPERVISOR_A"]):
        if ln["supervise_called"] is not True:
            continue
        k, one, g, total = ln["wave"], w["stop_rule"], ln["global_stop"], ln["n_tasks"]
        ticks, par, us = one["ticks"], one["params"], list(ln["units"])
        rows = [r for u in us for r in pa[u]]
        whole, cut = [r for r in rows if r["state"] == "COMPLETED"], {str(r["worker"]) for r in rows if r["state"] == "STARTED_INTERRUPTED"}
        good = [t for t in ticks if t[-1] != "error"]
        pairs = list(zip(good, good[1:]))
        if any(t[1] != t[2] + t[3] + t[4] for t in good):
            no(0, k)
        if any(t[1] + t[6] != total for t in good):
            no(1, k)
        if any(t[1] > len(whole) for t in good) or any(a[1] > b[1] for a, b in pairs):
            no(2, k)
        if any(t[0] > ln["t_stop"] for t in good) or any(a[0] >= b[0] for a, b in pairs):
            no(3, k)
        if any((t[2] >= par["min_samples"]) != (t[5] is not None and t[7] is not None) or t[7] is not None and t[7] != t[0] + (t[6] * par["maxfev"] * t[5]) / par["n_workers"] for t in good):
            no(4, k)
        if any(t[8] != ("format" if t[4] else "cost" if t[7] is not None and t[7] > par["deadline_rel"] else t[8] if t[8] in (None, "unit") else "없음") for t in good):
            no(5, k)
        if par["min_samples"] != 8:
            no(6, k)
        if set(one["closed_at"].values()) - {t[0] for t in good}:
            no(7, k)
        if set(one["closed_units"]) & set(one["unit_reasons"]):
            no(8, k)
        if ticks and ticks[-1][-1] == "unit" and not unit_text_ok(one, pa, g):
            no(9, k)
        if g is None:
            if not good or good[-1][6] != 0:
                no(10, k)
            if set(one["closed_units"]) != set(us):
                no(11, k)
            if set(ln["worker_end"]) != set("0123") or ln["worker_deadline"] != {}:
                no(12, k)
            if max((r["t_end"] - ln["t0"] for r in whole), default=0) > ln["t_stop"]:
                no(15, k)
        if not {*ln["worker_end"], *ln["worker_deadline"], *ln["workers"]} <= set("0123"):
            no(13, k)
        for wid, d in ln["worker_deadline"].items():
            mine = [r for r in sorted(rows, key=lambda r: r["task_id"]) if str(r["worker"]) == wid]
            left = next((r for r in mine if r["state"] != "COMPLETED"), None)
            if left is None or left["state"] != "NOT_STARTED" or d["next_task"] != left["task_id"]:
                no(14, k)
                break
        if any(not ln["t0"] <= v["t"] <= ln["t_return"] for d in (ln["workers"], ln["worker_end"]) for v in d.values()):
            no(16, k)
        if not one["n_calls"] <= len(ln["samples"]["rss"]) <= one["n_calls"] + 1:
            no(17, k)
        if cut & set(ln["worker_end"]):
            no(18, k)
        by = {}
        for r in whole:
            by.setdefault(r["worker"], []).append((r["t_start"], r["t_end"]))
        if any(b[0] < a[1] for v in by.values() for a, b in zip(sorted(v), sorted(v)[1:])):
            no(19, k)
        valid = [x["t_after"] for x in ln["samples"]["rss"] if x["value"] is not None and x["gap_since_valid"] <= 5.0]
        if ln["samples"]["rss"] and ln["t_stop"] - max(valid, default=0.0) > 6.5 and "메모리" not in str(g):
            no(20, k)
    return out


def unit_text_ok(one, pa, g):
    """unit 까닭의 글에 든 수가 마지막 tick 과 그 unit 의 행에서 나오는가."""
    now, left, us = one["ticks"][-1][0], one["ticks"][-1][6], one["params"]["units"]
    u = next(u for u in us if one["unit_reasons"].get(u) == g)
    rows = [r for r in pa[u] if r["t_start_rel"] is not None]
    begin = min(r["t_start_rel"] for r in rows)
    m = re.search(r"미완 ([0-9]+) \(wave", g)
    if "(진행 중)" in g:
        return f"now_rel {now:.3f} " in g and now - begin > 900 and sum(r["state"] != "COMPLETED" for r in pa[u]) <= int(m[1]) <= left and (len(us) > 1 or int(m[1]) == left)
    low = max(r["t_start_rel"] + r["wall"] for r in rows)
    if "(완료 하한)" in g:
        return f"max(started + wall) {low:.3f} " in g and low - begin > 900
    return f"하한 {low:.3f} · now_rel {now:.3f} " in g and low - begin <= 900 < now - begin


def past_record():
    """2026-12-08 실행의 기록 — 판정기에 넣지 않고 위의 관계만 산술로 본다."""
    run = REPO / "bms-balancing/evidence/reil_c4a_20261208/run"
    rec = {n: json.loads((run / f"{n}.json").read_bytes()) for n in ("STORE_A", "RULE_A")}
    rec["SUPERVISOR_A"] = [json.loads(x) for x in (run / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return rec


def section_2():
    seen = {name: audit(make()) for name, make in J.NORMAL.items()}
    full = {name: audit(make()) for name, make in J.FULL.items()}
    old = past_record()
    print(f"2026-12-08 의 기록: wave {len(old['SUPERVISOR_A'])} · tick {sum(len(r['ticks']) for r in old['RULE_A']['rules']):,} · 닫힌 unit {sum(len(r['closed_units']) for r in old['RULE_A']['rules'])}"
          f" · 어긴 관계 {len(audit(old))} / {len(RULES)}")
    print(f"정상 {len(seen)} 가운데 관계를 하나라도 어기는 것 {sum(map(bool, seen.values()))} (어기지 않는 것: {' · '.join(k for k, v in seen.items() if not v)}) · 전체 크기 {len(full)} 가운데 {sum(map(bool, full.values()))}")
    for i, (name, where) in enumerate(RULES):
        bad, big = [k for k, v in seen.items() if i in v], [k for k, v in full.items() if i in v]
        if bad or big:
            print(f"  {name} [{where}]: 정상 {len(bad)} · 전체 크기 {len(big)}" + (f" — {' · '.join(bad)}" if len(bad) <= 6 else ""))
    print("  어긴 것이 없는 관계:", " · ".join(name for i, (name, _) in enumerate(RULES) if not any(i in v for v in [*seen.values(), *full.values()])))
    for name in ("complete", "cost_stop", "unit_over_900_s"):
        rec = J.NORMAL[name]()
        one, ln = rec["RULE_A"]["waves"][0]["stop_rule"], rec["SUPERVISOR_A"]
        last, k = rec["RULE_A"]["waves"][2]["stop_rule"], ln[2]
        states = Counter(r["state"] for r in rec["STORE_A"]["phase_a"]["rho|A0|1"])
        print(f"  {name}: wave 1 계획 {ln[0]['n_tasks']} · tick {one['ticks']} · closed_at(J_V|A0|0) {one['closed_at']['J_V|A0|0']}" if name == "complete" else
              f"  {name}: wave 3 의 행 {dict(states)} · 마지막 tick {last['ticks'][-1]} · 계획 {k['n_tasks']}")
    rec = J.FULL["full_complete"]()
    ln = rec["SUPERVISOR_A"][0]
    print(f"  full_complete: wave 1 계획 {ln['n_tasks']:,} · 첫 tick 의 잔여 {rec['RULE_A']['rules'][0]['ticks'][0][6]} · 마지막 완료 {max(r['t_end'] for u in ln['units'] for r in rec['STORE_A']['phase_a'][u]) - ln['t0']} s · t_stop {ln['t_stop']} s")
    ln = J.NORMAL["deadline_seen_by_the_workers"]()["SUPERVISOR_A"][-1]
    rows = J.NORMAL["deadline_seen_by_the_workers"]()["STORE_A"]["phase_a"]["rho|A0|1"]
    due = {w: next(r["task_id"] for r in rows if str(r["worker"]) == w and r["state"] == "NOT_STARTED") for w in sorted(ln["worker_deadline"])}
    print(f"  deadline_seen_by_the_workers: 적힌 next_task {({w: d['next_task'] for w, d in sorted(ln['worker_deadline'].items())})} · 배정과 행에서 나오는 것 {due}"
          f" · 작업 1151 을 맡은 작업자 {ln['worker_assignment']['1151']}")
    late = J.NORMAL["stopped_after_all_rows_finished"]()
    ln, one = late["SUPERVISOR_A"][0], late["RULE_A"]["waves"][0]["stop_rule"]
    print(f"  stopped_after_all_rows_finished: 감시의 중지 {ln['global_stop']} · J_V|A1|0 {ln['units']['J_V|A1|0']['p5']} · 규칙이 닫음 {'J_V|A1|0' in one['closed_units']} — 규칙이 부를 때마다 now ≤ 첫 시작 + 900 이면 닫고 "
          "아니면 멈추므로 (reil_c4a_run.py:805–830), 중지 없이 끝난 wave 에 900 s 를 넘긴 unit 은 있을 수 없다")
    bad = {}
    for name, a, b, same in F.PAIRS:                                  # 사실 짝의 두 기록도 '앞뒤가 맞는 기록' 이라고 등록돼 있다
        if name.startswith(("비용 규칙의 tick", "비용 규칙이 unit")):
            A, B = audit(a()), audit(b())
            bad[name] = [RULES[i][0] for i in B if i not in A or any(k not in A[i] for k in B[i])]
    for name, xs in bad.items():
        print(f"  사실 짝 '{name}' 의 B 가 새로 어기는 관계: {' · '.join(xs) or '없음'}")


# ================================================================ 절 3 — CM-IF1
SET_OLD, SET_NEW = "halted and n >= done_first and tid not in parts", "halted and tid not in done_first and tid not in parts"      # random_runs_v4.py 와 같은 한 줄


def late_notice(m, told_first, starts, now=901.5, t_stop=901.75):
    """작업자 0 의 1024 가 하던 작업 · 1025–1027 이 끝난 작업 · 1029–1031 이 하던 작업. 규칙의 글은 `told_first` 를 첫 시작으로 적는다."""
    def stop(ln, one):
        text = f"unit {LATE_U} 900 s 초과 (진행 중) — 첫 시작 {told_first:.3f} · now_rel {now:.3f} · 미완 125 (wave {ln['wave']})"
        one["unit_reasons"], ln["t_stop"] = {LATE_U: text}, t_stop
        return m.said_by_the_rule(one, "unit", text, [now, 3, 3, 0, 0, None, 125, None])
    rec = m.folder(m.AFTER1, 2, stop, (), {1024, 1029, 1030, 1031}, frozenset({1025, 1026, 1027}))
    t0 = rec["SUPERVISOR_A"][2]["t0"]
    for tid, s in starts.items():
        def f(r, s=s):
            r["t_start_rel"] = s
            r.update(t_start=t0 + s + 1 / 1024, t_end=t0 + s + 1 / 1024 + 0.25) if r["state"] == "COMPLETED" else r.update(elapsed_s=t_stop - s)
        m.on_row(rec, tid, f)
    return rec


STARTS = {1024: 0.200, 1025: 1.0, 1026: 1.0 + 1 / 1024, 1027: 1.0 + 2 / 1024, 1029: 1.5, 1030: 1.5 + 1 / 1024, 1031: 1.5 + 2 / 1024}


def notices(m):
    return (("제때 온 통지 — 글 '첫 시작 0.200'", late_notice(m, 0.2, STARTS)), ("CM-IF1 — 0.200 의 통지가 늦음 · 글 '첫 시작 1.000'", late_notice(m, 1.0, STARTS)),
            ("없는 시각 — 글 '첫 시작 0.500'", late_notice(m, 0.5, STARTS)))


def section_3():
    m = module(edited(SRC, [(SET_OLD, SET_NEW)]))
    for title, rec in notices(m):
        rows = [r for r in rec["STORE_A"]["phase_a"][LATE_U] if r["state"] != "NOT_STARTED"]
        print("·", title)
        print("    행 (작업 · 작업자 · 상태 · 시작):", " ".join(f"{r['task_id']}·{r['worker']}·{'끝' if r['state'] == 'COMPLETED' else '하던 중'}·{r['t_start_rel']:.3f}" for r in rows))
        print("    글:", rec["SUPERVISOR_A"][2]["global_stop"])
        print("    거짓이 된 확인:", " / ".join(every(rec)) or "없음 (받아들임)", "· 유효성", rec["END_RECORD"]["validity"]["valid"])
    print(f"    규칙이 멈추는 식: 901.500 − 1.000 = {901.5 - 1.0} > 900. 통지가 제때면 0.200 + 900 = {0.2 + 900} s 를 처음 넘은 tick 에서 이미 멈춘다 → 0.200 의 통지는 901.500 의 tick 까지 {901.5 - 0.2:.1f} s 넘게 늦어야 한다")
    old = past_record()
    late, spans = [], []
    for ln, one in zip(old["SUPERVISOR_A"], old["RULE_A"]["rules"]):
        ends, k = sorted(r["t_end"] - ln["t0"] for u in ln["units"] for r in old["STORE_A"]["phase_a"][u]), 0
        for t in one["ticks"]:
            while k < t[1]:
                late.append(t[0] - ends[k])
                k += 1
        spans += [max(r["t_end"] - ln["t0"] for r in rs) - min(r["t_start_rel"] for r in rs) for rs in (old["STORE_A"]["phase_a"][u] for u in ln["units"])]
    print(f"    크기 비교 (2026-12-08 의 산술): 완료 통지가 규칙에 보이기까지 최대 {max(late):.3f} s · 중앙 {sorted(late)[len(late) // 2]:.3f} s ({len(late):,} 행) · unit 하나의 처음부터 끝까지 최대 {max(spans):.1f} s."
          " 시작 통지가 읽힌 때는 기록에 없다")


# ================================================================ 절 4 — CM-B6 · CM-N1
def section_4():
    print("· CM-B6 — 세 순서에 v4 의 판정 (`_orch` 가 돌아온 뒤 표지가 둘인가) 과 '멈춤 직전의 확인 결과를 남기는' 판정을 대 봄 (글에서 옮긴 순서표 · 시험을 돌리지 않음)")
    print("    순서표의 칸: A 의 표지 · B 의 표지 · 멈춤 (A 의 신호) · 부모가 B 에 보내는 종료 신호 · 돌아옴 [s]")
    wait = 10.0
    for title, a, b, kill in (("둘 다 제때", 0.0, 0.3, None), ("시간 초과 뒤 늦은 표지", 0.0, 10.05, 10.10), ("끝내 없음", 0.0, None, 10.10)):
        stop = max(a, b) if b is not None and b <= a + wait else a + wait
        kill = kill or stop + 0.1
        there = b is not None and b <= kill
        before = b is not None and b <= stop
        print(f"    {title}: A {a} · B {b} · 멈춤 {stop} · 종료 신호 {kill} → 멈춤 직전의 표지 {1 + before} · 돌아온 뒤의 표지 {1 + there} → v4 {'통과' if there else '떨어짐'} · 확인 결과를 남기면 {'통과' if before else '떨어짐'}")
    print("    늦은 표지가 들어올 틈: 부모의 한 바퀴 `q.get(timeout=0.05)` 와 `drain(0.05)` 사이 (약 0.1 s) — tests/test_reil_c5_pilot.py:103 · scripts/reil_c5_pilot.py:448–456 · :464–486 · :522–526")
    print("    이때도 표지는 자식의 시작 기록 (tests/c4a_callcount.py:770–773) 보다 늦으므로 계수기의 '시작 기록 하나' (:959) 는 지켜진다 — 지켜지지 않는 것은 '두 자식의 시작을 확인한 뒤에 멈춘다' 는 순서다")
    parts, green = (33, 240, 262), 120.6
    print(f"· CM-N1 — 2 × ({' + '.join(map(str, parts))}) + {green} = {2 * sum(parts) + green:.1f} s · 1,800 까지 {1800 - 2 * sum(parts) - green:.1f} s")
    text = (REPO / "bms-balancing/docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md").read_text(encoding="utf-8").splitlines()
    line = text[655]
    print("    요청서 L656 에 있는 글자:", {k: k in line for k in ("33 s", "240 s", "262 s", "120.6 s", "1,800 s", "판정기 v4 의 시간은 재지 않았다")})
    n = {"test_t05_judge_direct_cases": 3, "test_f8_the_judge_accepts_full_size_records": 3, "test_t05_judge_one_field_changes": 15, "test_t05_judge_partial_changes": 2}
    print(f"    이 셈에 든 새 시험 이름 {sum(n.values())} (직접 3 · 전체 크기 3 · 칸 15 · 사실 2) — 새 이름 210 (L655) 가운데 나머지 {210 - sum(n.values())} 의 시간은 셈에 없다")


# ================================================================ 절 5 — 인용
MON, RUN, LAU, HB, H = ("bms-balancing/scripts/" + n for n in ("reil_c4_monitor.py", "reil_c4a_run.py", "reil_c4a_launch.py", "reil_c4_hb.py", "reil_c4_h.py"))
C5, TC5, CNT = "bms-balancing/scripts/reil_c5_pilot.py", "bms-balancing/tests/test_reil_c5_pilot.py", "bms-balancing/tests/c4a_callcount.py"
REQ, REQ3 = ("bms-balancing/docs/" + n for n in ("REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", "REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md"))
LEDGER, OLDJ = "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md", "bms-balancing/docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt"
MODEL, FACTS = NAME + "/judge_model_v4.py", NAME + "/facts_v4.py"
CITES = [                                                              # (묶음, 파일, 줄, 그 줄에 있어야 하는 글자)
    ("가", MON, 286, 'if ev["structural"]:'), ("가", MON, 289, "break"), ("가", MON, 298, 'if ev["structural"] or dead:'), ("가", MON, 301, "continue"), ("가", MON, 315, "stop_rule is not None"),
    ("가", MON, 316, "apply_rule(stop_rule"), ("가", MON, 232, 'ev["structural"].append'), ("가", MON, 233, 'str(e)[:300]'), ("가", MON, 234, "[:400]"), ("가", MON, 318, "break"), ("가", MON, 360, "drain(0.1)"),
    ("가", MON, 185, "return"), ("가", MON, 189, '"structural", None'), ("가", RUN, 836, "except Exception"), ("가", RUN, 845, "return reason"),
    ("다", RUN, 59, "COST_MIN_SAMPLES"), ("다", RUN, 806, "self._closed[u] = now"), ("다", RUN, 842, '[None] * (len(_TICK_FIELDS) - 1) + ["error"]'), ("다", RUN, 859, "eligible.append"), ("다", RUN, 861, "n_excl += 1"),
    ("다", RUN, 863, "fmt.append"), ("다", RUN, 871, "n_rem = sum(1 for t in planned if t not in done)"), ("다", RUN, 873, "COST_MIN_SAMPLES"), ("다", RUN, 876, "proj = now + (n_rem * self.maxfev * c_med) / self.n_workers"),
    ("다", RUN, 885, "self._ticks.append([now, len(done), len(eligible), n_excl, len(fmt), c_med, n_rem, proj"), ("다", RUN, 895, '"min_samples": COST_MIN_SAMPLES'), ("다", RUN, 896, '"closed_at": dict(self._closed)'),
    ("다", MON, 200, 'if tid in ev["done"]:'), ("다", MON, 343, "t_stop = clock()"),
    ("바", MON, 273, 't["worker"] == w'), ("바", MON, 170, '"next_task": task["task_id"]'), ("바", MON, 187, '"worker_end"'), ("바", MON, 336, 'ev["worker_end"]) | set(ev["worker_deadline"])'), ("바", MON, 338, "not in ev[\"started\"]"),
    ("바", H, 705, '"worker": tid % n_workers'),
    ("사", MON, 173, '"t": clock()'), ("사", MON, 218, 'ev["started"].items()'), ("사", MON, 199, 'st["t"] - t0'), ("사", MON, 283, "handle(q.get(timeout=tick))"), ("사", RUN, 803, "first = min(starts)"),
    ("CM-B6", REQ, 832, "**기다리기만 한다**"), ("CM-B6", REQ3, 560, "이라는 따로 된 까닭으로 떨어진다"), ("CM-B6", LEDGER, 5853, "정해 둔 시간 안에서 기다린 뒤 중지 신호를 준다"), ("CM-B6", LEDGER, 5875, "두 자식의 시작을 확인한 뒤 멈춤"),
    ("CM-B6", LEDGER, 5974, "거짓으로 통과한다"), ("CM-B6", C5, 466, "handle(q.get(timeout=tick))"), ("CM-B6", C5, 478, "p.exitcode is not None"), ("CM-B6", C5, 479, "drain()"), ("CM-B6", C5, 523, "stop.set()"),
    ("CM-B6", C5, 526, "p.terminate()"), ("CM-B6", TC5, 103, "tick=0.05"), ("CM-B6", CNT, 772, '"child_start"'), ("CM-B6", CNT, 959, "len(st) != 1"),
    ("M", MODEL, 356, "번호 없는 항목의 꼴"), ("M", MODEL, 385, 'ln["structural"][0]'), ("M", MODEL, 297, '"UNDETERMINED"'), ("M", MODEL, 529, '"P5 의 값"'), ("M", MODEL, 538, '"n_workers")'), ("M", MODEL, 572, "== 4"),
    ("M", MODEL, 618, "first = min("), ("M", MODEL, 721, "HEADER.approval"), ("M", MODEL, 727, "IDENTITY 의 세 해시"), ("M", MODEL, 838, "argv.index("), ("M", MODEL, 1028, 'ln["task_ids"][1]'),
    ("F", FACTS, 337, "형식 오류 수"), ("F", FACTS, 345, '("execution_request", "sha256")'),
]
FREE = [                                                               # 범위로만 적은 것 — (묶음, 파일, 첫 줄, 끝 줄, 그 안에 있어야 하는 글자들)
    ("나", RUN, 1130, 1146, ("def _p5", "UNDETERMINED", "EXCEEDED_900")), ("나", RUN, 1236, 1242, ("_p5(", "p5")), ("나", RUN, 1264, 1284, ('"units"', "p5_units")), ("나", RUN, 1300, 1310, ("P5 UNDETERMINED",)),
    ("나", RUN, 1536, 1558, ("def handoff_a", "runner_a")), ("나", RUN, 1570, 1580, ("WITHIN_900",)),
    ("다", RUN, 864, 885, ('"format"', '"cost"', '"unit"')), ("다", RUN, 797, 830, ("in_progress", "lower_bound", "unobserved")),
    ("라", RUN, 675, 678, ("rsha != request_sha256",)), ("라", RUN, 696, 709, ('er = approval["execution_request"]', 'er["sha256"] != request_sha256')), ("라", RUN, 731, 731, ('"request_sha256": rsha, "approval": approval',)), ("라", RUN, 1784, 1792, ("argv", "execution_request")), ("라", RUN, 1864, 1870, ("request_sha256",)),
    ("라", RUN, 1700, 1701, ("seal_manifest_sha256 != SEAL_MANIFEST_SHA256",)), ("나", RUN, 919, 938, ("w == te - ts", "rel <= ts - t0")), ("나", RUN, 1540, 1541, ("runner_a — ",)),
    ("나", RUN, 1554, 1555, ("인계 0",)), ("나", RUN, 1304, 1307, ("P5 UNDETERMINED",)), ("라", RUN, 2016, 2019, ("--seal-manifest-sha256", "required=True")),
    ("마", LAU, 784, 797, ("def build_argv", "--seal-manifest-sha256", "run-a")), ("마", LAU, 938, 946, ("argv",)), ("마", LAU, 1074, 1108, ('"argv"', "_run_child")), ("마", LAU, 756, 762, ("argv",)), ("마", LAU, 588, 594, ("sha256",)),
    ("바", HB, 1100, 1108, ("phase_a_tasks",)), ("바", HB, 1160, 1168, ("phase_a_tasks",)), ("옛 판정기", OLDJ, 532, 558, ("approval_binding",)), ("옛 판정기", OLDJ, 184, 189, ("argv",)),
]


def section_5():
    texts, bad = {}, []

    def lines(f):
        if f not in texts:
            texts[f] = (REPO / f).read_text(encoding="utf-8").splitlines()
        return texts[f]
    for group, f, n, want in CITES:
        if want not in lines(f)[n - 1]:
            bad.append((group, f, n, want, lines(f)[n - 1].strip()[:120]))
    for group, f, a, b, wants in FREE:
        part = "\n".join(lines(f)[a - 1:b])
        bad += [(group, f, f"{a}–{b}", w, "범위 안에 없음") for w in wants if w not in part]
    print(f"줄 하나로 적은 인용 {len(CITES)} · 범위로 적은 인용 {len(FREE)} — 어긋남 {len(bad)}")
    for x in bad:
        print("   ", x)
    old = "\n".join(lines(OLDJ))
    print("옛 판정기 초안에 아예 나오지 않는 이름:", " · ".join(k for k in ("worker_end", "worker_deadline", "next_task", "closed_at", "min_samples", "ticks", "stop_rule", "p5_units") if k not in old))


# ================================================================ 절 6–9 — 검사 하나씩 넣어 보기. 앞의 다섯은 판정만, K3 · K6 은 정상 기록을 짓는 쪽도 고쳐야 한다
K1 = [('''                need("entry_task", "번호 없는 항목의 꼴", "partial" not in e and ((e.get("origin"), e.get("stage")) == ("ours", "stop_rule")
                                                                        or e.get("origin") == "worker" and "stage" not in e))
''', '''                need("entry_task", "번호 없는 항목의 꼴", "partial" not in e and ((e.get("origin"), e.get("stage")) == ("ours", "stop_rule")
                                                                        or e.get("origin") == "worker" and "stage" not in e))
                need("entry_task", "규칙의 사건은 맨 앞에 하나", e.get("kind") == "structural" and [i for i, x in enumerate(ln["structural"]) if x.get("stage") == "stop_rule"] in ([], [0]))
''')]
_N_POST = '''        need("operation_copy", "waves.n_post_checks", same(o, "n_post_checks", len(fails)))
'''
K2 = [(_N_POST, _N_POST + '''        need("rule_copy", "감시 줄의 P5 = 규칙 기록의 P5", all(ln["units"][u]["p5"] == p5[u][0] for u in us))
''')]
_UNIT = '''    first = min(r["t_start_rel"] for r in pa[u] if r["t_start_rel"] is not None)
    return f"첫 시작 {first:.3f}" if now - first > LIMIT_S and one["stop"].startswith(f"unit {u} {LIMIT_S} s ") else "\\0"
'''


def unit_text(late_notice_ok):
    """unit 까닭의 글 전체를 마지막 tick 과 그 unit 의 행에서 다시 짓는다 (K2b). late_notice_ok = '진행 중' 의 첫 시작에 작업자마다의 첫 시작을 허용 (K7)."""
    firsts = '''    for r in rows:
        firsts.setdefault(r["worker"], r["t_start_rel"])
''' if late_notice_ok else '''    firsts[None] = first
'''
    return [(_UNIT, '''    rows, firsts, wave = [r for r in pa[u] if r["t_start_rel"] is not None], {}, f"(wave {par['wave_id']})"
    first = min(r["t_start_rel"] for r in rows)
''' + firsts + '''    if "초과 (진행 중)" in one["stop"]:
        m = re.search(r" · 미완 ([0-9]+) \\(wave", one["stop"])
        ok = m is not None and 0 < int(m[1]) <= left and (len(par["units"]) > 1 or int(m[1]) == left)
        texts = [f"unit {u} {LIMIT_S} s 초과 (진행 중) — 첫 시작 {v:.3f} · now_rel {now:.3f} · 미완 {m[1]} {wave}" for v in sorted(set(firsts.values())) if ok and now - v > LIMIT_S]
        return next((t for t in texts if t == one["stop"]), "\\0")
    low = max(r["t_start_rel"] + r["wall"] for r in rows if num(r.get("wall")))
    if "초과 (완료 하한)" in one["stop"]:
        return f"unit {u} {LIMIT_S} s 초과 (완료 하한) — max(started + wall) {low:.3f} − 첫 시작 {first:.3f} = {low - first:.3f} s {wave}" if low - first > LIMIT_S else "\\0"
    return f"unit {u} {LIMIT_S} s 미확인 (완료 관측 지연) — 하한 {low:.3f} · now_rel {now:.3f} − 첫 시작 {first:.3f} = {now - first:.3f} s · " if low - first <= LIMIT_S < now - first else "\\0"
''')]


K2B, K7 = unit_text(False), unit_text(True)
_IDENT = '''    need("approval_copy", "IDENTITY 의 세 해시", all(same(ident, k, h["approval"][k]) for k in ("ledger_sha256", "request_sha256", "section_sha256")))
'''
K4 = [(_IDENT, _IDENT + '''    pc, sent = rec["PRECHECK"], lambda name: [argv[argv.index(name) + 1] for argv in (h["argv"], meta["argv"])]
    asked = [h["approval"]["request_sha256"], h["approval"]["approval"]["execution_request"]["sha256"], h["execution_request"]["sha256"], ident["request_sha256"], pc["approval"]["request_sha256"],
             pc["approval"]["approval"]["execution_request"]["sha256"], *sent("--execution-request-sha256")]
    need("approval_copy", "실행 요청서의 sha256 여덟 곳", len(set(asked)) == 1)
    given = [bind["sources_a"]["sha256"], h["consumed_binding"]["sources_a"]["sha256"], pc["approval"]["binding"]["sources_a"]["sha256"], pc["consumed"]["sources_a"]["sha256"], h["sources"]["sha256"],
             pc["sources"]["sha256_arg"], *sent("--sources-sha256")]
    need("approval_copy", "SOURCES_A 의 sha256 여덟 곳", len(set(given)) == 1)
''')]
_SEAL = '''    for where, v in input_places(rec, "C6_MANIFEST.json").items():
        need("seal_copy", where, v == pin["seal"])
'''
K5 = [(_SEAL, _SEAL + '''    argv = h["argv"]
    need("argv_form", "launcher 가 띄운 명령 = HEADER.argv", eq(rec["META"]["argv"][5:], argv))
    need("argv_form", "옵션 열넷이 생성 차례대로 한 번씩", argv[1] == "run-a" and tuple(argv[2::2]) == %r and len(argv) == 30)
''' % (tuple(J.NORMAL["complete"]()["HEADER"]["argv"][2::2]),))]
_CLOSED = '''        need("rule_record", "closed_units", set(one["closed_units"])'''
K3 = [(_CLOSED, '''        good, final = [v for v in ticks if v[-1] != "error"], sum(r["state"] == "COMPLETED" for u in us for r in pa[u])
        need("rule_ticks", "min_samples", same(par, "min_samples", 8))
        need("rule_ticks", "완료 = 적격 + 제외 + 형식 오류", all(v[1] == v[2] + v[3] + v[4] for v in good))
        need("rule_ticks", "계획 = 완료 + 잔여", all(v[1] + v[6] == ln["n_tasks"] for v in good))
        need("rule_ticks", "완료는 줄지 않고 최종 완료를 넘지 않음", all(a[1] <= b[1] for a, b in zip(good, good[1:])) and all(v[1] <= final for v in good))
        need("rule_ticks", "시각의 차례와 끝", all(a[0] <= b[0] for a, b in zip(good, good[1:])) and all(0 <= v[0] <= ln["t_stop"] for v in good))
        need("rule_ticks", "투영", all((v[2] >= 8) == (v[5] is not None) == (v[7] is not None) and (v[7] is None or v[7] == v[0] + (v[6] * par["maxfev"] * v[5]) / par["n_workers"]) for v in good))
        need("rule_ticks", "종류의 차례", all(v[8] == ("format" if v[4] else "cost" if v[7] is not None and v[7] > par["deadline_rel"] else "unit" if one["unit_reasons"] and v is good[-1] else None) for v in good))
        need("rule_ticks", "닫힌 시각이 tick 에 있음", set(one["closed_at"].values()) <= {v[0] for v in good} and not set(one["closed_units"]) & set(one["unit_reasons"]))
        need("rule_ticks", "중지 없이 끝난 wave", g is not None or bool(good) and good[-1][6] == 0 and set(one["closed_units"]) == set(us))
        rows = [r for u in us for r in pa[u] if r["state"] == "COMPLETED"] if good and good[-1][6] == 0 else []
        cs = sorted(r["wall"] / r["n_eval"] for r in rows if r["termination"] != "solver_error" and num(r["wall"]) and r["wall"] >= 0)
        need("rule_ticks", "다 끝난 뒤의 tick 은 행에서 다시 나옴", rows == [] or kind == "format" or eq(good[-1][1:6], [len(rows), len(cs), sum(r["termination"] == "solver_error" for r in rows), 0, cs[len(cs) // 2] if len(cs) >= 8 else None]))
''' + _CLOSED)]
_SHOWN = '''        need("stop_text", "감시", stop_shown(ln))
'''
K6 = [(_SHOWN, '''        ids, mine = set("0123"), {}
        for r in (r for u in us for r in pa[u]):
            mine.setdefault(str(r["worker"]), []).append(r)
        need("worker_ids", "번호", {*ln["worker_end"], *ln["worker_deadline"], *ln["workers"]} <= ids)
        need("worker_ids", "중지 없이 끝난 wave", g is not None or set(ln["worker_end"]) == ids and ln["worker_deadline"] == {})
        due = {w: next((r for r in mine.get(w, []) if r["state"] != "COMPLETED"), None) for w in ln["worker_deadline"]}
        need("worker_ids", "다음 작업", all(r is not None and r["state"] == "NOT_STARTED" and same(ln["worker_deadline"][w], "next_task", r["task_id"]) for w, r in due.items()))
        need("worker_ids", "끝을 알린 작업자에게 하던 작업이 없음", not {w for w, rs in mine.items() if any(r["state"] == "STARTED_INTERRUPTED" for r in rs)} & set(ln["worker_end"]))
''' + _SHOWN)]


def with_no_other(edits):
    return judge_with(*edits)


JUDGE_ONLY = {"K1": K1, "K2": K2, "K2b": K2B, "K4": K4, "K5": K5, "K7": K7}
SAYS = {"K1": "번호 없는 규칙 사건은 structural[0] 에 하나만", "K2": "감시 줄의 P5 = 규칙 기록의 P5", "K2b": "unit 까닭의 글을 마지막 tick 과 행에서 다시 지어 견줌", "K3": "비용 규칙의 tick 이 계획 · 최종 행 · 고정값 · 글과 맞음",
        "K4": "요청서 · SOURCES_A 의 sha256 이 여덟 곳에서 한 값", "K5": "META.argv[5:] = HEADER.argv · 옵션 열넷이 한 번씩", "K6": "작업자 번호 0–3 · 다음 작업 = 그 작업자의 첫 미착수 · 끝을 알린 작업자에게 하던 작업 없음",
        "K7": "K2b 에서 '진행 중' 의 첫 시작만 작업자마다의 첫 시작 가운데 하나로 넓힘"}


def caught(judge, rec, pin=J.PIN_SMALL):
    return first(judge(rec, pin))


def refusals(judges, model, label):
    """기존 거부 146 — 적힌 항목이 여전히 거짓인가 · 번호와 이름까지 그대로인가."""
    cases = model.FOLDER_REFUSE + model.DIRECT_REFUSE + model.MORE_REFUSE
    kept, exact, moved, broken = Counter(), Counter(), {}, []
    for case in cases:
        try:
            rec, pin = model.build(case)
        except Exception as e:  # noqa: BLE001 — 바탕이 바뀌어 그 경우를 지을 수 없다
            broken.append(f"{case[0]} ({type(e).__name__})")
            continue
        for k, judge in judges.items():
            got = judge(rec, pin)
            kept[k] += all(got[item][0] is False for item in case[1])
            if model.holds(case[1], got):
                exact[k] += 1
            else:
                base = model.NORMAL.get(case[2]) if isinstance(case[2], str) else None
                idle = " (바탕과 같은 기록 — 이 바탕에는 바꿀 글이 없어 변경이 헛돌았다)" if base and not cells(base(), rec) else ""
                moved.setdefault(k, []).append(f"{case[0]} → {first(got)}{idle}")
    for k in judges:
        print(f"    {label}{k}: 거부 {len(cases)} 가운데 여전히 거부 {kept[k]} · 번호와 이름까지 같음 {exact[k]}" + (f" · 달라진 것: {' / '.join(moved[k][:12])}" if k in moved else ""))
    if broken:
        print("    지을 수 없게 된 경우:", " · ".join(broken))


def section_6():
    judges = {k: judge_with(*e) for k, e in JUDGE_ONLY.items()}
    for k in judges:
        print(f"{k} — {SAYS[k]}")
    print("· 반례")
    for name, _, base, fn in COUNTER + MORE:
        rec = base(J)()
        fn(rec)
        hit = {k: caught(j, rec) for k, j in judges.items()}
        print(f"    {name}: " + (" · ".join(f"{k} 거부 [{v}]" for k, v in hit.items() if v != "두 항목 모두 참") or "여기 있는 검사로는 받아들임 (K3 · K6 은 9 절)"))
    m = module(edited(SRC, [(SET_OLD, SET_NEW)]))
    for title, rec in notices(m):
        print(f"    {title}: 지금 모형 [{caught(J.judge, rec)}] · K2b [{caught(judges['K2b'], rec)}] · K7 [{caught(judges['K7'], rec)}]")
    print("· 정상 — 축소 39 · 전체 크기 3")
    ok, off = Counter(), {}
    for name, make, pin in [(n, f, J.PIN_SMALL) for n, f in J.NORMAL.items()] + [(n, f, J.PIN) for n, f in J.FULL.items()]:
        rec = make()
        for k, j in judges.items():
            got = caught(j, rec, pin)
            ok[k] += got == "두 항목 모두 참"
            if got != "두 항목 모두 참":
                off.setdefault(k, []).append(f"{name} [{got}]")
    for k in judges:
        print(f"    {k}: 받아들임 {ok[k]} / 42" + (f" · 거부한 것: {' / '.join(off[k])}" if k in off else ""))
    print("· 기존 거부")
    refusals(judges, J, "")


def random_on(text, edits=()):
    """random_runs_v4 를 고친 모형의 글로 적재한다 (그 파일이 하는 한 줄 치환은 그대로 둔다)."""
    src = edited((TOOLS / "random_runs_v4.py").read_text(encoding="utf-8"), [('TEXT = SRC.read_text(encoding="utf-8")', "TEXT = GIVEN"), *edits])
    r = types.ModuleType("random_runs")
    r.__file__, r.GIVEN = str(TOOLS / "random_runs_v4.py"), text
    sys.modules.pop("field_table_v4", None)
    exec(compile(src, "random_runs", "exec"), r.__dict__)
    return r


def random_check(judges, r, n):
    """A 정상 · B 같은 실행에 변조 하나 — random_runs_v4.one 의 앞 두 부분."""
    ok, hit, off, kinds = Counter(), Counter(), {}, Counter()
    for seed in range(n):
        g = random.Random(seed)
        kw, kind, ran = r.normal(g)
        rec = r.finish(r.J.folder(**kw), kw, kind, g)
        kinds[kind] += 1
        for k, j in judges.items():
            got = caught(j, rec)
            ok[k] += got == "두 항목 모두 참"
            if got != "두 항목 모두 참":
                off.setdefault(k, []).append(f"{seed} {kind} [{got}]")
        names = list(r.BREAK)
        head = names.pop(seed % len(names))
        g.shuffle(names)
        for name in [head] + names:
            item, fn = r.BREAK[name]
            out = fn(rec, kw, kind, ran, g)
            if out is not None:
                for k, j in judges.items():
                    hit[k] += j(out)[item][0] is False
                break
    print("    멈춘 꼴:", " · ".join(f"{r.KIND[k]} {v}" for k, v in kinds.most_common()))
    for k in judges:
        print(f"    {k}: 정상 받아들임 {ok[k]} / {n} · 변조 거부 {hit[k]} / {n}" + (f" · 잘못 거부: {' / '.join(off[k][:8])}" if k in off else ""))


def pairs_check(judges, f, model):
    """사실 짝 102 의 두 기록 — 요청서가 '둘 다 앞뒤가 맞는 기록' 으로 등록한 것."""
    off, n, failed = {}, 0, []
    for name, a, b, _ in f.PAIRS:
        for side, make in (("A", a), ("B", b)):
            try:
                rec = make()
            except Exception as e:  # noqa: BLE001
                failed.append(f"{name} {side} ({type(e).__name__})")
                continue
            n += 1
            for k, j in judges.items():
                got = caught(j, rec)
                if got != "두 항목 모두 참":
                    off.setdefault(k, []).append(f"{name} {side} [{got}]")
    for k in judges:
        print(f"    {k}: 받아들임 {n - len(off.get(k, []))} / {n}" + (f" · 거부한 것: {' / '.join(off[k])}" if k in off else ""))
    if failed:
        print("    지을 수 없게 된 기록:", " · ".join(failed))


def section_7():
    judges = {k: judge_with(*e) for k, e in JUDGE_ONLY.items()}
    print(f"· 무작위 {N_RANDOM}")
    random_check(judges, random_on(SRC), N_RANDOM)


def section_8():
    print("· 사실 짝 102 의 두 기록")
    pairs_check({k: judge_with(*e) for k, e in JUDGE_ONLY.items()}, F, J)


# ---------------------------------------------------------------- 정상 기록을 짓는 쪽을 생산 코드의 관계에 맞춘 것 (K3 · K6 을 시험하려면 필요하다)
FOLDER_NEW = '''def rule_tick(now, rows, t0, one, kind=None):
    """실행기의 `_tick` (reil_c4a_run.py:847–888) 을 행에서 다시 센 것 — now 까지 끝난 완료 행만 본다."""
    par, ended = one["params"], [r for r in rows if r["state"] == "COMPLETED" and r["t_end"] - t0 <= now]
    fair = [r for r in ended if r["termination"] in ("converged", "budget")]
    cs = sorted(r["wall"] / r["n_eval"] for r in fair if num(r["wall"]) and r["wall"] >= 0 and r["n_eval"] > 0)
    c, left = cs[len(cs) // 2] if len(cs) >= 8 else None, par["n_tasks"] - len(ended)
    return [now, len(ended), len(cs), len(ended) - len(fair), len(fair) - len(cs), c, left, None if c is None else now + (left * par["maxfev"] * c) / par["n_workers"], kind]


def finished_late(ln, one, u):
    """다 끝난 unit 이 900 s 를 넘겼다 — 규칙이 '완료 하한' 으로 멈춘다 (reil_c4a_run.py:815–820). 중지 없이 끝난 wave 에는 그런 unit 이 있을 수 없다."""
    rs = [r for r in ln["_rows"] if r["unit"] == u]
    begin, low = min(r["t_start_rel"] for r in rs), max(r["t_start_rel"] + r["wall"] for r in rs)
    text = f"unit {u} 900 s 초과 (완료 하한) — max(started + wall) {low:.3f} − 첫 시작 {begin:.3f} = {low - begin:.3f} s (wave {ln['wave']})"
    now = max(r["t_end"] - ln["t0"] for r in ln["_rows"]) + 0.5
    one["unit_reasons"], ln["t_stop"] = {u: text}, now + 0.25
    return said_by_the_rule(one, "unit", text, rule_tick(now, ln["_rows"], ln["t0"], one)[:-1])


def folder(hide=None, stop_wave=None, stop=structural, partials=(), lost=(), done_first=0, uncalled=False, slow_unit=None, tweak=None, units=SMALL, extra=(), rest=None,
           changed=(), dl=None, edit=None, error=STOP_ERROR, p6=None, told=None, odd=None):
    hide, dl = {**{u: GATE for u in units if u.startswith("J_Vs|")}, **(hide or {})}, dl or deadlines()
    p, partials, pa, lines, rules, p6s = plan(units, hide, MAT["npy"]), dict(partials), {}, [], [], []
    for k, tasks in enumerate(p):
        last = k == len(p) - 1
        halted, skipped = stop_wave == k, uncalled and last
        t0 = dl["D_meas"] - (rest or 12.0) if last and (rest or uncalled) else 1024.0 + 2048.0 * k
        left, ends = dl["D_meas"] - t0, {x["unit"]: x["task_id"] for x in tasks}
        us = list(ends)
        ident = {"wave": k + 1, "n_tasks": len(tasks), "first_unit": us[0], "task_ids": [tasks[0]["task_id"], tasks[-1]["task_id"]], "t0": t0, "t0_utc": f"합성 {k + 1}",
                 "remaining": left, "task_unit": {str(x["task_id"]): x["unit"] for x in tasks}, "task_run_x0": {str(x["task_id"]): [x["run_id"], list(x["x0"])] for x in tasks},
                 "worker_assignment": {str(x["task_id"]): x["worker"] for x in tasks}}
        ln, one, parts, why = {**clone(LINE), **ident, "limits": dict(LIMITS, measure=left), "deadline_rel": left, "t_return": t0 + (128.0 if rest else 1024.0)}, clone(RULE), {}, None
        one["params"].update(maxfev=MAXFEV, units=us, wave_id=k + 1, n_tasks=len(tasks), deadline_rel=left)
        one["ticks"] = [[RULE["ticks"][0][0], 0, 0, 0, 0, None, len(tasks), None, None]]
        if halted:
            parts = {x["task_id"]: partial(x, pa, partials[x["task_id"]], t0, n) for n, x in enumerate(tasks) if x["task_id"] in partials}
            for q in parts.values():
                q["stop_error"] = clone(error)
        whole, waits = {}, {}
        for n, x in enumerate(tasks):
            tid = x["task_id"]
            waits[tid] = skipped or (halted and n >= done_first and tid not in parts and tid not in lost)
            if waits[tid] or halted and (tid in parts or tid in lost):
                continue
            r = whole[tid] = done(x, pa)
            at(r, t0, n, 901.0 if x["unit"] == slow_unit and tid == ends[slow_unit] else 0.25)
            if tweak:
                tweak(r)
        cut = [x for n, x in enumerate(tasks) if halted and (x["task_id"] in parts or x["task_id"] in lost)]
        ln["_rows"], ln["_cut"] = list(whole.values()), [(x, n / 1024) for n, x in enumerate(tasks) if x in cut]
        if skipped:
            why = f"단계 경계 — 남은 측정 시간 {left:.3f} s ≤ 60 s — wave {k + 1} 를 시작하지 않는다 (D_meas {dl['D_meas']:.3f})"
        elif halted:
            ln["structural"] = [clone(e) for e in extra] + [dict(clone(error), task_id=tid, t=1.0, partial=clone(q)) for tid, q in parts.items()]
            why = stop(ln, one)
            for x in cut:                                             # 하던 작업이 있는 작업자는 끝을 알리지 못한다 (reil_c4_monitor.py:181–187)
                ln["worker_end"].pop(str(x["worker"]), None)
        elif slow_unit in us:
            why = finished_late(ln, one, slow_unit)
        if not skipped and one["n_calls"]:                            # 다 끝난 unit 은 그 뒤의 tick 에서 닫힌다 (:805)
            own, spans = one["ticks"][1:], {}
            until = own[-1][0] if own and own[-1][0] is not None else ln["t_stop"] if why is not None else math.inf
            for u in us:
                rs = [whole[x["task_id"]] for x in tasks if x["unit"] == u and x["task_id"] in whole]
                if len(rs) == 128 and u not in one["unit_reasons"]:
                    t = max(r["t_end"] - t0 for r in rs) + 0.5
                    if t <= min(r["t_start_rel"] for r in rs) + LIMIT_S and t < until:
                        spans[u] = t
            looks = sorted(set(spans.values()))
            one["ticks"][1:] = [rule_tick(t, ln["_rows"], t0, one) for t in looks] + own
            one.update(n_calls=len(one["ticks"]), closed_units=sorted(spans, key=spans.get), closed_at={u: spans[u] for u in sorted(spans, key=spans.get)})
            if why is None:
                ln["t_stop"] = max(ln["t_stop"], looks[-1] + 0.25)
        else:
            one.update(closed_units=[], closed_at={})
        del ln["_rows"], ln["_cut"]
        ln["t_return"] = max(ln["t_return"], t0 + ln["t_stop"] + 0.5)
        for n, x in enumerate(tasks):
            tid = x["task_id"]
            if waits[tid]:
                r = {"task_id": tid, "worker": x["worker"], "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": why}
            elif tid in whole:
                r = whole[tid]
            else:
                r = {"task_id": tid, "worker": x["worker"], "state": "STARTED_INTERRUPTED", "t_start_rel": n / 1024, "n_eval_observed": f"≥ {partials.get(tid, 1)} · 미확인",
                     "elapsed_s": ln["t_stop"] - n / 1024, "interrupt_reason": why}
                if tid in parts:
                    r["structural_partial"] = parts[tid]
            pa.setdefault(x["unit"], []).append(r)
        if skipped:
            verdicts, _, post = after_wave(k + 1, us, pa, t0)
            lines.append({**ident, "supervise_called": False, "reason": why, "units": verdicts, "post_checks": post, "global_stop_returned": why})
            continue
        ln.update(supervise_called=True, reason=None, global_stop=why)
        if edit:
            edit(ln, k + 1)
        again = (p6 or {}).get(k + 1, P6)
        verdicts, basis, post = after_wave(k + 1, us, pa, t0, ln, again, (told or {}).get(k + 1, ()))
        returned = why if why is not None or not post else post_text(post, k + 1)
        assert returned is None or last
        lines.append({**ln, "units": verdicts, "post_checks": post, "global_stop_returned": returned})
        rules.append(one)
        p6s.append(again)
    return on_disk(books(units, hide, pa, lines, rules, p6s, BLANK, dl, HASHES, changed, odd=odd))


'''
_SEEN = '''    ln.update(t_stop=ln["deadline_rel"], worker_deadline={str(w): {"t": ln["t0"] + ln["deadline_rel"], "next_task": ln["task_ids"][1]} for w in range(4)})
'''
_COST = SRC[SRC.index("def cost(ln, one):"):SRC.index("def rule_broke(ln, one):")]
GEN = [
    (SRC[SRC.index("def folder("):SRC.index("def on_disk(made):")], FOLDER_NEW),
    (_SEEN, '''    ended, due = {str(r["task_id"]) for r in ln["_rows"]}, {}
    for t, w in ln["worker_assignment"].items():                      # 그 작업자의 첫 미착수 (reil_c4_monitor.py:166–171)
        if t not in ended:
            due.setdefault(str(w), int(t))
    assert due and not ln["_cut"]
    ln.update(t_stop=ln["deadline_rel"], worker_deadline={w: {"t": ln["t0"] + ln["deadline_rel"], "next_task": due[w]} for w in sorted(due)})
'''),
    ('''    ln["worker_end"].pop("1")
''', '''    ln["worker_end"].pop("1", None)
'''),
    (_COST, '''def cost(ln, one):
    tick, c = rule_tick(4.0, ln["_rows"], ln["t0"], one)[:-1], 1.0      # c 는 행의 wall / n_eval 에서 나온 값이 아니다 (느린 평가를 흉내 낸 수 그대로)
    if tick[2] < 8:
        return memory(ln, one)                                        # 적격 표본이 여덟이 안 되면 비용으로 멈출 수 없다
    left = tick[6]
    tick[5], tick[7] = c, 4.0 + left * MAXFEV * c / 4
    return said_by_the_rule(one, "cost", f"비용 중단 — 고정 비용 투영 now_rel 4.000 + ({left} × maxfev {MAXFEV} × c 1 s/평가) / 작업자 4 = {tick[7]:.3f} s > 잔여 {ln['remaining']:.3f} s "
                            f"(적격 표본 {tick[2]} · wave {ln['wave']})", tick)


def unit_over(ln, one):
    """진행 중인 unit 의 900 s 초과 — 시작했고 덜 끝난 unit 마다 까닭을 적고 앞의 것으로 멈춘다 (reil_c4a_run.py:797–830)."""
    begin, ended = {}, Counter(r["unit"] for r in ln["_rows"])
    for r in ln["_rows"]:
        begin[r["unit"]] = min(begin.get(r["unit"], math.inf), r["t_start_rel"])
    for x, t in ln["_cut"]:
        begin[x["unit"]] = min(begin.get(x["unit"], math.inf), t)
    size = Counter(ln["task_unit"].values())
    begin = {u: begin[u] for u in one["params"]["units"] if u in begin and ended[u] < size[u]}
    now = min(begin.values()) + 900.5
    one["unit_reasons"] = {u: f"unit {u} 900 s 초과 (진행 중) — 첫 시작 {v:.3f} · now_rel {now:.3f} · 미완 {size[u] - ended[u]} (wave {ln['wave']})" for u, v in begin.items() if now - v > 900}
    ln["t_stop"] = now + 0.25
    return said_by_the_rule(one, "unit", next(iter(one["unit_reasons"].values())), rule_tick(now, ln["_rows"], ln["t0"], one)[:-1])


'''),
    ('''    "cost_stop": lambda: halt(cost, lost=CUT),
''', '''    "cost_stop": lambda: folder(AFTER1, 2, cost, (), {1032, 1033, 1034, 1035}, 8),
'''),
    ('''    "slow_unit_in_a_stopped_wave": lambda: folder(ALL_RHO, 0, deadline, lost={893, 894, 895}, done_first=893, slow_unit="J_V|A1|0"),
''', '''    "slow_unit_in_a_stopped_wave": lambda: folder(ALL_RHO, 0, struck_at_902, {893: 3}, {894, 895}, 893, slow_unit="J_V|A1|0"),
'''),
    ('''def never_began(ln, one):
''', '''def struck_at_902(ln, one):
    """한 unit 이 901 s 만에 끝난 바로 뒤, 규칙을 부르기 전에 구조 사건을 읽었다 (reil_c4_monitor.py:286)."""
    ln["t_stop"] = 902.0
    return structural(ln, one)


def never_began(ln, one):
'''),
]
RANDOM_GEN = [
    ('''    kw.update(done_first=frozenset(t for q, i in zip(queue, at) for t in q[:i]),''', '''    if kind == "workers":                                              # 마감을 본 작업자에게는 하던 작업이 없다
        at[0] = min(at[0], len(queue[0]) - 2)
        kw.update(done_first=frozenset(t for q, i in zip(queue, at) for t in q[:i + 1]), partials={}, lost=set())
        return kw, kind, ran
    kw.update(done_first=frozenset(t for q, i in zip(queue, at) for t in q[:i]),'''),
]
FACTS_GEN = [                                                          # 비용 투영의 짝은 완료 여덟부터 지을 수 있다
    ('''cause("비용 투영", J.cost)
''', '''pair("중지의 까닭 — 비용 투영인가, 마감인가", *(lambda s=s: stop2(s, (), {1032, 1033, 1034, 1035}, 8) for s in (J.cost, J.deadline)), WHEN)
'''),
]


def fixed_model():
    m = module(edited(SRC, GEN))
    sys.modules["judge_model_v4"] = m
    sys.modules.pop("field_table_v4", None)
    f = types.ModuleType("facts_v4")
    f.__file__ = str(TOOLS / "facts_v4.py")
    sys.modules["facts_v4"] = f
    exec(compile(edited((TOOLS / "facts_v4.py").read_text(encoding="utf-8"), FACTS_GEN), "facts_v4", "exec"), f.__dict__)
    facts_of[id(m)] = f
    return m, f


ALL = K1 + K2 + K3 + K4 + K5 + K6 + K7


def gen_judges():
    return {"지금 모형": J.judge, "K3": judge_with(*K3), "K6": judge_with(*K6), "일곱 모두": judge_with(*ALL)}


def section_9():
    m, _ = fixed_model()
    judges = gen_judges()
    for k in ("K3", "K6"):
        print(f"{k} — {SAYS[k]}")
    print("· 고치지 않은 정상 기록 (축소 39 · 전체 크기 3) 에 넣으면")
    for k in ("K3", "K6"):
        off = [caught(judges[k], make(), pin) for make, pin in [(f, J.PIN_SMALL) for f in J.NORMAL.values()] + [(f, J.PIN) for f in J.FULL.values()]]
        print(f"    {k}: 받아들임 {off.count('두 항목 모두 참')} / 42 · 거부의 첫 까닭: " + " · ".join(f"{a} {n}" for a, n in Counter(x for x in off if x != "두 항목 모두 참").most_common(6)))
    print("· 짓는 쪽을 고친 정상 기록 (축소 39 · 전체 크기 3)")
    ok, off, wrong = Counter(), {}, Counter()
    for name, make, pin in [(n, f, J.PIN_SMALL) for n, f in m.NORMAL.items()] + [(n, f, J.PIN) for n, f in m.FULL.items()]:
        rec = make()
        for i in audit(rec):
            wrong[RULES[i][0]] += 1
        for k, j in judges.items():
            got = caught(j, rec, pin)
            ok[k] += got == "두 항목 모두 참"
            if got != "두 항목 모두 참":
                off.setdefault(k, []).append(f"{name} [{got}]")
    for k in judges:
        print(f"    {k}: 받아들임 {ok[k]} / 42" + (f" · 거부한 것: {' / '.join(off[k])}" if k in off else ""))
    print("    고친 뒤에도 남는 어긋남 (손대지 않은 관계):", " · ".join(f"{k} {n}" for k, n in wrong.most_common()) or "없음")
    print("· 반례 — 고친 정상 기록을 바탕으로")
    own = [("CM-B5 ③ 남의 작업을 다음 작업으로 적음", "K6", lambda m: m.NORMAL["deadline_seen_by_the_workers"], somebody_elses_task),
           ("CM-B5 (대조) 마감과 끝을 둘 다 알린 작업자 넷 — 고치지 않음", "K6", lambda m: m.NORMAL["deadline_seen_by_the_workers"], lambda rec: None)]
    for name, _, base, fn in COUNTER + MORE + own:
        rec = base(m)()
        fn(rec)
        print(f"    {name}: " + " · ".join(f"{k} [{caught(j, rec)}]" for k, j in judges.items() if k != "지금 모형" or not name.startswith("CM-B3")))
    print("· 기존 거부 (바탕을 고친 정상으로 바꿈)")
    refusals(judges, m, "")
    print("· 헛돈 경우의 변경 ('실패 n 건' 을 하나 늘림) 을 그 글이 있는 정상 기록에")
    for name, make in m.NORMAL.items():
        rec = make()
        hit = next((h for h in (re.search(r"wave [0-9]+ 실패 ([0-9]+) 건", str(ln["global_stop_returned"])) for ln in rec["SUPERVISOR_A"]) if h), None)
        if hit:
            m.reword(hit[0], hit[0].replace(f"실패 {hit[1]} 건", f"실패 {int(hit[1]) + 1} 건"))(rec)
            print(f"    {name}: " + " · ".join(f"{k} [{caught(j, rec)}]" for k, j in judges.items()))


def section_10():
    judges = gen_judges()
    print(f"· 무작위 {N_RANDOM} (짓는 쪽을 고친 것)")
    random_check(judges, random_on(edited(SRC, GEN), RANDOM_GEN), N_RANDOM)
    s = module(edited(edited(SRC, GEN), [(SET_OLD, SET_NEW)]))
    print("· 늦게 읽힌 시작 통지")
    for title, rec in notices(s):
        rec["SUPERVISOR_A"][2]["worker_end"] = {}
        print(f"    {title}: " + " · ".join(f"{k} [{caught(j, rec)}]" for k, j in judges.items()))


def section_11():
    m, f = fixed_model()
    print("· 사실 짝 102 의 두 기록 (짓는 쪽을 고친 것)")
    pairs_check(gen_judges(), f, m)


# ================================================================ 절 12 — 반례 11 개가 무엇을 어긋나게 하는가
START_KEYS, OPTION_KEYS = {"x0", "x_base", "x_first", "task_run_x0"}, {"options", "options_received", "options_generation", "options_error", "maxfev"}
KINDS = {1: "① 시작점이 달라져도 통과", 2: "② 옵션이 달라져도 통과", 3: "③ 인계 목록이 달라져도 통과", 4: "④ 셋 다 그대로 — 다른 칸만", 5: "⑤ 시험의 틈"}


def three(rec):
    """시작점 · 옵션 · 인계가 적힌 칸 전부 → {갈래: {자리: 값}}"""
    out = {"시작점": {}, "옵션": {}, "인계": {}}

    def walk(o, path):
        for k, v in o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ():
            kind = "시작점" if k in START_KEYS else "옵션" if k in OPTION_KEYS else "인계" if k == "handoff" else None
            if kind:
                out[kind][path + (k,)] = v
            else:
                walk(v, path + (k,))
    walk({k: v for k, v in rec.items() if k != "mat"}, ())
    return out


def moved_cells(base, rec):
    """{갈래: (바탕의 칸 수, 값이 바뀐 칸, 사라진 칸, 생긴 칸)}"""
    a, b = three(base), three(rec)
    return {k: (len(a[k]), sum(p in b[k] and not J.eq(v, b[k][p]) for p, v in a[k].items()), sum(p not in b[k] for p in a[k]), sum(p not in a[k] for p in b[k])) for k in a}


def handed(rec):
    """행에서 다시 구한 인계 — 실행 유효성이 참일 때 128 행이 모두 끝났고 행의 시각이 맞고 900 s 안인 unit (reil_c4a_run.py:1547–1580 가운데 행에서 정해지는 것)."""
    if rec["END_RECORD"]["validity"]["valid"] is not True:
        return []
    t0 = {u: ln["t0"] for ln in rec["SUPERVISOR_A"] for u in ln["units"]}
    return sorted(u for u, rows in rec["STORE_A"]["phase_a"].items() if u not in rec["STORE_A"]["not_run"] and len(rows) == 128
                  and all(r["state"] == "COMPLETED" and all(J.row_ok(r, t0[u])) for r in rows) and J.p5_told(rows, t0[u])[0] == "WITHIN_900")


def by_the_rule_copy(rec):
    """waves[].p5_units 를 믿으면 나와야 하는 인계 — 불명이 하나라도 있으면 유효성 거짓 · 인계 0 (:1304–1307 → :1540 → :1554)."""
    odd = [u for w in rec["RULE_A"]["waves"] for u, p in w["p5_units"].items() if p["verdict"] == "UNDETERMINED"]
    return [] if odd else handed(rec)


def section_12():
    m, _ = fixed_model()
    late = module(edited(SRC, [(SET_OLD, SET_NEW)]))
    sys.modules["judge_model_v4"], sys.modules["facts_v4"] = J, F
    changed = {name: (base(J), fn) for name, _, base, fn in COUNTER}
    names = list(changed)

    def after(name):
        base, fn = changed[name]
        a, b = base(), base()
        fn(b)
        rehashed(b, a)
        return name, a, b
    pick_up = lambda *names: [lambda n=n: after(n) for n in names]
    both = lambda kind, n: lambda: (f"정상 {n} (고친 것과 견줌)", getattr(m, kind)[n](), getattr(J, kind)[n]())
    on_time, too_late, _ = notices(late)
    ELEVEN = [("CJ-B2", pick_up(names[0])), ("CJ-B2", pick_up(names[1])), ("CM-B1", pick_up(names[2])), ("CM-B2", pick_up(names[3])), ("CM-B2", pick_up(names[4], names[5])),
              ("CM-B2", [both("NORMAL", "complete"), both("NORMAL", "cost_stop"), both("NORMAL", "unit_over_900_s"), both("FULL", "full_complete")]),
              ("CM-B3", pick_up(names[6])), ("CM-B4", pick_up(names[7])), ("CM-B5", pick_up(names[8], names[9]) + [both("NORMAL", "deadline_seen_by_the_workers")]),
              ("CM-B6", []), ("CM-IF1", [lambda: (too_late[0], on_time[1], too_late[1])])]
    items = load("cases_v4").current_items
    sys.modules["judge_model_v4"], sys.modules["facts_v4"] = J, F
    print("칸 수는 '바탕의 칸 · 값이 바뀐 것 / 사라진 것 / 생긴 것' 이다. 고르는 규칙: 시작점 칸이 바뀌거나 사라짐 → ① · 옵션 칸이 그러함 → ② · 인계가 바뀌었거나 행에서 다시 구한 것과 다름 → ③ · 모두 아님 → ④")
    count = Counter()
    for n, (ident, xs) in enumerate(ELEVEN, 1):
        if not xs:
            print(f"{n:2d} {ident} → {KINDS[5]} — 기록이 아니라 시험 안의 시간 순서다 (4 절)")
            count[5] += 1
            continue
        picks = []
        for make in xs:                                                   # 기록 하나씩 짓고 버린다 (전체 크기의 기록이 커서 함께 들고 있지 않는다)
            gc.collect()
            title, base, rec = make()
            d = moved_cells(base, rec)
            ho, run = sorted(rec["END_RECORD"]["handoff"]["units"]), sorted(rec["RUN_A"]["handoff"]["units"])
            normal = title.startswith("정상 ")
            start, option, hand = (d[k][1] + (0 if normal else d[k][2]) for k in ("시작점", "옵션", "인계"))
            pick = 1 if start else 2 if option else 3 if hand or ho != handed(rec) else 4
            picks.append(pick)
            pin = J.PIN if "full" in title else J.PIN_SMALL
            old = [k for k, ok in items(rec).items() if not ok]
            print(f"{n:2d} {title}")
            print("     " + " · ".join(f"{k} {v[0]:,} · {v[1]}/{v[2]}/{v[3]}" for k, v in d.items())
                  + f" | 인계 {len(sorted(base['END_RECORD']['handoff']['units']))} → {len(ho)} (사본 같음 {ho == run} · 행에서 다시 구한 것과 같음 {ho == handed(rec)} · p5_units 를 믿으면 {len(by_the_rule_copy(rec))})"
                  + f" | 두 항목: {first(J.judge(rec, pin))} | 옛 항목 23 의 거짓: {' · '.join(old) or '없음'}")
            if pick == 1:
                was, now = three(base), three(rec)                        # 한 번만 센다 (되부르는 함수라 부를 때마다 메모리가 쌓인다)
                gone = sorted({".".join(map(str, p[:-1])) for k in ("시작점", "옵션") for p in was[k] if p not in now[k]})
                print("     사라진 자리:", " · ".join(gone))
        assert len(set(picks)) == 1, (ident, picks)
        count[picks[0]] += 1
        print(f"     → {KINDS[picks[0]]}")
    print("합:", " · ".join(f"{KINDS[k]} {count[k]}" for k in KINDS))


def main():
    gc.disable()
    wanted = sys.argv[1:] or [str(i) for i in range(13)]
    for w in wanted:
        t = time.time()
        fn = globals()[f"section_{w}"]
        print(f"\n===== {w} 절 =====", flush=True)
        fn()
        gc.collect()
        print(f"[{w} 절 {time.time() - t:.1f} s]")


if __name__ == "__main__":
    main()
