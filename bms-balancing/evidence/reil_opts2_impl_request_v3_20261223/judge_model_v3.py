"""2b 구현 요청서 v3 의 계산 근거 1 — 판정기 규칙의 모형. 구현이 아니다 (판정기 v4 와 시험은 아직 없다).

요청서 v3 §4-7 의 두 항목 (`start_match` · `options_binding`) 을 글자대로 옮긴 작은 판정기로 넷을 본다.
  A. 정상인 기록을 거부하지 않는가 (드물지만 정상인 중지까지)
  B. 요청서의 거부 경우가 적힌 번호와 이름에서 걸리는가 · 두 창이 v2 에서 든 반례가 막히는가
  C. 확인을 하나씩 뺀 판정기를 이 경우들이 알아채는가 (칸 표의 경우까지 더한 결과는 field_table_v3.py)
  D. 2026-12-08 실행 기록 전체 (unit 77 · 행 7,040) 에서도 거부하지 않는가 — 새 칸만 계산해 채우고 나머지는 기록 그대로 쓴다

기록의 꼴은 2026-12-08 실행 기록에서 가져오고 (행 · 감시 줄 · 규칙 기록 · HEADER · END_RECORD 의 칸 전부), 값은 가짜로 채운다. 표준 라이브러리만 쓰고 커밋된 파일만
읽는다. venv · numpy · COBYQA · 시험 · 게이트 · 판정기 v3 를 부르지 않는다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.py"""
import ast
import gc
import hashlib
import json
import marshal
import math
import multiprocessing
import pickle
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
NS, ARR, V1 = BMS / "reil_c6_rebuild_20261124", BMS / "reil_c4_arrays_20261013", BMS / "evidence" / "reil_opts2_impl_request_20261223"
RUN = BMS / "evidence" / "reil_c4a_20261208" / "run"

# ================================================================ 1. 판정기에 글자로 적어 두는 것
GEN = "cobyqa-opts-v2"
OPT = {"disp": "False", "f_target": "-inf", "feasibility_tol": "1e-12", "final_tr_radius": "1e-06", "initial_tr_radius": "0.1", "maxfev": "2000",
       "maxiter": "4000", "scale": "True"}
IMPL = tuple(f"scipy/_lib/cobyqa/{n}.py" for n in ("framework", "main", "models", "problem", "settings"))
RADIUS, MAXFEV = 0.1, 2000
KINDS = (("J_V", "A0"), ("J_V", "A1"), ("J_V", "A2"), ("J_D", "A0"), ("rho", "A0"), ("J_Vs", "A0"), ("J_Vs", "A1"))
UNITS = tuple(f"{o}|{r}|{row}" for row in range(11) for o, r in KINDS)
BOX_OF = {"A0": "A0_their_box", "A1": "A1_A2_wide_box", "A2": "A1_A2_wide_box"}
PIN = {"units": UNITS, "seal": "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473",
       "options": "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff",
       "arrays": "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"}
SMALL = ("J_V|A0|0", "J_V|A1|0", "J_D|A0|0", "rho|A0|0", "J_Vs|A0|0", "J_V|A0|1", "J_D|A0|1", "rho|A0|1", "J_V|A0|2", "J_D|A0|2", "rho|A0|2")
PIN_SMALL = dict(PIN, units=SMALL)                                   # 시험은 unit 표만 열하나로 줄인다


# ================================================================ 2. 계획 · 시작점의 식 · 읽기
def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    """정본 글자 — 형까지 같아야 같다 (1 ≠ true · 1 ≠ 1.0 · NaN = NaN)."""
    return json.dumps(o, ensure_ascii=False, sort_keys=True)


def eq(a, b):
    """정본 글자가 같은가 — marshal 바이트가 같으면 형 · 값 · 차례가 모두 같으므로 글자를 만들지 않는다 (같은 뜻이고 빠르다)."""
    return marshal.dumps(a, 2) == marshal.dumps(b, 2) or canon(a) == canon(b)


def same(d, k, v):
    """그 칸이 있고 정본 글자가 같은가."""
    return isinstance(d, dict) and k in d and eq(d[k], v)


def npy(b):
    n = struct.unpack("<H", b[8:10])[0]
    assert b[:6] == b"\x93NUMPY" and ast.literal_eval(b[10:10 + n].decode("latin1")) == {"descr": "<f8", "fortran_order": False, "shape": (64, 4)}
    v = struct.unpack("<256d", b[10 + n:])
    return [list(v[i * 4:(i + 1) * 4]) for i in range(64)]


def shift_one(z, r):
    h = r / 2
    if z <= -1 + h:
        z = -1
    if -1 + h < z <= -1 + r:
        z = min(-1 + r, 1)
    if z >= 1 - h:
        z = 1
    if 1 - r <= z < 1 - h:
        z = max(1 - r, -1)
    return z


CACHE = {}


def predict(x0, lo, hi):
    """요청서 §4-3 의 식 — 예측 다섯 칸."""
    key = (*x0, *lo, *hi)
    if key not in CACHE:
        n = len(x0)
        tol = 10.0 * 2.0 ** -52 * max(float(n), 1.0) * max([1.0] + [abs(v) for v in lo + hi])
        base, moved, fixed = [], [], []
        for j, (v, a, b) in enumerate(zip(x0, lo, hi)):
            if abs(a - b) < tol:
                base.append(min(max(0.5 * (a + b), a), b))
                moved.append(False)
                fixed.append(j)
                continue
            x, f, s = min(max(v, a), b), 0.5 * (b - a), 0.5 * (b + a)
            z0 = (x - s) / f
            z = float(shift_one(z0, min(RADIUS, 1.0)))
            base.append(min(max((z + 0.0) * f + s, a), b))
            moved.append(z != z0 and not ((x == a and z == -1.0) or (x == b and z == 1.0)))
        CACHE[key] = {"x_base": base, "start_moved": moved, "start_moved_any": any(moved), "start_fixed": fixed,
                      "start_projected": [j for j in range(n) if not lo[j] <= x0[j] <= hi[j]]}
    return CACHE[key]


def npy_name(region, seed):
    return f"sobol_{BOX_OF[region]}_seed{seed}.npy"


PLANS = {}


def plan(units, not_run, points):
    """`make_plan` 의 결과를 한 번만 만든다 (모형을 빨리 돌리려는 것이다 — 규칙이 아니다)."""
    key = (tuple(units), tuple(sorted(u for u in units if u in not_run)), id(points))
    if key not in PLANS:
        PLANS[key] = make_plan(units, not_run, points)
    return PLANS[key]


def make_plan(units, not_run, points):
    """판정기가 스스로 만드는 계획 — 첫 wave = ρ 밖 unit 가운데 미실행이 아닌 것 (표의 순서) · 그 뒤 ρ 마다 wave 하나 · 작업 번호는 0 부터 이어서."""
    waves = [[u for u in units if not u.startswith("rho|") and u not in not_run]] + [[u] for u in units if u.startswith("rho|") and u not in not_run]
    out, tid = [], 0
    for us in filter(None, waves):
        tasks = []
        for u in us:
            o, r, row = u.split("|")
            for rid in range(128):
                seed, i = divmod(rid, 64)
                tasks.append({"task_id": tid, "run_id": rid, "unit": u, "objective": o, "region": r, "row": int(row), "seed": seed,
                              "x0": points[npy_name(r, seed)][i], "worker": tid % 4})
                tid += 1
        out.append(tasks)
    return out


ROW_ID = ("run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")


def best(rows):
    """행에서 다시 구한 J0 — 증인이 valid 인 행의 `value` 가운데 최소 (기록의 summaries 를 믿지 않는다)."""
    v = [r["value"] for r in rows if r.get("witness") == "valid"]
    return min(v) if v else None


# ================================================================ 3. 두 항목 (요청서 v3 §4-7) — need(이름, 자리, 맞는가). 처음 어긋난 번호와 이름이 결과다
class Bad(Exception):
    pass


class Need:
    def __init__(self, item, skip, used):
        self.item, self.skip, self.used, self.n = item, skip, used, 1

    def at(self, n):
        self.n = n

    def __call__(self, name, where, ok):
        key = (self.item, self.n, name, where)
        self.used.add(key)
        if not ok and key not in self.skip:
            raise Bad(name, where)


