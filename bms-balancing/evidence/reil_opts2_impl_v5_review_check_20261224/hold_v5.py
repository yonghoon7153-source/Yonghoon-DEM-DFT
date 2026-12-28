"""셋째 결과 '보류' 를 넣으면 무엇이 달라지는가 — 원장 §231 의 AI1 · AI2 를 미리 재 본 것이다. 구현이 아니고, 채택은 1저자가 정한다.

지금 (요청서 v5) 의 판정은 받음 · 거부 둘이다. 여기서는 확인을 하나도 빼지 않고 결과만 셋으로 나눈다:
  거부 = 사람이 손대지 않은 유효한 실행이 낼 수 없는 것이 어긋남 · 보류 = 유효한 실행도 걸릴 수 있는 확인 (우리가 고른 폭 · 지난 실행에서 본 버릇) 이 어긋남 (자동 인계 0 · 까닭을 적고 1저자가 본다) · 받음 = 어긋난 것이 없음.
고친 글은 harness_v5.py 의 SPLIT (한 확인을 정확한 부분과 폭으로 나눔) · ADDED (새 자리 셋) · EXACT 와 LOOSE (식을 고친 셋) · CHOSEN 과 NEW (보류의 목록) 에 있다.

usage: python3 -I -B hold_v5.py [정상 | 거부 | 반례 | 자리 | 무작위 | 자료 …]      (없으면 모두 · 프로세스 WORKERS 개, 없으면 넷 · 표준 라이브러리만 · 파일을 쓰지 않는다)"""
import functools
import importlib.util
import multiprocessing as mp
import os
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location("harness_v5", Path(__file__).resolve().parent / "harness_v5.py")
H = sys.modules["harness_v5"] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
J, L = H.J, H.L
WORKERS = int(os.environ.get("WORKERS", 4))


def pool(fn, args, size=4):
    with mp.get_context("fork").Pool(WORKERS) as p:
        return p.map(fn, args, chunksize=size)


# ---------------------------------------------------------------- 정상
def normal(name):
    full = name in H.FULL
    rec, pin = (H.FULL if full else H.NORMAL)[name](), J.PIN if full else J.PIN_SMALL
    return (name, *H.decide(rec, pin), H.ok(J.judge(rec, pin)))


def normals():
    got = pool(normal, [*H.FULL, *H.NORMAL], 1)
    print(f"1. 등록한 정상 기록 {len(got)} (작은 표 {len(H.NORMAL)} · 전체 크기 {len(H.FULL)}): 커밋된 모형 — 받음 {sum(g[3] for g in got)} | 셋으로 나눈 판정 — "
          + " · ".join(f"{k} {v}" for k, v in Counter(g[1] for g in got).most_common()))
    for name, what, why, _ in got:
        if what != "받음":
            print(f"   {what}: {name} — {why}")


# ---------------------------------------------------------------- 거부 360
def refusal(i):
    name, want = H.CASES[i][:2]
    rec, pin = J.build(H.CASES[i])
    what, why = H.decide(rec, pin)
    return name, what, why, J.holds(want, J.judge(rec, pin)), J.holds(want, H.JUDGE3(rec, pin, H.HOLD))


def refusals():
    got = pool(refusal, range(len(H.CASES)), 8)
    print(f"2. 등록한 거부 경우 {len(got)}: 커밋된 모형 — 적힌 까닭대로 거부 {sum(g[3] for g in got)} | 셋으로 나눈 판정 — "
          + " · ".join(f"{k} {v}" for k, v in Counter(g[1] for g in got).most_common()) + f" · 조용히 받는 것 {sum(g[1] == '받음' for g in got)}")
    print(f"   거부 가운데 적힌 까닭 그대로 {sum(g[1] == '거부' and g[4] for g in got)} · 다른 까닭으로 거부 {[(g[0], g[2]) for g in got if g[1] == '거부' and not g[4]]}")
    why = {}
    for name, what, text, *_ in got:
        if what == "보류":
            why.setdefault(text, []).append(name)
    for text, names in sorted(why.items(), key=lambda v: -len(v[1])):
        print(f"   보류 {len(names)} — {text}: {' · '.join(names)}")


