"""2b 구현 요청서 v2 의 설계 계산 — 구현이 아니다. 표준 라이브러리만 쓰고 저장소에 커밋된 파일만 읽는다. venv · numpy · COBYQA · 시험 · 게이트를 부르지 않는다.
읽는 것: 옛 C6 봉인 · Phase A 배열 · 2026-12-08 Phase A 실행 기록 넷 (HEADER · STORE_A · ROWS_A · SUPERVISOR_A) · 시험 파일 넷의 글자 · 2026-12-08 수집 목록.
요청서 v1 의 계산 (`../reil_opts2_impl_request_20261223/design_calc.py`) 은 그대로 유효하다. 여기에는 v2 에서 새로 필요한 것만 있다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v2_20261223/design_calc_v2.py"""
import ast
import copy
import hashlib
import json
import math
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
NS, ARR = BMS / "reil_c6_rebuild_20261124", BMS / "reil_c4_arrays_20261013"
RUN = BMS / "evidence" / "reil_c4a_20261208" / "run"
PIN = {NS / "MANIFEST.json": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e",
       ARR / "MANIFEST.json": "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c",
       BMS / "tests" / "test_c4a_callcount.py": "22dc3fd9cde56c5fb29b153b39f449c6251cbe0f3c1a2af834f8a3a59e262433",
       BMS / "evidence/reil_c4a_impl_20261208/b1/calls/NODEIDS_A.txt": "fe85bd735f209a9ab4c4c645e0f9258c8941aee4d58f5488ca88c7df64097378",
       RUN / "HEADER.json": "2b5f2dde7c44d4da7036555d57cdd76d85f3073edd4792a37d9079aaad987cc2",
       RUN / "STORE_A.json": "9d05499ea3c5bf807ded09703c8bf058dae3c28e89d06db14fd987783e231b4d",
       RUN / "ROWS_A.json": "c84a6be7f95116b218ca1125f4f7c8ea941104ef701562c93a0c993cad30212d",
       RUN / "SUPERVISOR_A.jsonl": "c496f5aa2d93e7a189915cc42c44ec77f8d16e452e0636cd2abf36a6820472ce"}
EPS = 2.0 ** -52
KINDS = (("J_V", "A0"), ("J_V", "A1"), ("J_V", "A2"), ("J_D", "A0"), ("rho", "A0"), ("J_Vs", "A0"), ("J_Vs", "A1"))
UNITS = [f"{o}|{r}|{row}" for row in range(11) for o, r in KINDS]
REGION_ARRAY = {"A0": "A0_their_box", "A1": "A1_A2_wide_box", "A2": "A1_A2_wide_box"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True)


# ---------------------------------------------------------------- 시작점의 식 (요청서 §4-3 · v1 의 계산과 같은 글자)
def shift_one(z, r, low=-1, high=1):
    h = r / 2
    if z <= low + h:
        z = low
    if low + h < z <= low + r:
        z = min(low + r, high)
    if z >= high - h:
        z = high
    if high - r <= z < high - h:
        z = max(high - r, low)
    return z


def predict_start(x0, lo, hi, r=0.1):
    n = len(x0)
    tol = 10.0 * EPS * max(float(n), 1.0) * max([1.0] + [abs(v) for v in lo + hi])
    x_base, moved, z, fixed = [], [], [], []
    for j in range(n):
        a, b = lo[j], hi[j]
        if abs(a - b) < tol:
            x_base.append(min(max(0.5 * (a + b), a), b))
            moved.append(False)
            z.append((None, None))
            fixed.append(j)
            continue
        x = min(max(x0[j], a), b)
        f, s = 0.5 * (b - a), 0.5 * (b + a)
        z0 = (x - s) / f
        zb = float(shift_one(z0, min(r, 1.0)))
        x_base.append(min(max((zb + 0.0) * f + s, a), b))
        moved.append(zb != z0 and not ((x == a and zb == -1.0) or (x == b and zb == 1.0)))
        z.append((z0, zb))
    return {"x_base": x_base, "start_moved": moved, "start_moved_any": any(moved), "start_fixed": fixed,
            "start_projected": [j for j in range(n) if x0[j] < lo[j] or x0[j] > hi[j]], "_z": z}


