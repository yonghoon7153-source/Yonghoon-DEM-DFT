"""2b 구현 요청서 v4 의 계산 근거 4 — 무작위 실행 기록. 구현이 아니다.

judge_model_v4.py 와 facts_v4.py 의 기록은 손으로 고른 것이다. 여기서는 실행 기록을 번호 (seed) 마다 무작위로 만들어 셋을 본다.
  A. 정상 실행 — 두 항목이 모두 참이어야 한다. 섞는 것: 멈추지 않음 · 중지의 까닭 열 가지 · 900 s 를 넘긴 unit · 시작하지 않은 마지막 wave / 작업자마다 다른 진도 /
     평가가 없는 행 · 평가 뒤 오류로 끝난 행 · 허용을 넘은 점 / 증인이 없거나 분모가 0 이라 건너뛴 ρ / 번호 없는 사건 · 첫 통지가 실패한 부분 기록 / 끝에서 달라진 입력 · 늦은 반환
  B. 같은 실행에 변조 하나 — 적힌 항목이 거짓이어야 한다. 변조는 기록의 사본끼리 (STORE_A · ROWS_A · 감시 줄) 맞춰 바꾼다
  C. 사실 하나만 다른 두 실행의 칸을 섞은 기록 — 시작점 · 옵션 · 인계를 정하는 칸이 섞였으면 거부해야 한다

판정 규칙은 모형의 것을 그대로 쓴다. 기록을 만드는 `folder` 에서 한 곳만 바꾼다 — 멈춘 wave 에서 완료한 작업을 '앞에서부터 몇 개' 가 아니라 집합으로 받는다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v4_20261224/random_runs_v4.py [실행 수 — 없으면 600]"""
import importlib.util
import multiprocessing
import random
import sys
import types
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "judge_model_v4.py"
OLD, NEW = "halted and n >= done_first and tid not in parts", "halted and tid not in done_first and tid not in parts"
TEXT = SRC.read_text(encoding="utf-8")
assert TEXT.count(OLD) == 1
J = sys.modules["judge_model_v4"] = types.ModuleType("judge_model_v4")
J.__file__ = str(SRC)
exec(compile(TEXT.replace(OLD, NEW), str(SRC), "exec"), J.__dict__)
_spec = importlib.util.spec_from_file_location("facts_v4", HERE / "facts_v4.py")
F = sys.modules["facts_v4"] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
FIRST = [u for u in J.SMALL if u.split("|")[0] in ("J_V", "J_D")]
RHO = [u for u in J.SMALL if u.startswith("rho|")]
MIX = ("행", "첫 wave 에서 멈춘 실행", "ρ 를 하나라도 건너뛴 실행", "평가가 없는 행이 든 실행", "돌려받은 부분 기록", "돌려받지 못한 행", "인계할 unit 이 없는 실행")
STOPS = {"structural": J.structural, "deadline": J.deadline, "workers": J.seen_by_workers, "cost": J.cost, "unit_over": J.unit_over, "memory": J.memory, "late": J.late_sample,
         "died": J.worker_died, "never": J.never_began, "disk": J.disk, "rule": J.rule_broke}
KIND = {"none": "멈추지 않음", "slow_unit": "900 s 를 넘긴 unit", "uncalled": "마지막 wave 를 시작하지 않음", "structural": "구조 중지", "deadline": "측정 마감", "workers": "작업자가 본 마감",
        "cost": "비용 투영", "unit_over": "진행 중 900 s 초과", "memory": "메모리 상한", "late": "늦은 표본", "died": "비정상 종료", "never": "시작하지 못한 wave", "disk": "디스크 한도", "rule": "규칙의 예외"}


