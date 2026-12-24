"""REIL-COBYQA-OPTS-IMPL-v3 두 창 회신의 반례를 요청서 v3 의 규칙 모형에 넣어 본 기록 (원장 §220). 구현이 아니다 — 판정기 v4 와 시험은 아직 없다.

모형은 요청서 v3 의 근거 폴더에 커밋된 judge_model_v3.py 그대로다. 회신에 든 코드는 쓰지 않았고, 반례는 글을 읽고 다시 만들었다.
  A. 두 창의 반례와, 같은 종류로 우리가 더 찾은 것 — v3 의 규칙이 받아들이는가 (받아들이면 빈칸이 맞다)
  B. 고친 규칙의 후보 — A 를 모두 막는가 · 정상 기록과 이미 등록한 거부 경우 89 의 결과가 그대로인가
  C. 등록한 시험을 모두 통과하는 '틀린 판정기' — 줄인 unit 표가 가리는 것. 77 unit 전체 크기의 기록이 잡는가
표준 라이브러리만 쓰고 커밋된 파일만 읽는다.
usage: python3 -I -B rule_model.py [bms-balancing 폴더]"""
import gc
import importlib.util
import multiprocessing
import random
import sys
import types
from pathlib import Path

BMS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
V3 = BMS / "evidence" / "reil_opts2_impl_request_v3_20261223"
TEXT = (V3 / "judge_model_v3.py").read_text(encoding="utf-8")


def model(*changes):
    """모형의 글에서 정한 자리만 바꾼 모듈 — 바꿀 글은 정확히 한 번 나와야 한다."""
    text = TEXT
    for old, new in changes:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    m = types.ModuleType("judge_model_v3")
    m.__file__ = str(V3 / "judge_model_v3.py")
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


J = model()
PT, U = J.PT, "J_V|A1|0"


# ================================================================ A. 반례 — (누가, 이름, 기록을 만드는 함수, 고친 규칙의 후보가 거부해야 할 자리)
def hide_partial(r, tid=PT):
    J.on_row(r, tid, lambda q: q.pop("structural_partial") and None)


def cj_b2():
    r = J.NORMAL["stopped"]()
    e = J.entry(r, PT)
    e["task_id"] = None
    del e["partial"]
    hide_partial(r)
    return r


def cj_b2_as_worker():
    """[C] 의 최소 정정만 넣으면 남는 꼴 — 출처까지 작업자의 것으로 바꾼다. 중지 까닭의 글은 (ours · optimize) 그대로다."""
    r = cj_b2()
    e = r["SUPERVISOR_A"][-1]["structural"][0]
    e["origin"] = "worker"
    del e["stage"]
    return r


def two_events():
    """두 작업이 서로 다른 구조 오류로 멈춘 정상 기록 — 중지 까닭은 첫 사건의 글이다."""
    r = J.NORMAL["two_partials"]()
    e = J.entry(r, 1030)
    e["type"] = "KeyError"
    J.on_part(r, 1030, lambda q: q["stop_error"].__setitem__("type", "KeyError"))
    return r


def first_event_erased():
    r = two_events()
    r["SUPERVISOR_A"][-1]["structural"].pop(0)
    hide_partial(r, 1029)
    return r


def reason_replaced():
    """사건과 부분 기록을 지우고, 해시 목록에 없는 두 파일의 중지 까닭을 '측정 마감' 으로 바꾼다. 행에 적힌 까닭은 그대로다."""
    r = J.NORMAL["stopped"]()
    r["SUPERVISOR_A"][-1]["structural"].clear()
    hide_partial(r)
    ln = r["SUPERVISOR_A"][-1]
    ln["global_stop"] = ln["global_stop_returned"] = r["END_RECORD"]["runner"]["persistent_stop"] = J.SLOW
    return r


def hand_over(r):
    ho = r["END_RECORD"]["handoff"]
    ho["units"] = sorted(ho["units"] + [U])
    del ho["excluded"][U]


def cl_b3():
    r = J.NORMAL["stopped_after_all_rows_finished"]()
    r["SUPERVISOR_A"][0]["units"][U]["p5"] = "WITHIN_900"
    hand_over(r)
    return r