def start_match(rec, pin, need):
    m, s, ls, end = rec["mat"], rec["STORE_A"], rec["SUPERVISOR_A"], rec["END_RECORD"]
    rows_a, nr, pa, den, run, units = rec["ROWS_A"]["rows"], s["not_run"], s["phase_a"], s["rho_denominators"], end["runner"], list(pin["units"])
    seen = dict.fromkeys(("checked", "observed", "unobserved", "partials", "partials_unobserved", "not_returned", "not_started"), 0)
    # 1. 재료의 바이트
    need.at(1)
    need("seal_manifest", "", m["seal_sha"] == pin["seal"])
    need("arrays_manifest", "", m["arr_sha"] == pin["arrays"])
    need("box_file", "", m["box_sha"] == m["seal"].get("SOBOL_PHASE_A.json"))
    in_box = {f"sobol_{k}.npy": v["npy_sha256"] for k, v in m["box"]["arrays"].items()}
    for where, d in (("봉인 MANIFEST", m["seal"]), ("배열 MANIFEST", m["arr"]), ("상자 파일", in_box)):
        need("npy_files", where, all(m["npy_sha"][n] == d.get(n) for n in m["npy_sha"]))
    for n in ("STORE_A.json", "ROWS_A.json"):
        need("record_files", n, m["rec_sha"][n] == end["records_before_end"]["files"].get(n))
    # 2. 미실행 규칙 · 중지 · ρ
    need.at(2)
    if end["waves"] == 0 and type(end["waves"]) is int:
        need("waves_zero", "준비가 마감을 넘김", end["prep_exceeded"] is True)
        need("waves_zero", "모두 비었음", not (s["planned_units"] or nr or pa or den or s["next_task_id"] or rows_a or ls or end["handoff"]["units"]))
        return dict(seen, note="볼 행 없음")
    need("waves_zero", "wave 가 있으면 준비가 마감 안", end["prep_exceeded"] is False)
    need("planned_units", "", s["planned_units"] == units)
    stops = [ln["global_stop_returned"] for ln in ls]
    need("stop", "마지막 줄에만", all(v is None for v in stops[:-1]))
    need("stop", "끝 기록과 같음", "persistent_stop" in run and run["persistent_stop"] == (stops[-1] if stops else None))
    for ln in ls:
        if ln["supervise_called"] is True:
            g, r = ln.get("global_stop", 0), ln["global_stop_returned"]
            need("stop", "감시의 중지와 같음", g is None or r == g)
            need("stop", "까닭이 있음", (r is None) == (g is None and ln.get("post_checks") == []))
    need("not_run_reason", "표 밖의 이름", set(nr) <= set(units))
    ran = [u for u in units if u not in nr]
    last = next((u for u in reversed(ran) if u.startswith("rho|")), None)        # 마지막으로 돈 wave 가 ρ 면 그 이름 · 첫 wave 면 None
    for u in units:
        kind, _, row = u.split("|")
        why = nr[u].get("category") if u in nr else None
        if kind == "J_Vs":
            need("not_run_reason", "J_Vs", why == "NOT_RUN:ENDPOINT_GATE")
        elif kind != "rho":
            need("not_run_reason", "J_V · J_D", u not in nr)
        else:
            pair = [pa.get(f"{d}|A0|{row}", []) for d in ("J_V", "J_D")]
            j0 = [best(rs) for rs in pair]
            blocked = (bool(stops) and stops[-1] is not None and (last is None or units.index(last) < units.index(u))
                       or any([r.get("state") for r in rs] != ["COMPLETED"] * 128 for rs in pair)
                       or any(v is None or not math.isfinite(v) or v <= 0 for v in j0))
            if u in nr:
                need("not_run_reason", "ρ", why == "NOT_RUN:RHO_PRECONDITION")
                need("rho_not_run_without_cause", "", blocked)
                continue
            need("rho_run_without_precondition", "", not blocked)
            need("rho_denominators", "값", same(den, u, j0))
            for r in pa.get(u, []):
                if r.get("state") == "COMPLETED" and r.get("witness") == "valid":
                    c = r.get("components")
                    need("rho_value", "", isinstance(c, dict) and r["value"] == max(c["J_V"] / j0[0], c["J_D"] / j0[1]))
    need("rho_denominators", "이름", set(den) == {u for u in ran if u.startswith("rho|")})
    # 3. 계획
    need.at(3)
    p = plan(units, nr, m["npy"])
    need("next_task_id", "", same(s, "next_task_id", sum(map(len, p))))
    # 4. 감시 기록
    need.at(4)
    need("line_count", "", len(ls) == len(p))
    for k, (ln, tasks) in enumerate(zip(ls, p)):
        t = {str(x["task_id"]): x for x in tasks}
        for key, v in (("wave", k + 1), ("n_tasks", len(tasks)), ("first_unit", tasks[0]["unit"]), ("task_ids", [tasks[0]["task_id"], tasks[-1]["task_id"]]),
                       ("task_unit", {i: x["unit"] for i, x in t.items()}), ("task_run_x0", {i: [x["run_id"], x["x0"]] for i, x in t.items()}),
                       ("worker_assignment", {i: x["worker"] for i, x in t.items()})):
            need("line_plan", key, same(ln, key, v))
        us = list(dict.fromkeys(x["unit"] for x in tasks))
        state = {u: [r.get("state") for r in pa.get(u, [])] for u in us}
        unfinished = {u for u in us if any(v != "COMPLETED" for v in state[u])}
        if ln["supervise_called"] is True:
            need("called_line", "구조 목록이 있음", isinstance(ln.get("structural"), list))
            need("called_line", "까닭 칸은 null", same(ln, "reason", None))
        else:
            need("uncalled_line", "표지", ln["supervise_called"] is False)
            need("uncalled_line", "까닭 = 중지", isinstance(ln.get("reason"), str) and ln["reason"] != "" and ln["reason"] == ln["global_stop_returned"])
            need("uncalled_line", "구조 목록이 없음", "structural" not in ln)
            need("uncalled_line", "행이 모두 시작 안 함", all(v == "NOT_STARTED" for u in us for v in state[u]))
        need("missing_stop", "", ln["global_stop_returned"] is not None or not (unfinished or ln.get("structural")))
        need("unit_verdict", "이름", isinstance(ln.get("units"), dict) and set(ln["units"]) == set(us))
        for u in us:
            need("unit_verdict", "미완 표시", (ln["units"][u].get("p5") == "INCOMPLETE") == (u in unfinished))
    need("call_counts", "wave 의 수", all(same(d, k, len(ls)) for d, k in ((end, "waves"), (run, "calls"), (run, "supervisor_lines"))))
    need("call_counts", "부른 수", same(run, "supervise_calls", sum(ln["supervise_called"] is True for ln in ls)))
    # 5. 행의 신원과 순서
    need.at(5)
    order, by, wave_of = [], {}, {}
    for k, tasks in enumerate(p):
        for x in tasks:
            if x["unit"] not in by:
                order.append(x["unit"])
            by.setdefault(x["unit"], []).append(x)
            wave_of[x["task_id"]] = k
    need("unit_set", "", set(pa) == set(order))
    for u in order:
        need("task_order", "", eq([r.get("task_id") for r in pa[u]], [x["task_id"] for x in by[u]]))
        for r, x in zip(pa[u], by[u]):
            need("row_state", "", r.get("state") in ("COMPLETED", "STARTED_INTERRUPTED", "NOT_STARTED"))
            for k in ROW_ID if r["state"] == "COMPLETED" else ("worker",):
                need("row_identity", k, same(r, k, x[k]))
    need("rows_copy", "", eq(rows_a, [r for u in order for r in pa[u]]))
    # 6. 완료 행의 시작점
    need.at(6)
    boxes, hit = {r: m["box"]["boxes"][k] for r, k in BOX_OF.items()}, dict.fromkeys(order, 0)
    for u in order:
        for r, x in zip(pa[u], by[u]):
            if r["state"] == "COMPLETED":
                o = start_fields(need, r, x, boxes, "", False)
                seen["checked"] += 1
                seen["observed" if o else "unobserved"] += 1
                hit[u] += o
    # 7. 구조 중지의 부분 기록
    need.at(7)
    task = {x["task_id"]: x for u in order for x in by[u]}
    row = {r["task_id"]: r for u in order for r in pa[u]}
    times = {}
    for k, ln in enumerate(ls):
        for e in ln.get("structural") or []:
            tid = e.get("task_id", 0.5)
            if tid is None:                                          # 규칙 · 작업자 자체의 사건 — 번호가 없는 것이 정상 (작업 0 과 다르다)
                need("entry_task", "번호 없는 항목에 부분 기록 없음", e.get("partial") is None)
                continue
            need("entry_task", "번호의 형", type(tid) is int)
            need("entry_task", "그 wave 의 작업", wave_of.get(tid) == k)
            need("entry_partial", "", isinstance(e.get("partial"), dict))
            need("pair", "행의 상태", row[tid]["state"] == "STARTED_INTERRUPTED")
            need("pair", "두 사본이 같음", eq(e["partial"], row[tid].get("structural_partial")))
            times[tid] = times.get(tid, 0) + 1
    for tid, r in row.items():
        seen["not_started"] += r["state"] == "NOT_STARTED"
        if "structural_partial" not in r:
            seen["not_returned"] += r["state"] == "STARTED_INTERRUPTED"
            continue
        need("pair", "행마다 항목 하나", times.get(tid) == 1)
        q, x = r["structural_partial"], task[tid]
        for k in ("task_id",) + ROW_ID:
            need("partial_identity", k, same(q, k, x[k]))
        low = r.get("n_eval_observed")
        low = re.fullmatch(r"≥ ([0-9]+) · 미확인", low) if isinstance(low, str) else None
        need("partial_eval_bound", "", low is not None and q.get("n_eval", 0) >= int(low.group(1)))
        o = start_fields(need, q, x, boxes, "partial_", True)
        seen["checked"] += 1
        seen["partials"] += 1
        seen["partials_unobserved"] += not o
    for ln in ls:
        need("structural_missing", "", not str(ln["global_stop_returned"]).startswith("구조 오류") or bool(ln.get("structural")))
    # 8. 인계와 셈
    need.at(8)
    verdict = {u: v for ln in ls for u, v in ln["units"].items()}
    ready = sorted(u for u in order if all(r["state"] == "COMPLETED" for r in pa[u]) and verdict[u].get("p4_ok") is True and verdict[u]["p5"] == "WITHIN_900")
    ho = end["handoff"]
    need("handoff_list", "인계", ho["units"] == (ready if end["validity"]["valid"] is True else []))
    need("handoff_list", "뺀 것", set(ho["excluded"]) == set(order) - set(ho["units"]))
    need("handoff_unobserved", "", all(hit[u] >= 1 for u in ho["units"]))
    need("nothing_checked", "", seen["checked"] > 0)
    return seen