# ================================================================ 1. 정상 실행
def normal(g):
    """→ (folder 의 인자, 멈춘 꼴, 돈 ρ). 실행기의 차례 (첫 wave → ρ 하나씩 · 멈추면 뒤의 ρ 는 미실행) 를 따른다."""
    hide, spoil = {}, {}
    for u in RHO:
        x, dep = g.random(), f"{g.choice(('J_V', 'J_D'))}|A0|{u.split('|')[2]}"
        if x < 0.24:                                                  # 이 ρ 는 선행 조건을 채우지 못한다
            hide[u] = J.PRE
            spoil[dep] = None if x < 0.12 else g.randrange(128)      # None = 유효한 증인이 하나도 없음 · 번호 = 그 행의 값이 0
    ran = [u for u in RHO if u not in hide]
    seed = g.random()
    never, failed, out = g.choice((0, 0.002, 0.05)), g.choice((0, 0.01, 0.2)), g.choice((0, 0.01))

    def tweak(r):
        bad, x = spoil.get(r["unit"], -1), random.Random(f"{seed} {r['task_id']}").random()      # 행마다 따로 정한다 — 중지의 꼴을 바꿔도 같은 행은 같다
        if bad is None:
            J.solver_error(r, 5)
        elif bad == r["run_id"]:
            r.update(value=0.0, fun=0.0)
        elif x < never + failed:
            J.solver_error(r, 0 if x < never else 1 + int(x * 1e6) % 40)
        elif x > 1 - out and r["run_id"]:
            leave_the_box(r)

    kind = g.choice(("none", "none", "structural", "structural", *(k for k in KIND if k not in ("none", "structural"))))
    kind = "none" if kind in ("uncalled", "never") and not ran else kind
    kw = {"hide": hide, "tweak": tweak, "changed": ("scripts/reil_p0.py",) * (g.random() < 0.04), "dl": dict(J.deadlines(), t_rec0=27600.0) if g.random() < 0.04 else None}
    if kind == "uncalled":
        kw["uncalled"] = True
    if kind in ("none", "uncalled"):
        return kw, kind, ran
    k = g.randrange(kind == "never", 1 + len(ran))                     # 멈춘 wave — 0 이 첫 wave (거기서 하나도 시작하지 못하면 볼 시작점이 없어 거부한다 — 8 `nothing_checked`)
    ran, late = ran[:k], ran[k:]
    hide.update(dict.fromkeys(late, J.PRE))
    units = [ran[-1]] if k else FIRST
    if kind == "slow_unit":                                            # 다 끝났지만 한 unit 이 900 s 를 넘겼다 — 사후 검사가 멈춘다
        return dict(kw, slow_unit=g.choice(units)), kind, ran
    kw.update(stop_wave=k, stop=STOPS[kind], done_first=frozenset())
    if kind == "never":
        return dict(kw, rest=61.0), kind, ran
    start = 128 * (len(FIRST) + k - 1) if k else 0
    queue = [list(range(start + w, start + 128 * len(units), 4)) for w in range(4)]
    at = [g.randrange(len(q)) for q in queue]                          # 작업자마다 진도가 다르다
    now = [q[i] for q, i in zip(queue, at)]                            # 멈출 때 돌고 있던 작업
    g.shuffle(now)
    n = g.randrange(5) if kind == "structural" else g.choice((0, 0, 0, 1))
    kw.update(done_first=frozenset(t for q, i in zip(queue, at) for t in q[:i]), partials={t: g.choice((0, 0, 1, 2, 30)) for t in now[:n]}, lost=set(now[n:]))
    if kind == "structural" and (n == 0 or g.random() < 0.1):
        kw["extra"] = [J.RULE_EVENT if g.random() < 0.7 else J.WORKER_EVENT]
    return kw, kind, ran


def leave_the_box(r):
    """돌려준 점의 첫 좌표가 상자 밖 0.25 — 잔차 · 등급 · 증인이 함께 바뀐다."""
    lo, hi = J.box_of(r["region"])
    r["x"][0] = hi[0] + 0.25
    r["residuals"], r["feasibility_class"], r["active"] = J.clone(J.residuals_of(tuple(r["x"]), tuple(lo), tuple(hi), r["region"] != "A2"))
    r["witness"] = "invalid:INFEASIBLE_RETURN"


def finish(rec, kw, kind, g):
    """folder 가 만들지 않는 것 — 첫 통지가 실패해 감시의 하한이 0 인 부분 기록."""
    for t in kw.get("partials", ()):
        if g.random() < 0.2:
            J.on_row(rec, t, lambda r: r.__setitem__("n_eval_observed", "≥ 0 · 미확인"))
    return rec


# ================================================================ 2. 변조 — f(기록, 인자, 멈춘 꼴, 돈 ρ, g) 는 고칠 자리가 없으면 None 을 돌려준다
def some(rec, g, pick):
    rs = [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if pick(r)]
    return g.choice(rs)["task_id"] if rs else None


def ended(r):
    return r["state"] == "COMPLETED"


def seen(r):
    return ended(r) and r["n_eval"] > 0


def unseen(r):
    return ended(r) and r["n_eval"] == 0


def row(pick, fn):
    """고른 행 하나를 두 파일에서 함께 바꾼다."""
    def f(rec, kw, kind, ran, g):
        t = some(rec, g, pick)
        if t is None:
            return None
        s = g.random()
        J.on_row(rec, t, lambda r: fn(r, random.Random(s)))
        return rec
    return f