def slow_and_stopped():
    """감시가 마감으로 멈춘 첫 wave 에 900 s 를 넘겨 끝난 unit 이 하나 있는 정상 기록."""
    r = J.folder(J.ALL_RHO, 0, stop=J.SLOW, lost={893, 894, 895}, done_first=893)
    fail = {"wave": 1, "check": "P5", "task_id": None, "unit": U, "value": {"item": "EXCEEDED_900"}}
    r["SUPERVISOR_A"][0]["units"][U]["p5"] = r["RULE_A"]["units"][U]["p5"] = r["RULE_A"]["waves"][0]["p5_units"][U]["verdict"] = "EXCEEDED_900"
    r["SUPERVISOR_A"][0]["post_checks"], r["RULE_A"]["post_checks"] = [dict(fail)], [dict(fail)]
    r["END_RECORD"]["handoff"]["units"].remove(U)
    r["END_RECORD"]["handoff"]["excluded"][U] = ["합성"]
    return r


def verdict_erased_in_the_line():
    r = slow_and_stopped()
    r["SUPERVISOR_A"][0]["units"][U]["p5"] = "WITHIN_900"
    r["SUPERVISOR_A"][0]["post_checks"] = []
    hand_over(r)
    return r


def rule_swapped():
    r = J.NORMAL["last_wave_not_started"]()
    a, b = r["RULE_A"]["waves"][-2:]
    for k in ("supervise_called", "stop_rule"):
        a[k], b[k] = b[k], a[k]
    return r


def rule_copied():
    r = J.NORMAL["complete"]()
    r["RULE_A"]["rules"][1] = J.clone(r["RULE_A"]["rules"][0])
    return r


def nan_at(unit, run, fn):
    def f():
        r = J.NORMAL["complete"]()
        for rs in J.rows_of(r):
            fn(next(q for q in rs if q["unit"] == unit and q["run_id"] == run))
        return r
    return f


NAN = float("nan")
CASES = [
    ("[C] CJ-B2", "번호만 지운 (ours · optimize) 사건 · 그 부분 기록을 세 곳에서 지움", cj_b2, ("start_match", 7, "entry_task")),
    ("[우리]", "위와 같고 사건의 출처를 작업자로 바꿈 (중지 까닭의 글은 그대로)", cj_b2_as_worker, ("start_match", 7, "structural_reason")),
    ("[우리]", "두 사건 가운데 첫 사건과 그 부분 기록을 지움 (중지 까닭은 지운 사건의 글)", first_event_erased, ("start_match", 7, "structural_reason")),
    ("[우리]", "사건과 부분 기록을 지우고 감시 줄과 끝 기록의 까닭을 마감으로 (행에 적힌 까닭은 구조 오류)", reason_replaced, ("start_match", 4, "row_reason")),
    ("[C] CL-B3", "900 s 를 넘긴 unit 의 판정만 WITHIN_900 으로 바꾸고 인계에 넣음 (같은 줄의 사후 검사는 초과)", cl_b3, ("start_match", 4, "unit_verdict")),
    ("[우리]", "감시가 멈춘 wave 에서 판정과 사후 검사를 함께 지우고 인계에 넣음 (RULE_A 는 초과)", verdict_erased_in_the_line, ("start_match", 4, "rule_copy")),
    ("[C] CK-B5", "부른 마지막 wave 와 부르지 않은 wave 의 표지 · 규칙을 맞바꿈", rule_swapped, ("options_binding", 3, "rule_wave")),
    ("[C] CK-B5", "규칙 목록의 둘째를 첫째의 사본으로", rule_copied, ("options_binding", 3, "rule_wave")),
    ("[C] CL-IF1", "유효한 ρ 행의 J_D 성분만 NaN", nan_at("rho|A0|0", 0, lambda q: q["components"].__setitem__("J_D", NAN)), ("start_match", 2, "valid_value")),
    ("[우리]", "분모를 구하는 유효한 J_V 행의 값이 NaN (다섯째 자리)", nan_at("J_V|A0|0", 5, lambda q: q.__setitem__("value", NAN)), ("start_match", 2, "valid_value")),
]