# ---------------------------------------------------------------- 두 창의 반례
LATE = ('t += 0.00009 + 0.00011 * wobble(wave, tid, 1)', 't += cause.get("gap", {}).get(tid, 0.0) + 0.00009 + 0.00011 * wobble(wave, tid, 1)')
QUIET = 'GRACE * sum(v == INF for v in ends.values()) + 0.0005'
STOPPED = '+ KILL_WAIT * left + 0.001'
NONE_YET = lambda setup, slow: lambda s: {"setup": setup, "rss": lambda k, now: (None, 0.0003, None) if k == 0 else None,  # noqa: E731
                                          "disk": lambda k, now: (L.AS_IT_IS, slow, None) if k == 0 else None}


@functools.lru_cache(None)
def made(*edits):
    return H.maker(*edits)


def held(gap, late, stop, w=2, begin=9.0):
    """작업자 하나가 앞의 작업을 끝내고 gap 초 쉰 뒤 보낸 시작 통지가 late 초 갇혀 있는 사이에, 메모리로 멈춘다."""
    m = made(LATE)

    def scene(s):
        tid = next(x["task_id"] for x in s.tasks if x["worker"] == w and s.begins[x["task_id"]] >= begin)
        return {"gap": {tid: gap}, "late": {tid: late}, "rss": m.after(s.begins[tid] + stop, (m.LIMITS["rss"] + 4096, 0.00031, None))}
    return m.folder(m.ALL_RHO, happens={0: scene}, wall=functools.partial(m.pace, c=0.0006))


def less(d):
    """그 wave 의 한가운데에서 행과 무관하게 d 바이트가 더 (음수면 덜) 적힌다."""
    return lambda s: {"others": ((s.t0 + (s.at - s.t0) * 0.5, d, True),)}


def one_row(change, unit="J_V|A0|0", run=5):
    def tweak(r):
        if r["unit"] == unit and r["run_id"] == run:
            change(r)
    return tweak


def other_text(r):
    r.update(warnings=sorted([*r["warnings"], "RuntimeWarning: overflow encountered in exp"]), warnings_n_distinct=4)


def label_failed(r):
    e = J.SHAPE["error"]["error"]
    r.update(n_out_PE="미확인", n_out_NE="미확인", label_error=dict(J.clone(e), stage="label", traceback=[*J.came_by("label", 1), *e["traceback"][1:]]))


def only_the_second_time(r):
    J.at_point(r, [0.6000000000000001, *r["x"][1:]])
    J.not_reevaluated(r)


def slow_precheck():
    """launcher 의 사전 대조가 320 s 걸렸다 — launcher 는 멈추지 않고 자식의 대기 한도만 그만큼 줄인다 (reil_c4a_launch.py 의 `timeout = max(0.0, t_l0 + child_wait_s - clock())`)."""
    rec = H.NORMAL["complete"]()
    rec["META"]["child"]["timeout_s"] = J.TIMES["child_wait"] - 320.0
    return rec


def counted_twice(s):
    """마지막 작업이 20 s 를 도는 조용한 사이의 디스크 표본 하나에서, 바깥 실행기의 감시 파일 (301 B) 이 임시 이름과 제 이름으로 두 번 세어진다 (reil_c4a_20261208/00_outer.py 의 publish)."""
    tid = s.tasks[-1]["task_id"]
    begin = s.t0 + s.begins[tid]
    return {"until": {tid: begin + 20.0}, "others": ((begin + 6.0, 301, False), (begin + 11.5, -301, False))}


def silent_watch(setup, slow):
    """감시를 준비하는 데 setup 초, 첫 메모리 표본에는 값이 없고 이어진 디스크 표본이 slow 초."""
    audit, J.audit = J.audit, lambda rec: []
    try:
        return J.folder(J.ALL_RHO, happens={0: NONE_YET(setup, slow)})
    finally:
        J.audit = audit


