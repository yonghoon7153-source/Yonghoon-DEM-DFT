"""REIL-COBYQA-OPTS-IMPL-v2 회신 대조용 모형 — 구현이 아니다. 요청서 v2 §4-7 의 판정 규칙을 글자대로 옮긴 작은 모형으로, §6-1 의 경우 목록이 그 규칙을 붙잡는지, 두 창이 든 반례가
실제로 빠져나가는지, 최소 정정을 넣으면 막히고 정상 기록은 그대로 받아들여지는지 본다. 표준 라이브러리만 쓰고 커밋된 파일만 읽는다 (venv · numpy · COBYQA · 시험 · 게이트를 부르지 않는다).
판정기 v4 와 시험은 아직 없다 — 여기 결과는 '글로 적은 규칙과 경우 목록' 에 대한 것이지 만든 코드의 시험이 아니다.
행은 봉인 시작점으로 만든 합성 행이다 (요청서의 작은 unit 표 11). 파일의 바이트는 짧은 표지로 대신한다. `fix` 를 켠 규칙은 v3 에 넣을 후보를 미리 재 본 것이다 (1저자 결정 전).
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_v2_review_check_20261223/rule_model.py"""
import contextlib
import io
import json
import math
import multiprocessing
import pickle
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[1]
with contextlib.redirect_stdout(io.StringIO()):
    D = runpy.run_path(str(BMS / "evidence/reil_opts2_impl_request_v2_20261223/design_calc_v2.py"))
plan, predict, BOX, SMALL, UNITS, START, j0_of, canon = (D[k] for k in ("plan", "predict_start", "BOX", "SMALL", "UNITS", "START", "j0_of", "canon"))
ID = ("run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")
FIVE = ("x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected")
OPT = {"disp": "False", "f_target": "-inf", "feasibility_tol": "1e-12", "final_tr_radius": "1e-06", "initial_tr_radius": "0.1", "maxfev": "2000",
       "maxiter": "4000", "scale": "True"}
IMPL = ("cobyqa/framework.py", "cobyqa/main.py", "cobyqa/models.py", "cobyqa/problem.py", "_cobyqa_py.py")
PRED = {(r, s, i): {k: v for k, v in predict(START[r, s][i], *BOX[r]).items() if k in FIVE} for r in ("A0", "A1", "A2") for s in (0, 1) for i in range(64)}
GATE = {"J_Vs|A0|0": {"category": "NOT_RUN:ENDPOINT_GATE"}}
STOP = "구조 오류: …"


def clone(o):
    return pickle.loads(pickle.dumps(o, -1))


# ---------------------------------------------------------------- 정상 기록 만들기
def done(x, n_eval=5):
    r = {k: x[k] for k in ("task_id",) + ID}
    r.update(clone(PRED[x["region"], x["seed"], x["run_id"] % 64]), state="COMPLETED", n_eval=n_eval, termination="converged", witness="valid",
             value=1.0 + x["run_id"] / 1000, options_received=dict(OPT), x_first=None, x_first_note=None)
    r["x_first"] = list(r["x_base"])
    return r


