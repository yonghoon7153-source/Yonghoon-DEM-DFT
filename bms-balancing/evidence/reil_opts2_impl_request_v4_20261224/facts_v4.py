"""2b 구현 요청서 v4 의 계산 근거 3 — 사본 표. 구현이 아니다 (judge_model_v4.py 의 모형으로 센다).

시작점 · 옵션 · 인계를 정하는 사실마다 적힌 곳을 모두 찾고, 그 가운데 일부만 바꾼 기록이 모두 거부되는지 본다.
  가. 갈리는 사실 — 그 사실 하나만 다른, 둘 다 앞뒤가 맞는 두 기록 A · B 를 만든다. 두 기록이 다른 칸이 곧 그 사실이 적힌 곳이다.
      자리를 A → B · B → A 로 하나씩, 여럿씩 바꾼다. 모두 바꾸면 B 가 되므로 받아들인다 — 이 기록만으로는 알 수 없는 것이다.
  나. 고정한 사실 — 등록한 값이 하나뿐이다. 그 값이 적힌 자리를 하나씩, 여럿씩, 그리고 모두 함께 바꾼다. 모두 바꿔도 거부해야 한다.
  다. 목록이 빠짐없는가 — 칸 표 (FIELD_TABLE_v4.json) 에서 한 칸만 바꿔도 거부되는 칸은 모두 위의 어느 사실에 들어야 한다.

usage (저장소 뿌리에서): python3 -I -B …/facts_v4.py [--write] [가 | 나 | 다]"""
import functools
import gc
import importlib.util
import itertools
import json
import multiprocessing
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = sys.modules.get("judge_model_v4") or load("judge_model_v4")
FT = sys.modules.get("field_table_v4") or load("field_table_v4")
TABLE = HERE / "FACTS_v4.json"
GONE = object()
ALL_SUBSETS, SAMPLES, EACH = 6, 24, 4                                   # 묶음이 이만큼까지면 부분집합 전부 · 뽑는 수 · 이름 하나에 칸이 이보다 많으면 골라서 본다