def part(fn, pick=lambda q: True):
    """돌려받은 부분 기록 하나를 세 곳에서 함께 바꾼다."""
    def f(rec, kw, kind, ran, g):
        t = some(rec, g, lambda r: "structural_partial" in r and pick(r["structural_partial"]))
        if t is None:
            return None
        s = g.random()
        J.on_part(rec, t, lambda q: fn(q, random.Random(s)))
        return rec
    return f


def move(*keys):
    def f(r, g):
        j = g.randrange(4)
        for k in keys:
            r[k] = r[k][:j] + [r["x_base"][j] + (0.001 if k == keys[0] else 0.0)] + r[k][j + 1:]
    return f


def flip(r, g):
    j = g.randrange(4)
    r["start_moved"] = r["start_moved"][:j] + [not r["start_moved"][j]] + r["start_moved"][j + 1:]
    r["start_moved_any"] = any(r["start_moved"])


OLD_CACHE = {}


def old_start(r):
    """반경 1.0 으로 계산한 예측 다섯 칸."""
    new = J.CACHE
    J.RADIUS, J.CACHE = 1.0, OLD_CACHE
    out = J.clone(J.predict(r["x0"], *J.box_of(r["region"])))
    J.RADIUS, J.CACHE = 0.1, new
    return out


def as_old(r, g):
    r.update(old_start(r))
    if r["x_first"] is not None:
        r["x_first"] = list(r["x_base"])


def units_swapped(rec, kw, kind, ran, g):
    a, b = g.sample(range(len(FIRST)), 2)
    pa, rows = rec["STORE_A"]["phase_a"], rec["ROWS_A"]["rows"]
    pa[FIRST[a]], pa[FIRST[b]] = pa[FIRST[b]], pa[FIRST[a]]
    x, y = rows[a * 128:(a + 1) * 128], rows[b * 128:(b + 1) * 128]
    rows[a * 128:(a + 1) * 128], rows[b * 128:(b + 1) * 128] = y, x
    return rec


def in_a_unit(fn):
    """첫 wave 의 unit 하나에서 완료 행이 둘 이상이면 그 행 묶음을 두 파일에서 함께 바꾼다."""
    def f(rec, kw, kind, ran, g):
        u = g.choice(FIRST)
        at = [i for i, r in enumerate(rec["STORE_A"]["phase_a"][u]) if ended(r)]
        if len(at) < 2:
            return None
        J.in_unit(rec, u, lambda rs: fn(rs, at, g))
        rec["ROWS_A"]["n_rows"] = len(rec["ROWS_A"]["rows"])
        return rec
    return f


def starts_swapped(rs, at, g):
    i, j = g.sample(at, 2)
    for k in ("run_id", "x0"):
        rs[i][k], rs[j][k] = rs[j][k], rs[i][k]


def row_erased(rs, at, g):
    rs.pop(g.choice(at))


def row_copied(rs, at, g):
    i, j = g.sample(at, 2)
    rs[i] = J.clone(rs[j])


def not_started(r, g):
    keep = {k: r[k] for k in ("task_id", "worker")}
    r.clear()
    r.update(keep, state="NOT_STARTED", t_start_rel=None, interrupt_reason="합성")


def stop_erased(rec, kw, kind, ran, g):
    if kind == "none":
        return None
    ln = rec["SUPERVISOR_A"][-1]
    ln["global_stop_returned"] = rec["END_RECORD"]["runner"]["persistent_stop"] = None
    if "global_stop" in ln:
        ln["global_stop"] = None
    return rec


def line_erased(rec, kw, kind, ran, g):
    if len(rec["SUPERVISOR_A"]) < 2:
        return None
    ln, run = rec["SUPERVISOR_A"].pop(), rec["END_RECORD"]["runner"]
    rec["END_RECORD"]["waves"] -= 1
    run.update(calls=run["calls"] - 1, supervisor_lines=run["supervisor_lines"] - 1, supervise_calls=run["supervise_calls"] - ln["supervise_called"])
    return rec


def handoff(source, to):
    def f(rec, kw, kind, ran, g):
        h = rec["END_RECORD"]["handoff"]
        if not h[source]:
            return None
        u = g.choice(sorted(h[source]))
        if source == "units":
            h["units"].remove(u)
            h["excluded"][u] = ["합성"]
        else:
            h["units"] = sorted(h["units"] + [u])
            del h["excluded"][u]
        return rec
    return f