def from_2026_12_08(units=("J_V|A0|1", "J_D|A0|1", "J_V|A0|2", "J_D|A0|2")):
    """ρ 의 분모를 정하는 네 unit 에, 2026-12-08 (반경 1.0) 의 결과를 점마다 한 행씩 옮긴 기록."""
    keep = ("x", "fun", "value", "status", "message", "termination", "nfev", "nit", "n_eval", "n_nonfinite", "residuals", "feasibility_class", "active", "witness", "n_out_PE", "n_out_NE", *J.WARN)
    real = {}
    for u in units:
        one = {}
        for r in J.REAL["STORE_A"]["phase_a"][u]:
            if r["x"] is not None:
                one.setdefault(repr(r["x"]), r)
        real[u] = {r["run_id"]: r for r in one.values()}

    def tweak(r):
        if r["run_id"] in real.get(r["unit"], ()):
            r.update({k: J.clone(real[r["unit"]][r["run_id"]][k]) for k in keep})
    return J.folder(tweak=tweak)


FALSE_REFUSAL = {                                                      # ㉡ — 실행기가 낼 수 있다고 두 창이 적은 기록
    "[C]CN-B4 가 = [A]CN-B3 · 정리 마감 1.0 s 앞에 돌아옴": lambda: J.returned_after_an_uncalled_wave(1.0),
    "[C]CN-B4 가 = [A]CN-B3 · 정리 마감 0.1 s 앞에 돌아옴": lambda: J.returned_after_an_uncalled_wave(0.1),
    "[C]CN-B4 나 · 중지 없이 끝난 wave 를 거두는 데 20.15 s": lambda: made((QUIET, QUIET + " + 20.05")).NORMAL["complete"](),
    "[A]CN-IF3(1) · 멈춘 wave 를 거두는 데 26.1 s": lambda: made((STOPPED, STOPPED + " + 26.0")).NORMAL["memory_stop"](),
    "[C]CN-B5 · 0.3 s 쉬고 보낸 통지가 4.8 s 갇힌 채 멈춤": lambda: held(0.3, 4.9, 5.1),
    "[C]CN-B5 · 0.9 s 쉬고 보낸 통지가 4.8 s 갇힌 채 멈춤": lambda: held(0.9, 4.9, 5.7),
    "[A]CN-B1 · 행 하나가 1 B 덜 적음": lambda: J.folder(happens={1: less(-1)}),
    "[A]CN-B1 · 행 하나가 아무것도 적지 않음 (−1,849 B)": lambda: J.folder(happens={1: less(-1849)}),
    "[A]CN-B1 · 라벨이 실패한 행이 아무것도 적지 않음": lambda: J.folder(tweak=one_row(label_failed, "rho|A0|0", 3), happens={1: less(-1849)}),
    "[A]CN-B1 · 행과 무관한 글 1,025 B": lambda: J.folder(happens={1: less(1025)}),
    "[A]CN-B2 · 평가 하나가 경고 15 개": lambda: J.folder(tweak=one_row(lambda r: r.update(warnings_n_total=r["warnings_n_total"] - 1))),
    "[A]CN-B2 · 흔한 경고 하나가 다른 글로 바뀜": lambda: J.folder(tweak=one_row(other_text)),
    "[A]CN-IF1 · 끝자리가 갈리는 좌표에서 재평가만 오류": lambda: J.folder(tweak=one_row(only_the_second_time, "J_V|A0|1", 3)),
    "[A]CN-IF2 · 감시 준비 0.0379 s · 첫 표본의 값이 없음 · 디스크 5.05 s": lambda: silent_watch(0.037876, 5.05),
    "[C]CN-IF2 · 두 행씩 네 점에 모임 (2+2+2+2)": lambda: pairs((2, 2, 2, 2)),
}