# ================================================================ B. 고친 규칙의 후보 — 요청서 v4 에 넣을지는 1저자가 정한다
FIX = model(
    ("    ran = [u for u in units if u not in nr]\n",
     """    for r in (r for rs in pa.values() for r in rs):
        if r.get("state") == "COMPLETED" and r.get("witness") == "valid":
            c = r.get("components")
            need("valid_value", "", all(type(v) in (int, float) and math.isfinite(v) for v in [r.get("value")] + ([c["J_V"], c["J_D"]] if r.get("objective") == "rho" else [])))
    ran = [u for u in units if u not in nr]
"""),
    ("""            need("unit_verdict", "미완 표시", (ln["units"][u].get("p5") == "INCOMPLETE") == (u in unfinished))
""", """            need("unit_verdict", "미완 표시", (ln["units"][u].get("p5") == "INCOMPLETE") == (u in unfinished))
        why = ln.get("global_stop") if ln["supervise_called"] is True else ln.get("reason")
        need("row_reason", "", all(r.get("interrupt_reason") == why for u in us for r in pa.get(u, []) if r.get("state") != "COMPLETED"))
        post, vs = ln["post_checks"], ln["units"]
        need("unit_verdict", "사후 검사의 P5", {u: v["p5"] for u, v in vs.items() if v["p5"] not in ("WITHIN_900", "INCOMPLETE")} == {f["unit"]: f["value"]["item"] for f in post if f["check"] == "P5"})
        need("unit_verdict", "사후 검사의 P4", {u for u, v in vs.items() if v["p4_ok"] is not True} == {f["unit"] for f in post if f["check"] == "P4" and f["unit"] is not None})
    need("rule_copy", "unit 판정", eq(rec["RULE_A"]["units"], {u: v for ln in ls for u, v in ln["units"].items()}))
    need("rule_copy", "사후 검사", eq(rec["RULE_A"]["post_checks"], [f for ln in ls for f in ln["post_checks"]]))
    need("rule_copy", "wave 마다", len(rec["RULE_A"]["waves"]) == len(ls) and all(
        eq({u: v["verdict"] for u, v in w["p5_units"].items()}, {u: v["p5"] for u, v in ln["units"].items()})
        and eq(w["p4_failures"], [f for f in ln["post_checks"] if f["check"] == "P4"]) for w, ln in zip(rec["RULE_A"]["waves"], ls)))
"""),
    ("""                need("entry_task", "번호 없는 항목에 부분 기록 없음", e.get("partial") is None)
""", """                need("entry_task", "번호 없는 항목의 꼴", "partial" not in e and ((e.get("origin"), e.get("stage")) == ("ours", "stop_rule") or (e.get("origin") == "worker" and "stage" not in e)))
"""),
    ("""        need("structural_missing", "", not str(ln["global_stop_returned"]).startswith("구조 오류") or bool(ln.get("structural")))
""", """        need("structural_missing", "", not str(ln["global_stop_returned"]).startswith("구조 오류") or bool(ln.get("structural")))
        if str(ln["global_stop_returned"]).startswith("구조 오류"):
            e = ln["structural"][0]
            need("structural_reason", "", ln["global_stop_returned"].startswith(f"구조 오류: {e.get('type')} ({e.get('origin')} · {e.get('stage')})"))
"""),
    ("""    need("maxfev", "부르지 않은 wave", all(same(w, "stop_rule", None) for w in rule["waves"] if w.get("supervise_called") is not True))
""", """    need("maxfev", "부르지 않은 wave", all(same(w, "stop_rule", None) for w in rule["waves"] if w.get("supervise_called") is not True))
    need("rule_wave", "차례", eq([w.get("wave") for w in rule["waves"]], list(range(1, len(rule["waves"]) + 1))) and all(w.get("supervise_called") is True for w in rule["waves"][:-1]))
    need("rule_wave", "한 wave 에 규칙 하나", eq(rule["rules"], [w["stop_rule"] for w in called]) and all(same(w["stop_rule"]["params"], "wave_id", w["wave"]) for w in called))
"""),
    ("""                o = start_fields(need, r, x, boxes, "", False)
""", """                o = start_fields(need, r, x, boxes, "", False)
                e = r.get("termination") == "solver_error"
                need("row_result", "", (r.get("witness") == "invalid:SOLVER_ERROR") == e and all((r.get(k, 0) is None) == e for k in ("x", "fun", "nfev")) and (not e or r.get("value", 0) is None))
"""),
    ("""    ho = end["handoff"]
""", """    ho = end["handoff"]
    if end["validity"]["valid"] is True:
        need("valid_pieces", "", end["pre"]["ok"] is True and end["row_integrity_ok"] is True and run["ok"] is True and run["problems"] == []
             and all(f["check"] == "P5" and f["value"]["item"] == "EXCEEDED_900" for ln in ls for f in ln["post_checks"]))
"""),
    ('("mat", "STORE_A", "ROWS_A", "SUPERVISOR_A", "END_RECORD"))', '("mat", "STORE_A", "ROWS_A", "SUPERVISOR_A", "END_RECORD", "RULE_A"))'),
)