def npy(b):
    n = struct.unpack("<H", b[8:10])[0]
    h = ast.literal_eval(b[10:10 + n].decode("latin1"))
    assert b[:6] == b"\x93NUMPY" and h == {"descr": "<f8", "fortran_order": False, "shape": (64, 4)}, h
    v = struct.unpack("<256d", b[10 + n:])
    return [list(v[i * 4:(i + 1) * 4]) for i in range(64)]


for p, want in PIN.items():
    assert sha(p.read_bytes()) == want, p
ns_man, arr_man = (json.loads((d / "MANIFEST.json").read_bytes()) for d in (NS, ARR))
sob_b = (NS / "SOBOL_PHASE_A.json").read_bytes()
assert sha(sob_b) == ns_man["SOBOL_PHASE_A.json"]
SOB = json.loads(sob_b)
START, BOX = {}, {}
for region, key in REGION_ARRAY.items():
    BOX[region] = SOB["boxes"][key]
    for seed in (0, 1):
        b = (ARR / f"sobol_{key}_seed{seed}.npy").read_bytes()
        assert sha(b) == arr_man[f"sobol_{key}_seed{seed}.npy"]
        START[region, seed] = npy(b)

# ---------------------------------------------------------------- A. 판정기의 계획 규칙을 v1 의 실제 실행 기록에
print("A. 판정기의 계획 규칙 (요청서 §4-7) — 2026-12-08 실행 기록으로")


def plan(units, not_run):
    """판정기가 스스로 만드는 계획 — 1 파 = ρ 밖 unit 가운데 미실행이 아닌 것 (표 순서) · 그 뒤 ρ unit 마다 한 파 · 번호는 0 부터 이어짐."""
    waves = [[u for u in units if not u.startswith("rho|") and u not in not_run]]
    waves = [w for w in waves if w] + [[u] for u in units if u.startswith("rho|") and u not in not_run]
    out, tid = [], 0
    for us in waves:
        tasks = []
        for u in us:
            o, r, row = u.split("|")
            for rid in range(128):
                seed, i = divmod(rid, 64)
                tasks.append({"task_id": tid, "run_id": rid, "unit": u, "objective": o, "region": r, "row": int(row), "seed": seed,
                              "x0": START[r, seed][i], "worker": tid % 4})
                tid += 1
        out.append(tasks)
    return out


ID = ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")


def plan_check(units, store, rows, lines):
    """→ 어긋남의 종류별 수 (빈 dict = 맞음). 시작점 다섯 칸과 x_first 는 v1 기록에 없으므로 여기서 보지 않는다."""
    bad = {}

    def add(k, n=1):
        bad[k] = bad.get(k, 0) + n
    p = plan(units, store["not_run"])
    if len(lines) != len(p):
        add("파 수")
    for k, (ln, tasks) in enumerate(zip(lines, p)):
        t = {str(x["task_id"]): x for x in tasks}
        want = {"wave": k + 1, "n_tasks": len(tasks), "first_unit": tasks[0]["unit"], "task_ids": [tasks[0]["task_id"], tasks[-1]["task_id"]],
                "task_unit": {i: x["unit"] for i, x in t.items()}, "task_run_x0": {i: [x["run_id"], x["x0"]] for i, x in t.items()},
                "worker_assignment": {i: x["worker"] for i, x in t.items()}}
        for key, v in want.items():
            if ln.get(key) != v:
                add(f"감시 줄의 {key}")
    order = [u for tasks in p for u in dict.fromkeys(x["unit"] for x in tasks)]
    if set(order) != set(store["phase_a"]) or set(order) | set(store["not_run"]) != set(units) or set(order) & set(store["not_run"]):
        add("unit 집합")
    by_unit = {}
    for tasks in p:
        for x in tasks:
            by_unit.setdefault(x["unit"], []).append(x)
    for u in order:
        rs = store["phase_a"].get(u, [])
        if [r.get("task_id") for r in rs] != [x["task_id"] for x in by_unit[u]]:
            add("unit 안의 작업 번호 · 순서")
        for r, x in zip(rs, by_unit[u]):
            if any(r.get(key) != x[key] for key in ID):
                add("행의 식별 · x0")
    joined = [r for u in order for r in store["phase_a"].get(u, [])]
    if len(joined) != len(rows) or any(canon(a) != canon(b) for a, b in zip(joined, rows)):
        add("ROWS_A ≠ STORE_A (계획 순서)")
    return bad