# 요청서 §9 의 6 ⑩ ("우리가 고른 폭 때문에 드문 정상 실행이 거부될 수 있다") 과 20 ("이론으로만 있는 정상 실행의 거부") 에 우리가 적어 둔 것을 하나씩 지은 장면
BORN = ('t0 + 0.0063 + 0.0041 * w', 't0 + cause.get("born", {}).get(w, 0.0) + 0.0063 + 0.0041 * w')      # 작업자 하나가 늦게 뜸
STUCK = ('    while reason is None:\n        get(tick)\n',                                                      # 통지를 읽은 바로 뒤에 기계가 통째로 멎음 (한 번)
         '    while reason is None:\n        get(tick)\n        if state["now"] - t0 >= cause.get("asleep", (INF,))[0]:\n            state["now"], cause["asleep"] = state["now"] + cause["asleep"][1], (INF,)\n')
CLOSE_FIRST = ('        if broken:                                                     # 규칙 안의 예외 — 글로 바꾸어 멈춘다 (:836–845)\n',
               '        if broken:                                                     # 규칙 안의 예외 — 글로 바꾸어 멈춘다 (:836–845)\n            self._units(now)\n')
CHOKED = ('drained = not (cause.get("garbled") and cut_off) and', 'drained = not (cause.get("garbled") and cut_off or cause.get("choked")) and')


def task_at(s, share, w=2):
    """작업자 w 가 하는 작업 가운데 앞에서 share 만큼 간 것."""
    mine = [x["task_id"] for x in s.tasks if x["worker"] == w]
    return mine[int(len(mine) * share)]


def in_the_first(scene, *edits, **kw):
    """첫 wave (작은 표의 896 작업) 에서 그 일이 일어나고 끝까지 돈 실행."""
    return made(*edits).folder(happens={0: scene}, **kw)


def fell_at_the_exit(s):
    """마지막 말을 하고 0.01 s 뒤, 끝나는 길에 넘어진 작업자."""
    return {"died": {2: (s.run({})[0]["worker_end"]["2"]["t"] + 0.01, -11)}}


def longer_paths(more=7 * (1100 - 167)):
    """1,100 자의 경로에서 돌림 — 경고 덩어리 하나에 경로가 일곱 번 들어간다."""
    m = made()
    kept, m.LOOP.BLOCK = m.LOOP.BLOCK, m.LOOP.BLOCK + more
    try:
        return m.folder(first=m.LOOP.FIRST_SIZE + m.CELLS * more)
    finally:
        m.LOOP.BLOCK = kept


def took_longer(where, by):
    """끝난 뒤의 두 시각 — launcher 가 기다린 시간 (wait) 이나 기록을 다 쓴 때 (rows) 가 by 초 늦다."""
    if where == "rows":
        return made().folder(odd={"last_time": H.NORMAL["complete"]()["END_RECORD"]["deadlines"]["t_rec0"] + by})
    rec = H.NORMAL["complete"]()
    rec["META"]["child"]["wait_s"] = round(rec["META"]["child"]["wait_s"] + by, 3)
    return rec


def closed_then_broke():
    """규칙이 ρ 의 unit 을 닫은 그 바퀴에서 메모리가 모자람 — unit 은 닫힌 것으로 남고 tick 에는 예외만 적힌다 (reil_c4a_run.py:805 · :836–845)."""
    one = J.NORMAL["complete"]()["RULE_A"]["rules"][1]
    k = [v[0] for v in one["ticks"]].index(one["closed_at"][one["closed_units"][0]])
    return made(CLOSE_FIRST).folder({"rho|A0|1": J.PRE, "rho|A0|2": J.PRE}, 1, lambda s: {"rule": lambda i, now: ("error", "MemoryError", "") if i == k else None})


