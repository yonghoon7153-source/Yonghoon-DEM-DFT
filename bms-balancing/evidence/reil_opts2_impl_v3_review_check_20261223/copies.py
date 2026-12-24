"""같은 사실이 적힌 곳들 — 그 일부만 바꾼 모든 조합을 요청서 v3 의 규칙과 고친 규칙의 후보에 넣어 본다 (원장 §220 · 구현이 아니다).

사실 하나가 기록의 n 곳에 적혀 있으면, 하나 이상 n−1 곳 이하만 바꾼 기록은 스스로 어긋난다. 그런 조합 2^n − 2 가지를 모두 만든다.
받아들여지는 조합이 하나라도 있으면 그 곳들은 서로 이어지게 대조되지 않는 것이다. n 곳을 모두 바꾼 기록은 어긋나지 않으므로 따로 적는다.
한 곳씩만 바꾸는 계산 (v3 의 칸 표) 으로는 이것을 볼 수 없다 — 곳마다 '다른 어느 한 곳' 과만 이어져 있어도 모두 걸리기 때문이다.
어긋나지 않거나 결과를 바꾸지 않는 조합은 FINE 에 까닭과 함께 적고, 후보가 받아들인 조합이 그것과 정확히 같은지 단언한다.
표준 라이브러리만 쓰고 커밋된 파일만 읽는다.
usage: python3 -I -B copies.py [bms-balancing 폴더]"""
import gc
import importlib.util
import multiprocessing
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rule_model", HERE / "rule_model.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
J, FIX, U, PT = R.J, R.FIX, R.U, R.PT


def rows(rec, name):
    return [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs] if name == "STORE_A" else rec["ROWS_A"]["rows"]


def row(name, unit, run, fn):
    return lambda rec: fn(next(r for r in rows(rec, name) if r.get("unit") == unit and r.get("run_id") == run))


def by_id(name, tid, fn):
    return lambda rec: fn(next(r for r in rows(rec, name) if r["task_id"] == tid))


def last(fn):
    return lambda rec: fn(rec["SUPERVISOR_A"][-1])


def reasons(name, new):
    def f(rec):
        for r in rows(rec, name):
            if r["state"] != "COMPLETED":
                r["interrupt_reason"] = new
    return f


def end_stop(new):
    return lambda rec: rec["END_RECORD"]["runner"].update(persistent_stop=new)


def drop_partial(name):
    return by_id(name, PT, lambda r: r.pop("structural_partial"))


# ---------------------------------------------------------------- 1. 작업자가 돌려준 부분 기록 — '돌려받지 못함' 으로 바꾼다
def numberless(**kw):
    def f(ln):
        e = ln["structural"][0]
        e["task_id"] = None
        del e["partial"]
        e.update(kw)
        if kw:
            del e["stage"]
    return last(f)


def partial_places(entry):
    return {"감시 줄의 구조 사건": entry, "STORE_A 의 행": drop_partial("STORE_A"), "ROWS_A 의 행": drop_partial("ROWS_A"),
            "감시 줄의 중지 까닭 (감시)": last(lambda ln: ln.update(global_stop=J.SLOW)), "감시 줄의 중지 까닭 (돌려준 것)": last(lambda ln: ln.update(global_stop_returned=J.SLOW)),
            "끝 기록의 중지 까닭": end_stop(J.SLOW), "STORE_A 의 행의 까닭": reasons("STORE_A", J.SLOW), "ROWS_A 의 행의 까닭": reasons("ROWS_A", J.SLOW)}


# ---------------------------------------------------------------- 2. unit 의 900 s 판정 — 초과를 '안' 으로 바꾼다
def handed_over(rec):
    ho = rec["END_RECORD"]["handoff"]
    ho["units"] = sorted(ho["units"] + [U])
    del ho["excluded"][U]


VERDICT = {"감시 줄의 unit 판정": lambda rec: rec["SUPERVISOR_A"][0]["units"][U].update(p5="WITHIN_900"),
           "감시 줄의 사후 검사": lambda rec: rec["SUPERVISOR_A"][0].update(post_checks=[]),
           "RULE_A 의 unit 판정": lambda rec: rec["RULE_A"]["units"][U].update(p5="WITHIN_900"),
           "RULE_A 의 wave 마다의 판정": lambda rec: rec["RULE_A"]["waves"][0]["p5_units"][U].update(verdict="WITHIN_900"),
           "RULE_A 의 사후 검사": lambda rec: rec["RULE_A"].update(post_checks=[]), "인계": handed_over}