def true_reason(r):
    """모형의 정상 기록 가운데 번호 없는 사건이 첫 사건인 것은 중지 까닭의 글이 그 사건의 것이 아니었다 — 감시 모듈이 쓰는 글로 맞춘다 (reil_c4_monitor.py:234 · :288)."""
    ln = r["SUPERVISOR_A"][-1] if r["SUPERVISOR_A"] else {}
    es = ln.get("structural") or []
    if es and str(ln.get("global_stop")).startswith("구조 오류"):
        e, old = es[0], ln["global_stop"]
        new = f"구조 오류: {e.get('type')} ({e.get('origin')} · {e.get('stage')}) {e.get('message')}"
        ln["global_stop"] = ln["global_stop_returned"] = r["END_RECORD"]["runner"]["persistent_stop"] = new
        for rs in J.rows_of(r):
            for q in rs:
                if q.get("interrupt_reason") == old:
                    q["interrupt_reason"] = new
    return r


def no_count():
    """시작점을 적은 뒤 계수기를 만들기 전에 멈춘 부분 기록 — 평가 수의 칸이 없다 (두 창이 함께 말한 꼴)."""
    r = J.NORMAL["stopped_no_call_partial"]()
    J.on_part(r, PT, lambda q: q.pop("n_eval") and None)
    return r


def stopped_in_reeval():
    """최적화가 끝난 뒤의 재평가에서 난 구조 중지."""
    r, why = J.folder(J.AFTER1, 2, stop=J.STOP.replace("optimize", "reeval"), partials={PT: 3}, lost={1030}, done_first=5), {"stage": "reeval"}
    J.entry(r, PT).update(why)
    J.on_part(r, PT, lambda q: q["stop_error"].update(why))
    return r


MORE = {"평가 수의 칸이 없는 부분 기록": no_count, "재평가 단계의 구조 중지": stopped_in_reeval,
        "비용 규칙의 중지": lambda: J.folder(J.AFTER1, 2, stop="비용 — 합성", lost={1029, 1030, 1031, 1032}, done_first=5),
        "작업자의 비정상 종료": lambda: J.folder(J.AFTER1, 2, stop="작업자 1 비정상 종료 (exitcode -9) — 종료 메시지 없음", lost={1029, 1030, 1031, 1032}, done_first=5)}