STATED = {                                                            # ㉡ — 이름 앞은 §9 의 번호
    "6 ⑩ 끝난 작업의 통지가 12 s 늦게 떠남": lambda: in_the_first(lambda s: {"late": {task_at(s, 0.9999): 12.0}}),
    "6 ⑩ 작업자 하나를 띄우는 데 6 s": lambda: in_the_first(lambda s: {"born": {2: 6.0}}, BORN),
    "6 ⑩ 작업과 작업 사이에서 작업자만 3 s 멎음": lambda: in_the_first(lambda s: {"gap": {task_at(s, 0.4): 3.0}}, LATE),
    "6 ⑩ 8 s 멎었다 깨어난 바퀴에 측정 마감이 지나 있음": lambda: made(STUCK).halt(lambda s: {"asleep": (J.SHORT - 3.0, 8.0)}, rest=J.SHORT),
    "6 ⑩ 8 s 멎었다 깨어난 바퀴에 구조 오류가 와 있음": lambda: made(STUCK).halt(lambda s: {"asleep": (s.at - s.t0, 8.0)}, partials={J.PT: 2}),
    "6 ⑩ 8 s 멎었다 깨어난 바퀴에 작업자가 죽어 있음": lambda: made(STUCK).halt(lambda s: {"died": {1: (s.at, -9)}, "asleep": (s.at - s.t0, 8.0)}),
    "6 ⑩ 마지막 말을 한 작업자가 끝나는 길에 넘어짐": lambda: in_the_first(fell_at_the_exit),
    "6 ⑩ 끝 기록을 쓴 뒤 프로세스가 끝나는 데 70 s 더": lambda: took_longer("wait", 70.0),
    "6 ⑩ launcher 의 사전 대조가 320 s": slow_precheck,
    "6 ⑩ 마지막 wave 가 돌아온 뒤 기록에 70 s": lambda: took_longer("rows", 70.0),
    "6 ⑩ 증거 폴더에 모르는 파일 5,000 B": lambda: in_the_first(lambda s: {"others": ((s.t0 + (s.at - s.t0) * 0.5, 5000, False),)}),
    "6 ⑩ 경로가 1,100 자인 곳에서 돌림": longer_paths,
    "20 통지가 밀려 있는데 감시가 1.1 s 멎음": lambda: in_the_first(lambda s: dict(J.piled_up(s), asleep=(17.0, 1.1)), STUCK, wall=J.hasty),
    "20 첫 평가를 세기 바로 앞에서 메모리 오류": lambda: J.halt(partials={J.PT: 0}, error=dict(J.STOP_ERROR, traceback=J.came_by("optimize", 1))),
    "20 감시 파일이 두 번 세어진 표본 하나": lambda: J.folder(happens={1: counted_twice}),
    "20 규칙이 unit 을 닫은 바퀴에서 메모리 오류": closed_then_broke,
    "20 작업자가 모두 끝난 뒤 큐를 비우다 메모리 오류": lambda: made(CHOKED).folder(happens={3: lambda s: {"choked": True}}),
}
BIG = {f"[A]CN-B1 · 전체 크기의 {k + 1} 번째 wave 에서 {d:+,} B": (lambda k=k, d=d: J.folder(units=J.UNITS, happens={k: less(d)})) for k in (1, 5) for d in (-1, -1849, 1025)}
FALSE_RECORD = {                                                       # ㉠ — 참이 아닌데 커밋된 모형이 받는 기록
    "[C]CN-B1 · 900.017 s 에 끝난 unit 을 899.0 s 로 (모든 사본에서)": lambda: J.ended_sooner(1.0),
    "[C]CN-B1 · 같은 것을 899.5 s 로": lambda: J.ended_sooner(0.5),
    "[C]CN-B3 가 · 반경 1.0 의 결과 236 행을 섞음": from_2026_12_08,
    "[C]CN-B3 나 · 값을 정하지 않는 성분 하나 (작업 903 의 J_V 1.0 → 0.9)": lambda: H.changed(H.NORMAL["complete"](), 903, lambda r: r["components"].__setitem__("J_V", 0.9)),
}
BIG_STATED = {"20 끝자리가 갈리는 좌표에서 다시 계산한 값이 1e-7 (비) 다름 (작업 3539)": lambda: H.changed(H.FULL["full_20261208"](), 3539, lambda r: r.update(value=r["value"] * (1 + 1e-7)))}
BIG_FALSE = {"[C]CN-B2 · 작업 3539 의 value 만 5e-10 (비) 바꿈": lambda: H.changed(H.FULL["full_20261208"](), 3539, lambda r: r.update(value=0.05122353911786843))}