# ---------------------------------------------------------------- 3. 실행의 유효성 — 사후 검사 P4 실패로 무효인 실행을 유효로 바꾼다
def p4_failed():
    r = J.folder(J.ALL_RHO, 0, stop=J.SLOW, lost={893, 894, 895}, done_first=893)
    fail = {"wave": 1, "check": "P4", "task_id": 5, "unit": U, "value": {"item": "합성"}}
    ln, rule, end = r["SUPERVISOR_A"][0], r["RULE_A"], r["END_RECORD"]
    ln["units"][U]["p4_ok"] = rule["units"][U]["p4_ok"] = end["validity"]["valid"] = end["runner"]["ok"] = False
    ln["post_checks"], rule["post_checks"], rule["waves"][0]["p4_failures"], end["runner"]["problems"] = [dict(fail)], [dict(fail)], [dict(fail)], ["P4 실패 1 건"]
    ready = end["handoff"]["units"]
    end["handoff"] = {"units": [], "excluded": {**end["handoff"]["excluded"], **{u: ["합성"] for u in ready}}}
    return r


def all_ready(rec):
    end, vs = rec["END_RECORD"], {u: v for ln in rec["SUPERVISOR_A"] for u, v in ln["units"].items()}
    ready = sorted(u for u, v in vs.items() if v["p5"] == "WITHIN_900" and v["p4_ok"] is True)       # 바꾼 뒤의 감시 줄이 말하는 unit
    end["handoff"] = {"units": ready, "excluded": {u: ["합성"] for u in vs if u not in ready}}


VALID = {"감시 줄 (unit 판정과 사후 검사)": lambda rec: (rec["SUPERVISOR_A"][0]["units"][U].update(p4_ok=True), rec["SUPERVISOR_A"][0].update(post_checks=[])),
         "RULE_A (unit · wave · 사후 검사)": lambda rec: (rec["RULE_A"]["units"][U].update(p4_ok=True), rec["RULE_A"]["waves"][0].update(p4_failures=[]), rec["RULE_A"].update(post_checks=[])),
         "끝 기록의 실행기 판정": lambda rec: rec["END_RECORD"]["runner"].update(ok=True, problems=[]),
         "끝 기록의 유효성과 인계": lambda rec: (rec["END_RECORD"]["validity"].update(valid=True), all_ready(rec))}

# ---------------------------------------------------------------- 4. ρ 의 분모 — J_V 의 최소를 절반으로 바꾼다
RHO = "rho|A0|0"


def new_ratio(name):
    def f(rec):
        for r in rows(rec, name):
            if r.get("unit") == RHO:
                r["value"] = max(r["components"]["J_V"] / 0.5, r["components"]["J_D"] / 2.0)
    return f


DEN = {"적힌 분모": lambda rec: rec["STORE_A"]["rho_denominators"].update({RHO: [0.5, 2.0]}),
       "STORE_A 의 최소 행": row("STORE_A", "J_V|A0|0", 0, lambda r: r.update(value=0.5)), "ROWS_A 의 최소 행": row("ROWS_A", "J_V|A0|0", 0, lambda r: r.update(value=0.5)),
       "STORE_A 의 ρ 값": new_ratio("STORE_A"), "ROWS_A 의 ρ 값": new_ratio("ROWS_A")}


# ---------------------------------------------------------------- 5. wave 를 불렀는가 — 부르지 않은 마지막 wave 를 부른 것으로 바꾼다
def new_rule(rec):
    one, n = J.clone(rec["RULE_A"]["rules"][-1]), len(rec["SUPERVISOR_A"])
    one["params"]["wave_id"] = n
    return one


def called_line(ln):
    ln.update(supervise_called=True, reason=None, structural=[], global_stop=ln["global_stop_returned"])


CALLED = {"감시 줄": last(called_line),
          "RULE_A 의 wave": lambda rec: rec["RULE_A"]["waves"][-1].update(supervise_called=True, stop_rule=J.clone(NEW)),
          "RULE_A 의 규칙 목록": lambda rec: rec["RULE_A"]["rules"].append(J.clone(NEW)),
          "끝 기록의 부른 수": lambda rec: rec["END_RECORD"]["runner"].update(supervise_calls=rec["END_RECORD"]["runner"]["supervise_calls"] + 1)}
NEW = new_rule(J.NORMAL["last_wave_not_started"]())

# ---------------------------------------------------------------- 6. wave 의 비용 규칙 — 둘째 wave 의 규칙을 첫째의 사본으로 바꾼다
COST = {"RULE_A 의 규칙 목록": lambda rec: rec["RULE_A"]["rules"].__setitem__(1, J.clone(rec["RULE_A"]["rules"][0])),
        "RULE_A 의 wave": lambda rec: rec["RULE_A"]["waves"][1].update(stop_rule=J.clone(rec["RULE_A"]["waves"][0]["stop_rule"]))}


# ---------------------------------------------------------------- 7. 그 행에 평가가 있었는가 — 있던 평가를 없던 것으로 바꾼다 (두 파일을 함께)
def seen(**kw):
    def f(rec):
        J.on_row(rec, 128 * 3 + 7, lambda r: r.update(kw))
    return f


CALL = {"평가 수": seen(n_eval=0), "첫 인자와 까닭": seen(x_first=None, x_first_note=J.NO_CALL), "종료의 종류": seen(termination="solver_error"),
        "증인의 분류": seen(witness="invalid:SOLVER_ERROR"), "결과 칸 넷": seen(value=None, fun=None, x=None, nfev=None)}