# ================================================================ C. 틀린 판정기 — 계획 (test_f8) 은 맞고 다른 자리에서만 틀린 것
WRONG = [
    ("[C] CL-B2 — A2 행의 예측에 A0 의 상자를 씀",
     [("""    boxes, hit = {r: m["box"]["boxes"][k] for r, k in BOX_OF.items()}, dict.fromkeys(order, 0)
""", """    boxes, hit = {r: m["box"]["boxes"][BOX_OF["A0"] if r == "A2" else k] for r, k in BOX_OF.items()}, dict.fromkeys(order, 0)
""")]),
    ("[우리] ρ 의 앞 조건을 볼 때 행 번호를 마지막 글자로 읽음",
     [("""        kind, _, row = u.split("|")
""", """        kind, row = u.split("|")[0], u[-1]
""")]),
    ("[우리] 인계 목록을 행 번호의 크기로 늘어놓음 (실행기는 글자 차례)",
     [("""    need("handoff_list", "인계", ho["units"]""", """    ready.sort(key=lambda u: (u.split("|")[:2], int(u.split("|")[2])))
    need("handoff_list", "인계", ho["units"]""")]),
    ("[우리] 중지 뒤의 ρ 인지를 이름의 글자 차례로 가름",
     [("units.index(last) < units.index(u)", "last < u")]),
]


def big_stopped():
    """77 unit — 행 9 의 ρ wave 에서 멈추고 행 10 의 ρ 는 미실행."""
    base = 128 * 44 + 128 * 9
    return J.folder({"rho|A0|10": J.PRE}, 10, partials={base + 5: 3}, lost={base + 6}, done_first=5, units=J.UNITS)


def big_without_the_last_rho():
    """77 unit — 행 10 의 J_D 에 유효한 증인이 없어 그 ρ 만 미실행."""
    return J.folder({"rho|A0|10": J.PRE}, tweak=lambda r: J.solver_error(r, 6) if r["unit"] == "J_D|A0|10" else None, units=J.UNITS)


def verdict(judge, rec, pin):
    return " · ".join(f"{k} " + ("참" if v[0] else f"거짓 {v[1]} {v[2]}") for k, v in judge(rec, pin).items())


FT = None