def pairs(sizes, unit="J_V|A0|1", start=20):
    """시작점이 다른 행들이 sizes 의 수만큼씩 서로 다른 점에 모여 비트까지 같은 결과로 끝난다."""
    where, at = {}, start
    for k, n in enumerate(sizes):
        where.update(dict.fromkeys(range(at, at + n), k))
        at += n

    def tweak(r):
        if r["unit"] == unit and r["run_id"] in where:
            k = where[r["run_id"]]
            J.at_point(r, [J.SHAPE["one"]["x"][0] + 1e-6 * (start + k), *r["x"][1:]])
            r.update(fun=1.0 + (start + k) / 1000, value=1.0 + (start + k) / 1000)
    return J.folder(tweak=tweak)


GROUPS = (("㉡ 실행기가 낼 수 있다고 한 기록", FALSE_REFUSAL), ("㉡ 전체 크기", BIG), ("㉡ 우리가 요청서 §9 의 6 ⑩ 과 20 에 적어 둔 드문 실행", STATED), ("㉡ 그 가운데 전체 크기", BIG_STATED), ("㉠ 참이 아닌 기록", FALSE_RECORD), ("㉠ 전체 크기", BIG_FALSE))


def counterexample(key):
    group, name = key
    big = any(GROUPS[group][1] is d for d in (BIG, BIG_STATED, BIG_FALSE))
    rec, pin = GROUPS[group][1][name](), J.PIN if big else J.PIN_SMALL
    return group, name, rec["RUN_A"]["validity"]["valid"], H.first(J.judge(rec, pin)), H.decide(rec, pin)


def counterexamples():
    got = pool(counterexample, [(k, n) for k, (_, d) in enumerate(GROUPS) for n in d], 1)
    print("3. 두 창의 반례 — 커밋된 모형의 답 → 셋으로 나눈 판정의 답")
    for k, (title, _) in enumerate(GROUPS):
        print(f"   {title}")
        for _, name, valid, now, (what, why) in (g for g in got if g[0] == k):
            print(f"     {name} (실행 유효 {valid}): {now} → {what}" + (f" ({why})" if why and why != now else ""))


# ---------------------------------------------------------------- 요청서가 스스로 적은 자리 — 폭 안의 거짓 (§4-10 의 끝 4) · 마지막 wave 가 돌아온 때를 앞당긴 거짓 일곱
def stated(job):
    kind, k = job
    if kind == "폭":
        what, base, measure, tell_it, inside, outside, _ = J.WITHIN[k]
        lie, far = tell_it(inside), tell_it(outside)
        more = len(lie["RUN_A"]["handoff"]["units"]) - len(H.NORMAL[base]()["RUN_A"]["handoff"]["units"])
        return kind, f"{base} — {what} ({measure(lie):.3f} · 인계 +{more})", H.first(J.judge(lie)), H.decide(lie), H.decide(far)
    late = H.NORMAL["invalid_returned_too_late"]()
    by = (0.5, 60.0, 600.0, 6000.0, 26000.0, (gap := late["END_RECORD"]["deadlines"]["D_clean"] - late["SUPERVISOR_A"][-1]["t_return"]) - 60.0, gap - 0.5)[k]
    rec = J.returned_sooner(by)
    return kind, f"마감의 {by:.1f} s 앞", H.first(J.judge(rec)), H.decide(rec), None


def limits():
    got = pool(stated, [*(("폭", k) for k in range(len(J.WITHIN))), *(("앞당김", k) for k in range(7))], 1)
    print("4. 요청서가 스스로 적은 자리 — 커밋된 모형의 답 → 셋으로 나눈 판정의 답")
    for kind, name, now, (what, why), far in got:
        print(f"   {name}: {now} → {what}" + (f" ({why})" if why and why != now else "") + (f" · 폭을 넘긴 같은 거짓은 {far[0]} ({far[1]})" if far else ""))