def denominator(rec, kw, kind, ran, g):
    if not ran:
        return None
    d = rec["STORE_A"]["rho_denominators"][g.choice(ran)]
    d[g.randrange(2)] *= 1.5
    return rec


def rho_hidden(rec, kw, kind, ran, g):
    """까닭 없이 숨긴 ρ — 멈추지 않은 실행에서 돈 ρ 하나를 처음부터 미실행으로 적고 나머지를 모두 거기에 맞춘 기록."""
    return J.folder(**dict(kw, hide={**kw["hide"], g.choice(ran): J.PRE})) if kind == "none" and ran else None


def rho_forced(rec, kw, kind, ran, g):
    """앞 조건이 없는데 돌렸다고 적은 ρ."""
    if kind != "none" or not kw["hide"]:
        return None
    u = g.choice(sorted(kw["hide"]))
    return J.folder(**dict(kw, hide={k: v for k, v in kw["hide"].items() if k != u}))


def fewer(q, g):
    q["n_eval"] = 0


def set_at(*path, value):
    def f(rec, kw, kind, ran, g):
        J.put(*path, value=value)(rec)
        return rec
    return f


def old_options_in(rec, kw, kind, ran, g):
    rec[g.choice(("HEADER", "STORE_A", "END_RECORD"))]["options"]["passed"] = dict(J.OPT, initial_tr_radius="1.0")
    return rec


def rule_changed(rec, kw, kind, ran, g):
    if not rec["RULE_A"]["rules"]:
        return None
    g.choice(rec["RULE_A"]["rules"])["params"]["maxfev"] = 4000
    return rec


def rule_erased(rec, kw, kind, ran, g):
    rules = rec["RULE_A"]["rules"]
    if not rules:
        return None
    rules.pop(g.randrange(len(rules)))
    return rec


def old_radius(r, g):
    r["options_received"] = dict(J.OPT, initial_tr_radius="1.0")


def entry_erased(rec, kw, kind, ran, g):
    es = rec["SUPERVISOR_A"][-1].get("structural") or []
    ts = [e for e in es if e["task_id"] is not None]
    if not ts:
        return None
    es.remove(g.choice(ts))
    return rec


START, BIND = "start_match", "options_binding"
BREAK = {                                                              # 이름: (거짓이어야 할 항목, 바꾸는 함수)
    "시작점과 첫 인자를 같이 옮김": (START, row(seen, move("x_base", "x_first"))),
    "첫 인자만 옮김": (START, row(seen, move("x_first"))),
    "이동 표지 하나를 뒤집음": (START, row(ended, flip)),
    "옛 반경 1.0 의 시작점으로 적음": (START, row(lambda r: ended(r) and old_start(r)["x_base"] != r["x_base"], as_old)),
    "평가한 행을 미관측으로 적음": (START, row(seen, lambda r, g: r.update(x_first=None, x_first_note=J.NO_CALL))),
    "평가가 없는 행에 첫 인자를 적음": (START, row(unseen, lambda r, g: r.update(x_first=list(r["x_base"]), x_first_note=None))),
    "평가가 없는 행을 정상 종료로 적음": (START, row(unseen, lambda r, g: r.update(termination="converged"))),
    "작업자 번호를 바꿈": (START, row(lambda r: True, lambda r, g: r.update(worker=(r["worker"] + 1) % 4))),
    "멈추지 않은 실행에 시작 안 한 행": (START, lambda rec, kw, kind, ran, g: row(ended, not_started)(rec, kw, kind, ran, g) if kind == "none" else None),
    "ρ 의 값을 바꿈": (START, row(lambda r: ended(r) and r["objective"] == "rho" and r["witness"] == "valid", lambda r, g: r.update(value=r["value"] + 0.5))),
    "적힌 분모를 바꿈": (START, denominator),
    "두 행의 시작점을 맞바꿈": (START, in_a_unit(starts_swapped)),
    "두 unit 의 행을 맞바꿈": (START, units_swapped),
    "행 하나를 지움": (START, in_a_unit(row_erased)),
    "다른 행의 사본으로 바꿈": (START, in_a_unit(row_copied)),
    "전역 중지를 지움": (START, stop_erased),
    "감시 줄 하나를 지우고 수를 맞춤": (START, line_erased),
    "인계할 unit 을 뺌": (START, handoff("units", "excluded")),
    "뺀 unit 을 인계함": (START, handoff("excluded", "units")),
    "준비가 마감을 넘겼다고 적음": (START, set_at("END_RECORD", "prep_exceeded", value=True)),
    "작업 번호의 끝을 바꿈": (START, set_at("STORE_A", "next_task_id", value=128)),
    "ρ 를 까닭 없이 숨김": (START, rho_hidden),
    "앞 조건이 없는 ρ 를 돌림": (START, rho_forced),
    "부분 기록의 신원을 바꿈": (START, part(lambda q, g: q.update({g.choice(("run_id", "seed", "row", "worker")): 77}))),
    "부분 기록의 시작점과 첫 인자를 같이 옮김": (START, part(move("x_base", "x_first"), lambda q: q["n_eval"] > 0)),
    "부분 기록의 평가 수를 0 으로 적음": (START, part(fewer, lambda q: q["n_eval"] > 0)),
    "감시 줄의 부분 기록을 지움": (START, entry_erased),
    "행의 부분 기록을 지움": (START, row(lambda r: "structural_partial" in r, lambda r, g: r.pop("structural_partial") and None)),
    "한 행의 옵션을 옛 반경으로": (BIND, row(ended, old_radius)),
    "부분 기록의 옵션을 옛 반경으로": (BIND, part(old_radius)),
    "한 기록의 옵션을 옛 반경으로": (BIND, old_options_in),
    "비용 규칙 하나의 maxfev 를 바꿈": (BIND, rule_changed),
    "비용 규칙 하나를 지움": (BIND, rule_erased),
    "식별의 세대를 옛 이름으로": (BIND, set_at("HEADER", "identity", "options_generation", value="cobyqa-opts-v1")),
    "STORE_A 의 스키마를 v1 으로": (BIND, set_at("STORE_A", "schema", value="reil-c4a-store-a-v1")),
}