def load_fields():
    spec = importlib.util.spec_from_file_location("field_table_v3", V3 / "field_table_v3.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def field(args):
    job, want, k = args
    return FT.text(FT.outcome(job, WRONG_JUDGES[k])) == want


WRONG_JUDGES = []


def random_normal(seed):
    g = random.Random(seed)
    kw, kind, ran = RR.normal(g)
    rec = true_reason(RR.finish(RR.J.folder(**kw), kw, kind, g))
    return all(v[0] for v in FIX.judge(rec).values())


def main():
    global FT, RR
    gc.disable()
    print("A. v3 의 규칙에 넣은 결과 / 고친 규칙의 후보에 넣은 결과")
    for who, name, make, want in CASES:
        rec = make()
        old, new = J.judge(rec), FIX.judge(rec)
        first = next(((k, v[1], v[2]) for k, v in new.items() if not v[0]), None)
        print(f"  {who} {name}\n     v3: {verdict(J.judge, rec, J.PIN_SMALL)} / 후보: {verdict(FIX.judge, rec, J.PIN_SMALL)}")
        assert all(v[0] for v in old.values()) and first == want, (name, old, new)
    for name, make in (("두 사건이 있는 정상 기록", two_events), ("감시가 멈춘 wave 에 900 s 를 넘긴 unit 이 있는 정상 기록", slow_and_stopped)):
        assert all(v[0] for m in (J, FIX) for v in m.judge(make()).values()), name
    r = nan_at("rho|A0|0", 0, lambda q: q["components"].__setitem__("J_V", NAN))()
    s = nan_at("J_V|A0|0", 0, lambda q: q.__setitem__("value", NAN))()
    print(f"  견줄 것 — 같은 ρ 행의 J_V 만 NaN: v3 {verdict(J.judge, r, J.PIN_SMALL)} · 분모 행의 첫 자리가 NaN: v3 {verdict(J.judge, s, J.PIN_SMALL)} (자리에 따라 결과가 갈린다)")

    print("B. 고친 규칙의 후보가 정상 기록을 거부하지 않는가")
    for name, make in J.NORMAL.items():
        assert all(v[0] for v in FIX.judge(true_reason(make())).values()), name
    got = FIX.judge(J.NORMAL["stop_rule_event"]())["start_match"]
    print(f"  모형의 정상 기록 {len(J.NORMAL)} 모두 참 (`stop_rule_event` 는 중지 까닭의 글을 감시 모듈이 쓰는 글로 고친 뒤 — 고치기 전에는 {got[1]} {got[2]})")
    for name, make in MORE.items():
        assert all(v[0] for m in (J, FIX) for v in m.judge(make()).values()), name
    print(f"  등록한 17 밖의 정상 꼴 {len(MORE)} ({' · '.join(MORE)}) 모두 참")
    FULL = {"끝까지 돈 실행": J.folder(units=J.UNITS), "행 9 의 ρ 에서 멈춘 실행": big_stopped(), "행 10 의 ρ 만 앞 조건이 없는 실행": big_without_the_last_rho()}
    for name, rec in FULL.items():
        assert all(v[0] for m in (J, FIX) for v in m.judge(rec, J.PIN).values()), name
    print(f"  77 unit 전체 크기의 합성 기록 {len(FULL)} ({' · '.join(FULL)}) 모두 참")
    real = FIX.judge(J.real_run(), J.PIN)
    assert all(v[0] for v in real.values())
    print(f"  2026-12-08 실행 기록 (새 칸만 계산해 채움) 참 — 대조 {real['start_match'][4]['checked']:,}")
    both = []
    for c in J.FOLDER_REFUSE + J.DIRECT_REFUSE:
        got = FIX.judge(*J.build(c))
        if not J.holds(c[1], got):                                     # 적힌 항목의 번호와 이름은 그대로이고, 새 확인 하나가 옵션 항목까지 거짓으로 만든 것만 허락한다
            assert list(c[1]) == ["start_match"] and got["start_match"][1:3] == c[1]["start_match"] and got["options_binding"][1:3] == (3, "rule_wave"), (c[0], got)
            both.append(c[0])
    n = len(J.FOLDER_REFUSE + J.DIRECT_REFUSE)
    print(f"  등록한 거부 경우 {n} — 적힌 항목의 번호와 이름은 모두 그대로. {n - len(both)} 은 결과 전체가 같고, {len(both)} ({' · '.join(both)}) 는 옵션 항목도 함께 거짓이 된다 (3 rule_wave — 시험의 기대값을 두 항목으로 적어야 한다)")
    spec = importlib.util.spec_from_file_location("random_runs_v3", V3 / "random_runs_v3.py")
    RR = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(RR)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        n = 600
        ok = pool.map(random_normal, range(n), chunksize=8)
    print(f"  무작위 정상 실행 {n} (v3 의 근거와 같은 만들기) 가운데 참 {sum(ok)}")
    assert all(ok)

    print("C. 틀린 판정기 — 등록한 시험이 알아채는가 · 전체 크기의 기록이 알아채는가")
    FT = load_fields()
    jobs = FT.all_jobs(FT.paths())
    want = FT.registered(FT.json.loads(FT.TABLE.read_text(encoding="utf-8")), jobs)
    for name, changes in WRONG:
        WRONG_JUDGES.append(model(*changes).judge)
    cases = [(c[1], *J.build(c)) for c in J.FOLDER_REFUSE + J.DIRECT_REFUSE]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for k, (name, _) in enumerate(WRONG):
            judge = WRONG_JUDGES[k]
            normal = sum(all(v[0] for v in judge(make()).values()) for make in J.NORMAL.values())
            refuse = sum(J.holds(w, judge(rec, pin)) for w, rec, pin in cases)
            fields = sum(pool.map(field, [(j, t, k) for j, t in want.items()], chunksize=16))
            print(f"  {name}\n     등록한 시험: 정상 {normal} / {len(J.NORMAL)} · 거부 {refuse} / {len(cases)} · 칸 표 {fields} / {len(want)} 이 기대대로 (모두 통과 = 알아채지 못함)")
            for full, rec in FULL.items():
                print(f"     전체 크기 — {full}: {verdict(judge, rec, J.PIN)}")
            assert normal == len(J.NORMAL) and refuse == len(cases) and fields == len(want)
            assert any(not v[0] for rec in FULL.values() for v in judge(rec, J.PIN).values())


RR = None
if __name__ == "__main__":
    main()