# ---------------------------------------------------------------- 무작위 정상 실행
def runs(seed):
    R = sys.modules.get("random_runs_v5") or H.load("random_runs_v5")
    g = random.Random(seed)
    R.LOOP.SALT = 7919 * seed + 1
    R.J.CALM.clear()
    kw, _ = R.normal(g)
    rec = R.finish(R.built(kw), kw, g)
    what, why = H.decide(rec)
    stop = next((ln["global_stop"] for ln in reversed(rec["SUPERVISOR_A"]) if ln.get("global_stop")), "") or ""
    return what, why, H.ok(J.judge(rec)), re.sub(r"[0-9][0-9.,]*", "·", stop.split(" — ")[0])[:60] if what != "받음" else ""


def random_normals(n=240):
    H.load("random_runs_v5")
    got = pool(runs, range(n), 4)
    print(f"5. 무작위 정상 실행 {n} (random_runs_v5.py 의 앞 {n}): 커밋된 모형 — 받음 {sum(g[2] for g in got)} | 셋으로 나눈 판정 — " + " · ".join(f"{k} {v}" for k, v in Counter(g[0] for g in got).most_common()))
    for (why, stop), k in Counter((g[1], g[3]) for g in got if g[0] != "받음").most_common():
        print(f"   보류 {k} — {why} · 그 실행이 멈춘 까닭: {stop}")
    print("   (무작위 실행의 한 갈래는 unit 이 900 s 가까이 도는 장면을 일부러 짓는다 — 보류의 비율은 실제 실행의 비율이 아니다)")


# ---------------------------------------------------------------- 보류의 조건이 2026-12-08 의 기록에서 몇 번 걸리는가
def real():
    pa, lines = J.REAL["STORE_A"]["phase_a"], J.REAL_LINES
    wave = {t: ln for ln in lines for t in range(ln["task_ids"][0], ln["task_ids"][1] + 1)}
    rows = [r for rs in pa.values() for r in rs]
    back = [r for r in rows if r["termination"] != "solver_error"]
    span = sorted(((max(r["t_end"] for r in rs) - wave[rs[0]["task_id"]]["t0"] - min(r["t_start_rel"] for r in rs), u) for u, rs in pa.items()), reverse=True)
    print(f"6. 2026-12-08 의 기록 — unit {len(span)} · 첫 시작에서 마지막 끝까지 가장 긴 것 {span[0][0]:.1f} s ({span[0][1]}) · {900 - H.NEAR:.0f} – 900 s 에서 끝난 것 {sum(900 - H.NEAR < v <= 900 for v, _ in span)} · 900 s 를 넘긴 것 {sum(v > 900 for v, _ in span)}")
    on = [r for r in back if H.edge(r)]
    print(f"   돌아온 행 {len(back):,} · 끝자리가 갈리는 좌표에 놓인 행 {len(on)} · 두 수 (fun · value) 가 다른 행 {sum(not J.eq(r['fun'], r['value']) for r in back)} · 재평가 오류 {sum(r.get('reeval_error') is not None for r in rows)} · 라벨 오류 {sum('label_error' in r for r in rows)}")
    print(f"   평가 한 번에 경고가 열여섯이 아닌 행 {sum(r['warnings_n_total'] != 16 * r['n_eval'] for r in rows)} · 프로세서 시간이 걸린 시간보다 1 s 넘게 긴 행 {sum(r['cpu'] > r['t_end'] - r['t_start'] + 1 for r in rows)}")
    print(f"   그 행과 감시 줄로 지은 전체 크기의 기록 (full_20261208): {H.decide(H.FULL['full_20261208'](), J.PIN)[0]}")


SECTIONS = {"정상": normals, "거부": refusals, "반례": counterexamples, "자리": limits, "무작위": random_normals, "자료": real}
if __name__ == "__main__":
    for name in sys.argv[1:] or SECTIONS:
        began = time.time()
        SECTIONS[name]()
        print(f"   ({name} · {time.time() - began:.0f} s)", file=sys.stderr, flush=True)