def start_fields(need, r, x, boxes, tag, partial):
    """6 — 한 행의 시작점 (7 은 부분 기록에 같은 규칙을 쓴다: 평가 수가 없으면 0 · termination 은 보지 않는다). → 관측했는가"""
    want = predict(x["x0"], *boxes[x["region"]])
    for k, t in (("x_base", float), ("start_moved", bool), ("start_moved_any", None), ("start_fixed", int), ("start_projected", int)):
        v = r.get(k)
        need(tag + "start_type", k, type(v) is bool if t is None else isinstance(v, list) and all(type(q) is t for q in v))
        need(tag + "start_value", k, v == want[k])
    n = r.get("n_eval", 0 if partial else None)
    need(tag + "eval_count", "", type(n) is int and n >= 0)
    if n:
        v = r.get("x_first")
        need(tag + "first_call", "형", isinstance(v, list) and all(type(q) is float for q in v))
        need(tag + "first_call", "값", v == r["x_base"])
        need(tag + "first_call_note", "", same(r, "x_first_note", None))
        return True
    if not partial:
        need(tag + "no_call_termination", "", r.get("termination") == "solver_error")
    need(tag + "no_call_value", "", same(r, "x_first", None))
    need(tag + "no_call_note", "", isinstance(r.get("x_first_note"), str) and r["x_first_note"] != "")
    return False


def options_binding(rec, pin, need):
    m, s, h, end, rule = rec["mat"], rec["STORE_A"], rec["HEADER"], rec["END_RECORD"], rec["RULE_A"]
    # 1. 바이트
    need.at(1)
    need("seal_manifest", "", m["seal_sha"] == pin["seal"])
    need("options_file", "적어 둔 값", m["opt_sha"] == pin["options"])
    need("options_file", "MANIFEST 의 항목", m["opt_sha"] == m["seal"].get("COBYQA_OPTIONS.json"))
    for n in ("HEADER.json", "STORE_A.json", "RULE_A.json"):
        need("record_files", n, m["rec_sha"][n] == end["records_before_end"]["files"].get(n))
    # 2. 봉인의 표
    need.at(2)
    t = m["opt"]
    need("planned", "", eq({k: v.get("planned") for k, v in t["options"].items()}, OPT))
    need("documented", "", all(v.get("documented") is True for v in t["options"].values()))
    need("all_documented", "", t.get("all_documented") is True)
    need("accepted", "", t.get("accepted") is True)
    need("implementation", "", sorted(t["implementation_files_sha256"]) == sorted(IMPL))
    # 3. 세 파일의 옵션 · 비용 규칙의 maxfev
    need.at(3)
    meta = {"generation": GEN, "sealed_sha256": pin["options"], "seal_manifest_sha256": pin["seal"], "passed": OPT}
    need("meta", "HEADER", isinstance(h.get("options"), dict) and eq({k: v for k, v in h["options"].items() if k != "maxfev"}, meta))
    need("meta", "STORE_A", same(s, "options", meta))
    need("meta", "END_RECORD", same(end, "options", meta))
    need("options_error", "", same(end, "options_error", None))
    need("maxfev", "HEADER.options", same(h["options"], "maxfev", MAXFEV))
    need("maxfev", "HEADER", same(h, "maxfev", MAXFEV))
    called = [w for w in rule["waves"] if w.get("supervise_called") is True]
    need("maxfev", "규칙 기록의 수", len(rule["rules"]) == len(called) == end["runner"]["supervise_calls"] and len(rule["waves"]) == end["waves"])
    need("maxfev", "RULE_A.rules", all(same(r["params"], "maxfev", MAXFEV) for r in rule["rules"]))
    need("maxfev", "RULE_A.waves", all(same((w.get("stop_rule") or {}).get("params"), "maxfev", MAXFEV) for w in called))
    need("maxfev", "부르지 않은 wave", all(same(w, "stop_rule", None) for w in rule["waves"] if w.get("supervise_called") is not True))
    # 4. 앞단 식별
    need.at(4)
    i = h["identity"]
    need("identity", "세대", same(i, "options_generation", GEN))
    need("identity", "읽은 MANIFEST", same(i, "manifest_sha256_actual", pin["seal"]))
    need("identity", "맞아야 할 MANIFEST", same(i, "manifest_sha256_expected", pin["seal"]))
    need("identity", "문제 없음", same(i, "ok", True) and same(i, "problems", []))
    # 5. 스키마
    need.at(5)
    need("schema", "STORE_A", same(s, "schema", "reil-c4a-store-a-v2"))
    need("schema", "END_RECORD", same(end, "schema", "reil-c4a-end-record-v2"))
    # 6. 행
    need.at(6)
    for r in (r for rs in s["phase_a"].values() for r in rs):
        if r.get("state") == "COMPLETED":
            need("row_options", "", same(r, "options_received", OPT))
        if "structural_partial" in r:
            need("partial_options", "", same(r["structural_partial"], "options_received", OPT))
    return {}


READS = {"start_match": (start_match, ("mat", "STORE_A", "ROWS_A", "SUPERVISOR_A", "END_RECORD")),
         "options_binding": (options_binding, ("mat", "STORE_A", "HEADER", "END_RECORD", "RULE_A"))}


def judge(rec, pin=PIN_SMALL, skip=frozenset(), used=None, items=tuple(READS)):
    """→ {항목: (참 / 거짓, 번호, 이름, 자리, 세는 수)}. 항목마다 읽는 파일만 넘긴다. 확인 도중의 예외도 그 번호의 거짓이다."""
    out, used = {}, set() if used is None else used
    for item in items:
        need, (f, files) = Need(item, skip, used), READS[item]
        try:
            out[item] = (True, None, None, None, f({k: rec[k] for k in files}, pin, need))
        except Bad as e:
            out[item] = (False, need.n, *e.args, None)
        except Exception as e:  # noqa: BLE001 — 어떤 꼴의 기록에서도 판정기는 예외로 끝나지 않는다
            out[item] = (False, need.n, "unreadable", type(e).__name__, None)
    return out


# ================================================================ 4. 합성 기록 — 꼴은 2026-12-08 기록 · 값은 가짜
def load(name):
    return json.loads((RUN / name).read_bytes())