FACTS = [
    ("부분 기록이 돌아왔다 → 돌아오지 않았다 (사건을 지움)", J.NORMAL["stopped"], partial_places(last(lambda ln: ln["structural"].clear()))),
    ("같은 것 (사건의 번호와 부분 기록만 지움)", J.NORMAL["stopped"], partial_places(numberless())),
    ("같은 것 (사건을 작업자의 번호 없는 사건으로 바꿈)", J.NORMAL["stopped"], partial_places(numberless(origin="worker"))),
    ("unit 의 900 s 판정 → 초과를 안으로", R.slow_and_stopped, VERDICT),
    ("실행의 유효성 → P4 실패로 무효인 실행을 유효로", p4_failed, VALID),
    ("ρ 의 분모 → J_V 의 최소를 절반으로", J.NORMAL["complete"], DEN),
    ("wave 를 불렀는가 → 부르지 않은 마지막 wave 를 부른 것으로", J.NORMAL["last_wave_not_started"], CALLED),
    ("wave 의 비용 규칙 → 둘째 wave 의 규칙을 첫째의 사본으로", J.NORMAL["complete"], COST),
    ("행의 평가 → 있던 평가를 없던 것으로", J.NORMAL["complete"], CALL),
]
REASON5 = frozenset(("감시 줄의 중지 까닭 (감시)", "감시 줄의 중지 까닭 (돌려준 것)", "끝 기록의 중지 까닭", "STORE_A 의 행의 까닭", "ROWS_A 의 행의 까닭"))
LATE = {REASON5: "마감으로 멈춘 뒤 부분 기록이 도착한 정상 꼴 (`late_structural_after_the_deadline`) 과 같다 — 어긋나지 않는다"}
SAME = "실행은 여전히 무효이고 인계는 0 이다 — 결과가 바뀌지 않는다"
FINE = {0: LATE, 1: LATE, 2: LATE,
        4: {frozenset(("끝 기록의 실행기 판정",)): SAME, frozenset(("감시 줄 (unit 판정과 사후 검사)", "RULE_A (unit · wave · 사후 검사)")): SAME,
            frozenset(("감시 줄 (unit 판정과 사후 검사)", "RULE_A (unit · wave · 사후 검사)", "끝 기록의 실행기 판정")): SAME},
        8: {frozenset(("종료의 종류", "증인의 분류", "결과 칸 넷")): "평가한 뒤 오류로 끝난 정상 행과 같다 (2026-12-08 기록에 1,899 행) — 어긋나지 않는다"}}
BASE = {}


def one(args):
    k, mask = args
    _, make, places = FACTS[k]
    if k not in BASE:
        BASE[k] = make()
    rec = {n: v if n == "mat" else J.clone(v) for n, v in BASE[k].items()}
    for i, fn in enumerate(places.values()):
        if mask >> i & 1:
            fn(rec)
    return [all(v[0] for v in m.judge(rec).values()) for m in (J, FIX)]


def main():
    gc.disable()
    jobs = [(k, m) for k, (_, _, p) in enumerate(FACTS) for m in range(2 ** len(p))]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        got = dict(zip(jobs, pool.map(one, jobs, chunksize=8)))
    total = [0, 0, 0]
    print("사실마다: 적힌 곳 n · 일부만 바꾼 조합 2^n − 2 · 그 가운데 어긋난 채 받아들인 것 (v3 의 규칙 / 고친 규칙의 후보)")
    for k, (name, _, places) in enumerate(FACTS):
        n, names = len(places), list(places)
        assert got[k, 0] == [True, True], (name, "바탕 기록이 정상이어야 한다")
        part, fine = list(range(1, 2 ** n - 1)), FINE.get(k, {})
        said = {m: frozenset(names[i] for i in range(n) if m >> i & 1) for m in part}
        old, new = [m for m in part if got[k, m][0]], [m for m in part if got[k, m][1]]
        assert {said[m] for m in new} == set(fine) and set(new) <= set(old), (name, [said[m] for m in new])
        old = [m for m in old if said[m] not in fine]
        total = [x + y for x, y in zip(total, (len(part), len(old), len(fine)))]
        print(f"  {name}\n     곳 {n} ({' · '.join(names)})\n     조합 {len(part)} · 어긋난 채 받아들임 {len(old)} / 0 · 모든 곳을 바꾸면 "
              + " / ".join("받아들임" if v else "거부" for v in got[k, 2 ** n - 1]))
        for m in sorted(old, key=lambda m: (bin(m).count("1"), m))[:3]:
            print("       v3 이 받아들인 것: " + " + ".join(x for x in names if x in said[m]))
        for places_, why in fine.items():
            print("       둘 다 받아들이고 그것이 맞는 것: " + " + ".join(x for x in names if x in places_) + " — " + why)
    print(f"합 — 조합 {total[0]} · v3 이 어긋난 채 받아들인 것 {total[1]} · 후보 0 · 둘 다 받아들이고 그것이 맞는 것 {total[2]}")


if __name__ == "__main__":
    main()