# ================================================================ 1. 두 기록의 다른 칸
def diff(a, b, path=()):
    """→ [(경로, A 의 값, B 의 값)]. 길이가 다른 목록은 그 목록 전체가 한 칸이다."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in list(a) + [k for k in b if k not in a]:
            out += diff(a.get(k, GONE), b.get(k, GONE), path + (k,))
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [x for i, (v, w) in enumerate(zip(a, b)) for x in diff(v, w, path + (i,))]
    return [] if a is not GONE and b is not GONE and J.eq(a, b) else [(path, a, b)]


def put(rec, path, v):
    """칸 하나를 바꾸고 되돌릴 것을 돌려준다 — 뺀 칸을 다시 넣으면 차례가 바뀌므로 차례까지 되돌린다."""
    par = FT.at(rec, path[:-1])
    k = path[-1]
    old = (par, k, par[k] if not isinstance(par, dict) or k in par else GONE, list(par.items()) if isinstance(par, dict) else None)
    if v is GONE:
        del par[k]
    else:
        par[k] = v
    return old


def undo(saved):
    for par, k, v, items in reversed(saved):
        if items is None:
            par[k] = v
        else:
            par.clear()
            par.update(items)


def pattern(path):
    """자리의 이름 — 파일.경로 (unit · 번호 · 파일 이름은 묶는다)."""
    out = []
    for i, k in enumerate(path):
        out.append("[]" if isinstance(k, int) else ("" if i == 0 else ".") + FT.norm(k, path[i - 1] if i else None))
    return "".join(out)


def judged(rec, pin):
    got = J.judge(rec, pin)
    return " + ".join(f"{k} {v[1]} {v[2]}" for k, v in sorted(got.items()) if not v[0]) or "받아들임"


# ================================================================ 2. 갈리는 사실 — (이름, A, B). 두 기록은 그 사실만 다르다
PAIRS = []


def pair(name, a, b, same=()):
    """same = 그 사실이 아닌 관측 칸의 이름 — B 의 값을 A 에도 쓴다 (A 가 그래도 앞뒤가 맞는지는 아래에서 본다)."""
    PAIRS.append((name, a, b, same))


CUT = J.CUT
LAST = {1151}                                                          # 둘째 ρ wave 의 마지막 작업
RHO2 = 1200                                                            # 마지막 ρ wave 의 한 작업


def only(cond, fn):
    return lambda r: fn(r) if cond(r) else None


def one(tid, fn):
    return only(lambda r: r["task_id"] == tid, fn)


def valued(tid, v):
    """최적화기가 돌려준 값 `fun` 과 다시 계산한 `value` 는 같은 수다."""
    return one(tid, lambda r: r.update(value=v, fun=v))


def better_rho(r):
    r["components"]["J_V"] += 0.5
    v = max(r["components"]["J_V"], r["components"]["J_D"] / 2.0)
    r.update(value=v, fun=v)


def outside(r):
    """돌려준 점의 둘째 좌표가 상자 밖 1.0 — 잔차 · 등급 · 증인이 함께 바뀐다."""
    lo, hi = J.box_of("A1")
    r["x"][1] = hi[1] + 1.0
    r["residuals"], r["feasibility_class"], r["active"] = J.clone(J.residuals_of(tuple(r["x"]), tuple(lo), tuple(hi), True))
    r["witness"] = "invalid:INFEASIBLE_RETURN"


def out_of_budget(r):
    r.update(status=5, message=J.ENDED[5][1], termination="budget", n_eval=J.MAXFEV, nfev=J.MAXFEV)


def left_open(rec):
    """비용 규칙이 첫 wave 의 첫 unit 을 900 s 안에 닫지 않은 것으로 적는다 (다음 tick 전에 wave 가 끝난 것)."""
    u = "J_V|A0|0"
    for r in (rec["RULE_A"]["rules"][0], rec["RULE_A"]["waves"][0]["stop_rule"]):
        r["closed_units"].remove(u)
        del r["closed_at"][u]


def where(rec, test, only_files=J.PARTS):
    """기록에서 조건에 맞는 끝 칸들 → [(경로, 값)]."""
    out = []

    def go(o, path):
        for k, v in o.items() if isinstance(o, dict) else enumerate(o):
            go(v, path + (k,)) if isinstance(v, (dict, list)) else out.append((path + (k,), v)) if test(v) else None
    for f in only_files:
        go(rec[f], (f,))
    return out


def stop2(stop, *a, **kw):
    return J.folder(J.AFTER1, 2, stop, *a, **kw)


def steady(ln, until):
    """메모리 감시는 until 까지 4 초마다 제때 쟀다."""
    xs = ln["samples"]["rss"]
    while xs[-1]["t_after"] + 4.0 < until:
        t = xs[-1]["t_after"] + 4.0
        xs.append(dict(xs[0], t_before=t - 0.25, t_after=t, latency=t - (t - 0.25), gap_since_valid=t - xs[-1]["t_after"]))


def watched(key, what):
    """감시 표본에서 나오는 나머지 까닭 (reil_c4_monitor.py:49–77)."""
    def stop(ln, one):
        name, xs, top = {"rss": "메모리", "disk": "디스크"}[key], ln["samples"][key], ln["limits"][key + "_gap"]
        last = 0.0 if what == "첫 표본 지연" else xs[-1]["t_after"]
        now = last + (1.0 if what == "표본 예외" else top + 1.5)
        gap, ln["t_stop"] = now - last, now + 0.5
        x = dict(xs[0], t_before=now - 0.25, t_after=now, latency=now - (now - 0.25), gap_since_valid=gap)
        if key == "disk":
            steady(ln, now)
        if what == "공백":
            return f"{name} 공백 (확인 · 표본 아님) — 마지막 유효 표본 뒤 {gap:.2f} s > {top} s"
        if what in ("표본 예외", "표본 없음"):
            x.update(value=None, error="OSError: 합성" if what == "표본 예외" else None)
        xs[:] = [x] if what == "첫 표본 지연" else xs + [x]
        return f"{name} 감시 실패 (표본 예외): OSError: 합성" if what == "표본 예외" else f"{name} {what} — 마지막 유효 표본 뒤 {gap:.2f} s > {top} s"
    return stop


def deadline_again(where):
    def stop(ln, one):
        J.deadline(ln, one)
        return f"단계 경계 — 측정 마감 {ln['limits']['measure']} s ({where} 뒤 재검사) · 신규 시작 중지"
    return stop


def unit_late(kind):
    """다 끝난 unit 을 비용 규칙이 900 s 뒤에야 보았다 (reil_c4a_run.py:816–826). 마지막 작업의 끝 = 시작 127/1024 + 걸린 시간."""
    def stop(ln, one):
        u, end = ln["first_unit"], 127 / 1024 + (901.0 if kind == "초과 (완료 하한)" else 0.25)
        now = max(end, 900.0) + 0.5
        text = f"unit {u} 900 s {kind} — " + (f"max(started + wall) {end:.3f} − 첫 시작 0.000 = {end:.3f} s (wave {ln['wave']})" if kind == "초과 (완료 하한)" else
                                              f"하한 {end:.3f} · now_rel {now:.3f} − 첫 시작 0.000 = {now:.3f} s · 하한에서 뺀 wall 0 (wave {ln['wave']})")
        one["unit_reasons"], ln["t_stop"] = {u: text}, now + 0.25
        return J.said_by_the_rule(one, "unit", text, [now, 128, 128, 0, 0, 0.001, 0, now])
    return stop


def bad_sample(ln, one):
    text = f"비용 표본 형식 오류 — task 1024: wall -1.0 (유한한 비음수 int · float 아님) · 형식 오류 1 행 (wave {ln['wave']})"
    return J.said_by_the_rule(one, "format", text, [4.0, 5, 4, 0, 1, None, 123, None])


def rule_misbehaved(ln, one):
    """비용 규칙이 문자열도 None 도 아닌 것을 돌려주었다 — 감시가 우리 구조 오류로 적는다 (reil_c4_monitor.py:222)."""
    ln["structural"] = [{"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule", "type": "TypeError", "message": "합성", "t": 1.0}]
    return J.structural(ln, one)


def later(**kw):
    """마감 시각의 표를 하나 옮긴 것."""
    return lambda: J.folder(dl={k: v + kw.get(k, 0.0) for k, v in J.deadlines().items()})


def in_wave(n, fn):
    return lambda: J.folder(edit=lambda ln, k: fn(ln) if k == n else None)


def rewritten(test, fn):
    """기록을 다 지은 뒤 조건에 맞는 칸을 모두 같은 규칙으로 바꾼 것."""
    def change(rec):
        for path, v in where(rec, lambda v: True):
            if test(path):
                put(rec, path, fn(v))
    return lambda: J.changed_after(J.folder(), change)


def size_unread(rec):
    """launcher 가 산출 용량을 재다가 오류를 만났다."""
    size = rec["META"]["check4"]["bytes"]
    J.launcher_says_no("check4_ok")(rec)
    rec["META"]["check4"].update(errors=["OSError: 합성"], bytes=size)


def approved(*tail):
    """승인 블록의 한 칸이 적힌 모든 곳 — HEADER 와 launcher 의 사전 대조에 결속의 사본이 넷, 세 해시는 IDENTITY 에도 있다."""
    return lambda path: path[0] in ("HEADER", "PRECHECK", "IDENTITY") and path[-len(tail):] == tail and (path[1] in ("approval", "consumed", "consumed_binding") or path[0] == "IDENTITY" and len(path) == 2)


WHEN = ("t_stop", "elapsed_s", "t_return")                             # 언제 멈췄는가 — 까닭과 다른 사실이다 (따로 본다)


def cause(name, stop, lost=CUT, rival=J.deadline, **kw):
    """중지의 까닭 하나와 측정 마감 — 멈춘 시각은 같다."""
    pair(f"중지의 까닭 — {name}인가, 마감인가", lambda: J.halt(stop, lost=lost, **kw), lambda: J.halt(rival, lost=lost, **kw), WHEN)


def unseen(what):
    """그 일도 있었지만 감시가 마감을 먼저 보았다 (reil_c4_monitor.py 의 확인 차례)."""
    def f(ln, one):
        what(ln, one)
        return J.deadline(ln, one)
    return f


def later_by(stop, s):
    """같은 까닭으로 s 초 뒤에 멈췄다."""
    def f(ln, one):
        text = stop(ln, one)
        ln["t_stop"] += s
        return text
    return f


def as_a_worker(ln, one):
    """번호 없는 작업자의 예외 — 사건은 마감 뒤에 모은 것일 수도 있다."""
    ln["structural"] = [J.clone(J.WORKER_EVENT)]
    return J.structural(ln, one)


pair("완료한 wave 인가, 마감에 멈춘 wave 인가 (행은 모두 끝남)", J.folder, lambda: J.folder(None, 3, J.deadline, done_first=128), WHEN)
pair("멈춘 시각 (중단 행의 지난 시간)", lambda: J.halt(J.memory, lost=CUT), lambda: J.halt(later_by(J.memory, 0.5), lost=CUT))
cause("메모리 상한", J.memory)
cause("디스크 상한 (실행 무효)", J.disk)
for key, name in (("rss", "메모리"), ("disk", "디스크")):
    for what in ("표본 예외", "첫 표본 지연", "표본 없음", "늦은 성공 표본", "공백"):
        cause(f"{name} 감시의 {what}", watched(key, what))
cause("작업의 구조 오류", J.structural, partials={J.PT: 3}, lost={1030})
cause("작업자 자체의 예외", as_a_worker, rival=unseen(as_a_worker))
cause("작업자의 비정상 종료", J.worker_died, rival=unseen(J.worker_died))
cause("비용 투영", J.cost)
cause("진행 중인 unit 의 900 s 초과", J.unit_over)
cause("비용 규칙 안의 예외 (실행 무효)", J.rule_broke)
cause("비용 표본의 형식 오류 (실행 무효)", bad_sample, tweak=one(1024, lambda r: r.update(wall=-1.0)))
cause("비용 규칙의 반환이 꼴 밖 (우리 구조 오류)", rule_misbehaved)
for kind, slow in (("초과 (완료 하한)", "rho|A0|1"), ("미확인 (완료 관측 지연)", None)):
    pair(f"중지의 까닭 — 다 끝난 unit 의 900 s {kind}인가, 마감인가", lambda kind=kind, slow=slow: stop2(unit_late(kind), (), (), 128, slow_unit=slow),
         lambda slow=slow: stop2(J.deadline, (), (), 128, slow_unit=slow), WHEN)
for seen in ("표본 수집", "디스크 표본"):
    pair(f"중지의 까닭 — 마감을 {seen} 뒤에 보았는가, 앞에서 보았는가", lambda seen=seen: J.halt(deadline_again(seen), lost=CUT), lambda: J.halt(J.deadline, lost=CUT))
pair("중지의 까닭 — 마감을 감시가 보았는가, 작업자가 보았는가", lambda: J.halt(J.deadline), lambda: J.halt(J.seen_by_workers), ("worker_deadline",))
pair("마지막 wave 를 불렀는가", lambda: J.folder(uncalled=True), lambda: J.folder(None, 3, J.never_began, rest=61.0))
pair("wave 를 하나라도 불렀는가", J.NORMAL["waves_zero"], J.folder)
pair("작업이 끝났는가", lambda: stop2(J.deadline, (), CUT, 5), lambda: stop2(J.deadline, (), CUT - {1029}, 6))
pair("unit 이 다 끝났는가 (마지막 작업 하나)", lambda: stop2(J.deadline, (), LAST, 127), lambda: stop2(J.deadline, (), (), 128))
pair("unit 이 시작했는가 (첫 작업 하나)", lambda: stop2(J.deadline), lambda: stop2(J.deadline, (), {1024}))
pair("작업이 시작했는가", lambda: J.halt(J.deadline, lost=CUT), lambda: J.halt(J.deadline, lost=CUT - {1032}))
pair("부분 기록을 돌려받았는가", lambda: J.halt(partials={1029: 3, 1030: 1}, lost={1031}), lambda: J.halt(partials={1029: 3}, lost={1030, 1031}))
pair("부분 기록이 첫 평가를 했는가", J.NORMAL["first_notice_failed"], lambda: J.halt(partials={J.PT: 0}, lost={1030}))
pair("완료 행이 첫 평가를 했는가", lambda: J.folder(tweak=one(140, lambda r: J.solver_error(r, 6))), lambda: J.folder(tweak=one(140, lambda r: J.solver_error(r, 0))))
pair("완료 행이 오류로 끝났는가", J.folder, lambda: J.folder(tweak=one(140, lambda r: J.solver_error(r, r["n_eval"]))))
pair("완료 행이 수렴했는가, 평가 수를 다 썼는가", J.folder, lambda: J.folder(tweak=one(12, out_of_budget)))
pair("완료 행의 평가 수", J.folder, lambda: J.folder(tweak=one(140, lambda r: r.update(n_eval=70, nfev=70))))
pair("완료 행의 점이 허용 안인가 (증인인가)", J.folder, lambda: J.folder(tweak=one(140, outside)))
pair("완료 행의 다시 계산한 값 (분모가 아닌 행)", J.folder, lambda: J.folder(tweak=valued(140, 5.0)))
pair("ρ 의 분모의 값", J.folder, lambda: J.folder(tweak=valued(256, 1.5)))
pair("ρ 행의 값", J.folder, lambda: J.folder(tweak=one(RHO2, better_rho)))
pair("ρ 를 돌렸는가 (J_D 의 증인이 하나라도 있는가)", lambda: J.folder(tweak=only(lambda r: r["unit"] == "J_D|A0|2" and r["run_id"], lambda r: J.solver_error(r, 6))),
     lambda: J.folder({"rho|A0|2": J.PRE}, tweak=J.no_witness(2)))
pair("unit 이 900 s 를 넘겼는가", J.folder, lambda: J.folder(slow_unit="rho|A0|2"))
pair("행의 시각이 맞는가 (P4)", J.folder, lambda: J.folder(tweak=one(RHO2, lambda r: r.update(wall=0.5))))
pair("작업자가 남았는가 (P1)", J.folder, lambda: J.folder(edit=lambda ln, k: ln.update(owned_alive_after=1) if k == 4 else None))
pair("wave 뒤에 다시 잰 용량이 상한 안인가 (P6)", J.folder, lambda: J.folder(p6={4: {"new": J.LIMITS["disk_new"] + 1, "free": J.P6["free"]}}))
pair("비용 규칙이 unit 을 닫았는가", J.folder, lambda: J.changed_after(J.folder(), left_open))
pair("정리 마감 안에 돌아왔는가 (D_clean)", J.folder, J.NORMAL["invalid_returned_too_late"])
pair("끝에서 입력이 달라졌는가", J.folder, J.NORMAL["invalid_input_changed_at_the_end"])
pair("run/ 에 모르는 파일이 있는가", J.folder, lambda: J.folder(odd={"stray": "memo.txt"}))
pair("끝 기록을 쓰기 전에 잰 산출 용량이 상한 안인가", J.folder, lambda: J.folder(odd={"bytes": J.LIMITS["disk_new"] + 1}))
pair("launcher 의 용량 확인이 통과했는가", J.folder, J.NORMAL["launcher_size_check_failed"])
pair("launcher 의 사후 대조가 통과했는가", J.folder, J.NORMAL["launcher_postcheck_failed"])
pair("launcher 자신의 오류가 없는가", J.folder, lambda: J.changed_after(J.folder(), J.launcher_error))
pair("단계의 시작 시각", J.folder, later(t_a0=1.0, D_prep=1.0))
pair("측정을 시작한 시각 (마감 시각의 기준)", J.folder, later(t_run0=1.0, D_meas=1.0, D_clean=1.0, D_rec=1.0))
pair("마지막 wave 가 돌아온 시각", J.folder, later(t_rec0=1.0))
pair("wave 의 시작 시각과 남은 시간", lambda: J.folder(rest=100.0), lambda: J.folder(rest=101.0), ("t_return",))
pair("wave 의 시작 시각 (UTC 의 글)", J.folder, in_wave(2, lambda ln: ln.update(t0_utc="합성 — 다른 때")))
pair("wave 가 돌아온 시각", J.folder, in_wave(2, lambda ln: ln.update(t_return=ln["t_return"] + 1.0)))
pair("완료 행의 끝 시각과 걸린 시간", J.folder, lambda: J.folder(tweak=one(255, lambda r: r.update(t_end=r["t_end"] + 0.125, wall=r["wall"] + 0.125))), ("closed_at",))
pair("완료 행의 경고", J.folder, lambda: J.folder(tweak=one(140, lambda r: r.update(warnings=["합성"], warnings_n_total=9, warnings_n_distinct=1, warnings_distinct_exact=False, warnings_n_truncated=2))),
     ("warnings_n_distinct",))
pair("메모리 표본의 값 (상한 안)", J.folder, in_wave(2, lambda ln: ln["samples"]["rss"][0].update(value=ln["samples"]["rss"][0]["value"] + 4096)))
pair("디스크 표본의 새 산출 (상한 안)", J.folder, in_wave(2, lambda ln: ln["samples"]["disk"][0]["value"].__setitem__(0, ln["samples"]["disk"][0]["value"][0] + 4096)))
pair("디스크 표본의 여유 (하한 위)", J.folder, in_wave(2, lambda ln: ln["samples"]["disk"][0]["value"].__setitem__(1, ln["samples"]["disk"][0]["value"][1] - 4096)))
pair("wave 뒤에 다시 잰 새 산출 (상한 안)", J.folder, lambda: J.folder(p6={2: dict(J.P6, new=J.P6["new"] + 4096)}))
pair("wave 뒤에 다시 잰 여유 (하한 위)", J.folder, lambda: J.folder(p6={2: dict(J.P6, free=J.P6["free"] - 4096)}))
for n, name in ((0, "시각"), (1, "완료 수"), (2, "적격 표본 수"), (3, "뺀 표본 수"), (4, "형식 오류 수"), (6, "남은 작업 수")):
    pair(f"비용 규칙의 tick — {name}", J.folder, rewritten(lambda p, n=n: p[0] == "RULE_A" and p[-3:-2] == ("ticks",) and p[-1] == n and p[2] == 1, lambda v: v + 1))
for name, what in (("E3A_ROWS.json", "봉인 · 배열 · 자료가 아닌 것"), ("LFP_Data.xlsx", "자료 파일")):
    pair(f"입력 하나의 sha256 ({what})", J.folder, rewritten(lambda p, name=name: name in p and p[-1] == "sha256", lambda v: "0" * 64))
    pair(f"입력 하나의 크기 ({what})", J.folder, rewritten(lambda p, name=name: name in p and p[-1] == "bytes", lambda v: v + 1))
pair("입력 하나의 자리", J.folder, rewritten(lambda p: "E3A_ROWS.json" in p and p[-1] == "path", lambda v: v + "′"))
pair("게시한 파일의 자리", J.folder, rewritten(lambda p: p[-2:] == ("store_publish", "path"), lambda v: v + "′"))
pair("launcher 의 용량 확인에 오류가 있는가", J.folder, lambda: J.changed_after(J.folder(), size_unread))
for tail in (("approval", "decision"), ("approval", "kind"), ("approval", "scope"), ("approval", "user_text"), ("execution_request", "path"), ("execution_request", "sha256"), ("approval_scope",), ("paths", "data"),
             ("paths", "evidence"), ("paths", "work"), ("sources_a", "path"), ("sources_a", "sha256"), ("sources_a_frame", "path"), ("sources_a_frame", "sha256"), ("ledger_sha256",), ("request_sha256",),
             ("section_sha256",)):
    pair("승인 블록의 " + ".".join(tail), J.folder, rewritten(approved(*tail), lambda v: v + "′"))


# ================================================================ 3. 고정한 사실 — (이름, 바꾸는 함수: 기록 → [(경로, 새 값)])
PINNED = []


def pinned(name, find, base="stopped"):
    PINNED.append((name, find, base))


def swapped(old, new):
    """그 글자가 들어 있는 모든 칸."""
    return lambda rec: [(p, v.replace(old, new)) for p, v in where(rec, lambda v: isinstance(v, str) and old in v)]


def keyed(key, new, old=None):
    """이름이 key 인 모든 칸 (old 를 주면 그 값인 것만)."""
    return lambda rec: [(p, new) for p, v in where(rec, lambda v: old is None or J.eq(v, old)) if p[-1] == key]


def of_task(tid, path, new):
    """그 작업의 칸 — 행의 두 파일과 (있으면) 부분 기록의 세 곳 · 감시 줄의 계획."""
    def find(rec):
        out = []
        for u, rs in rec["STORE_A"]["phase_a"].items():
            out += [("STORE_A", "phase_a", u, i) for i, r in enumerate(rs) if r["task_id"] == tid]
        out += [("ROWS_A", "rows", i) for i, r in enumerate(rec["ROWS_A"]["rows"]) if r["task_id"] == tid]
        out = [b + ("structural_partial",) if "structural_partial" in FT.at(rec, b) and path[0] in FT.at(rec, b)["structural_partial"] and path[0] not in FT.at(rec, b) else b for b in out]
        for n, ln in enumerate(rec["SUPERVISOR_A"]):
            out += [("SUPERVISOR_A", n, "structural", m, "partial") for m, e in enumerate(ln.get("structural") or []) if e.get("task_id") == tid]
        done = [(b + path, new) for b in out if path[0] in FT.at(rec, b)]
        for n, ln in enumerate(rec["SUPERVISOR_A"]):
            if str(tid) in ln["task_unit"]:
                done += {"x0": [(("SUPERVISOR_A", n, "task_run_x0", str(tid), 1) + path[1:], new)], "worker": [(("SUPERVISOR_A", n, "worker_assignment", str(tid)), new)],
                         "run_id": [(("SUPERVISOR_A", n, "task_run_x0", str(tid), 0), new)], "unit": [(("SUPERVISOR_A", n, "task_unit", str(tid)), new)]}.get(path[0], [])
        return done
    return find


def both(*finds):
    return lambda rec: [c for f in finds for c in f(rec)]


def category(unit, new):
    """그 unit 의 미실행 분류 — 미실행 표의 세 사본 · 사건 · 단계의 결과."""
    def find(rec):
        out = [(p, new) for p, v in where(rec, lambda v: True) if p[-1] == "category" and p[-2] == unit]
        return out + [(("STORE_A", "events", i, "category"), new) for i, e in enumerate(rec["STORE_A"]["events"]) if e["key"] == unit and "category" in e]
    return find


OTHERS = {"disp": "True", "f_target": "0.0", "feasibility_tol": "1e-08", "final_tr_radius": "1e-08", "maxiter": "100", "scale": "False"}


def dropped_unit(rec):
    return [(("STORE_A", "planned_units"), rec["STORE_A"]["planned_units"][:-1]), (("HEADER", "units"), rec["HEADER"]["units"][:-1]),
            (("COUNTS", "plan_counts", "phase_a", "planned_units"), rec["COUNTS"]["plan_counts"]["phase_a"]["planned_units"] - 1)]


def gate(first=None, last=None):
    """첫 셀의 끝점 전압이 달라진 기록 — 관문의 판정까지 규칙대로 (reil_c4_h.py:507)."""
    def change(rec):
        r = rec["HEADER"]["p0_binding"]["rows"][0]
        r.update(V_first=first or r["V_first"], V_last=last or r["V_last"])
        rec["HEADER"]["gates"]["0"] = J.gate_of(r["V_first"], r["V_last"])
    return lambda: J.changed_after(J.folder(), change)


def timed_out(rec):
    """대기 시간이 지난 바로 뒤에 자식이 스스로 끝났다 — 종료 코드는 0 이다 (reil_c4a_launch.py:766 · :774)."""
    m = rec["META"]
    m["child"].update(timed_out=True, exited_after_kill=True)
    m["stage"]["terms"]["timeout_false"] = m["stage"]["complete"] = m["handoff_allowed"] = False


def refused_before_the_start(rec):
    """launcher 의 사전 대조가 떨어졌다고 적은 기록 — 그러면 자식을 띄우지 않으므로 이 실행 기록이 있을 수 없다."""
    return [((f, k), v) for f, k, v in (("PRECHECK", "ok", False), ("PRECHECK", "problems", ["합성"]), ("META", "precheck_ok", False), ("META", "precheck_problems", ["합성"]),
                                        ("META", "handoff_allowed", False))] + [(("META", "stage", "terms", "precheck_ok"), False), (("META", "stage", "complete"), False)]


def into(other):
    """그 사실이 달라진 기록 (실행기의 규칙대로 지은 것) 과 다른 모든 칸 — 그 기록은 앞뒤가 맞아도 두 항목이 받지 않는다."""
    return lambda rec: [(p, v) for p, _, v in diff(rec, other())]


pinned("봉인 MANIFEST 의 sha256", swapped(J.PIN["seal"], "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"))
pinned("옵션 표의 sha256", swapped(J.PIN["options"], "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14"))
pinned("배열 MANIFEST 의 sha256", swapped(J.PIN["arrays"], "0" * 64))
pinned("옵션의 세대", swapped(J.GEN, "cobyqa-opts-v1"))
pinned("initial_tr_radius 의 값", keyed("initial_tr_radius", 1.0))
pinned("나머지 옵션 여섯의 값", both(*(keyed(k, v) for k, v in OTHERS.items())))
pinned("maxfev", both(keyed("maxfev", 400), lambda rec: [(p, v.replace(f"maxfev {J.MAXFEV}", "maxfev 400")) for p, v in where(rec, lambda v: isinstance(v, str) and f"maxfev {J.MAXFEV}" in v)]), "cost_stop")
pinned("완료 작업의 x0", of_task(140, ("x0", 0), 1.25))
pinned("완료 작업의 run 번호", of_task(140, ("run_id",), 13))
pinned("완료 작업의 작업자", of_task(140, ("worker",), 9))
pinned("완료 작업의 예측 시작점과 첫 평가점", both(of_task(140, ("x_base", 0), 1.25), of_task(140, ("x_first", 0), 1.25)))
pinned("부분 기록 작업의 x0", of_task(J.PT, ("x0", 0), 1.25))
pinned("부분 기록 작업의 예측 시작점과 첫 평가점", both(of_task(J.PT, ("x_base", 0), 1.25), of_task(J.PT, ("x_first", 0), 1.25)))
pinned("J_Vs 의 미실행 분류", category("J_Vs|A0|0", J.PRE))
pinned("ρ 의 미실행 분류", category("rho|A0|2", J.GATE))
pinned("계획한 unit 의 목록", dropped_unit)
pair("첫 셀의 끝점의 첫 전압", J.folder, gate(first=2.0))
pair("첫 셀의 끝점의 마지막 전압", J.folder, gate(last=3.5))
pinned("끝점 관문의 판정", into(gate(2.0, 3.6)), gate(first=2.0))
pinned("준비 마감을 넘겼는가", keyed("prep_exceeded", True))
pinned("메모리 상한", keyed("rss", 2 * J.LIMITS["rss"], J.LIMITS["rss"]))
pinned("측정 시간", keyed("measure", 2 * J.TIMES["measure"], J.TIMES["measure"]))
pinned("사전 대조가 통과했는가", refused_before_the_start)
pinned("STORE_A 의 게시가 성공했는가", into(lambda: J.folder(odd={"publish": "OSError: 합성"})), J.folder)
pinned("끝에서 입력을 다시 읽었는가", into(lambda: J.folder(odd={"reread": "OSError: 합성"})), J.folder)
pinned("끝에서 옵션을 다시 읽었는가", into(lambda: J.folder(odd={"options": "OSError: 합성"})), J.folder)
pinned("필수 증거 (P2) 의 실패가 적혔는가", into(lambda: J.folder(told={4: [("P2", "missing_key", None, None, {"key": "drain_ok"})]})), J.folder)
pinned("행 신원 (P3) 의 실패가 적혔는가", into(lambda: J.folder(told={4: [("P3", "duplicate", RHO2, "rho|A0|2", {"count": 2})]})), J.folder)
pinned("감시 호출이 예외로 끝났는가", into(lambda: J.folder(odd={"supervise": "RuntimeError: 합성"})), J.folder)
pinned("감시 줄 쓰기가 실패했는가", into(lambda: J.folder(odd={"line": "OSError: 합성"})), J.folder)
pinned("단계가 예외로 끝났는가", into(lambda: J.folder(odd={"stage": "RuntimeError: 합성"})), J.folder)
pinned("끝 기록을 쓴 뒤에 잰 산출 용량이 상한 안인가", into(lambda: J.folder(odd={"last_bytes": J.LIMITS["disk_new"] + 1})), J.folder)
pair("launcher 가 시간 초과로 적었는가 (자식은 스스로 끝남)", J.folder, lambda: J.changed_after(J.folder(), timed_out), ("exited_after_kill",))
pinned("자식이 신호로 끝났는가 (launcher 의 종료 코드)", into(lambda: J.changed_after(J.folder(), lambda rec: (timed_out(rec), J.child_timed_out(rec)))), lambda: J.changed_after(J.folder(), timed_out))


def at_wave(n, key, new, others=()):
    """n 번째 wave 의 한 칸이 적힌 모든 곳 — 감시 줄 · 운영 · 자원 · 규칙의 두 사본. others = 다른 이름으로 적힌 칸."""
    def find(rec):
        heads = [("SUPERVISOR_A", n), ("OPERATION", "waves", n), ("RESOURCES", "waves", n), ("RULE_A", "waves", n), ("RULE_A", "waves", n, "stop_rule", "params"), ("RULE_A", "rules", n, "params")]
        out = []
        for h in heads:
            try:
                d = FT.at(rec, h)
            except (IndexError, KeyError, TypeError):                 # 부르지 않은 wave 에는 규칙 기록이 없다
                continue
            out += [(h + (k,), new) for k in (key, *others) if isinstance(d, dict) and k in d]
        return out
    return find


def not_run_wave():
    return J.folder(uncalled=True)


def fixed(*cells):
    """적힌 곳이 정해진 칸들."""
    return lambda rec: [(tuple(path), v) for path, v in cells]


def input_not_expected(rec):
    return [((*head, "E3A_ROWS.json", k), v) for head in (("IDENTITY", "start"), ("HEADER", "inputs_start")) for k, v in (("sha256", "1" * 64), ("ok", False))]


def data_not_checked(rec):
    return [((*head, "LFP_Data.xlsx", "ok"), False) for head in (("IDENTITY", "start"), ("HEADER", "inputs_start"), ("PRECHECK", "data"), ("META", "postcheck", "data"))]


OTHER_LIMITS = [(k, v) for d in (J.LIMITS, J.TIMES) for k, v in d.items() if k not in ("rss", "measure", "disk_new")] + [("n_workers", 4), ("tick_s", 1.0), ("disk_every_s", 5.0)]
for base, name in ((J.folder, "wave"), (not_run_wave, "부르지 않은 wave")):
    pinned(f"{name} 의 번호", at_wave(3, "wave", 9, ("wave_id",)), base)
    pinned(f"{name} 의 작업 수", at_wave(3, "n_tasks", 127), base)
    pinned(f"{name} 의 첫 unit", at_wave(3, "first_unit", "rho|A0|1"), base)
    pinned(f"{name} 의 작업 번호의 범위", at_wave(3, "task_ids", [1152, 1278]), base)
    pinned(f"{name} 의 작업마다의 unit", fixed((("SUPERVISOR_A", 3, "task_unit", "1200"), "rho|A0|1")), base)
pinned("완료 작업의 unit", of_task(140, ("unit",), "J_V|A0|0"))
pinned("완료 작업의 나머지 신원 (목적 · 영역 · 셀 · seed)", both(*(of_task(140, (k,), v) for k, v in (("objective", "rho"), ("region", "A2"), ("row", 5), ("seed", 7)))))
pinned("나머지 한도 · 시간 · 작업자 수 · 감시 간격", both(*(keyed(k, 2 * v, v) for k, v in OTHER_LIMITS)), J.folder)
pinned("산출 용량의 상한", both(keyed("disk_new", 2 * J.LIMITS["disk_new"], J.LIMITS["disk_new"]), fixed((("META", "check4", "limit"), 2 * J.LIMITS["disk_new"]))), J.folder)
pinned("기록 파일의 sha256", both(*(swapped(v, "0" * 64) for v in J.HASHES.values())), J.folder)
pinned("게시한 파일의 크기", lambda rec: [(p, v + 1) for p, v in where(rec, lambda v: type(v) is int) if p[-2:] == ("store_publish", "bytes")], J.folder)
pinned("기록의 판 (schema)", fixed((("STORE_A", "schema"), "reil-c4a-store-a-v1"), (("END_RECORD", "schema"), "reil-c4a-end-record-v1")))
pinned("봉인의 대조가 통과했는가", fixed((("HEADER", "identity", "ok"), False), (("HEADER", "identity", "problems"), ["합성"])))
pinned("배열 네 파일이 봉인과 같은가", lambda rec: [(("HEADER", "arrays", "c6_direct_match", k), False) for k in rec["HEADER"]["arrays"]["c6_direct_match"]])
pinned("시작할 때 입력이 기대값과 같은가", input_not_expected)
pinned("자료 파일을 launcher 와 실행기가 모두 확인했는가", data_not_checked)
pinned("끝점 관문의 기준과 행 번호", fixed(*((("HEADER", "gates", "0", k), v) for k, v in (("c_a", 3.6), ("c_b", 2.0), ("nu", 0.02))), (("HEADER", "p0_binding", "rows", 0, "row"), 99)))
pinned("셈의 나머지 칸 (빠진 unit · 작업 · 행)", fixed(
    (("COUNTS", "identities", "units"), False), (("COUNTS", "identities", "runs"), False), (("COUNTS", "plan_counts", "phase_a", "row_count_mismatch"), 1),
    (("COUNTS", "plan_counts", "phase_a", "unaccounted_runs"), 128), (("COUNTS", "plan_counts", "phase_a", "unaccounted_units"), ["J_V|A0|0"]), (("COUNTS", "plan_counts", "phase_a", "unit_classes", J.CLASSES[3]), 1),
    (("END_RECORD", "counts_for_validity", "row_count_mismatch"), 1), (("END_RECORD", "experiment", "unit_classes", J.CLASSES[3]), 1)))
pinned("경고 집계의 나머지 칸", fixed((("WARNINGS", "distinct_truncated_keys", "label"), "합성"), (("WARNINGS", "keys_overflow"), 1)))
pinned("자식이 멈춤으로 끝났는가 (launcher 의 stop · kind)", fixed((("META", "child_result", "stop"), "합성"), (("META", "child_result", "kind"), "HStop")))
pinned("끝 기록을 기록 한도 안에 다 썼는가", into(lambda: J.folder(odd={"last_time": J.deadlines()["D_rec"] + 1.0})), J.folder)


# ================================================================ 4. 계산
STATE = {}                                                             # 사실 → (기록들, 다른 칸들, 고정값). 기록은 지금 보는 사실의 것만 있다


def trial(job):
    """(사실, 방향, 칸 번호들) → 판정의 글. 방향 0 = A 에서 B 의 값으로 · 1 = B 에서 A 의 값으로."""
    fact, way, ids = job
    recs, changes, pin = STATE[fact]
    saved = [put(recs[way], changes[i][0], changes[i][2 - way]) for i in ids]
    try:
        return judged(recs[way], pin)
    finally:
        undo(saved)


def once(job):
    """같은 기록은 한 번만 본다 — A 에서 이 칸들만 바꾼 것은 B 에서 나머지를 바꾼 것과 같다. 바꾸는 칸이 적은 쪽으로 적는다."""
    fact, way, ids = job
    recs, changes, _ = STATE[fact]
    if len(recs) == 1:
        return job
    those = set(ids)
    return min(job, (fact, 1 - way, tuple(i for i in range(len(changes)) if i not in those)), key=lambda j: (len(j[2]), j[1]))


def places_of(fact):
    """자리의 이름 → 칸 번호들 (행 128 개의 같은 칸은 이름이 하나다)."""
    out = {}
    for i, c in enumerate(STATE[fact][1]):
        out.setdefault(pattern(c[0]), []).append(i)
    return out


def some_of(fact):
    """하나씩 바꿔 볼 칸 — 이름 하나에 칸이 많으면 처음 · 마지막과 뽑은 둘."""
    rng = random.Random(1)
    return [i for ids in places_of(fact).values() for i in (ids if len(ids) <= EACH else sorted({ids[0], ids[-1], *rng.sample(ids[1:-1], EACH - 2)}))]


def mixes(fact, rng):
    """여럿씩 바꿔 볼 묶음 (모두는 뺀다) — 파일마다 · 칸 이름마다 · 자리마다 묶고, 묶음이 적으면 부분집합 전부, 많으면 하나만과 하나만 빼고. 거기에 자리와 칸을 뽑은 것."""
    changes, out, by_place = STATE[fact][1], set(), places_of(fact)
    by_file, by_key = {}, {}
    for i, (path, _, _) in enumerate(changes):
        by_file.setdefault(path[0], []).append(i)
        by_key.setdefault(next(k for k in reversed(path) if isinstance(k, str)), []).append(i)
    for groups in (by_file, by_key, by_place):
        few = range(1, len(groups)) if len(groups) <= ALL_SUBSETS else (1, len(groups) - 1)
        out |= {tuple(sorted(i for g in s for i in groups[g])) for k in few for s in itertools.combinations(groups, k)}
    out |= {tuple(sorted(i for g in by_place.values() if rng.random() < p for i in g)) for p in (0.2, 0.5, 0.8) for _ in range(SAMPLES // 6)}
    out |= {tuple(i for i in range(len(changes)) if rng.random() < p) for p in (0.1, 0.5, 0.9) for _ in range(SAMPLES // 6)}
    return sorted(s for s in out if 0 < len(s) < len(changes))


def for_test(facts):
    """등록 시험이 쓰는 기록 (요청서 §6-1) — 자리의 이름마다 처음 칸 하나 · 파일마다 그 파일의 자리 전부를, 두 방향으로. 고정한 사실은 모두 함께까지. 위의 두 함수가 만드는 것의 일부다."""
    out = {}
    for fact in facts:
        recs, changes, _ = STATE[fact]
        by_file, all_of = {}, tuple(range(len(changes)))
        for i, (path, _, _) in enumerate(changes):
            by_file.setdefault(path[0], []).append(i)
        for ids in [(ids[0],) for ids in places_of(fact).values()] + [tuple(ids) for ids in by_file.values()] + [all_of]:
            if len(ids) < len(changes) or fact[0] == "나":
                out.update(dict.fromkeys(once((fact, way, ids)) for way in range(len(recs))))
    return list(out)


def facts_of(which="가나"):
    return [(part, row[0]) for part, rows in (("가", PAIRS), ("나", PINNED)) if part in which for row in rows]


@functools.cache
def shared(name):
    """여러 사실이 함께 쓰는 바탕 기록 — 바꾼 것은 그때마다 되돌린다."""
    return J.folder() if name == "folder" else J.NORMAL[name]()


def made(fact):
    """→ (기록들, 다른 칸들) — 갈리는 사실은 기록이 둘, 고정한 사실은 하나."""
    part, name = fact
    if part == "가":
        _, a, b, same = next(row for row in PAIRS if row[0] == name)
        recs = [shared("folder") if a is J.folder and not same else a(), b()]
        for path, _, v in diff(*recs) if same else ():
            if set(path) & set(same):
                put(recs[0], path, v if v is GONE else J.clone(v))
        return recs, diff(*recs)
    _, find, a = next(row for row in PINNED if row[0] == name)
    rec = shared("stopped") if a == "stopped" else shared("folder") if a is J.folder else J.NORMAL[a]() if isinstance(a, str) else a()
    return [rec], [(p, None, v) for p, v in find(rec)]


def prepare(facts):
    """사실마다 기록과 다른 칸을 STATE 에 넣고 그 사실을 낸다. 다음으로 넘어가면 기록과 값은 내려놓고 자리만 남긴다 (모두 들고 있으면 작업자까지 12 GiB 를 넘게 쓴다)."""
    for fact in facts:
        recs, changes = made(fact)
        STATE[fact] = (recs, changes, J.PIN_SMALL)
        yield fact
        STATE[fact] = ([None] * len(recs), [(p, None, None) for p, *_ in changes], J.PIN_SMALL)
        del recs, changes


def run(pool, jobs):
    return dict(zip(jobs, pool.map(trial, jobs, chunksize=4)))


def main(which):
    rng, doc = random.Random(20261224), json.loads(TABLE.read_text(encoding="utf-8")) if TABLE.exists() else {}
    record, seen, whole = {}, {}, []
    for k in prepare(facts_of(which)):
        ways = range(len(STATE[k][0]))
        jobs = [(k, way, ids) for ids in [(i,) for i in some_of(k)] + mixes(k, rng) for way in ways]
        if k[0] == "나":
            whole.append((k, 0, tuple(range(len(STATE[k][1])))))
            jobs.append(whole[-1])
        record.update((j, once(j)) for j in jobs)
        with multiprocessing.get_context("fork").Pool(4) as pool:
            base = {j: v for j, v in run(pool, [(k, way, ()) for way in ways]).items() if v != "받아들임"}
            assert not base, ("앞뒤가 맞지 않는 바탕", [(j[0], j[1], v[:200]) for j, v in base.items()])
            seen.update(run(pool, dict.fromkeys(record[j] for j in jobs)))
    got = {j: seen[r] for j, r in record.items()}
    if set(which) & set("가나"):
        report(got, record, doc)
    bad = [(j[0][1], j[1], [pattern(STATE[j[0]][1][i][0]) for i in j[2]][:12]) for j, v in got.items() if v == "받아들임"]
    print(f"일부만 바꾼 기록 {len(seen) - len(whole)} · 등록한 값을 모두 바꾼 기록 {len(whole)} — 받아들인 것 {len(bad)}")
    test = for_test(STATE)
    assert set(test) <= set(seen)
    print("등록 시험이 쓰는 것 " + " · ".join(f"{title} {sum(j[0][0] == part for j in test)}" for part, title in (("가", "갈리는 사실"), ("나", "고정한 사실")) if part in which) + " (모두 위에 들어 있다)")
    if "다" in which:
        doc["사실에 들지 않은 칸"] = left = uncovered()
        print(f"다. 한 칸만 바꿔도 거부되는 칸 가운데 어느 사실에도 들지 않은 것 {len(left)}", *left, sep="\n   ")
    if "--write" in sys.argv:
        TABLE.write_text(json.dumps(doc, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    assert not bad, bad[:8]


def report(got, record, doc):
    for part, title in (("가", "갈리는 사실"), ("나", "고정한 사실")):
        if not any(k[0] == part for k in STATE):
            continue
        doc[title] = {}
        print(f"{part}. {title} — 자리 = 이름 (칸 수) · 거부 = 하나씩 + 여럿씩 바꾼 기록 가운데 거부된 수 / 만든 수 (같은 기록은 한 번만 센다)")
        for k in (k for k in STATE if k[0] == part):
            all_of, names = tuple(range(len(STATE[k][1]))), places_of(k)
            one = {j: v for j, v in got.items() if j[0] == k and len(j[2]) == 1 and (len(all_of) > 1 or part == "가")}
            few = {record[j]: v for j, v in one.items()}
            many = {record[j]: v for j, v in got.items() if j[0] == k and 1 < len(j[2]) < len(all_of) and record[j] not in few}
            why = {n: sorted({v for i in ids for way in (0, 1) for v in [one.get((k, way, (i,)))] if v} or {got.get((k, 0, all_of), "")}) for n, ids in names.items()}
            doc[title][k[1]] = {"자리": {n: [len(ids), *why[n]] for n, ids in names.items()}, "하나씩": len(few), "여럿씩": len(many)}
            if part == "나":
                doc[title][k[1]]["모두 함께"] = got[k, 0, all_of]
            print(f"   {k[1]}: 자리 {len(names)} ({len(all_of)} 칸 · 파일 {len({c[0][0] for c in STATE[k][1]})}) · "
                  f"거부 {sum(v != '받아들임' for v in few.values())}/{len(few)} + {sum(v != '받아들임' for v in many.values())}/{len(many)}" + (f" · 모두 함께 → {got[k, 0, all_of]}" if part == "나" else ""))


# ================================================================ 5. 목록이 빠짐없는가
def uncovered():
    """칸 표에서 한 칸만 바꿔도 거부되는 칸 가운데, 이름이 사실의 자리와 같지도 그 위 · 아래에 있지도 않은 것."""
    inside = {pattern(c[0]) for _, changes, _ in STATE.values() for c in changes}
    out = []
    table = json.loads(FT.TABLE.read_text(encoding="utf-8"))
    for key in [*table["본다"], *table["일부만 본다"]]:
        name = key.split("|", 2)[0] + ("" if key.split("|", 2)[2].startswith("[") else ".") + key.split("|", 2)[2]
        parts = re.split(r"(?=\.|\[)", name)
        up = {"".join(parts[:i]) for i in range(2, len(parts) + 1)}
        if not up & inside and not any(p.startswith(name) and p[len(name)] in ".[" for p in inside if len(p) > len(name)):
            out.append(key)
    return out


# ================================================================ 6. 확인을 하나씩 뺄 때 쓰는 것 (field_table_v4.py --checks 가 부른다)
def one_changes(fact):
    """한 칸만 바꾼 기록의 목록."""
    return [(fact, way, i) for way in range(len(STATE[fact][0])) for i in some_of(fact)]


def refused(job, skip=frozenset()):
    """한 칸만 바꾼 기록의 판정 → {항목: (번호, 이름, 자리)}."""
    fact, way, i = job
    recs, changes, pin = STATE[fact]
    saved = [put(recs[way], changes[i][0], changes[i][2 - way])]
    try:
        return {k: v[1:4] for k, v in J.judge(recs[way], pin, skip).items() if not v[0]}
    finally:
        undo(saved)


if __name__ == "__main__":
    gc.disable()
    main("".join(a for a in sys.argv[1:] if a in ("가", "나", "다")) or "가나다")