REAL = {n: load(n + ".json") for n in ("STORE_A", "HEADER", "END_RECORD", "RULE_A")}
REAL_LINES = [json.loads(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def materials():
    """판정기가 읽는 재료 — 후보 봉인은 v1 때 사전 등록한 바이트 둘과 옛 봉인의 상자 파일 (나머지 아홉은 옛 봉인과 같은 바이트로 등록했다)."""
    seal, opt, box, arr = ((d / n).read_bytes() for d, n in ((V1, "expected_v2_MANIFEST.json"), (V1, "expected_v2_COBYQA_OPTIONS.json"),
                                                             (NS, "SOBOL_PHASE_A.json"), (ARR, "MANIFEST.json")))
    names = sorted({npy_name(r, k) for r in BOX_OF for k in (0, 1)})
    raw = {n: (ARR / n).read_bytes() for n in names}
    return {"seal_sha": sha(seal), "seal": json.loads(seal), "opt_sha": sha(opt), "opt": json.loads(opt), "box_sha": sha(box), "box": json.loads(box),
            "arr_sha": sha(arr), "arr": json.loads(arr), "npy_sha": {n: sha(b) for n, b in raw.items()}, "npy": {n: npy(b) for n, b in raw.items()}}


MAT = materials()
META = {"generation": GEN, "sealed_sha256": PIN["options"], "seal_manifest_sha256": PIN["seal"], "passed": OPT}
NO_CALL = "fun 이 한 번도 불리지 않았다"
STOP, LATE, SLOW = ("구조 오류: AttributeError (ours · optimize) 합성", "잔여 12.000 s ≤ 60 s — 합성", "단계 경계 — 측정 마감 25800.0 s · 신규 시작 중지 · 진행 중 작업 중단")
PRE, GATE = "NOT_RUN:RHO_PRECONDITION", "NOT_RUN:ENDPOINT_GATE"


def clone(o):
    return pickle.loads(pickle.dumps(o, -1))


def _shape(pick):
    r = next(r for rs in REAL["STORE_A"]["phase_a"].values() for r in rs if pick(r))
    return dict(r, message=(r["message"] or None) and "합성", warnings=r["warnings"][:1])


SHAPE = {"one": _shape(lambda r: r["objective"] == "J_V" and r["witness"] == "valid"), "rho": _shape(lambda r: r["objective"] == "rho"),
         "error": _shape(lambda r: r["termination"] == "solver_error")}
LINE = {k: v for k, v in REAL_LINES[1].items() if k not in ("task_unit", "task_run_x0", "worker_assignment")}
LINE["samples"] = {k: v[:1] for k, v in LINE["samples"].items()}
RULE = dict(REAL["RULE_A"]["rules"][1], ticks=REAL["RULE_A"]["rules"][1]["ticks"][:1])


def done(x, pa):
    """완료 행 하나 — 가짜 값은 run_id 만으로 정한다 (unit 을 맞바꿔도 분모가 같다) · J_V 의 최소 1.0 · J_D 의 최소 2.0 · ρ 는 두 비 가운데 큰 쪽이 행마다 다르다."""
    r = clone(SHAPE["rho" if x["objective"] == "rho" else "one"])
    r.update({k: clone(x[k]) for k in ("task_id",) + ROW_ID}, options_received=dict(OPT), **clone(predict(x["x0"], *box_of(x["region"]))))
    r.update(x_first=list(r["x_base"]), x_first_note=None)
    i = x["run_id"]
    v = (2.0 if x["objective"] == "J_D" else 1.0) + i / 1000
    if x["objective"] == "rho":
        j0 = [best(pa[f"{d}|A0|{x['row']}"]) for d in ("J_V", "J_D")]
        r["components"] = {"J_V": 1.0 + i % 7 / 100, "J_D": 2.0 + i % 5 / 50}
        v = max(r["components"]["J_V"] / j0[0], r["components"]["J_D"] / j0[1]) if all(j0) else 1.0
    r.update(value=v, fun=v)
    return r


def box_of(region):
    return MAT["box"]["boxes"][BOX_OF[region]]


def solver_error(r, n_eval):
    """최적화 오류로 끝난 완료 행 — 평가 수 0 이면 첫 인자를 보지 못했다."""
    keep = {k: r[k] for k in ("task_id",) + ROW_ID + ("options_received", "x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected", "x_first",
                                                      "x_first_note")}
    r.clear()
    r.update(clone(SHAPE["error"]), **keep)
    r["n_eval"] = n_eval
    if n_eval == 0:
        r.update(x_first=None, x_first_note=NO_CALL)


PART_KEYS = ("task_id",) + ROW_ID + ("t_start", "options_received", "x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected", "x_first",
                                     "x_first_note", "n_nonfinite", "warnings", "warnings_n_total", "warnings_n_distinct", "warnings_distinct_exact",
                                     "warnings_n_truncated", "warnings_n_overflow")
STOP_ERROR = {"kind": "structural", "origin": "ours", "stage": "optimize", "type": "AttributeError", "message": "합성", "traceback": ["합성"]}


def partial(x, pa, n_eval):
    full = done(x, pa)
    q = {k: full[k] for k in PART_KEYS}
    q.update(n_eval=n_eval, stop_error=clone(STOP_ERROR))
    if n_eval == 0:
        q.update(x_first=None, x_first_note=NO_CALL)
    return q


def interrupted(x, stop, low):
    return {"task_id": x["task_id"], "worker": x["worker"], "state": "STARTED_INTERRUPTED", "t_start_rel": 0.5, "n_eval_observed": f"≥ {low} · 미확인",
            "elapsed_s": 0.25, "interrupt_reason": stop}


def folder(hide=None, stop_wave=None, stop=STOP, partials=(), lost=(), done_first=0, uncalled=False, slow_unit=None, tweak=None, units=SMALL):
    """실행 기록 하나.
    hide = {unit: 미실행의 까닭} (J_Vs 는 늘 미실행) · stop_wave = 그 번호의 wave 에서 전역 중지 (뒤 wave 는 계획에 없다 — hide 로 따로 준다) ·
    partials = {작업 번호: 부분 기록의 평가 수} · lost = 돌려받지 못한 작업 · done_first = 멈춘 wave 에서 완료한 작업의 수 (나머지는 시작 안 함) ·
    uncalled = 마지막 wave 를 남은 시간이 모자라 부르지 않음 · slow_unit = 다 끝났지만 900 s 를 넘겨 사후 검사로 멈춘 unit · tweak(행) = 완료 행을 고침."""
    nr = {u: {"category": GATE, "reason": "합성"} for u in units if u.startswith("J_Vs|")}
    nr.update({u: {"category": c, "reason": "합성"} for u, c in (hide or {}).items()})
    p = plan(units, nr, MAT["npy"])
    partials, pa, lines, waves, rules = dict(partials), {}, [], [], []
    for k, tasks in enumerate(p):
        halted, skipped = stop_wave == k, uncalled and k == len(p) - 1
        why = LATE if skipped else stop if halted and slow_unit is None else f"runner_a 사후 검사 — P5 EXCEEDED_900 {slow_unit}" if halted else None
        entries = []
        for n, x in enumerate(tasks):
            tid = x["task_id"]
            if skipped or (halted and slow_unit is None and n >= done_first and tid not in partials and tid not in lost):
                r = {"task_id": tid, "worker": x["worker"], "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": why}
            elif halted and (tid in partials or tid in lost):
                r = interrupted(x, why, partials.get(tid, 1))
                if tid in partials:
                    r["structural_partial"] = partial(x, pa, partials[tid])
                    entries.append(dict(clone(STOP_ERROR), task_id=tid, t=1.0, partial=clone(r["structural_partial"])))
            else:
                r = done(x, pa)
                if tweak:
                    tweak(r)
            pa.setdefault(x["unit"], []).append(r)
        us = list(dict.fromkeys(x["unit"] for x in tasks))
        verdict = {u: "INCOMPLETE" if any(r["state"] != "COMPLETED" for r in pa[u]) else "EXCEEDED_900" if u == slow_unit else "WITHIN_900" for u in us}
        post = [{"wave": k + 1, "check": "P5", "task_id": None, "unit": slow_unit, "value": {"item": "EXCEEDED_900"}}] if halted and slow_unit else []
        ident = {"wave": k + 1, "n_tasks": len(tasks), "first_unit": us[0], "task_ids": [tasks[0]["task_id"], tasks[-1]["task_id"]],
                 "task_unit": {str(x["task_id"]): x["unit"] for x in tasks}, "task_run_x0": {str(x["task_id"]): [x["run_id"], list(x["x0"])] for x in tasks},
                 "worker_assignment": {str(x["task_id"]): x["worker"] for x in tasks}, "units": {u: {"p4_ok": True, "p5": v} for u, v in verdict.items()},
                 "global_stop_returned": why, "post_checks": post}
        basis = {u: {"verdict": v, "basis": {} if v == "INCOMPLETE" else {"first_start_rel": 0.0, "last_end_rel": 1.0, "span_s": 1.0, "limit_s": 900}}
                 for u, v in verdict.items()}
        if skipped:
            lines.append({**{q: LINE[q] for q in ("t0", "t0_utc", "remaining")}, **ident, "supervise_called": False, "reason": why})
            waves.append({"wave": k + 1, "supervise_called": False, "reason": why, "stop_rule": None, "p4_failures": [], "p5_units": basis})
            continue
        lines.append({**clone(LINE), **ident, "supervise_called": True, "reason": None, "structural": entries, "global_stop": None if post else why})
        one = clone(RULE)
        one["params"].update(maxfev=MAXFEV, units=us, wave_id=k + 1, n_tasks=len(tasks))
        one.update(closed_units=us, closed_at=dict.fromkeys(us, 1.0))
        rules.append(one)
        waves.append({"wave": k + 1, "supervise_called": True, "stop_rule": clone(one), "p4_failures": [], "p5_units": basis})
    order = [u for tasks in p for u in dict.fromkeys(x["unit"] for x in tasks)]
    pa = {u: pa[u] for u in sorted(pa)}                                # STORE_A 는 이름순으로 적힌다 — 실행 순서와 다르다
    units_ok = {u: v for ln in lines for u, v in ln["units"].items()}
    ready = sorted(u for u in order if units_ok[u]["p5"] == "WITHIN_900")
    s, h, end, rule = clone(BLANK["STORE_A"]), clone(BLANK["HEADER"]), clone(BLANK["END_RECORD"]), clone(BLANK["RULE_A"])
    s.update(planned_units=list(units), not_run=nr, phase_a=pa, next_task_id=sum(map(len, p)),
             rho_denominators={u: [best(pa[f"{d}|A0|{u.split('|')[2]}"]) for d in ("J_V", "J_D")] for u in order if u.startswith("rho|")})
    stop_all, n_called = lines[-1]["global_stop_returned"], sum(ln["supervise_called"] for ln in lines)
    end["runner"].update(calls=len(lines), supervise_calls=n_called, supervisor_lines=len(lines), persistent_stop=stop_all)
    end.update(waves=len(lines), handoff={"units": ready, "excluded": {u: ["합성"] for u in order if u not in ready}})
    rule.update(rules=rules, waves=waves, units=clone(units_ok), post_checks=[clone(q) for ln in lines for q in ln["post_checks"]])
    return {"mat": dict(MAT, rec_sha={n: "sha256 — " + n for n in FILES}), "STORE_A": s, "SUPERVISOR_A": lines, "HEADER": h, "END_RECORD": end, "RULE_A": rule,
            "ROWS_A": {"rows": [clone(r) for u in order for r in pa[u]], "n_rows": sum(len(pa[u]) for u in order), "order": "합성"}}


FILES = [n for n in REAL["END_RECORD"]["records_before_end"]["files"]]
BLANK = clone(dict(REAL, STORE_A={k: v for k, v in REAL["STORE_A"].items() if k != "phase_a"}, RULE_A={k: v for k, v in REAL["RULE_A"].items() if k != "rules"}))
BLANK["STORE_A"].update(schema="reil-c4a-store-a-v2", options=META, events=BLANK["STORE_A"]["events"][:1] + BLANK["STORE_A"]["events"][-2:],
                        summaries=dict(list(BLANK["STORE_A"]["summaries"].items())[:1]),
                        row_integrity={"ok": True, "units": dict(list(BLANK["STORE_A"]["row_integrity"]["units"].items())[:1])})
BLANK["HEADER"].update(maxfev=MAXFEV, options=dict(META, maxfev=MAXFEV))
BLANK["HEADER"]["identity"].update(options_generation=GEN, manifest_sha256_actual=PIN["seal"], manifest_sha256_expected=PIN["seal"], full_c6_check="NOT_RUN")
BLANK["HEADER"]["implementation_basis"]["opts_path"] = "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md"
BLANK["END_RECORD"].update(schema="reil-c4a-end-record-v2", options=META, options_error=None)
BLANK["END_RECORD"]["records_before_end"]["files"] = {n: "sha256 — " + n for n in FILES}


def waves_zero(prep=True, not_run=None):
    r = folder()
    r["STORE_A"].update(planned_units=[], not_run=not_run or {}, phase_a={}, rho_denominators={}, next_task_id=0)
    r["ROWS_A"].update(rows=[], n_rows=0)
    r["RULE_A"].update(rules=[], waves=[], units={})
    r["SUPERVISOR_A"] = []
    r["END_RECORD"].update(waves=0, prep_exceeded=prep, handoff={"units": [], "excluded": {}})
    r["END_RECORD"]["runner"].update(calls=0, supervise_calls=0, supervisor_lines=0, persistent_stop=None)
    return r


# ================================================================ 5. 정상 기록 — 앞의 일곱은 요청서 §6-1 의 폴더 시험에도 쓴다
AFTER1 = {"rho|A0|2": PRE}
ALL_RHO = {f"rho|A0|{i}": PRE for i in range(3)}
PT = 1029                                                             # `stopped` 에서 부분 기록을 돌려받은 작업 — 둘째 ρ wave 의 run 5 (예측의 넷째 좌표가 정확히 1.0)


def no_witness(r):
    if r["unit"] == "J_D|A0|1":
        solver_error(r, 6)


def zero_value(r):
    if r["unit"] == "J_D|A0|0" and r["run_id"] == 0:
        r.update(value=0.0, fun=0.0)


def never_called(unit, ids):
    return lambda r: solver_error(r, 0) if r["unit"] == unit and r["run_id"] in ids else None


def nan_partial():
    r = folder(AFTER1, 2, partials={PT: 3}, lost={1030}, done_first=5)
    on_part(r, PT, lambda q: q.__setitem__("fun", float("nan")))
    return {k: v if k == "mat" else json.loads(json.dumps(v)) for k, v in r.items()}     # 판정기처럼 파일마다 따로 읽는다


def notice_failed():
    r = folder(AFTER1, 2, partials={PT: 1}, lost={1030}, done_first=5)
    on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"))
    return r


def rule_event():
    r = folder(AFTER1, 2, lost={1029, 1030}, done_first=5)
    r["SUPERVISOR_A"][-1]["structural"].append({"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule", "type": "ValueError", "message": "합성", "t": 1.0})
    return r


NORMAL = {
    "complete": folder,
    "stopped": lambda: folder(AFTER1, 2, partials={PT: 3}, lost={1030}, done_first=5),
    "no_call_row": lambda: folder(tweak=never_called("J_V|A0|1", {7})),
    "stopped_no_call_partial": lambda: folder(AFTER1, 2, partials={PT: 0}, lost={1030}, done_first=5),
    "rho_precondition": lambda: folder({"rho|A0|1": PRE}, tweak=no_witness),
    "last_wave_not_started": lambda: folder(uncalled=True),
    "first_wave_stop_no_call": lambda: folder(ALL_RHO, 0, partials={1: 0}, lost={0, 2, 3}),
    "waves_zero": waves_zero,
    "zero_denominator_rho_not_run": lambda: folder({"rho|A0|0": PRE}, tweak=zero_value),
    "first_wave_stop_midway": lambda: folder(ALL_RHO, 0, partials={300: 2}, lost={301, 302, 303}, done_first=300),
    "stopped_after_all_rows_finished": lambda: folder(ALL_RHO, 0, slow_unit="J_V|A1|0"),
    "measurement_deadline": lambda: folder(AFTER1, 2, stop=SLOW, lost={1029, 1030, 1031, 1032}, done_first=5),
    "late_structural_after_the_deadline": lambda: folder(AFTER1, 2, stop=SLOW, partials={PT: 3}, lost={1030}, done_first=5),
    "partial_with_nan": nan_partial,
    "first_notice_failed": notice_failed,
    "stop_rule_event": rule_event,
    "two_partials": lambda: folder(AFTER1, 2, partials={1029: 3, 1030: 2}, lost={1031}, done_first=5),
}
FOLDER_ACCEPT = tuple(NORMAL)[:7]


# ================================================================ 6. 거부 경우 — (이름, {항목: (번호, 이름)}, 바탕, 바꾸는 함수). 행은 두 파일 · 부분 기록은 세 곳을 함께 바꾼다
def rows_of(rec):
    return [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs], rec["ROWS_A"]["rows"]


def on_row(rec, tid, fn, files=2):
    for rs in rows_of(rec)[:files]:
        fn(next(r for r in rs if r["task_id"] == tid))


def entry(rec, tid):
    return next(e for ln in rec["SUPERVISOR_A"] for e in ln.get("structural") or [] if e["task_id"] == tid)


def on_part(rec, tid, fn, places=3):
    """부분 기록의 세 사본 — STORE_A 의 행 · ROWS_A 의 행 · 감시 줄의 항목."""
    for rs in rows_of(rec)[:places]:
        fn(next(r for r in rs if r["task_id"] == tid)["structural_partial"])
    if places == 3:
        fn(entry(rec, tid)["partial"])


def put(*path, value):
    def f(rec):
        d = rec
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
    return f


def nudge(key):
    return lambda r: r.__setitem__(key, [r[key][0] + 0.001] + r[key][1:])


def both_points(r):
    nudge("x_base")(r)
    r["x_first"] = list(r["x_base"])


def in_unit(rec, unit, fn):
    """한 unit 의 행 목록을 두 파일에서 함께 바꾼다."""
    rs = rec["STORE_A"]["phase_a"][unit]
    ids = {r["task_id"] for r in rs}
    at = next(i for i, r in enumerate(rec["ROWS_A"]["rows"]) if r["task_id"] in ids)
    fn(rs)
    rec["ROWS_A"]["rows"][at:at + 128] = clone(rs)


def swap_pair(rs):
    for k in ("run_id", "x0"):
        rs[2][k], rs[3][k] = rs[3][k], rs[2][k]


def swap_units(rec):
    pa, rows = rec["STORE_A"]["phase_a"], rec["ROWS_A"]["rows"]
    pa["J_V|A0|0"], pa["J_V|A1|0"] = pa["J_V|A1|0"], pa["J_V|A0|0"]
    rows[0:128], rows[128:256] = rows[128:256], rows[0:128]


def unseen(**kw):
    def f(r):
        solver_error(r, 0)
        r.update(kw)
    return f


def everywhere(rec):
    w = dict(OPT, final_tr_radius="1e-05")
    for f in ("HEADER", "STORE_A", "END_RECORD"):
        rec[f]["options"]["passed"] = dict(w)
    for rs in rows_of(rec):
        for r in rs:
            r["options_received"] = dict(w)


def table(rec, fn):
    """봉인의 표를 바꾸고 두 sha256 과 기록에 적힌 값을 모두 맞춘다 — 바이트가 아니라 칸의 확인이 걸리게."""
    rec["mat"]["opt"] = clone(rec["mat"]["opt"])
    fn(rec["mat"]["opt"])
    rec["pin"] = dict(PIN_SMALL, seal="새 MANIFEST", options="새 표")
    rec["mat"].update(seal_sha="새 MANIFEST", opt_sha="새 표", seal=dict(rec["mat"]["seal"], **{"COBYQA_OPTIONS.json": "새 표"}))
    for f in ("HEADER", "STORE_A", "END_RECORD"):
        rec[f]["options"].update(sealed_sha256="새 표", seal_manifest_sha256="새 MANIFEST")
    rec["HEADER"]["identity"].update(manifest_sha256_actual="새 MANIFEST", manifest_sha256_expected="새 MANIFEST")


def S(n, name):
    return {"start_match": (n, name)}


def O(n, name):
    return {"options_binding": (n, name)}


def add_rho(rec, uid, den):
    rec["STORE_A"]["rho_denominators"][uid] = den


def ran_on_zero(rec):
    """분모가 0 인데 ρ 가 돈 기록 — 적힌 분모도 0 으로 맞춘다."""
    on_row(rec, 256, lambda q: q.update(value=0.0, fun=0.0))
    add_rho(rec, "rho|A0|0", [1.0, 0.0])


FOLDER_REFUSE = [                                                      # 요청서 §6-1 — 폴더의 사본으로도 보는 거부 41 (v2 의 이름 그대로 · 판정 전체 거짓 · 인계 0 까지)
    ("box_file", S(1, "box_file"), "complete", put("mat", "box_sha", value="다름")),
    ("npy_file", S(1, "npy_files"), "complete", lambda r: r["mat"].update(npy_sha=dict(r["mat"]["npy_sha"], **{"sobol_A0_their_box_seed0.npy": "다름"}))),
    ("arrays_manifest", S(1, "arrays_manifest"), "complete", put("mat", "arr_sha", value="다름")),
    ("unit_hidden_wrong_reason", S(2, "not_run_reason"), None, lambda: folder({"J_V|A1|0": GATE})),
    ("unit_hidden_data_gate", S(2, "not_run_reason"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": "NOT_RUN:JD_EMPTY_MASK"})),
    ("rho_hidden", S(2, "rho_not_run_without_cause"), None, lambda: folder({"rho|A0|1": PRE})),
    ("rho_hidden_before_the_stop", S(2, "rho_not_run_without_cause"), None,
     lambda: folder({"rho|A0|0": PRE, "rho|A0|2": PRE}, 1, partials={897: 3}, lost={898}, done_first=1)),
    ("supervisor_x0", S(4, "line_plan"), "complete", lambda r: nudge(1)(r["SUPERVISOR_A"][0]["task_run_x0"]["3"])),
    ("pair_swap", S(5, "row_identity"), "complete", lambda r: in_unit(r, "J_V|A1|0", swap_pair)),
    ("unit_swap", S(5, "task_order"), "complete", swap_units),
    ("row_order_in_unit", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.insert(5, rs.pop(6)))),
    ("duplicate_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.__setitem__(9, clone(rs[8])))),
    ("missing_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.pop() and None)),
    ("rows_a_only", S(5, "rows_copy"), "complete", lambda r: r["ROWS_A"]["rows"][77].__setitem__("wall", 0.5)),
    ("x_base_and_x_first_changed", S(6, "start_value"), "complete", lambda r: on_row(r, 140, both_points)),
    ("x_first_only", S(6, "first_call"), "complete", lambda r: on_row(r, 140, nudge("x_first"))),
    ("moved_flag_only", S(6, "start_value"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("start_moved", [not q["start_moved"][0]] + q["start_moved"][1:]))),
    ("no_call_with_value", S(6, "no_call_value"), "complete", lambda r: on_row(r, 140, lambda q: (q.update(x_first=q["x_base"]), unseen(x_first=list(q["x_base"]))(q))[0:0])),
    ("no_call_without_note", S(6, "no_call_note"), "complete", lambda r: on_row(r, 140, unseen(x_first_note=None))),
    ("no_call_but_converged", S(6, "no_call_termination"), "complete", lambda r: on_row(r, 140, unseen(termination="converged"))),
    ("evaluated_without_value", S(6, "first_call"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("x_first", None))),
    ("partial_x_base_and_x_first_changed", S(7, "partial_start_value"), "stopped", lambda r: on_part(r, PT, both_points)),
    ("partial_missing_in_row", S(7, "pair"), "stopped", lambda r: on_row(r, PT, lambda q: q.pop("structural_partial") and None)),
    ("partial_missing_in_line", S(7, "pair"), "stopped", lambda r: r["SUPERVISOR_A"][-1]["structural"].clear()),
    ("partial_no_call_with_value", S(7, "partial_no_call_value"), "stopped_no_call_partial", lambda r: on_part(r, PT, lambda q: q.__setitem__("x_first", list(q["x_base"])))),
    ("unit_never_observed", S(8, "handoff_unobserved"), None, lambda: folder(tweak=never_called("J_V|A1|0", range(128)))),
    ("seal_manifest", {**S(1, "seal_manifest"), **O(1, "seal_manifest")}, "complete", put("mat", "seal_sha", value="다름")),
    ("options_file", O(1, "options_file"), "complete", put("mat", "opt_sha", value="다름")),
    ("planned_value", O(2, "planned"), "complete", lambda r: table(r, lambda t: t["options"]["final_tr_radius"].__setitem__("planned", "1e-05"))),
    ("documented_false", O(2, "documented"), "complete", lambda r: table(r, lambda t: t["options"]["scale"].__setitem__("documented", False))),
    ("accepted_false", O(2, "accepted"), "complete", lambda r: table(r, lambda t: t.__setitem__("accepted", False))),
    ("implementation_names", O(2, "implementation"), "complete", lambda r: table(r, lambda t: t["implementation_files_sha256"].pop(IMPL[2]) and None)),
    ("header_options", O(3, "meta"), "complete", put("HEADER", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("store_options", O(3, "meta"), "complete", put("STORE_A", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("end_options", O(3, "meta"), "complete", put("END_RECORD", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("one_value_everywhere", O(3, "meta"), "complete", everywhere),
    ("header_generation", O(4, "identity"), "complete", put("HEADER", "identity", "options_generation", value="cobyqa-opts-v1")),
    ("store_schema_v1", O(5, "schema"), "complete", put("STORE_A", "schema", value="reil-c4a-store-a-v1")),
    ("end_schema_v1", O(5, "schema"), "complete", put("END_RECORD", "schema", value="reil-c4a-end-record-v1")),
    ("one_row", O(6, "row_options"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("options_received", dict(OPT, initial_tr_radius="1.0")))),
    ("one_partial", O(6, "partial_options"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("options_received", dict(OPT, initial_tr_radius="1.0")))),
]


def entry_twice(rec):
    s = rec["SUPERVISOR_A"][-1]["structural"]
    s.append(clone(s[0]))


def unnumbered(rec):
    """번호를 지운 항목에 부분 기록을 남기고 행의 것은 지움 — 돌려받은 부분 기록이 '돌려받지 못함' 으로 숨는다."""
    entry(rec, PT)["task_id"] = None
    on_row(rec, PT, lambda q: q.pop("structural_partial") and None)


def erased(rec):
    rec["SUPERVISOR_A"][-1]["structural"].clear()
    on_row(rec, PT, lambda q: q.pop("structural_partial") and None)


def true_id(rec):
    rec["SUPERVISOR_A"][0]["structural"][0]["task_id"] = True


def quietly_unfinished(rec):
    """중지가 없는 wave 의 행 하나를 시작 안 함으로 — p5 와 인계까지 맞춘다."""
    on_row(rec, 140, lambda q: (q.clear(), q.update(task_id=140, worker=0, state="NOT_STARTED", t_start_rel=None, interrupt_reason="합성"))[0:0])
    rec["SUPERVISOR_A"][0]["units"]["J_V|A1|0"]["p5"] = "INCOMPLETE"
    rec["END_RECORD"]["handoff"]["units"].remove("J_V|A1|0")
    rec["END_RECORD"]["handoff"]["excluded"]["J_V|A1|0"] = ["합성"]


def dropped_unit(rec):
    rec["END_RECORD"]["handoff"]["units"].remove("J_V|A1|0")


def dropped_and_noted(rec):
    dropped_unit(rec)
    rec["END_RECORD"]["handoff"]["excluded"]["J_V|A1|0"] = ["합성"]


def fake_stop(rec):
    """마지막 감시 줄에만 중지를 적고 뒤의 ρ 를 숨김."""
    rec["SUPERVISOR_A"][-1]["global_stop_returned"] = STOP


def other_wave(rec):
    ls = rec["SUPERVISOR_A"]
    ls[0]["structural"].append(ls[-1]["structural"].pop())


def fewer_lines(rec):
    for d in (rec["SUPERVISOR_A"], rec["RULE_A"]["rules"], rec["RULE_A"]["waves"]):
        d.pop()
    rec["END_RECORD"]["waves"] = 3
    rec["END_RECORD"]["runner"].update(calls=3, supervise_calls=3, supervisor_lines=3)


def flag_and_count(rec):
    rec["SUPERVISOR_A"][0]["supervise_called"] = False
    rec["RULE_A"]["waves"][0].update(supervise_called=False, stop_rule=None)
    rec["RULE_A"]["rules"].pop(0)
    rec["END_RECORD"]["runner"]["supervise_calls"] -= 1


def look_started(rec):
    """부르지 않은 wave 의 표지만 참으로 (부른 횟수도 맞춤)."""
    rec["SUPERVISOR_A"][-1].update(supervise_called=True, reason=None, global_stop=LATE)
    rec["RULE_A"]["rules"].append(clone(rec["RULE_A"]["rules"][-1]))
    rec["RULE_A"]["waves"][-1].update(supervise_called=True, stop_rule=clone(rec["RULE_A"]["rules"][-1]))
    rec["END_RECORD"]["runner"]["supervise_calls"] += 1


def uncalled(rec):
    """마지막 wave 를 '부르지 않음' 으로 앞뒤가 맞게 적는다 — 행은 완료한 그대로 둔다."""
    ln = rec["SUPERVISOR_A"][-1]
    ln.update(supervise_called=False, reason=LATE, global_stop_returned=LATE)
    del ln["structural"], ln["global_stop"]
    rec["RULE_A"]["rules"].pop()
    rec["RULE_A"]["waves"][-1].update(supervise_called=False, stop_rule=None)
    rec["END_RECORD"]["runner"].update(supervise_calls=3, persistent_stop=LATE)


def stop_without_a_cause(rec):
    """돌려준 중지와 끝 기록의 지속 중지는 서로 같지만 감시의 중지도 사후 검사도 없다."""
    fake_stop(rec)
    rec["END_RECORD"]["runner"]["persistent_stop"] = STOP


def early_stop(rec):
    rec["SUPERVISOR_A"][0].update(global_stop=STOP, global_stop_returned=STOP)


def extra_unit(rec):
    rec["STORE_A"]["phase_a"]["J_Vs|A0|0"] = clone(rec["STORE_A"]["phase_a"]["J_V|A0|0"])


def entry_of(tid, on_the_row=False):
    """마지막 감시 줄에 그 작업의 항목을 하나 더 (행에도 같은 부분 기록을 둘 수 있다)."""
    def f(rec):
        e = clone(entry(rec, PT))
        e.update(task_id=tid)
        rec["SUPERVISOR_A"][-1]["structural"].append(e)
        if on_the_row:
            on_row(rec, tid, lambda q: q.__setitem__("structural_partial", clone(e["partial"])))
    return f


def one_sided_type(rec):
    entry(rec, PT)["partial"]["worker"] = True


def true_at_one(key):
    """예측이 정확히 1.0 인 좌표에 true — 값으로는 같다."""
    def f(rec):
        r = next(r for r in rows_of(rec)[0] if r["unit"] == "J_V|A0|2" and 1.0 in r["x_base"])
        j = r["x_base"].index(1.0)
        on_row(rec, r["task_id"], lambda q: q[key].__setitem__(j, True))
    return f


DIRECT_REFUSE = [                                                      # 요청서 §6-1 — 확인 함수를 바로 불러서만 보는 거부 48
    ("data_unit_hidden_alone", S(2, "not_run_reason"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": PRE})),
    ("rho_run_on_a_zero_denominator", S(2, "rho_run_without_precondition"), "complete", ran_on_zero),
    ("denominator_changed", S(2, "rho_denominators"), "complete", lambda r: add_rho(r, "rho|A0|1", [1.5, 2.0])),
    ("call_flag_only", S(4, "uncalled_line"), "complete", put("SUPERVISOR_A", 0, "supervise_called", value=False)),
    ("partial_task_id_changed", S(7, "partial_identity"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("task_id", 896))),
    ("partial_count_erased", S(7, "partial_eval_bound"), "stopped", lambda r: on_part(r, PT, lambda q: (q.pop("n_eval"), q.update(x_first=None, x_first_note=NO_CALL))[0:0])),
    ("rule_maxfev", O(3, "maxfev"), "complete", lambda r: [d["params"].__setitem__("maxfev", 1024) for d in (r["RULE_A"]["rules"][1], r["RULE_A"]["waves"][1]["stop_rule"])][0:0]),
    ("record_file_changed_later", {**S(1, "record_files"), **O(1, "record_files")}, "complete", lambda r: r["mat"]["rec_sha"].__setitem__("STORE_A.json", "다름")),
    ("waves_zero_without_the_deadline", S(2, "waves_zero"), None, lambda: waves_zero(prep=False)),
    ("waves_zero_with_leftovers", S(2, "waves_zero"), None, lambda: waves_zero(not_run={"J_Vs|A0|0": {"category": GATE, "reason": "합성"}})),
    ("deadline_flag_with_waves", S(2, "waves_zero"), "complete", put("END_RECORD", "prep_exceeded", value=True)),
    ("stop_only_in_the_last_line", S(2, "stop"), None, lambda: (lambda r: (fake_stop(r), r)[1])(folder({"rho|A0|2": PRE}))),
    ("stop_in_an_earlier_line", S(2, "stop"), "complete", early_stop),
    ("stop_without_a_cause", S(2, "stop"), None, lambda: (lambda r: (stop_without_a_cause(r), r)[1])(folder({"rho|A0|2": PRE}))),
    ("stop_seen_by_the_monitor_only", S(2, "stop"), "complete", put("SUPERVISOR_A", 1, "global_stop", value=STOP)),
    ("unknown_name_among_the_not_run", S(2, "not_run_reason"), "complete", put("STORE_A", "not_run", "J_X|A0|0", value={"category": GATE, "reason": "합성"})),
    ("rho_hidden_as_a_gate", S(2, "not_run_reason"), "stopped", put("STORE_A", "not_run", "rho|A0|2", "category", value=GATE)),
    ("denominator_for_a_rho_that_did_not_run", S(2, "rho_denominators"), "stopped", lambda r: add_rho(r, "rho|A0|2", [1.0, 2.0])),
    ("rho_value_does_not_follow_the_denominators", S(2, "rho_value"), "complete", lambda r: on_row(r, 900, lambda q: q.__setitem__("value", q["value"] + 0.001))),
    ("next_task_id_is_short", S(3, "next_task_id"), "complete", put("STORE_A", "next_task_id", value=1279)),
    ("one_line_missing", S(4, "line_count"), "complete", fewer_lines),
    ("call_flag_and_count", S(4, "uncalled_line"), "complete", flag_and_count),
    ("uncalled_wave_marked_as_called", S(4, "called_line"), "last_wave_not_started", look_started),
    ("uncalled_line_with_a_structural_list", S(4, "uncalled_line"), "last_wave_not_started", put("SUPERVISOR_A", -1, "structural", value=[])),
    ("finished_rows_in_an_uncalled_wave", S(4, "uncalled_line"), "complete", uncalled),
    ("unfinished_rows_without_a_stop", S(4, "missing_stop"), "complete", quietly_unfinished),
    ("finished_unit_marked_incomplete", S(4, "unit_verdict"), "complete", put("SUPERVISOR_A", 0, "units", "J_V|A1|0", "p5", value="INCOMPLETE")),
    ("call_count_only", {**S(4, "call_counts"), **O(3, "maxfev")}, "complete", put("END_RECORD", "runner", "supervise_calls", value=3)),
    ("rows_of_a_unit_that_did_not_run", S(5, "unit_set"), "complete", extra_unit),
    ("true_in_x_base", S(6, "start_type"), "complete", true_at_one("x_base")),
    ("true_in_x_first", S(6, "first_call"), "complete", true_at_one("x_first")),
    ("partial_x0_changed", S(7, "partial_identity"), "stopped", lambda r: on_part(r, PT, nudge("x0"))),
    ("partial_copies_differ_in_type", S(7, "pair"), "stopped", one_sided_type),
    ("entry_twice", S(7, "pair"), "stopped", entry_twice),
    ("entry_number_is_true", S(7, "entry_task"), None, lambda: (lambda r: (true_id(r), r)[1])(folder(ALL_RHO, 0, partials={1: 3}, lost={0, 2, 3}))),
    ("entry_for_a_task_of_an_earlier_wave", S(7, "entry_task"), "stopped", entry_of(5)),
    ("partial_on_a_finished_row", S(7, "pair"), "stopped", entry_of(1024, True)),
    ("entry_moved_to_an_earlier_line", S(4, "missing_stop"), "stopped", other_wave),
    ("entry_without_partial", S(7, "entry_partial"), "stopped", lambda r: entry(r, PT).pop("partial") and None),
    ("returned_partial_without_a_number", S(7, "entry_task"), "stopped", unnumbered),
    ("returned_partial_erased_everywhere", S(7, "structural_missing"), "stopped", erased),
    ("finished_unit_dropped_from_the_handoff", S(8, "handoff_list"), "complete", dropped_and_noted),
    ("unfinished_unit_in_the_handoff", S(8, "handoff_list"), "stopped", lambda r: r["END_RECORD"]["handoff"]["units"].append("rho|A0|1")),
    ("nothing_checked", S(8, "nothing_checked"), None, lambda: folder(ALL_RHO, 0, lost={0, 1, 2, 3}, stop=SLOW)),
    ("first_wave_not_started", S(8, "nothing_checked"), None, lambda: folder(ALL_RHO, uncalled=True)),
    ("all_documented_false", O(2, "all_documented"), "complete", lambda r: table(r, lambda t: t.__setitem__("all_documented", False))),
    ("options_error_without_a_field", O(3, "options_error"), "complete", lambda r: r["END_RECORD"].pop("options_error")),
    ("identity_with_problems", O(4, "identity"), "complete", put("HEADER", "identity", "problems", value=["합성"])),
]
BASE = {}


def build(case):
    """경우 하나의 기록 → (기록, 고정값)."""
    name, want, base, fn = case
    if base is None:
        rec = fn()
    else:
        if base not in BASE:
            BASE[base] = pickle.dumps(NORMAL[base](), -1)
        rec = pickle.loads(BASE[base])
        fn(rec)
    return rec, rec.pop("pin", PIN_SMALL)


PARTS = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "END_RECORD", "RULE_A", "mat")


def touched(case, rec, pin):
    """바탕에서 바뀐 기록의 이름 (재료의 바이트는 '재료' · 판정기의 두 고정값까지 맞춘 것은 그렇게 적는다)."""
    if case[2] is None:
        return "기록을 다시 만듦"
    old = pickle.loads(BASE[case[2]])
    return " · ".join(["재료" if n == "mat" else n for n in PARTS if not eq(rec[n], old[n])] + (["고정값 둘"] if pin is not PIN_SMALL else []))


def holds(want, got):
    """시험의 단언 — 적힌 항목만 거짓이고 번호와 이름이 맞고, 나머지 항목은 참."""
    return all((v[0] is False and (v[1], v[2]) == want[k]) if k in want else v[0] is True for k, v in got.items())


def show(got):
    return " · ".join(f"{k} " + ("참" if v[0] else f"거짓 {v[1]} {v[2]}" + (f" ({v[3]})" if v[3] else "")) for k, v in got.items())


# ================================================================ 7. 출력
def real_run():
    """2026-12-08 실행 기록에 새 칸만 계산해 채운 기록 (나머지 칸 · 값 · 순서는 그대로)."""
    s, rows = REAL["STORE_A"], load("ROWS_A.json")
    for r in [r for rs in s["phase_a"].values() for r in rs] + rows["rows"]:
        r.update(clone(predict(r["x0"], *box_of(r["region"]))), options_received=dict(OPT))
        r.update(x_first=list(r["x_base"]), x_first_note=None)
    s.update(schema="reil-c4a-store-a-v2", options=META)
    h, end = clone(BLANK["HEADER"]), clone(REAL["END_RECORD"])
    files = {n: sha((RUN / n).read_bytes()) for n in FILES}
    end.update(schema="reil-c4a-end-record-v2", options=META, options_error=None)
    return {"mat": dict(MAT, rec_sha=files), "STORE_A": s, "ROWS_A": rows, "SUPERVISOR_A": REAL_LINES, "HEADER": h, "END_RECORD": end, "RULE_A": REAL["RULE_A"]}


JOB = {}


def survives(key):
    """이 확인 하나를 뺀 판정기에서 시험의 단언이 하나도 깨지지 않는가 — 그 확인에 처음 걸린 경우만 다시 판정한다 (다른 경우의 결과는 바뀔 수 없다)."""
    skip = frozenset([key])
    return all(holds(want, judge(rec, pin, skip)) for want, rec, pin, got in JOB["tests"]
               if any(v[0] is False and (k, v[1], v[2], v[3]) == key for k, v in got.items()))


def leave_one_out(tests, keys):
    """tests = [(기대, 기록, 고정값)] → 하나 빼도 모두 통과하는 확인. 정상 기록은 확인을 빼도 늘 받아들여지므로 따로 보지 않는다."""
    JOB["tests"] = [(want, rec, pin, judge(rec, pin)) for want, rec, pin in tests]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        return [k for k, ok in zip(keys, pool.map(survives, keys, chunksize=2)) if ok]


def label(k):
    return f"{'시작점' if k[0] == 'start_match' else '옵션'} {k[1]} {k[2]}" + (f" ({k[3]})" if k[3] else "")


def wrap(names, width=5):
    return "\n".join("     " + " · ".join(names[i:i + width]) for i in range(0, len(names), width))


def main():
    gc.disable()                                                        # 순환 참조를 만들지 않는다 — 큰 기록 수십 개를 들고 있을 때 빠르다
    used = set()
    print(f"A. 정상 기록 {len(NORMAL)} — 모두 받아들여야 한다 (앞의 {len(FOLDER_ACCEPT)} 은 폴더 시험에도 쓴다)")
    for name, make in NORMAL.items():
        got = judge(make(), used=used)
        n = got["start_match"][4] or {}
        print(f"  {name}: {show(got)} · " + (n.get("note") or f"대조 {n['checked']} (관측 일치 {n['observed']} · 미관측 {n['unobserved']} · 부분 기록 {n['partials']}, 그 가운데 미관측 "
              f"{n['partials_unobserved']}) · 돌려받지 못함 {n['not_returned']} · 시작 안 함 {n['not_started']}" if n else "세지 못함"))
        assert all(v[0] for v in got.values()), name
    print("B. 거부 경우 — 적힌 항목만 거짓이고 번호와 이름이 맞아야 한다 ([ ] 안은 바꾼 기록 · 해시는 그 뒤에 맞춘다)")
    tests = []
    for tag, cases in (("폴더의 사본으로도 보는 것", FOLDER_REFUSE), ("확인 함수를 바로 불러서만 보는 것", DIRECT_REFUSE)):
        print(f"  {tag} {len(cases)}")
        for case in cases:
            rec, pin = build(case)
            got = judge(rec, pin, used=used)
            tests.append((case[1], rec, pin))
            print(f"    {case[0]}: {show(got)} [{touched(case, rec, pin)}]")
            assert holds(case[1], got), (case[0], case[1], got)
    keys = sorted(used)
    left = leave_one_out(tests, keys)
    print(f"C. 확인을 하나씩 뺀 판정기 — 모형이 나눈 확인 {len(keys)} (시작점 {sum(k[0] == 'start_match' for k in keys)} · 옵션 {sum(k[0] != 'start_match' for k in keys)}) 가운데 "
          f"위의 거부 {len(tests)} 만으로는 {len(left)} 을 알아채지 못한다. 칸 표의 경우를 더하면 어떻게 되는지는 field_table_v3.py 가 본다")
    print(wrap([label(k) for k in left]))
    print("D. 2026-12-08 실행 기록 전체 (새 칸만 계산해 채움)")
    got = judge(real_run(), PIN)
    print(f"  {show(got)} · {json.dumps(got['start_match'][4], ensure_ascii=False)}")
    assert all(v[0] for v in got.values())


if __name__ == "__main__":
    main()