# ================================================================ 3. 사실 하나만 다른 두 실행을 섞기
LOOSE = ("SUPERVISOR_A[].t_stop",                                       # 사본이 아닌 관측 — 사본 표 (FACTS_v4.json) 의 '근거 자리'
         "STORE_A.phase_a.<unit>[].n_eval_observed", "ROWS_A.rows[].n_eval_observed")


def neighbour(kw, kind, ran, g):
    """그 실행에서 사실 하나만 바꾼 실행 → (이름, folder 의 인자) · 바꿀 것이 없으면 None."""
    ways = []
    if kind in STOPS and kind != "never" and not kw["partials"] and not kw.get("extra"):
        other = g.choice([k for k in STOPS if k not in (kind, "never", "structural")])
        ways.append(("중지의 까닭", dict(kw, stop=STOPS[other])))
    if kw.get("lost"):
        t = g.choice(sorted(kw["lost"]))
        ways.append(("끝난 작업 하나", dict(kw, lost=kw["lost"] - {t}, done_first=kw["done_first"] | {t})))
        ways.append(("시작한 작업 하나", dict(kw, lost=kw["lost"] - {t})))
        if kind == "structural" and kw["partials"]:
            ways.append(("돌려받은 부분 기록 하나", dict(kw, lost=kw["lost"] - {t}, partials={**kw["partials"], t: 1})))
    if kw.get("partials"):
        t = g.choice(sorted(kw["partials"]))
        ways.append(("부분 기록의 첫 평가", dict(kw, partials={**kw["partials"], t: 0 if kw["partials"][t] else 1})))
    if kind == "none":
        ways.append(("900 s 를 넘긴 unit", dict(kw, slow_unit=g.choice([ran[-1]] if ran else FIRST))))
    if kw["dl"] is None:
        ways.append(("늦은 반환", dict(kw, dl=dict(J.deadlines(), t_rec0=27600.0))))
    if not kw["changed"]:
        ways.append(("끝에서 달라진 입력", dict(kw, changed=("scripts/reil_p0.py",))))
    unit, run = g.choice(FIRST), g.randrange(1, 128)

    def one_more(fn):
        return lambda r: fn(r) if r["unit"] == unit and r["run_id"] == run and r["termination"] == "converged" else kw["tweak"](r)
    ways.append(("오류로 끝난 행 하나", dict(kw, tweak=one_more(lambda r: J.solver_error(r, 3)))))
    ways.append(("평가가 없는 행 하나", dict(kw, tweak=one_more(lambda r: J.solver_error(r, 0)))))
    return g.choice(ways)