store = json.loads((RUN / "STORE_A.json").read_bytes())
rows_doc = json.loads((RUN / "ROWS_A.json").read_bytes())
lines = [json.loads(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
assert UNITS == store["planned_units"]
rows = rows_doc["rows"]
print(f"  unit 표 77 = 기록의 planned_units {UNITS == store['planned_units']} · 미실행 {len(store['not_run'])} · 감시 줄 {len(lines)} · 행 {len(rows)}")
print(f"  정상 기록 → 어긋남 {plan_check(UNITS, store, rows, lines) or '없음'}")
p = plan(UNITS, store["not_run"])
exec_order = [u for tasks in p for u in dict.fromkeys(x["unit"] for x in tasks)]
name_order = list(store["phase_a"])
print(f"  STORE_A 의 unit 순 = 이름순 {name_order == sorted(name_order)} · 실행 순서와 자리가 다른 unit {sum(a != b for a, b in zip(name_order, exec_order))} / {len(exec_order)}"
      f" · 그래서 '두 파일의 행을 적힌 순서대로' 견주면 다른 행 {sum(a['task_id'] != b['task_id'] for a, b in zip([r for u in name_order for r in store['phase_a'][u]], rows))} / {len(rows)}")
old = {canon(r["options_received"]) for r in rows}
planned = {k: v["planned"] for k, v in json.loads((NS / "COBYQA_OPTIONS.json").read_bytes())["options"].items()}
print(f"  행의 options_received 는 한 가지 ({len(old)}) 이고 옛 봉인 표의 planned 여덟과 같음 {old == {canon(planned)}}")


def swap_pair(s, rs):
    a, b = s["phase_a"]["J_V|A0|0"][:2]
    ra, rb = (next(r for r in rs if r["task_id"] == t["task_id"]) for t in (a, b))
    for x, y in ((a, b), (ra, rb)):
        for k in ("run_id", "x0"):
            x[k], y[k] = y[k], x[k]


def swap_rows(s, rs):
    u = s["phase_a"]["J_D|A0|3"]
    i, j = (next(k for k, r in enumerate(rs) if r["task_id"] == t["task_id"]) for t in u[5:7])
    u[5], u[6], rs[i], rs[j] = u[6], u[5], rs[j], rs[i]


def swap_units(s, rs):
    s["phase_a"]["J_V|A1|2"], s["phase_a"]["J_V|A2|2"] = s["phase_a"]["J_V|A2|2"], s["phase_a"]["J_V|A1|2"]


def duplicate(s, rs):
    u = s["phase_a"]["rho|A0|4"]
    i = next(k for k, r in enumerate(rs) if r["task_id"] == u[9]["task_id"])
    u[9], rs[i] = copy.deepcopy(u[8]), copy.deepcopy(u[8])


def drop(s, rs):
    t = s["phase_a"]["rho|A0|10"].pop()["task_id"]
    rs[:] = [r for r in rs if r["task_id"] != t]


def rows_only(s, rs):
    rs[77]["value"] = 0.0


def hide_unit(s, rs):
    s["not_run"]["J_V|A2|5"] = {"category": "NOT_RUN:ENDPOINT_GATE", "reason": "거짓"}
    ids = {r["task_id"] for r in s["phase_a"].pop("J_V|A2|5")}
    rs[:] = [r for r in rs if r["task_id"] not in ids]


def v1_rule_ok(s):
    """요청서 v1 §4-7 의 행 규칙 — 행의 run_id 로 배열을 찾아 x0 를 견주고 unit 마다 run_id 0–127 이 한 번씩인지 본다.
    (v1 의 '두 파일의 행이 순서까지 같다' 는 여기 넣지 않았다 — 적힌 순서로 견주면 위 줄처럼 정상 기록부터 거부한다.)"""
    for u, rs in s["phase_a"].items():
        if sorted(r["run_id"] for r in rs) != list(range(128)) or any(r["x0"] != START[u.split("|")[1], r["run_id"] // 64][r["run_id"] % 64] for r in rs):
            return False
    return True


for name, f in (("두 작업의 번호 · 시작점 맞바꿈", swap_pair), ("한 unit 안에서 행 순서 맞바꿈", swap_rows), ("두 unit 의 행을 통째로 맞바꿈", swap_units),
                ("한 행을 옆 행의 사본으로", duplicate), ("마지막 행 하나를 뺌", drop), ("ROWS_A 만 바꿈", rows_only),
                ("한 unit 을 미실행으로 옮겨 숨김", hide_unit)):
    s2 = dict(store, phase_a={u: [dict(r) for r in rs] for u, rs in store["phase_a"].items()}, not_run=dict(store["not_run"]))
    r2 = [dict(r) for r in rows]
    f(s2, r2)
    print(f"  변조 — {name}: v1 의 행 규칙이 받아들임 {v1_rule_ok(s2)} · 새 규칙의 어긋남 {plan_check(UNITS, s2, r2, lines)}")


def j0_of(rs):
    """행에서 다시 구한 Ĵ⁽⁰⁾ — 증인이 valid 인 행의 재평가 값 가운데 최소 (`h.phase_a_summary` 와 같은 뜻 · 기록의 summaries 를 믿지 않는다)."""
    v = [r["value"] for r in rs if r.get("witness") == "valid"]
    return min(v) if v else None


def rho_blocked(u, units, s, ls):
    """ρ 가 선행 조건 때문에 미실행일 수 있는 셋 (`rho_wave`) — 그 ρ 보다 앞 차례의 wave 가 전역 중지로 끝남 · 같은 행의 두 단일 목적 가운데 하나가 128 행 완료가 아님 ·
    그 둘의 행에서 다시 구한 분모가 유한한 양수가 아님."""
    if ls and ls[-1].get("global_stop_returned"):
        last = ls[-1]["first_unit"]
        if not last.startswith("rho|") or units.index(last) < units.index(u):
            return True
    for d in (f"J_V|A0|{u.split('|')[2]}", f"J_D|A0|{u.split('|')[2]}"):
        rs = s["phase_a"].get(d, [])
        if [r.get("state") for r in rs] != ["COMPLETED"] * 128:
            return True
        j0 = j0_of(rs)
        if j0 is None or not math.isfinite(j0) or j0 <= 0:
            return True
    return False


def not_run_check(units, s, ls):
    """미실행 규칙 — 입력의 바이트가 고정되어 있어 자료 관문의 결과도 정해져 있다: J_Vs 는 모두 끝점 관문으로 미실행 · J_V 와 J_D 는 모두 실행 · ρ 는 선행 조건으로만 ·
    전역 중지는 마지막 감시 줄에만."""
    nr, bad = s["not_run"], []
    if any(ln.get("global_stop_returned") for ln in ls[:-1]):
        bad.append("전역 중지 뒤에 감시 줄이 있음")
    for u in units:
        kind, why = u.split("|")[0], (nr.get(u) or {}).get("category")
        if kind == "J_Vs" and why != "NOT_RUN:ENDPOINT_GATE":
            bad.append(f"{u}: 끝점 관문의 미실행이 아님")
        elif kind in ("J_V", "J_D") and u in nr:
            bad.append(f"{u}: 미실행일 수 없음")
        elif kind == "rho" and u in nr and why != "NOT_RUN:RHO_PRECONDITION":
            bad.append(f"{u}: 나올 수 없는 까닭")
        elif kind == "rho" and u in nr and not rho_blocked(u, units, s, ls):
            bad.append(f"{u}: 선행 조건이 어긋난 자리가 없음")
    return bad


def hide(units, category, stop=None):
    """unit 을 미실행으로 옮기고 번호 · 작업자 · 감시 줄 · ROWS_A 를 전부 앞뒤가 맞게 다시 만든 기록 — 계획 규칙만으로는 보이지 않는다. stop 이 있으면 마지막 감시 줄에 적는다."""
    nr = dict(store["not_run"], **{u: {"category": category, "reason": "거짓"} for u in units})
    pa, ls, rs = {}, [], []
    for k, tasks in enumerate(plan(UNITS, nr)):
        t = {str(x["task_id"]): x for x in tasks}
        ls.append(dict(lines[k], wave=k + 1, n_tasks=len(tasks), first_unit=tasks[0]["unit"], task_ids=[tasks[0]["task_id"], tasks[-1]["task_id"]],
                       task_unit={i: x["unit"] for i, x in t.items()}, task_run_x0={i: [x["run_id"], x["x0"]] for i, x in t.items()},
                       worker_assignment={i: x["worker"] for i, x in t.items()}))
        for x in tasks:
            r = dict(store["phase_a"][x["unit"]][x["run_id"]], task_id=x["task_id"], worker=x["worker"])
            pa.setdefault(x["unit"], []).append(r)
            rs.append(r)
    ls[-1]["global_stop_returned"] = stop
    return dict(store, phase_a=pa, not_run=nr), rs, ls


header = json.loads((RUN / "HEADER.json").read_bytes())
print(f"  미실행 {len(store['not_run'])} = J_Vs 전부 {set(store['not_run']) == {u for u in UNITS if u.startswith('J_Vs|')}} · 까닭의 종류 {sorted({v['category'] for v in store['not_run'].values()})}"
      f" · HEADER.gates 에서 끝점을 받아들인 행 {sum(g['accepted'] is not False for g in header['gates'].values())} / {len(header['gates'])}"
      f" · 돈 J_D {sum(u.startswith('J_D|') for u in store['phase_a'])} · 돈 ρ {sum(u.startswith('rho|') for u in store['phase_a'])}")
print(f"  행에서 다시 구한 J0 = summaries 의 J0: {sum(j0_of(store['phase_a'][u]) == v['J0'] for u, v in store['summaries'].items())} / {len(store['summaries'])}")
print(f"  미실행 규칙 — 정상 기록의 어긋남 {not_run_check(UNITS, store, lines) or '없음'}")
for name, us, cat, stop in (("J_V 하나를 끝점 관문으로 숨김", ["J_V|A2|5"], "NOT_RUN:ENDPOINT_GATE", None),
                            ("J_D 하나를 자료 관문으로 숨김", ["J_D|A0|3"], "NOT_RUN:JD_EMPTY_MASK", None),
                            ("같은 행의 J_D 와 ρ 를 함께 자료 관문으로 숨김", ["J_D|A0|3", "rho|A0|3"], "NOT_RUN:JD_EMPTY_MASK", None),
                            ("ρ 하나를 선행 조건으로 숨김", ["rho|A0|3"], "NOT_RUN:RHO_PRECONDITION", None),
                            ("마지막 ρ 에서 중지된 실행에서 앞의 ρ 를 선행 조건으로 숨김", ["rho|A0|3"], "NOT_RUN:RHO_PRECONDITION", "구조 오류: …"),
                            ("없던 전역 중지를 적고 그 뒤의 ρ 를 숨김", ["rho|A0|10"], "NOT_RUN:RHO_PRECONDITION", "구조 오류: …")):
    s2, r2, l2 = hide(us, cat, stop)
    print(f"  앞뒤가 맞게 다시 만든 기록 — {name}: 계획 규칙의 어긋남 {plan_check(UNITS, s2, r2, l2) or '없음'} · 미실행 규칙의 어긋남 {not_run_check(UNITS, s2, l2) or '없음'}")

# ---------------------------------------------------------------- B. 갈래 문턱과 고정 폭의 경계 — 시험이 적어 둘 기대값
print("B. 문턱과 양옆 (정규화 좌표 · r 0.1) — T3 의 기대값")
for t in (-0.95, -0.9, 0.9, 0.95):
    pts = (math.nextafter(t, -math.inf), t, math.nextafter(t, math.inf))
    print("  " + " · ".join(f"{z!r} → {float(shift_one(z, 0.1))!r}" for z in pts))
TOL = 10.0 * EPS * 2.0
print(f"  2 차원 상자 [0, 1] × [0, w] — tol = 20·EPS = {TOL!r}")
for tag, w in (("바로 아래", math.nextafter(TOL, 0.0)), ("같음", TOL), ("바로 위", math.nextafter(TOL, 1.0))):
    q = predict_start([0.3, 0.5 * w], [0.0, 0.0], [1.0, w])
    print(f"    폭 {tag} {w!r}: start_fixed {q['start_fixed']}")

# ---------------------------------------------------------------- C. 고칠 시험 `test_b0_1` 의 새 칸 일곱
print("C. tests/test_reil_c4_0b2.py `test_b0_1` 의 시작점에 대한 새 칸")
X0 = [0.9, 0.8, 0.3, 0.1]
src = (BMS / "tests" / "test_reil_c4_0b2.py").read_text(encoding="utf-8")
assert re.search(r"^X0 = \[0\.9, 0\.8, 0\.3, 0\.1\]", src, re.M)
q = predict_start(X0, *BOX["A0"])
print("  " + " · ".join(f"{k} {q[k]!r}" for k in ("x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected")))
print(f"  그 시험의 가짜 호출이 넘기는 첫 값 x_first {X0} · x_base 와 다른 좌표 {[j for j in range(4) if q['x_base'][j] != X0[j]]}")

# ---------------------------------------------------------------- D. 격리 자식에 -B — 고친 뒤의 바이트를 미리 정한다
print("D. tests/test_c4a_callcount.py 의 격리 자식 열 줄")
b = (BMS / "tests" / "test_c4a_callcount.py").read_bytes()
text = b.decode("utf-8")
out, hits = [], []
for n, line in enumerate(text.split("\n"), 1):
    new = re.sub(r"""(["'])-I\1, (?=["']-c["']|str\(script\))""", lambda m: f"{m.group(1)}-I{m.group(1)}, {m.group(1)}-B{m.group(1)}, ", line)
    if new != line:
        hits.append(n)
    out.append(new)
new_text = "\n".join(out)
nb = new_text.encode("utf-8")
print(f"  지금 {len(b)} B {sha(b)} · 고칠 줄 {hits} ({len(hits)} 줄 · 자리마다 6 B)")
print(f"  고친 뒤 {len(nb)} B {sha(nb)} · 늘어난 바이트 {len(nb) - len(b)}")


def constant(source, name):
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)


for name in ("SCRIPT_D", "GCODE"):
    a, c = (constant(s, name) for s in (text, new_text))
    print(f"  {name}: 지금 {len(a.encode())} B {sha(a.encode())} → 고친 뒤 {len(c.encode())} B {sha(c.encode())}")
left = [n for n, line in enumerate(new_text.split("\n"), 1) if re.search(r"""["']-I["'], (?!["']-B["'])""", line)]
print(f"  고친 뒤에도 -B 없이 '-I' 로 띄우는 줄 {left}")
prog = json.loads((BMS / "evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json").read_bytes())["programs"]
entry = {k: v for k, v in prog.items() if "script_d" in k} if isinstance(prog, dict) else [x for x in prog if "script_d" in json.dumps(x)]
print(f"  허용표의 고정 스크립트 항목 {json.dumps(entry, ensure_ascii=False, sort_keys=True)}")

# ---------------------------------------------------------------- E. 정확한 경계 16 점 — 두 집합을 나눠 센다
print("E. 정확히 경계에 놓은 시작점 16 (r 0.1)")


def ulps(a, b):
    n = 0
    while a != b:
        a, n = math.nextafter(a, b), n + 1
    return n


norm, raw, moved = [], [], 0
for region, tag in (("A0", "A0"), ("A1", "A1·A2")):
    lo, hi = BOX[region]
    for j in range(4):
        for side, v in (("하한", lo[j]), ("상한", hi[j])):
            x0 = [0.5 * (a + b) for a, b in zip(lo, hi)]
            x0[j] = v
            q = predict_start(x0, lo, hi)
            z0, zb = q["_z"][j]
            moved += q["start_moved"][j]
            if z0 != zb:
                norm.append(f"{tag} 좌표 {j} {side} {v!r}")
            if q["x_base"][j] != v:
                raw.append((f"{tag} 좌표 {j} {side} {v!r} → {q['x_base'][j]!r}", ulps(v, q["x_base"][j])))
print(f"  '옮김' 으로 적히는 점 {moved} · 정규화 값이 바뀌는 점 {len(norm)}: {norm}")
print(f"  원 단위 값이 달라지는 점 {len(raw)}: " + " · ".join(f"{s} ({n} ULP)" for s, n in raw))
lo, hi = BOX["A0"]
for j, v in ((0, 0.6000000000000001), (3, 5e-324), (2, 0.005000000000000001)):
    x0 = [0.5 * (a + b) for a, b in zip(lo, hi)]
    x0[j] = v
    q = predict_start(x0, lo, hi)
    print(f"  경계 바로 옆 A0 좌표 {j} {v!r}: 정규화 {q['_z'][j][0]!r} → {q['_z'][j][1]!r} · 옮김 {q['start_moved'][j]} · x_base {q['x_base'][j]!r} ({ulps(v, q['x_base'][j])} ULP)")

# ---------------------------------------------------------------- F. T5 가 쓸 봉인 행의 셈
print("F. 정상 폴더에 쓸 봉인 행 — 한 unit 128 행")
for region, tag in (("A0", "A0"), ("A1", "A1·A2")):
    lo, hi = BOX[region]
    qs = [predict_start(x, lo, hi) for s in (0, 1) for x in START[region, s]]
    center = sum(all(x[j] == 0.5 * (lo[j] + hi[j]) for j in range(4)) for s in (0, 1) for x in START[region, s])
    print(f"  {tag}: 안 옮긴 행 {sum(not q['start_moved_any'] for q in qs)} · 옮긴 행 {sum(q['start_moved_any'] for q in qs)} · 정확한 중앙 행 {center}")
SMALL = ["J_V|A0|0", "J_V|A1|0", "J_D|A0|0", "rho|A0|0", "J_Vs|A0|0", "J_V|A0|1", "J_D|A0|1", "rho|A0|1", "J_V|A0|2", "J_D|A0|2", "rho|A0|2"]
assert [u for u in UNITS if u in SMALL] == SMALL                 # 실제 표에서 뽑은 것 — 순서도 그대로
gate = {"J_Vs|A0|0": {"category": "NOT_RUN:ENDPOINT_GATE"}}


def small(not_run, stop, no_witness=(), unstarted=()):
    """작은 표의 실행 하나 — 미실행 규칙이 보는 칸만 채운 행. no_witness = 유효 증인이 하나도 없는 unit · unstarted = 시작하지 않은 wave 의 unit."""
    sp = plan(SMALL, not_run)
    ls = [{"first_unit": t[0]["unit"], "global_stop_returned": None} for t in sp]
    ls[-1]["global_stop_returned"] = stop
    s = {"not_run": not_run, "phase_a": {}}
    for t in sp:
        for x in t:
            row = {"state": "NOT_STARTED"} if x["unit"] in unstarted else \
                {"state": "COMPLETED", "witness": "invalid" if x["unit"] in no_witness else "valid", "value": 1.0}
            s["phase_a"].setdefault(x["unit"], []).append(row)
    return sp, s, ls


sp, s2, l2 = small(gate, None)
run_order = [u for tasks in sp for u in dict.fromkeys(x["unit"] for x in tasks)]
print(f"  시험용 작은 unit 표 {len(SMALL)} (미실행 {len(gate)}): 파 {len(sp)} · 도는 unit {len(run_order)} · 행 {sum(map(len, sp))} · 실행 순서 = 이름순 {run_order == sorted(run_order)}"
      f" · 미실행 규칙의 어긋남 {not_run_check(SMALL, s2, l2) or '없음'}")
stop_nr = dict(gate, **{"rho|A0|2": {"category": "NOT_RUN:RHO_PRECONDITION"}})
sp, s2, l2 = small(stop_nr, "구조 오류: …")
print(f"  같은 표에서 둘째 ρ (rho|A0|1) 가 구조 중지로 끊긴 실행: 파 {len(sp)} · 도는 unit {len(s2['phase_a'])} · 행 {sum(map(len, sp))} · 미실행 규칙의 어긋남 {not_run_check(SMALL, s2, l2) or '없음'}")
sp, s2, l2 = small(dict(stop_nr, **{"rho|A0|0": {"category": "NOT_RUN:RHO_PRECONDITION"}}), "구조 오류: …")
print(f"  그 실행에서 끝난 첫 ρ (rho|A0|0) 를 숨김: 미실행 규칙의 어긋남 {not_run_check(SMALL, s2, l2)}")
skip_nr = dict(gate, **{"rho|A0|1": {"category": "NOT_RUN:RHO_PRECONDITION"}})
sp, s2, l2 = small(skip_nr, None, no_witness=("J_D|A0|1",))
print(f"  정상 실행 — J_D|A0|1 의 유효 증인이 0 이라 그 ρ 만 건너뜀: 파 {len(sp)} · 도는 unit {len(s2['phase_a'])} · 행 {sum(map(len, sp))} · 미실행 규칙의 어긋남 {not_run_check(SMALL, s2, l2) or '없음'}")
sp, s2, l2 = small(gate, "남은 시간이 모자람 …", unstarted=("rho|A0|2",))
print(f"  정상 실행 — 남은 시간이 모자라 마지막 ρ (rho|A0|2) 의 파를 시작하지 않음: 파 {len(sp)} · 표의 unit {len(s2['phase_a'])} · 행 {sum(map(len, sp))}"
      f" (시작 안 함 {sum(r['state'] == 'NOT_STARTED' for rs in s2['phase_a'].values() for r in rs)}) · 미실행 규칙의 어긋남 {not_run_check(SMALL, s2, l2) or '없음'}")

# ---------------------------------------------------------------- G. 시험 이름 수 — 지금 파일에서 센 것 (수집을 부르지 않는다)
print("G. 시험 이름 수")
old_ids = [x for x in (BMS / "evidence/reil_c4a_impl_20261208/b1/calls/NODEIDS_A.txt").read_text(encoding="utf-8").split("\n") if x]
per = {}
for i in old_ids:
    f = i.split("::")[0]
    per[f] = per.get(f, 0) + 1


def names(path):
    """시험 함수 수 · 이름 수 — 매개변수는 데코레이터에 글자로 적힌 목록의 길이."""
    funcs = total = 0
    for node in ast.parse((BMS / path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            n = 1
            for d in node.decorator_list:
                if isinstance(d, ast.Call) and ast.unparse(d.func).endswith("parametrize"):
                    assert isinstance(d.args[1], (ast.List, ast.Tuple)), (path, node.name)
                    n *= len(d.args[1].elts)
            funcs, total = funcs + 1, total + n
    return funcs, total


for f, want in (("tests/test_reil_c5_pilot.py", (30, 43)), ("tests/test_reil_c6_profile.py", (15, 20))):
    assert names(f) == want, (f, names(f))
    per[f] = names(f)[1]
three = sum(per[f"tests/{f}"] for f in ("test_c4a_callcount.py", "test_reil_c4a.py", "test_reil_c4_0b2.py", "test_reil_c5_pilot.py", "test_reil_c6_profile.py"))
print(f"  2026-12-08 수집 목록 {len(old_ids)} 이름 · C5 · C6 파일을 더해 {sum(per.values())} · M3 의 옛 파일 다섯 {three}")
print("  파일마다 " + " · ".join(f"{k.split('/')[-1]} {v}" for k, v in sorted(per.items())))