def unseen(r):
    r.update(n_eval=0, termination="solver_error", witness="invalid:SOLVER_ERROR", value=None, x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")
    return r


def part(x, n_eval=3):
    r = done(x, n_eval)
    for k in ("state", "termination", "witness", "value"):
        r.pop(k)
    if n_eval == 0:
        r.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")
    return r


def folder(not_run=GATE, stop_wave=None, partials=(), lost=(), unstarted=(), no_witness=(), unseen_rows=(), seen_only=None, stop=STOP):
    """실행 기록 하나. partials = {작업 번호: 부분 기록의 평가 수} (중지한 wave) · lost = 돌려받지 못한 작업 · unstarted = 부르지 않은 wave 의 unit ·
    seen_only = 중지한 wave 에서 완료한 작업의 수 (나머지는 시작 안 함)."""
    p = plan(SMALL, not_run)
    if stop_wave is not None:
        p = p[:stop_wave + 1]
    partials = dict(partials)
    pa, lines = {}, []
    for k, tasks in enumerate(p):
        called = tasks[0]["unit"] not in unstarted
        last = stop_wave == k
        t = {str(x["task_id"]): x for x in tasks}
        ln = {"wave": k + 1, "supervise_called": called, "reason": None if called else "남은 시간이 모자람", "n_tasks": len(tasks), "first_unit": tasks[0]["unit"],
              "task_ids": [tasks[0]["task_id"], tasks[-1]["task_id"]], "task_unit": {i: x["unit"] for i, x in t.items()},
              "task_run_x0": {i: [x["run_id"], list(x["x0"])] for i, x in t.items()}, "worker_assignment": {i: x["worker"] for i, x in t.items()},
              "global_stop_returned": stop if last else (None if called else "남은 시간이 모자람"), "post_checks": [], "units": {}}
        if called:
            ln.update(structural=[], owned_alive_after=0, drain_ok=True)
        for n, x in enumerate(tasks):
            tid = x["task_id"]
            if not called or (last and tid not in partials and tid not in lost and seen_only is not None and n >= seen_only):
                r = {"task_id": tid, "worker": x["worker"], "state": "NOT_STARTED", "interrupt_reason": ln["global_stop_returned"]}
            elif last and (tid in partials or tid in lost):
                r = {"task_id": tid, "worker": x["worker"], "state": "STARTED_INTERRUPTED", "n_eval_observed": f"≥ {partials.get(tid, 1)} · 미확인",
                     "interrupt_reason": stop}
                if tid in partials:
                    r["structural_partial"] = part(x, partials[tid])
                    ln["structural"].append({"task_id": tid, "kind": "structural", "partial": clone(r["structural_partial"])})
            else:
                r = done(x)
                if x["unit"] in no_witness:
                    r.update(witness="invalid:SOLVER_ERROR", termination="solver_error", value=None)
                if (x["unit"], x["run_id"]) in unseen_rows:
                    unseen(r)
            pa.setdefault(x["unit"], []).append(r)
        lines.append(ln)
    ran = [u for tasks in p for u in dict.fromkeys(x["unit"] for x in tasks)]
    full = [u for u in ran if all(r["state"] == "COMPLETED" for r in pa[u])]
    for ln in lines:
        for u in dict.fromkeys(ln["task_unit"].values()):
            ln["units"][u] = {"p4_ok": True, "p5": "WITHIN_900" if u in full else "INCOMPLETE"}
    den = {u: [j0_of(pa[f"{o}|A0|{u.split('|')[2]}"]) for o in ("J_V", "J_D")] for u in ran if u.startswith("rho|")}
    meta = {"generation": "v2", "sealed_sha256": "opt2", "seal_manifest_sha256": "man2", "passed": dict(OPT)}
    calls = sum(ln["supervise_called"] for ln in lines)
    return {"store": {"schema": "store-v2", "planned_units": list(SMALL), "not_run": clone(not_run), "phase_a": pa, "rho_denominators": den, "options": clone(meta)},
            "rows": [clone(r) for u in ran for r in pa[u]], "lines": lines,
            "header": {"maxfev": 2000, "options": dict(clone(meta), maxfev=2000), "identity": {"options_generation": "v2", "manifest_sha256_actual": "man2"}},
            "end": {"schema": "end-v2", "options": clone(meta), "options_error": None, "prep_exceeded": False, "waves": len(lines), "handoff": sorted(full),
                    "runner": {"calls": len(lines), "supervise_calls": calls, "persistent_stop": lines[-1]["global_stop_returned"] if lines else None}},
            "rule": [{"maxfev": 2000} for ln in lines if ln["supervise_called"]],
            "mat": {"seal_man": "man2", "arr_man": "arr", "box": "box", "box_in_seal": "box", "npy": "npy", "npy_in_seal": "npy", "npy_in_arr": "npy", "npy_in_box": "npy",
                    "opt": "opt2", "opt_in_seal": "opt2"},
            "table": {"names": sorted(OPT), "planned": dict(OPT), "documented": True, "all_documented": True, "accepted": True, "impl": list(IMPL)}}


# ---------------------------------------------------------------- 요청서 v2 §4-7 의 두 항목 — 확인마다 이름을 붙여 하나씩 끌 수 있다
class Bad(Exception):
    pass


def judge(rec, skip=frozenset(), fix=False, units=SMALL, pin=("man2", "opt2")):
    """→ ({항목: (참 / 거짓, 걸린 번호, 확인의 이름)}, 지나간 확인의 이름). fix = 두 창의 최소 정정과 우리가 더한 것을 넣은 규칙."""
    used, out = [], {}
    for item, f, pre in (("start_match", _start, "S"), ("options_binding", _options, "O")):
        def need(n, name, ok, pre=pre):
            used.append(f"{pre}{n} {name}")
            if not ok and used[-1] not in skip:
                raise Bad(n, used[-1])
        try:
            f(rec, need, units, pin, fix)
            out[item] = (True, None, None)
        except Bad as e:
            out[item] = (False, e.args[0], e.args[1])
    return out, used


def six(need, n, r, x, partial=False, tag=""):
    """§4-7 의 6 — 한 행의 시작점. partial 이면 7 이 6 의 규칙을 쓰는 것 (평가 수가 없으면 0 · termination 은 보지 않음)."""
    want = PRED[x["region"], x["seed"], x["run_id"] % 64]
    typ = (isinstance(r.get("x_base"), list) and all(type(v) is float for v in r["x_base"]) and isinstance(r.get("start_moved"), list)
           and all(type(v) is bool for v in r["start_moved"]) and type(r.get("start_moved_any")) is bool
           and all(isinstance(r.get(k), list) and all(type(v) is int for v in r[k]) for k in ("start_fixed", "start_projected")))
    need(n, tag + "형", typ)
    for k in FIVE:
        need(n, tag + k, r.get(k) == want[k])
    ne = r.get("n_eval", 0 if partial else None)
    need(n, tag + "평가 수의 형", type(ne) is int and ne >= 0)
    if ne:
        xf = r.get("x_first")
        need(n, tag + "x_first = x_base", isinstance(xf, list) and all(type(v) is float for v in xf) and xf == r.get("x_base"))
        need(n, tag + "관측한 행의 까닭 null", r.get("x_first_note", 0) is None)
        return True
    if not partial:
        need(n, tag + "평가 0 은 solver_error", r.get("termination") == "solver_error")
    need(n, tag + "평가 0 은 x_first null", r.get("x_first", 0) is None)
    need(n, tag + "평가 0 은 까닭 있음", isinstance(r.get("x_first_note"), str) and r["x_first_note"] != "")
    return False


def _start(rec, need, units, pin, fix):
    m, s, ls = rec["mat"], rec["store"], rec["lines"]
    need(1, "봉인 MANIFEST", m["seal_man"] == pin[0])
    need(1, "배열 MANIFEST", m["arr_man"] == "arr")
    need(1, "상자 파일", m["box"] == m["box_in_seal"])
    for k in ("npy_in_seal", "npy_in_arr", "npy_in_box"):
        need(1, k, m["npy"] == m[k])
    nr, pa = s["not_run"], s["phase_a"]
    if not rec["end"]["waves"] and not (s["planned_units"] or pa or rec["rows"] or ls or rec["end"]["handoff"]):
        if fix:
            need(8, "+ wave 0 의 근거", nr == {} and rec["end"].get("prep_exceeded") is True)
        return                                        # 볼 행 없음 — 1 만 본다
    need(2, "planned_units", s["planned_units"] == units)
    need(2, "중지는 마지막 줄에만", not any(ln["global_stop_returned"] for ln in ls[:-1]))
    for u in units:
        kind, why = u.split("|")[0], (nr.get(u) or {}).get("category")
        if kind == "J_Vs":
            need(2, "J_Vs 의 까닭", why == "NOT_RUN:ENDPOINT_GATE")
        elif kind in ("J_V", "J_D"):
            need(2, "J_V · J_D 는 미실행 불가", u not in nr)
        elif u in nr:
            need(2, "ρ 미실행의 까닭", why == "NOT_RUN:RHO_PRECONDITION")
            need(2, "ρ 미실행의 선행 조건", D["rho_blocked"](u, units, s, ls))
        elif fix:
            need(2, "+ 돈 ρ 의 선행 조건", not D["rho_blocked"](u, units, s, ls))
            need(2, "+ ρ 의 분모", s["rho_denominators"].get(u) == [j0_of(pa.get(f"{o}|A0|{u.split('|')[2]}", [])) for o in ("J_V", "J_D")])
    if fix:
        need(2, "+ 중지가 끝 기록과 같음", rec["end"]["runner"]["persistent_stop"] == (ls[-1]["global_stop_returned"] if ls else None))
    p = plan(units, nr)
    need(4, "줄 수", len(ls) == len(p))
    for k, (ln, tasks) in enumerate(zip(ls, p)):
        t = {str(x["task_id"]): x for x in tasks}
        for key, v in (("wave", k + 1), ("n_tasks", len(tasks)), ("first_unit", tasks[0]["unit"]), ("task_ids", [tasks[0]["task_id"], tasks[-1]["task_id"]]),
                       ("task_unit", {i: x["unit"] for i, x in t.items()}), ("task_run_x0", {i: [x["run_id"], x["x0"]] for i, x in t.items()}),
                       ("worker_assignment", {i: x["worker"] for i, x in t.items()})):
            need(4, key, ln[key] == v)
    if fix:
        state = {r["task_id"]: r["state"] for rs in pa.values() for r in rs}
        for ln, tasks in zip(ls, p):
            if ln["supervise_called"] is True:
                need(4, "+ 부른 줄에 구조 목록", isinstance(ln.get("structural"), list))
            else:
                need(4, "+ 부르지 않은 줄의 모양", ln["supervise_called"] is False and bool(ln["reason"]) and bool(ln["global_stop_returned"]) and not ln.get("structural")
                     and all(state.get(x["task_id"]) == "NOT_STARTED" for x in tasks) and all(v["p5"] == "INCOMPLETE" for v in ln["units"].values()))
        run = rec["end"]["runner"]
        need(4, "+ 부른 횟수", run["supervise_calls"] == sum(ln["supervise_called"] is True for ln in ls) and run["calls"] == rec["end"]["waves"] == len(ls))
    by, order, wave_of = {}, [], {}
    for k, tasks in enumerate(p):
        for x in tasks:
            if x["unit"] not in by:
                order.append(x["unit"])
            by.setdefault(x["unit"], []).append(x)
            wave_of[x["task_id"]] = k
    need(5, "unit 집합", set(pa) == set(order))
    for u in order:
        need(5, "작업 번호의 순서", [r["task_id"] for r in pa.get(u, [])] == [x["task_id"] for x in by[u]])
        for r, x in zip(pa.get(u, []), by[u]):
            if r["state"] == "COMPLETED":
                for k in ID:
                    need(5, k, r.get(k) == x[k])
    joined = [r for u in order for r in pa.get(u, [])]
    need(5, "ROWS_A = STORE_A", canon(rec["rows"]) == canon(joined) if fix else rec["rows"] == joined)
    seen, checked, observed, ok_rows = {}, 0, 0, {}
    for u in order:
        for r, x in zip(pa.get(u, []), by[u]):
            if r["state"] == "COMPLETED":
                o = six(need, 6, r, x)
                checked, observed = checked + 1, observed + o
                ok_rows[u] = ok_rows.get(u, 0) + 1
                seen[u] = seen.get(u, 0) + o
    task = {x["task_id"]: x for u in order for x in by[u]}
    row = {r["task_id"]: r for u in order for r in pa.get(u, [])}
    hits = {}
    for k, ln in enumerate(ls):
        for e in ln.get("structural") or []:
            tid = e.get("task_id")
            if tid is None:
                continue
            if fix:
                need(7, "+ 항목 번호의 형", type(tid) is int)
            hits[tid] = hits.get(tid, 0) + 1
            need(7, "항목의 작업이 계획에", tid in task and wave_of.get(tid) == k)
            need(7, "partial 은 dict", isinstance(e.get("partial"), dict))
            r = row.get(tid) or {}
            need(7, "행의 상태", r.get("state") == "STARTED_INTERRUPTED")
            need(7, "두 사본이 같음", canon(e.get("partial")) == canon(r.get("structural_partial")) if fix else e.get("partial") == r.get("structural_partial"))
    for tid, r in row.items():
        if "structural_partial" in r:
            need(7, "행 → 항목 하나", hits.get(tid) == 1)
            if isinstance(r["structural_partial"], dict) and tid in task:
                if fix:
                    q, x = r["structural_partial"], task[tid]
                    for k in ("task_id",) + ID:
                        need(7, f"+ 부분: {k}", canon(q.get(k)) == canon(x[k]))
                    low = re.fullmatch(r"≥ ([0-9]+) · 미확인", r.get("n_eval_observed") or "")
                    need(7, "+ 부분: 평가 수 ≥ 감시 하한", low is not None and q.get("n_eval", 0) >= int(low.group(1)))
                o = six(need, 7, r["structural_partial"], task[tid], partial=True, tag="부분: ")
                checked, observed = checked + 1, observed + o
    for u in rec["end"]["handoff"]:
        need(8, "인계 unit 완료 128", ok_rows.get(u) == 128)
        need(8, "인계 unit 관측 하나 이상", seen.get(u, 0) >= 1)
    need(8, "대조한 행이 있음", checked > 0)
    if not fix:                                       # 고친 규칙에서는 인계할 unit 마다의 확인만 남긴다 (첫 wave 에서 평가 전에 멈춘 정상 중지)
        need(8, "관측 일치가 있음", observed > 0)


def _options(rec, need, units, pin, fix):
    m, t, s, h, e = rec["mat"], rec["table"], rec["store"], rec["header"], rec["end"]
    need(1, "봉인 MANIFEST", m["seal_man"] == pin[0])
    need(1, "옵션 표 = 적어 둔 값", m["opt"] == pin[1])
    need(1, "옵션 표 = MANIFEST 의 항목", m["opt"] == m["opt_in_seal"])
    need(2, "이름 여덟", t["names"] == sorted(OPT))
    need(2, "planned", t["planned"] == OPT)
    need(2, "documented", t["documented"] is True)
    need(2, "all_documented", t["all_documented"] is True)
    need(2, "accepted", t["accepted"] is True)
    need(2, "구현 파일 이름", sorted(t["impl"]) == sorted(IMPL))
    for tag, d in (("HEADER", h["options"]), ("STORE_A", s["options"]), ("END_RECORD", e["options"])):
        for k, v in (("generation", "v2"), ("sealed_sha256", pin[1]), ("seal_manifest_sha256", pin[0]), ("passed", OPT)):
            need(3, f"{tag}.{k}", d.get(k) == v)
    need(3, "options_error", e.get("options_error") is None)
    if fix:
        need(3, "+ options_error 칸이 있음", "options_error" in e)
        for tag, v in [("HEADER.options.maxfev", h["options"].get("maxfev")), ("HEADER.maxfev", h.get("maxfev"))] + [("규칙의 maxfev", q.get("maxfev")) for q in rec["rule"]]:
            need(3, "+ " + tag, type(v) is int and v == 2000)
    need(4, "identity 의 세대", h["identity"]["options_generation"] == "v2")
    need(4, "identity 의 MANIFEST", h["identity"]["manifest_sha256_actual"] == pin[0])
    need(5, "STORE_A 스키마", s["schema"] == "store-v2")
    need(5, "END_RECORD 스키마", e["schema"] == "end-v2")
    for r in (r for rs in s["phase_a"].values() for r in rs):
        if r["state"] == "COMPLETED":
            need(6, "완료 행", r["options_received"] == OPT)
        elif "structural_partial" in r:
            need(6, "부분 기록", isinstance(r["structural_partial"], dict) and r["structural_partial"].get("options_received") == OPT)


# ---------------------------------------------------------------- §6-1 의 경우 목록
def find(rec, tid):
    return next(r for rs in rec["store"]["phase_a"].values() for r in rs if r["task_id"] == tid)


def on(rec, tid, fn, copies):
    """한 행을 바꾼다 — copies 1 = STORE_A 만 · 2 = ROWS_A 도 · 3 = 감시 줄의 사본도 (부분 기록)."""
    fn(find(rec, tid))
    if copies >= 2:
        fn(next(r for r in rec["rows"] if r["task_id"] == tid))


def on_part(rec, tid, fn, copies):
    fn(find(rec, tid)["structural_partial"])
    if copies >= 2:
        fn(next(r for r in rec["rows"] if r["task_id"] == tid)["structural_partial"])
    if copies >= 3:
        fn(next(e for ln in rec["lines"] for e in ln.get("structural") or [] if e["task_id"] == tid)["partial"])


def shift(key):
    def f(r):
        r[key] = [r[key][0] + 0.001] + r[key][1:]
    return f


def both_x(r):
    r["x_base"] = [r["x_base"][0] + 0.001] + r["x_base"][1:]
    r["x_first"] = list(r["x_base"])


def swap_ids(rec):
    for rs in (rec["store"]["phase_a"]["J_V|A0|0"], rec["rows"]):
        a, b = (next(r for r in rs if r["task_id"] == t) for t in (0, 1))
        for k in ("run_id", "x0"):
            a[k], b[k] = b[k], a[k]


def order_in_unit(rec, copies):
    a, b = (find(rec, t) for t in (5, 6))
    rs = rec["store"]["phase_a"]["J_V|A0|0"]
    i, j = rs.index(a), rs.index(b)
    rs[i], rs[j] = rs[j], rs[i]
    if copies >= 2:
        rec["rows"][i], rec["rows"][j] = rec["rows"][j], rec["rows"][i]


def unit_swap(rec, copies):
    pa = rec["store"]["phase_a"]
    pa["J_V|A0|0"], pa["J_V|A1|0"] = pa["J_V|A1|0"], pa["J_V|A0|0"]
    if copies >= 2:
        rec["rows"][0:128], rec["rows"][128:256] = rec["rows"][128:256], rec["rows"][0:128]


def dup(rec, copies):
    rs = rec["store"]["phase_a"]["J_V|A0|0"]
    rs[9] = clone(rs[8])
    if copies >= 2:
        rec["rows"][9] = clone(rec["rows"][8])


def drop(rec, copies):
    u = list(rec["store"]["phase_a"])[-1]
    rec["store"]["phase_a"][u].pop()
    if copies >= 2:
        rec["rows"].pop()


def setter(*path, value):
    def f(rec):
        d = rec
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
    return f


BASE = {"complete": folder(), "stopped": folder(dict(GATE, **{"rho|A0|2": {"category": "NOT_RUN:RHO_PRECONDITION"}}), stop_wave=2, partials={1025: 3}, lost=(1026,), seen_only=1)}
assert BASE["stopped"]["lines"][-1]["first_unit"] == "rho|A0|1" and BASE["stopped"]["lines"][-1]["task_ids"][0] == 1024 and len(BASE["complete"]["rows"]) == 1280
PT = 1025
NOTE = "까닭"


def hidden(units, category, base="complete"):
    nr = dict(GATE, **{u: {"category": category} for u in units})
    if base == "stopped":
        nr["rho|A0|2"] = {"category": "NOT_RUN:RHO_PRECONDITION"}
        r = folder(nr, stop_wave=1, partials={896 + 1: 3}, lost=(896 + 2,), seen_only=1)
        assert r["lines"][-1]["first_unit"] == "rho|A0|1"
        return r
    return folder(nr)


def cases(copies, partial_copies):
    """요청서 v2 §6-1 의 거부 경우 42 (26 + 1 + 15) — (이름, 항목, 걸려야 하는 번호, 기록). copies = 행을 바꿀 때 고치는 파일 수 · partial_copies = 부분 기록의 사본 수."""
    C = []

    def add(name, item, n, fn, base="complete"):
        rec = clone(BASE[base])
        got = fn(rec)
        C.append((name, item, n, rec if got is None else got))
    S, O = "start_match", "options_binding"
    add("box_file", S, 1, setter("mat", "box", value="다른 상자"))
    add("npy_file", S, 1, setter("mat", "npy", value="다른 npy"))
    add("arrays_manifest", S, 1, setter("mat", "arr_man", value="다른 목록"))
    add("unit_hidden_wrong_reason", S, 2, lambda r: hidden(["J_V|A1|0"], "NOT_RUN:ENDPOINT_GATE"))
    add("unit_hidden_data_gate", S, 2, lambda r: hidden(["J_D|A0|1", "rho|A0|1"], "NOT_RUN:JD_EMPTY_MASK"))
    add("rho_hidden", S, 2, lambda r: hidden(["rho|A0|1"], "NOT_RUN:RHO_PRECONDITION"))
    add("rho_hidden_before_the_stop", S, 2, lambda r: hidden(["rho|A0|0"], "NOT_RUN:RHO_PRECONDITION", "stopped"))
    add("supervisor_x0", S, 4, lambda r: r["lines"][0]["task_run_x0"]["3"][1].__setitem__(0, 0.7))
    add("pair_swap", S, 5, swap_ids)
    add("unit_swap", S, 5, lambda r: unit_swap(r, copies))
    add("row_order_in_unit", S, 5, lambda r: order_in_unit(r, copies))
    add("duplicate_row", S, 5, lambda r: dup(r, copies))
    add("missing_row", S, 5, lambda r: drop(r, copies))
    add("rows_a_only", S, 5, lambda r: r["rows"][77].__setitem__("value", 0.5))
    row = [("x_base_and_x_first_changed", 6, both_x), ("x_first_only", 6, shift("x_first")),
           ("moved_flag_only", 6, lambda q: q.__setitem__("start_moved", [not q["start_moved"][0]] + q["start_moved"][1:])),
           ("no_call_with_value", 6, lambda q: (unseen(q), q.__setitem__("x_first", list(q["x_base"])))[0:0]),
           ("no_call_without_note", 6, lambda q: (unseen(q), q.__setitem__("x_first_note", None))[0:0]),
           ("no_call_but_converged", 6, lambda q: (unseen(q), q.__setitem__("termination", "converged"))[0:0]),
           ("evaluated_without_value", 6, lambda q: q.__setitem__("x_first", None))]
    for name, n, fn in row:
        add(name, S, n, lambda r, fn=fn: on(r, 40, fn, copies))
    add("partial_x_base_and_x_first_changed", S, 7, lambda r: on_part(r, PT, both_x, partial_copies), "stopped")

    def lose_row(r):
        find(r, PT).pop("structural_partial")
        if copies >= 2:
            next(q for q in r["rows"] if q["task_id"] == PT).pop("structural_partial")
    add("partial_missing_in_row", S, 7, lose_row, "stopped")
    add("partial_missing_in_line", S, 7, lambda r: r["lines"][-1].__setitem__("structural", []), "stopped")
    add("partial_no_call_with_value", S, 7, lambda r: on_part(r, PT, lambda q: q.__setitem__("n_eval", 0), partial_copies), "stopped")
    add("unit_never_observed", S, 8, lambda r: folder(unseen_rows={("J_V|A1|0", i) for i in range(128)}))
    add("nothing_checked", S, 8, lambda r: folder(dict(GATE, **RHO3), stop_wave=0, partials={}, lost=(0, 1, 2, 3), seen_only=0))
    add("seal_manifest", "both", 1, setter("mat", "seal_man", value="다른 봉인"))
    add("options_file", O, 1, setter("mat", "opt", value="다른 표"))
    for name, k, v in (("planned_value", "planned", dict(OPT, final_tr_radius="1e-05")), ("documented_false", "documented", False), ("accepted_false", "accepted", False),
                       ("implementation_names", "impl", IMPL[:4])):
        add(name, O, 2, setter("table", k, value=v))
    for name, f in (("header_options", "header"), ("store_options", "store"), ("end_options", "end")):
        add(name, O, 3, setter(f, "options", "passed", value=dict(OPT, initial_tr_radius="1.0")))

    def everywhere(r):
        w = dict(OPT, final_tr_radius="1e-05")
        for f in ("header", "store", "end"):
            r[f]["options"]["passed"] = dict(w)
        for q in [q for rs in r["store"]["phase_a"].values() for q in rs] + r["rows"]:
            q["options_received"] = dict(w)
    add("one_value_everywhere", O, 3, everywhere)
    add("header_generation", O, 4, setter("header", "identity", "options_generation", value="v1"))
    add("store_schema_v1", O, 5, setter("store", "schema", value="store-v1"))
    add("end_schema_v1", O, 5, setter("end", "schema", value="end-v1"))
    old = dict(OPT, initial_tr_radius="1.0")
    add("one_row", O, 6, lambda r: on(r, 40, lambda q: q.__setitem__("options_received", dict(old)), copies))
    add("one_partial", O, 6, lambda r: on_part(r, PT, lambda q: q.__setitem__("options_received", dict(old)), partial_copies), "stopped")
    return C


def waves_zero(**kw):
    r = clone(BASE["complete"])
    r["store"].update(planned_units=[], not_run={}, phase_a={}, rho_denominators={})
    r.update(rows=[], lines=[], rule=[])
    r["end"].update(waves=0, handoff=[], prep_exceeded=True, runner={"calls": 0, "supervise_calls": 0, "persistent_stop": None})
    r["end"].update({k: v for k, v in kw.items() if k in r["end"]})
    r["store"].update({k: v for k, v in kw.items() if k in r["store"]})
    return r


NOT_RUN = {"category": "NOT_RUN:RHO_PRECONDITION"}
RHO3 = {f"rho|A0|{i}": NOT_RUN for i in range(3)}
ACCEPT = {"waves_zero": waves_zero, "complete": lambda: BASE["complete"], "stopped": lambda: BASE["stopped"], "no_call_row": lambda: folder(unseen_rows={("J_V|A0|1", 7)}),
          "stopped_no_call_partial": lambda: folder(dict(GATE, **{"rho|A0|2": {"category": "NOT_RUN:RHO_PRECONDITION"}}), stop_wave=2, partials={1025: 0}, lost=(1026,), seen_only=1),
          "rho_precondition": lambda: folder(dict(GATE, **{"rho|A0|1": {"category": "NOT_RUN:RHO_PRECONDITION"}}), no_witness=("J_D|A0|1",)),
          "last_wave_not_started": lambda: folder(unstarted=("rho|A0|2",))}


def expected(item, n, got):
    """§6-1 의 단언 — 그 항목만 거짓이고 번호가 맞다 ("both" 는 둘 다 거짓 · n 이 쌍이면 항목마다의 번호)."""
    num = dict(zip(("start_match", "options_binding"), n if isinstance(n, tuple) else (n, n)))
    return all((got[k][0] is False and got[k][1] == num[k]) if item in (k, "both") else got[k][0] is True for k in num)


def show(got):
    return " · ".join(f"{k} " + ("참" if v[0] else f"거짓 ({v[1]} · {v[2]})") for k, v in got.items())


# ---------------------------------------------------------------- 정상 상태를 더함 · 두 창의 반례 · 칸마다 하나씩
def nan_partial():
    r = clone(BASE["stopped"])
    on_part(r, PT, lambda q: q.__setitem__("fun", float("nan")), 3)
    return {k: json.loads(json.dumps(v)) for k, v in r.items()}          # 판정기처럼 파일마다 따로 읽는다


def failed_notice():
    r = folder(dict(GATE, **{"rho|A0|2": NOT_RUN}), stop_wave=2, partials={PT: 1}, lost=(1026,), seen_only=1)
    on(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"), 2)
    return r


def rule_event():
    r = folder(dict(GATE, **{"rho|A0|2": NOT_RUN}), stop_wave=2, partials={}, lost=(1025, 1026), seen_only=1)
    r["lines"][-1]["structural"].append({"task_id": None, "kind": "structural", "stage": "stop_rule"})
    return r


MORE = {"first_wave_stop_no_call (첫 wave · 평가 전 부분 기록 하나 · 나머지는 못 돌려받음)": lambda: folder(dict(GATE, **RHO3), stop_wave=0, partials={1: 0}, lost=(0, 2, 3), seen_only=0),
        "partial_with_nan (부분 기록의 fun 이 NaN)": nan_partial,
        "first_notice_failed (감시 하한 0 · 부분 기록의 평가 수 1)": failed_notice,
        "stop_rule_event (작업 번호가 없는 구조 사건)": rule_event,
        "two_partials": lambda: folder(dict(GATE, **{"rho|A0|2": NOT_RUN}), stop_wave=2, partials={1025: 3, 1026: 2}, lost=(1027,), seen_only=1)}


def zero_j0(r):
    v = min((q["value"], q["task_id"]) for q in r["store"]["phase_a"]["J_D|A0|0"])[1]
    on(r, v, lambda q: q.__setitem__("value", 0.0), 2)


def lose_count(q):
    q.pop("n_eval")
    q.update(x_first=None, x_first_note=NOTE)


def fake_stop():
    r = hidden(["rho|A0|2"], "NOT_RUN:RHO_PRECONDITION")
    r["lines"][-1]["global_stop_returned"] = STOP                        # 끝 기록의 persistent_stop 은 null 그대로
    return r


def flag(r):
    r["lines"][0]["supervise_called"] = False


COUNTER = [("[C]CJ-B2 부분 기록 속 작업 번호만 바꿈 (세 사본)", "start_match", 7, "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("task_id", 896), 3)),
           ("[A]CK-IF2 부분 기록 속 x0 만 바꿈 (세 사본)", "start_match", 7, "stopped", lambda r: on_part(r, PT, shift("x0"), 3)),
           ("[C]CJ-B2 감시 하한 3 인데 평가 수를 지우고 미관측으로 (세 사본)", "start_match", 7, "stopped", lambda r: on_part(r, PT, lose_count, 3)),
           ("[C]CJ-B2 한 사본의 정수 1 을 true 로", "start_match", 7, "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("worker", True), 2)),
           ("[C]CK-B2 분모가 0 인데 ρ 가 돈 기록", "start_match", 2, "complete", zero_j0),
           ("[C]CK-B2 적힌 분모 하나만 다름", "start_match", 2, "complete", lambda r: r["store"]["rho_denominators"]["rho|A0|1"].__setitem__(0, 1.5)),
           ("[C]CK-B3 완료한 wave 의 호출 표지만 false", "start_match", 4, "complete", flag),
           ("[C]CK-B5 비용 규칙의 maxfev 만 1024", "options_binding", 3, "complete", lambda r: r["rule"][1].__setitem__("maxfev", 1024)),
           ("[A]CK-N1 options_error 칸이 없음", "options_binding", 3, "complete", lambda r: r["end"].pop("options_error") and None),
           ("[A]CK-N1 wave 0 인데 준비 마감을 넘기지 않았음", "start_match", 8, "complete", lambda r: waves_zero(prep_exceeded=False)),
           ("[A]CK-N1 wave 0 인데 미실행 목록이 있음", "start_match", 8, "complete", lambda r: waves_zero(not_run=clone(GATE))),
           ("[우리] 마지막 줄에만 중지를 적고 뒤의 ρ 를 숨김 (끝 기록에는 중지 없음)", "start_match", 2, "complete", lambda r: fake_stop())]


def counter(fixcases=COUNTER):
    out = []
    for name, item, n, base, fn in fixcases:
        rec = clone(BASE[base])
        got = fn(rec)
        out.append((name, item, n, got if isinstance(got, dict) else rec))
    return out


def fields():
    """칸마다 하나씩 — 온전한 기록에서 한 칸만 (사본은 모두 함께) 바꾼 기록. 경우 목록에 없는 확인이 혼자서도 일을 하는지 본다."""
    S, O, F = "start_match", "options_binding", []

    def add(name, item, n, fn, base="complete"):
        rec = clone(BASE[base])
        got = fn(rec)
        F.append((name, item, n, got if isinstance(got, dict) else rec))
    other = {"run_id": 41, "unit": "J_V|A1|0", "objective": "J_D", "region": "A1", "row": 1, "seed": 1, "worker": 3}
    for k, v in other.items():
        add(f"행의 {k}", S, 5, lambda r, k=k, v=v: on(r, 40, lambda q: q.__setitem__(k, v), 2))
        add(f"부분 기록의 {k}", S, 7, lambda r, k=k, v=v: on_part(r, PT, lambda q: q.__setitem__(k, v if v != q[k] else 99), 3), "stopped")
    add("행의 x0", S, 5, lambda r: on(r, 40, shift("x0"), 2))
    for k, v in (("wave", 9), ("n_tasks", 1), ("first_unit", "J_V|A1|0"), ("task_ids", [0, 1])):
        add(f"감시 줄의 {k}", S, 4, lambda r, k=k, v=v: r["lines"][0].__setitem__(k, v))
    add("감시 줄의 task_unit", S, 4, lambda r: r["lines"][0]["task_unit"].__setitem__("3", "J_V|A1|0"))
    add("감시 줄의 worker_assignment", S, 4, lambda r: r["lines"][0]["worker_assignment"].__setitem__("3", 0))
    add("감시 줄 하나를 뺌", S, 4, lambda r: r["lines"].pop() and None)
    add("앞 줄에 중지를 적음", S, 2, lambda r: r["lines"][0].__setitem__("global_stop_returned", STOP))
    add("planned_units 의 순서", S, 2, lambda r: r["store"]["planned_units"].reverse())
    add("J_Vs 의 까닭", S, 2, lambda r: r["store"]["not_run"].__setitem__("J_Vs|A0|0", {"category": "NOT_RUN:JD_EMPTY_MASK"}))
    add("ρ 미실행의 까닭", S, 2, lambda r: r["store"]["not_run"].__setitem__("rho|A0|2", {"category": "NOT_RUN:ENDPOINT_GATE"}), "stopped")
    add("계획에 없는 unit 을 더함", S, 5, lambda r: r["store"]["phase_a"].__setitem__("J_Vs|A0|0", []))
    typed = (("start_moved_any", lambda q: q.__setitem__("start_moved_any", not q["start_moved_any"]), "값"), ("start_fixed", lambda q: q.__setitem__("start_fixed", [0]), "값"),
             ("start_projected", lambda q: q.__setitem__("start_projected", [0]), "값"), ("start_moved", lambda q: q.__setitem__("start_moved", [int(v) for v in q["start_moved"]]), "형"),
             ("n_eval", lambda q: q.__setitem__("n_eval", True), "형"), ("x_first_note", lambda q: q.__setitem__("x_first_note", NOTE), "관측한 행"))
    for k, f, why in typed:
        add(f"행의 {k} ({why})", S, 6, lambda r, f=f: on(r, 40, f, 2))
        add(f"부분 기록의 {k} ({why})", S, 7, lambda r, f=f: on_part(r, PT, f, 3), "stopped")
    add("부분 기록의 start_moved (값)", S, 7, lambda r: on_part(r, PT, lambda q: q.__setitem__("start_moved", [not q["start_moved"][0]] + q["start_moved"][1:]), 3), "stopped")
    add("부분 기록의 x_first", S, 7, lambda r: on_part(r, PT, shift("x_first"), 3), "stopped")
    zero = dict(GATE, **{"rho|A0|2": NOT_RUN})

    def no_call(fn):
        r = folder(zero, stop_wave=2, partials={PT: 0}, lost=(1026,), seen_only=1)
        on_part(r, PT, fn, 3)
        return r
    add("평가 0 인 부분 기록에 x_first", S, 7, lambda r: no_call(lambda q: q.__setitem__("x_first", list(q["x_base"]))))
    add("평가 0 인 부분 기록에 까닭 없음", S, 7, lambda r: no_call(lambda q: q.__setitem__("x_first_note", "")))
    add("부분 기록이 dict 가 아님 (세 사본)", "both", (7, 6), lambda r: (on(r, PT, lambda q: q.__setitem__("structural_partial", "글"), 2), r["lines"][-1]["structural"][0].__setitem__("partial", "글"))[0:0], "stopped")

    def wrong_state(r):
        on(r, PT, lambda q: q.__setitem__("state", "NOT_STARTED"), 2)
    add("부분 기록이 있는 행의 상태", S, 7, wrong_state, "stopped")
    add("같은 항목이 두 번", S, 7, lambda r: r["lines"][-1]["structural"].append(clone(r["lines"][-1]["structural"][0])), "stopped")
    add("다른 wave 의 줄에 적힌 항목", S, 7, lambda r: r["lines"][0]["structural"].append(r["lines"][-1]["structural"].pop()), "stopped")
    add("항목의 번호가 true", S, 7, lambda r: r["lines"][0]["structural"].append({"task_id": True, "partial": {}}))
    add("끝나지 않은 unit 을 인계에", S, 8, lambda r: r["end"]["handoff"].append("rho|A0|1"), "stopped")
    add("부른 줄에 구조 목록이 없음", S, 4, lambda r: r["lines"][0].pop("structural") and None)
    add("끝 기록의 부른 횟수", S, 4, lambda r: r["end"]["runner"].__setitem__("supervise_calls", 3))
    # 고친 규칙의 확인이 서로 가리지 않게 — 옆의 칸까지 맞춘 기록

    def zero_both(r):
        zero_j0(r)
        r["store"]["rho_denominators"]["rho|A0|0"][1] = 0.0
    add("분모가 0 인데 ρ 가 돌았고 적힌 분모도 0", S, 2, zero_both)

    def flag_and_count(r):
        flag(r)
        r["end"]["runner"]["supervise_calls"] -= 1
    add("호출 표지와 부른 횟수를 함께 바꿈", S, 4, flag_and_count)

    def fewer_lines(r):
        r["lines"].pop()
        r["end"]["runner"].update(calls=3, supervise_calls=3)
        r["end"]["waves"] = 3
    add("감시 줄 하나를 빼고 횟수도 맞춤", S, 4, fewer_lines)

    def true_id(r):
        r = folder(dict(GATE, **RHO3), stop_wave=0, partials={1: 3}, lost=(0, 2, 3), seen_only=0)
        r["lines"][0]["structural"][0]["task_id"] = True
        return r
    add("첫 wave 에서 작업 1 의 항목 번호를 true 로", S, 7, true_id)

    def true_count(r):
        r = folder(zero, stop_wave=2, partials={PT: 1}, lost=(1026,), seen_only=1)
        on_part(r, PT, lambda q: q.__setitem__("n_eval", True), 3)
        return r
    add("감시 하한 1 · 부분 기록의 평가 수가 true", S, 7, true_count)
    add("all_documented", O, 2, setter("table", "all_documented", value=False))
    add("표의 이름 하나가 다름", O, 2, setter("table", "names", value=sorted(OPT)[:-1] + ["scal"]))
    for f, tag in (("header", "HEADER"), ("store", "STORE_A"), ("end", "END_RECORD")):
        for k in ("generation", "sealed_sha256", "seal_manifest_sha256"):
            add(f"{tag}.options.{k}", O, 3, setter(f, "options", k, value="v1"))
    add("options_error 에 글이 있음", O, 3, setter("end", "options_error", value="읽지 못함"))
    add("identity 의 MANIFEST", O, 4, setter("header", "identity", "manifest_sha256_actual", value="man1"))
    add("HEADER.maxfev", O, 3, setter("header", "maxfev", value=1024))
    add("HEADER.options.maxfev", O, 3, setter("header", "options", "maxfev", value=1024))
    return F


JOB = {}


def _unseen(c):
    return all(expected(item, n, judge(r, frozenset([c]), JOB["fix"])[0]) for item, n, r, got in JOB["base"] if any(v[2] == c for v in got.values()))


def loose(names, tests, good, fix, every=True):
    """하나씩 뺐을 때 시험의 단언이 하나도 깨지지 않는 확인. 처음 걸린 확인이 그것인 경우만 다시 판정한다 (다른 경우의 결과는 바뀔 수 없다).
    every 가 거짓이면 올바른 판정기에서 단언이 깨지는 경우를 빼고 센다."""
    base = [(item, n, r, judge(r, fix=fix)[0]) for _, item, n, r in tests]
    bad = [t[0] for t, b in zip(tests, base) if not expected(b[0], b[1], b[3])]
    assert not (every and bad), bad
    assert all(v[0] for r in good for v in judge(r, fix=fix)[0].values())
    JOB.update(base=[b for b in base if expected(b[0], b[1], b[3])], fix=fix)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        return [c for c, ok in zip(names, pool.map(_unseen, names, chunksize=4)) if ok]


def full_plan(area=lambda r: r, cell=lambda c: int(c), units=UNITS, not_run=None):
    """계획을 잘못 읽는 두 판정기 — 영역이나 셀을 다르게 푼다. → {작업 번호: (셀, x0)}."""
    out = {}
    for tasks in plan(units, D["store"]["not_run"] if not_run is None else not_run):
        for x in tasks:
            o, r, c = x["unit"].split("|")
            out[x["task_id"]] = (cell(c), tuple(START[area(r), x["seed"]][x["run_id"] % 64]))
    return out


def wrap(names, width=6):
    return "\n".join("     " + " · ".join(names[i:i + width]) for i in range(0, len(names), width))


if __name__ == "__main__":
    good6 = {n: f() for n, f in ACCEPT.items()}
    more = {n: f() for n, f in MORE.items()}
    print("A. 정상 기록 (앞의 일곱이 요청서 v2 §6-1 의 받아들임) — 요청서 v2 §4-7 의 규칙 (v2) 과 최소 정정을 넣은 규칙 (고친 것)")
    for name, rec in list(good6.items()) + list(more.items()):
        a, b = judge(rec)[0], judge(rec, fix=True)[0]
        print(f"  {name}: wave {len(rec['lines'])} · 인계 {len(rec['end']['handoff'])}\n     v2: {show(a)} · 고친 것: {show(b)}")
    one, two = (json.loads('{"fun": NaN, "worker": %s}' % w) for w in ("1", "1"))
    print(f"  NaN 이 든 기록을 두 파일에서 따로 읽었을 때 — dict 째 == {one == two} · 칸마다 == {all(one[k] == two[k] for k in one)} · 정본 글자 비교 {canon(one) == canon(two)}"
          f" (표준 json 은 NaN 을 늘 같은 객체로 돌려주고, dict 의 == 는 같은 객체를 같다고 본다)")
    tru = json.loads('{"fun": NaN, "worker": true}')
    print(f"  정수 1 과 true — dict 째 == {one == tru} · 정본 글자 비교 {canon(one) == canon(tru)}")
    print("B. §6-1 의 거부 경우 42 를 '한 군데 바꾼다' 의 뜻 셋으로 — 올바른 판정기에서 시험의 단언 (그 항목만 거짓 · 걸린 번호) 이 깨지는 경우")
    sets = {}
    for tag, c, pc in (("ㄱ. STORE_A 만", 1, 1), ("ㄴ. STORE_A 와 ROWS_A", 2, 2), ("ㄷ. 부분 기록은 감시 줄까지 셋", 2, 3)):
        sets[tag] = cases(c, pc)
        miss = [(n, show(judge(r)[0])) for n, item, k, r in sets[tag] if not expected(item, k, judge(r)[0])]
        print(f"  {tag}: {len(miss)} / {len(sets[tag])}")
        for n, t in miss:
            print(f"     {n} → {t}")
    full = sets["ㄷ. 부분 기록은 감시 줄까지 셋"]
    print("C. 두 창이 든 반례와 우리 것 — v2 규칙이 받아들이는가 · 고친 규칙이 어디서 거부하는가")
    con = counter()
    for name, item, n, rec in con:
        a, b = judge(rec)[0], judge(rec, fix=True)[0]
        print(f"  {name}\n     v2: {'받아들임' if all(v[0] for v in a.values()) else show(a)} · 고친 것: {show(b)} · 기대 {item} {n} {'맞음' if expected(item, n, b) else '다름'}")
    print("D. 확인을 하나씩 뺀 판정기 — 시험의 단언이 하나도 깨지지 않으면 그 확인은 시험이 붙잡지 못한다 (확인의 수는 이 모형이 나눈 단위다)")

    def universe(fix):
        recs = list(good6.values()) + ([*more.values()] if fix else [])
        return sorted({x for r in recs for x in judge(r, fix=fix)[1]})
    n2, n3 = universe(False), universe(True)
    by = {tag: loose(n2, t, list(good6.values()), False, every=False) for tag, t in sets.items()}
    l2 = by["ㄷ. 부분 기록은 감시 줄까지 셋"]
    for tag, x in by.items():
        more_than = [c for c in x if c not in l2]
        print(f"  v2 의 규칙 · 거부 {len(full)} · 정상 {len(good6)} · {tag}: 확인 {len(n2)} 가운데 {len(x)} 이 빠져도 모두 통과" + (f" (ㄷ 보다 더 놓치는 것 {len(more_than)})" if more_than else ""))
        if more_than:
            print(wrap(more_than))
    F = fields()
    both = full + con + F
    g3 = list(good6.values()) + list(more.values())
    l3 = loose(n3, both, g3, True)
    print(f"  고친 규칙 · 거부 {len(full)} + 반례 {len(con)} + 칸마다 하나씩 {len(F)} · 정상 {len(g3)}: 확인 {len(n3)} 가운데 {len(l3)} (같은 것을 겹쳐 보는 확인이라 하나쯤 빠져도 해가 없다)")
    print(wrap(l3))
    l2f = loose(n2, full + F, list(good6.values()), False, every=False)
    print(f"  v2 의 규칙을 그대로 두고 칸마다 하나씩의 기록 {len(F)} 만 더해도 {len(l2)} → {len(l2f)} 로 준다 (남는 것은 겹쳐 보는 확인: {' · '.join(l2f)}). 그때 새로 붙잡히는 {len(l2) - len(l2f)}:")
    print(wrap([c for c in l2 if c not in l2f]))
    print("E. 작은 unit 표가 놓치는 계획의 오류 — 잘못 읽는 판정기 둘을 작은 표 (11) 와 전체 표 (77) 에서 바른 계획과 견줌")
    for name, kw in (("A2 에 A0 의 배열을 씀", {"area": lambda r: "A0" if r == "A2" else r}), ("셀 번호를 마지막 한 글자로 읽음", {"cell": lambda c: int(c[-1])})):
        res = []
        for units, nr in ((SMALL, GATE), (UNITS, None)):
            w, g = full_plan(units=units, not_run=nr), full_plan(units=units, not_run=nr, **kw)
            res.append(f"{sum(w[k] != g[k] for k in w)} / {len(w)}")
        print(f"  {name}: 다른 작업 — 작은 표 {res[0]} · 전체 표 {res[1]}")