def blended(kw, kind, ran, g):
    """→ [(사실, 섞인 이름의 수, 판정)] — 두 실행의 다른 칸을 이름으로 묶어 일부만 옮긴 기록 셋."""
    name, other = neighbour(kw, kind, ran, g)
    try:
        a, b = J.folder(**kw), J.folder(**other)
    except (AssertionError, StopIteration, KeyError):                  # 만들 수 없는 짝 (멈춘 wave 의 뒤가 바뀌는 등)
        return []
    if not all(v[0] for r in (a, b) for v in J.judge(r).values()):
        return [(name, 0, "앞뒤가 맞는 짝이 아니다")]
    names, out = {}, []
    for c in F.diff(a, b):
        names.setdefault(F.pattern(c[0]), []).append(c)
    bound = [n for n in names if n not in LOOSE]
    for p in (0.2, 0.5, 0.8):
        part = [n for n in names if g.random() < p]
        if not 0 < sum(n in bound for n in part) < len(bound):
            continue
        saved = [F.put(a, c[0], c[2]) for n in part for c in names[n]]
        out.append((name, len(part), F.judged(a, J.PIN_SMALL)))
        F.undo(saved)
    return out


# ================================================================ 4. 돌리기
def one(seed):
    g = random.Random(seed)
    kw, kind, ran = normal(g)
    rec = finish(J.folder(**kw), kw, kind, g)
    a = J.judge(rec)
    n = a[START][4] or {}
    mix = (sum(map(len, rec["STORE_A"]["phase_a"].values())), kw.get("stop_wave") == 0, any(u in kw["hide"] for u in RHO), bool(n.get("unobserved")),
           n.get("partials", 0), n.get("not_returned", 0), not rec["END_RECORD"]["handoff"]["units"])
    names = list(BREAK)
    first = names.pop(seed % len(names))                               # 변조를 돌아가며 고르고, 바꿀 자리가 없으면 나머지에서 무작위로 고른다
    g.shuffle(names)
    for name in [first] + names:
        item, fn = BREAK[name]
        out = fn(rec, kw, kind, ran, g)
        if out is not None:
            b = J.judge(out)[item]
            break
    return seed, kind, all(v[0] for v in a.values()), mix, name, b[0], (item, b[1], b[2]), blended(kw, kind, ran, g) if seed % 2 else [], str([v[1:4] for v in a.values() if not v[0]])


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    with multiprocessing.get_context("fork").Pool(4) as pool:
        got = pool.map(one, range(n), chunksize=8)
    kinds, mix = Counter(r[1] for r in got), [sum(r[3][i] for r in got) for i in range(len(MIX))]
    print(f"A. 무작위 정상 실행 {n} — 두 항목 모두 참 {sum(r[2] for r in got)} · 잘못 거부 {sum(not r[2] for r in got)}")
    print("   멈춘 꼴: " + " · ".join(f"{v} {kinds[k]}" for k, v in KIND.items()))
    print("   섞인 것: " + " · ".join(f"{k} {v:,}" for k, v in zip(MIX, mix)))
    print(f"B. 같은 실행에 변조 하나씩 {n} (변조의 종류 {len(BREAK)}) — 적힌 항목이 거짓 {sum(r[5] is False for r in got)} · 놓침 {sum(r[5] is not False for r in got)}")
    for name, (item, _) in BREAK.items():
        hit = Counter(r[6] for r in got if r[4] == name)
        print(f"   {'시작점' if item == START else '옵션'} · {name} {sum(hit.values())}: " + " · ".join(f"{no} {nm} {c}" for (_, no, nm), c in sorted(hit.items(), key=str)))
    pairs = [x for r in got for x in r[7]]
    taken = [x for x in pairs if x[2] in ("받아들임", "앞뒤가 맞는 짝이 아니다")]
    print(f"C. 사실 하나만 다른 두 실행을 섞은 기록 {len(pairs)} — 거부 {len(pairs) - len(taken)} · 받아들임 {len(taken)}")
    for name in dict.fromkeys(x[0] for x in pairs):
        rows = [x for x in pairs if x[0] == name]
        print(f"   {name} {len(rows)}: " + " · ".join(f"{k.replace('start_match ', '')} {v}" for k, v in Counter(x[2] for x in rows).most_common(6)))
    bad = [r for r in got if not r[2] or r[5] is not False]
    for r in bad[:10]:
        print("   문제:", r[:7], r[8])
    for r in got:
        for x in r[7]:
            if x in taken:
                print("   문제 (섞기):", r[0], r[1], x)
    assert not bad and not taken and all(any(r[4] == name for r in got) for name in BREAK)


if __name__ == "__main__":
    main()
