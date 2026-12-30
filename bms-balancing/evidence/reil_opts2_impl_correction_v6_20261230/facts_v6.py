"""2b 구현 요청서 v6 의 계산 근거 5 — 사실 표. 구현이 아니다 (judge_model_v6.py 의 모형으로 센다).

시작점 · 옵션 · 인계를 정하는 사실마다 적힌 곳을 모두 찾고, 그 가운데 일부만 바꾼 기록이 하나도 '받음' 이 되지 않는지 (거부이거나 보류인지) 본다. 글자까지 같은 값이 여러 곳에 적힌 것은
copies_v6.py 가 기계로 뽑아 따로 본다. 여기는 한 사실이 곳마다 다른 꼴로 (행의 상태 · 셈 · 까닭의 글 · 인계 목록 …) 적힌 것이다.
  가. 갈리는 사실 — 그 사실 하나만 다른, 둘 다 앞뒤가 맞는 두 기록 A · B 를 만든다 (둘 다 감시 루프의 모사가 만든 실행이다). 두 기록이 다른 칸이 곧 그 사실이 적힌 곳이다.
      자리를 A → B · B → A 로 하나씩, 여럿씩 바꾼다. 모두 바꾸면 B 가 되므로 받는다 — 이 기록만으로는 알 수 없는 것이다.
  나. 고정한 사실 — 맞는 값이 하나뿐이다. 그 값이 적힌 자리를 하나씩, 여럿씩, 그리고 모두 함께 바꾼다. 모두 바꿔도 받지 않아야 한다.
  다. 목록이 빠짐없는가 — 칸 표 (FIELD_TABLE_v6.json) 에서 한 칸만 바꿔도 받지 않는 칸은 모두 위의 어느 사실이나 사본 표 (COPIES_v6.json) 에 들어야 한다.
  라. 한 사실로 적은 자리들 가운데 따로 바뀔 수 있는 조각이 있는가 — 가 · 나 의 '여럿씩' 은 묶음과 뽑기라 조각을 놓칠 수 있다. 깨진 확인을 따라가며 찾고, 다른 줄의 자리와 겹치는 것만도 바꿔 본다
      (한 줄에 다른 사실이 통째로 들어 있으면 거기서 드러난다). 따로 돌린다.
      산출의 크기를 적은 칸만 바뀐 것은 조각으로 세지 않고 따로 적는다 — 그 폴더에 실행 전부터 있던 것이 얼마였는지는 기록에 없다.
  마. 맞춘 칸에 그 사실의 자국이 남는가 — 가 의 두 기록은 그 사실이 아닌 관측을 같은 값으로 맞춘 것이라, 맞춘 칸이 사실은 그 사실을 말하는 칸이면 가 에서 보이지 않는다. 맞추기 전의 두 기록에서
      이야기는 한쪽 것으로 적고 맞추는 칸에만 다른 쪽에서 본 값을 남긴다 — 이름 하나씩 · 끝난 뒤의 시각을 모두 · 그 짝에서만 맞춘 칸을 모두 · 맞추는 칸을 모두, 두 방향으로. 받은 칸은 이름마다
      까닭 (WHY) 이 있어야 한다.

usage (저장소 뿌리에서): python3 -I -B …/facts_v6.py [--write] [가 | 나 | 다 | 마] · python3 -I -B …/facts_v6.py --pieces (라)"""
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


J = sys.modules.get("judge_model_v6") or load("judge_model_v6")
FT = sys.modules.get("field_table_v6") or load("field_table_v6")
TABLE = HERE / "FACTS_v6.json"
COPIES = HERE / "COPIES_v6.json"
GONE = object()
ALL_SUBSETS, SAMPLES, EACH = 6, 24, 4                                   # 묶음이 이만큼까지면 부분집합 전부 · 뽑는 수 · 이름 하나에 칸이 이보다 많으면 골라서 본다
WHOLE = ("ticks", "rss", "disk")                                       # 한 칸으로 보는 목록 — 실행이 조금만 달라도 길이와 값이 함께 달라지는 tick 과 표본


# ================================================================ 1. 두 기록의 다른 칸
def diff(a, b, path=()):
    """→ [(경로, A 의 값, B 의 값)]. 길이가 다른 목록과 tick · 표본의 목록은 그 목록 전체가 한 칸이다."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in list(a) + [k for k in b if k not in a]:
            out += diff(a.get(k, GONE), b.get(k, GONE), path + (k,))
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and path[-1] not in WHOLE:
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


# 그대로 두어도 보류인 바탕 기록이 있는 사실 → (첫 기록에서 걸리는 확인, 둘째 기록에서 걸리는 확인). 그 확인은 빼고 센다 (그것만 걸린 기록은 '받음' 으로 본다).
# 정말 그 기록에서 그것이 걸리는지는 `main` 이 본다
UNDER_900, IN_A_STOP = ("start_match", 4, "unit_verdict", "900 s 바로 아래"), ("start_match", 9, "rule_record", J.IN_A_STOP)
ITSELF = {"중지의 까닭 — 끝난 통지를 늦게 받은 unit 의 900 s 초과 (진행 중)인가, 같은 바퀴의 메모리 상한인가": ({UNDER_900, IN_A_STOP},) * 2,
          "중지의 까닭 — 다 끝난 unit 의 900 s 미확인 (완료 관측 지연)인가, 같은 바퀴의 메모리 상한인가": ({UNDER_900, IN_A_STOP},) * 2,
          "중지의 까닭 — 다 끝난 unit 의 900 s 초과 (완료 하한)인가, 같은 바퀴의 메모리 상한인가": ({IN_A_STOP},) * 2,      # 한도를 넘긴 unit 은 넘기지 않지만, 그 wave 의 나머지 unit 이 인계 목록에 있다
          "unit 이 다 끝났는가 (마지막 작업 하나)": (set(), {IN_A_STOP}),      # 멈춘 바로 뒤에 다 끝난 unit 도 멈춘 wave 의 것이다
          "완료 행의 값이 유한한가": (set(), {("start_match", 6, "row_result", "값이 없던 행")})}      # 유한하지 않은 쪽은 값을 한 번도 얻지 못한 행이다 — 한 번이라도 얻었으면 유한하지 않던 평가의 수가 이 사실을 말하지 못한다


def itself(name):
    return frozenset().union(*ITSELF.get(name, ()))


def judged(rec, pin, itself=frozenset()):
    got = FT.caught(J.judge(rec, pin))
    if itself:
        got = {k: (answer, tuple(at for at in some if answer == "거부" or (k, *at) not in itself)) for k, (answer, some) in got.items()}
        got = {k: v for k, v in got.items() if v[1]}
    return FT.text(got)


# ================================================================ 2. 갈리는 사실 — (이름, A, B). 두 기록은 그 사실만 다르다
PAIRS = []
CLOCKS = ("t0_utc", "start_utc", "end_utc", "utc")
OUTSIDE = ("wait_s", "child_maxrss_kib")
AFTERWARDS = ("t_return", "t_rec0", "final_snapshot")
PREPARED = ("prepare_elapsed_s",)
END_SIZE = ("stderr_bytes_at_end", "stderr_bytes")                      # 실행기가 끝에서 잰 stderr 의 크기 · 판정기가 잰 그 파일의 크기 (`mat`)
ROUNDS = ("ticks", "n_calls", "rss", "rss_samples")                    # 감시가 몇 바퀴를 돌았는가 — 멈춘 까닭과 따로 정해지는 사실이다 (따로 한 줄을 둔다)
STOPPED_AT = ("t_stop", "elapsed_s")                                   # 멈춘 시각과 거기서 나온 중단 행의 지난 시간 — 멈춘 까닭과 따로 정해지는 사실이다 (따로 한 줄을 둔다)
CLUES = ("origin", "message", "traceback")
# 맞춘 칸에 다른 쪽의 값이 남아도 받는 까닭 — 이름마다 하나 (마 가 이 목록 밖의 이름을 받으면 멈춘다)
WHY = {
    **dict.fromkeys(CLOCKS, "벽시계의 글 — 실행 도중에 맞춰질 수 있는 다른 시계라 이 기록의 시각과 견주지 않는다"),
    **dict.fromkeys(AFTERWARDS, "할 일이 끝난 뒤에 적는 시각 — 더 늦을 수 있어 폭 안에서만 견준다"),
    "prepare_elapsed_s": "준비에 걸린 시간 — 측정을 시작한 시각과 1 s 안에서만 견준다",
    "wait_s": "launcher 가 밖에서 잰 시간 — 자식을 띄우고 끝내는 데 드는 폭 안에서만 견준다",
    "child_maxrss_kib": "launcher 가 밖에서 잰 메모리 — 표본 사이에 더 컸을 수 있다",
    **dict.fromkeys(END_SIZE, "끝에서 잰 stderr 의 크기 — 덩어리의 크기를 몇 바이트 안에서만 알아 행 하나의 차이는 말하지 못한다 (그 차이는 wave 안의 표본과 뒤에 다시 잰 크기가 말한다). 실제 파일의 크기는 그 값과 맞아야 한다"),
    **dict.fromkeys(ROUNDS, "감시가 언제 몇 바퀴를 돌았는가 — 그 사실과 따로 정해진다"),
    "disk": "같은 바퀴의 표본을 언제 쟀는가 — 그 사실과 따로 정해진다",
    "closed_at": "끝 통지를 읽은 tick 의 시각 — 끝난 시각과 따로 한 줄을 둔다",
    **dict.fromkeys(("t_end", "wall", "last_end_rel", "span_s"), "마지막 작업이 끝난 시각과 걸린 시간 — 그 통지를 읽은 때와 따로 한 줄을 둔다"),
    "t_stop": "멈춘 시각 — 마지막 표본 뒤라는 것과 폭만 정해진다. 중단 행의 지난 시간과 함께 움직이고, 따로 한 줄을 둔다",
    "elapsed_s": "중단 행의 지난 시간 — 멈춘 시각에서 시작한 시각을 뺀 것이라 그것과 함께 움직인다. 따로 한 줄을 둔다",
    "worker_end": "작업자가 끝난 시각 — 마지막 작업보다 뒤라는 것과 폭만 정해진다. 멈춘 뒤에 끝난 작업자의 통지는 있기도 없기도 하다",
    "worker_deadline": "작업자가 마감을 보았다는 통지 — 멈춘 뒤의 통지는 있기도 없기도 하다",
    "cpu": "프로세스 시간 — 걸린 시간보다 길 수 없다는 것만 정해진다",
    "exitcodes": "종료 코드는 멈추거나 남은 수를 센 뒤에 읽는다 — 그 사이에 끝나거나 죽을 수 있다",
    "structural": "멈춘 뒤에 비운 통지에도 작업자의 예외가 있을 수 있다. 오류가 난 때는 멈추기 앞일 수도 바로 뒤일 수도 있다",
    "run_files": "launcher 의 파일 목록은 나중에 센 것이다 — 그 사이에 없어졌을 수 있다",
    **dict.fromkeys(CLUES, "오류가 지나온 자리에 목적함수가 있으면 평가한 것이지만, 없다고 평가하지 않은 것은 아니다"),
}


def pair(name, a, b, same=(), back=(), own=()):
    """두 실행이 다르면 그 사실이 아닌 관측도 함께 달라진다. 그런 칸은 두 기록에 같은 값을 써서 (맞춘 뒤에도 둘 다 앞뒤가 맞는지는 아래에서 본다) 두 기록이 그 사실만 다르게 한다.
    늘 맞추는 것: 벽시계 (B 의 것) · 할 일이 끝난 뒤의 시각 (늦은 쪽) · 준비에 걸린 시간 (짧은 쪽) · launcher 가 밖에서 잰 것 (큰 쪽). own = 그 가운데 그 사실 자체라서 맞추지 않는 이름.
    짝마다 따로: same = B 의 값을 A 에도 쓰는 이름 · back = A 의 값을 B 에도 쓰는 이름."""
    PAIRS.append((name, a, b, {**dict.fromkeys(CLOCKS, "B"), **dict.fromkeys(AFTERWARDS, "늦은 쪽"), **dict.fromkeys(PREPARED, "짧은 쪽"), **dict.fromkeys(OUTSIDE, "큰 쪽"), **dict.fromkeys(same, "B"), **dict.fromkeys(back, "A"),
                              **dict.fromkeys(own)}))


def evened(rule, x, y):
    """그 칸에 두 기록이 함께 쓸 값."""
    return {"A": x, "B": y}[rule] if rule in "AB" else min(x, y) if rule == "짧은 쪽" else max(x, y)


def far_apart(name, x, y, recs, rules):
    """맞추는 이름이어도 그 사실을 말하는 칸인가 — 돌아온 시각이 끝내지 못한 작업자 하나를 기다리는 시간보다 더 다르다 (멈춘 때가 크게 다른 두 실행이다). launcher 가 기다린 시간은 한쪽만 시간을 넘겼거나,
    실행이 끝난 때가 그 사실이고 폭보다 더 다르다."""
    if name == "t_return":
        return abs(x - y) >= J.LOOP.GRACE
    (a, b) = (r["META"]["child"] for r in recs)
    return name == "wait_s" and (a["timed_out"] is not b["timed_out"] or rules["final_snapshot"] is None and abs(a["wait_s"] - b["wait_s"]) >= J.LEFT_OVER_S - 10.0)


RHO2 = 1200                                                            # 마지막 ρ wave 의 한 작업
OVER = (J.LIMITS["rss"] + 4096, 0.00031, None)                         # 상한을 넘은 메모리 표본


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


def lower_part(r):
    """작은 쪽 성분이 더 작았다 — 값은 큰 쪽이 정하므로 그대로다."""
    c = r["components"]
    k = "J_V" if c["J_V"] < c["J_D"] / 2.0 else "J_D"
    c[k] -= 0.25


def where(rec, test, only_files=J.PARTS):
    """기록에서 조건에 맞는 끝 칸들 → [(경로, 값)]."""
    out = []

    def go(o, path):
        for k, v in o.items() if isinstance(o, dict) else enumerate(o):
            go(v, path + (k,)) if isinstance(v, (dict, list)) else out.append((path + (k,), v)) if test(v) else None
    for f in only_files:
        go(rec[f], (f,))
    return out


# ---------------------------------------------------------------- 멈춘 까닭 — 두 실행이 끝만 다르게, 마감의 바로 앞 (또는 같은 바퀴) 에 놓는다. 까닭이 다르면 멈춘 시각도 조금 다르다: 한쪽의 시각이 두 까닭에 다 맞으면 그것으로 맞춘다
def at_the_end(cause, key="rss", back=1, early=0.00001):
    """마감에 멈출 실행에서 그 표본을 재던 (끝에서 back 째) 때에 일어난 일."""
    def f(s):
        s.at = s.t0 + s.run({})[0]["samples"][key][-back]["t_before"] - early
        return cause(s)
    return f


def cause(name, stop, same=STOPPED_AT, back=(), **both):
    """중지의 까닭 하나와 측정 마감. both = 두 실행에 다 있는 것."""
    pair(f"중지의 까닭 — {name}인가, 마감인가", lambda: J.halt(stop, rest=J.SHORT, **both), lambda: J.halt(rest=J.SHORT, afterwards=True, **both), same, back)


def beaten(happens):
    """그 일이 있었지만 같은 바퀴의 메모리 표본이 먼저 멈췄다 — 표본은 규칙보다 앞이다 (reil_c4_monitor.py:300–318)."""
    def f(s):
        c = dict(happens(s))
        return dict(c, rss=J.after(s.run(c)[0]["samples"]["rss"][-1]["t_before"] - 0.00001, OVER))
    return f


def rival(name, a, b, same=STOPPED_AT, **even):
    pair(f"중지의 까닭 — {name}인가, 같은 바퀴의 메모리 상한인가", a, b, same, **even)


def sample(key, value, first=False):
    """메모리 · 디스크 표본 하나가 이렇다 — 값 · 걸린 시간 · 오류."""
    return lambda s: {key: (lambda k, now: value if k == 0 else None) if first else J.after(s.at - s.t0, value)}


def edge_during(key):
    """그 표본을 재는 사이에 마감이 지났다 — 표본 바로 뒤에 다시 보아 멈춘다 (reil_c4_monitor.py:312 · :332)."""
    def f(s):
        at, plain = s.at - s.t0, {"rss": 880000000, "disk": J.LOOP.AS_IT_IS}[key]
        return {key: lambda k, now: (plain, s.left - now + 0.0001, None) if now >= at else None}
    return f


def with_(happens, **more):
    return lambda s: dict(happens(s), **more)


def ends_later(dt):
    """마지막 작업이 dt 만큼 늦게 끝난다."""
    def f(s):
        done, tid = s.run({})[3], s.tasks[-1]["task_id"]
        return {"until": {tid: done[tid]["t_end"] + dt}}
    return f


cause("메모리 상한", at_the_end(J.memory))
cause("디스크 한도 (실행 무효)", at_the_end(J.disk, "disk"), back=ROUNDS)
cause("메모리 표본의 예외", at_the_end(J.failed_sample))
cause("메모리의 첫 표본 지연", sample("rss", (880000000, 5.3172, None), first=True), ())       # 처음에 멈춘 실행이라 시각도 그 까닭의 것이다
cause("메모리의 늦은 성공 표본", at_the_end(J.late_sample), (), STOPPED_AT)
cause("디스크 표본을 재는 동안의 메모리 공백", at_the_end(J.slow_disk, "disk", 2))
cause("디스크 표본의 예외", at_the_end(sample("disk", (None, 0.00071, "OSError: 합성")), "disk"), back=ROUNDS)
cause("디스크의 첫 표본 지연", sample("disk", (J.LOOP.AS_IT_IS, 15.3172, None), first=True), ())
cause("디스크의 늦은 성공 표본", at_the_end(sample("disk", (J.LOOP.AS_IT_IS, 15.3172, None)), "disk"), (), ROUNDS)      # 표본 하나가 15 s 걸려, 멈춘 시각도 그 까닭의 것이다
cause("작업의 구조 오류", at_the_end(J.nothing_else), back=("structural",), partials={J.PT: 3})      # 오류는 두 실행에 다 있다 — 마감에 멈춘 실행은 멈춘 뒤에 비운 통지에서 읽는다
cause("작업자 자체의 예외", at_the_end(J.worker_broke, early=0.4), back=("structural", *ROUNDS))   # 마감에 멈춘 뒤에 비운 통지에도 작업자의 예외가 있을 수 있다
cause("작업자의 비정상 종료", at_the_end(J.worker_died, early=0.4), back=("exitcodes", *ROUNDS))    # 종료 코드는 멈춘 뒤에 읽는다 — 마감에 멈춘 뒤 죽은 작업자도 같은 코드를 남긴다
cause("비용 규칙 안의 예외 (실행 무효)", at_the_end(J.rule_error))
cause("비용 규칙이 던진 예외 (우리 구조 오류)", at_the_end(J.rule_raised), ("n_calls", "ticks", *STOPPED_AT))        # 부른 수를 올리는 줄에서 난 예외라 셈도 tick 도 늘지 않는다 (reil_c4a_run.py:833)
rival("비용 투영", lambda: J.folder(J.AFTER1, happens={2: J.slow_evaluations}), lambda: J.folder(J.AFTER1, happens={2: beaten(J.slow_evaluations)}))
rival("비용 표본의 형식 오류 (실행 무효)", lambda: J.read_back(J.folder(J.AFTER1, tweak=J.no_wall)), lambda: J.read_back(J.folder(J.AFTER1, tweak=J.no_wall, happens={2: beaten(J.nothing_else)})), (), back=STOPPED_AT)
rival("진행 중인 unit 의 900 s 초과", J.halt, lambda: J.halt(beaten(J.nothing_else)))
rival("다 끝난 unit 의 900 s 초과 (완료 하한)", lambda: J.folder(J.ALL_RHO, happens={0: J.just_over}), lambda: J.folder(J.ALL_RHO, happens={0: beaten(J.just_over)}), same=("t_stop",))      # 중단 행이 없으면 멈춘 시각은 마지막 표본 뒤라는 것만 정해진다
rival("끝난 통지를 늦게 받은 unit 의 900 s 초과 (진행 중)", lambda: J.folder(J.ALL_RHO, happens={0: J.seen_too_late}), lambda: J.folder(J.ALL_RHO, happens={0: beaten(J.seen_too_late)}), (), back=("t_stop",))
rival("다 끝난 unit 의 900 s 미확인 (완료 관측 지연)", *(lambda more=more: J.folder(J.ALL_RHO, happens={0: lambda s: J.whole_too_late(s, *more)}) for more in ((), OVER[:1])), (), back=("t_stop",))
for key, name in (("rss", "메모리"), ("disk", "디스크")):
    pair(f"마감을 {name} 표본 뒤에 보았는가, 한 바퀴의 처음에 보았는가", lambda key=key: J.halt(at_the_end(edge_during(key), key), rest=J.SHORT), lambda: J.halt(rest=J.SHORT),
         same=(key, *STOPPED_AT), back=ROUNDS if key == "disk" else ())     # 마감을 다시 본 시각은 표본의 끝보다 뒤지만 적히지 않는다 — 표본의 끝이 마감 앞이어도 맞다
pair("멈춘 시각 (중단 행의 지난 시간)", lambda: J.halt(J.memory), lambda: J.halt(sample("rss", OVER[:1] + (0.00071, None))), back=("rss",))
# ---------------------------------------------------------------- 작업과 unit 이 어디까지 갔는가
pair("마지막 wave 를 불렀는가", lambda: J.folder(uncalled=True), lambda: J.folder(rest=61.0082, happens={3: J.never_ready}))
pair("wave 를 하나라도 불렀는가", J.NORMAL["waves_zero"], J.folder, own=("t_rec0", "final_snapshot", "prepare_elapsed_s"))      # 준비가 마감 (900 s) 을 넘긴 실행이라 준비에 걸린 시간과 끝난 때도 그 사실이다
pair("부른 wave 가 시작했는가", lambda: J.folder(J.AFTER1, rest=61.0082, happens={2: J.never_ready}), lambda: J.halt(done_first=0, rest=61.0082), same=("t_stop",))
pair("작업의 시작 통지가 왔는가", lambda: J.halt(J.memory), lambda: J.halt(with_(J.memory, late={1032: 1e6})), same=ROUNDS)
# 멈춘 바로 뒤에 끝난 것 — 두 실행은 끝내라는 신호가 그 작업의 완료 앞에 닿았는가 뒤에 닿았는가만 다르다. 멈춘 뒤에 끝난 작업자의 통지는 있기도 없기도 하다
pair("작업이 끝났는가 (멈춘 바로 뒤)", lambda: J.halt(J.one_finishes_after(J.memory, wait=0.0002)), lambda: J.halt(J.one_finishes_after(J.memory)), back=("worker_end",))
pair("작업 넷이 마감 바로 뒤에 끝났는가", lambda: J.halt(rest=J.SHORT), lambda: J.halt(J.all_see_the_deadline, rest=J.SHORT), same=END_SIZE, back=("worker_deadline", "worker_end", "t_stop"))   # 끝난 뒤의 통지는 강제로 끝나기 앞이면 있고 뒤면 없다
pair("unit 이 다 끝났는가 (마지막 작업 하나)", *(lambda t=t: J.halt(J.one_finishes_after(J.memory, 3, t), done_first=(32, 32, 32, 31)) for t in (0.0002, 0.0009)), back=("worker_end",))
pair("마지막 wave 가 중지 없이 끝났는가 (작업 하나만 남은 채 멈췄는가)", lambda: J.folder(None, 3, J.memory, done_first=(32, 32, 32, 31), words={4: (J.LOOP.BLOCK, 0, J.LOOP.BLOCK)}), J.folder, back=("t_stop",))      # 멈출 때 하던 작업은 글을 이미 적었다 (적지 않은 실행도 있다 — 따로 정해지는 사실이다)
pair("unit 이 900 s 를 넘겼는가 (마지막 작업이 마감 앞에 끝났는가)", lambda: J.folder(rest=900.0231, wall=J.quick, happens={3: lambda s: J.last_task_ends(s, -0.0002)}),
     lambda: J.folder(rest=900.0231, wall=J.quick, happens={3: J.ends_with_the_deadline}), STOPPED_AT, back=("rss",))
pair("부분 기록을 돌려받았는가", lambda: J.halt(partials={1029: 3, 1030: 1}), lambda: J.halt(partials={1029: 3}))
# 첫 평가를 했는가 — 오류가 지나온 자리와 경고는 한쪽으로만 말한다 (`fun` 이 있으면 불린 것이지만, 없다고 안 불린 것은 아니다). 그 한쪽은 거부 경우 셋이 따로 본다
pair("부분 기록이 첫 평가를 했는가", J.NORMAL["first_notice_failed"], lambda: J.halt(partials={J.PT: 0}), ("traceback",))
# ---------------------------------------------------------------- 완료 행 하나
pair("완료 행이 첫 평가를 했는가", lambda: J.folder(tweak=one(140, lambda r: J.solver_error(r, 6))), lambda: J.folder(tweak=one(140, lambda r: J.solver_error(r, 0))), CLUES)
pair("완료 행이 오류로 끝났는가", J.folder, lambda: J.folder(tweak=one(RHO2, lambda r: J.solver_error(r, r["n_eval"]))), ("worker_end", "t_stop"), back=END_SIZE)   # 오류로 끝난 작업은 통지가 하나 적어 뒤의 시각이 조금씩 달라진다 — 그래서 마지막 wave 의 행이다 (앞의 것이면 그 뒤 wave 의 시작 시각까지 달라진다)
pair("완료 행이 수렴했는가, 평가 수를 다 썼는가", lambda: J.folder(tweak=one(12, lambda r: r.update(J.heard(J.MAXFEV), n_eval=J.MAXFEV, nfev=J.MAXFEV, nit=J.LONG))), lambda: J.folder(tweak=one(12, J.out_of_budget)))      # 평가 수와 반복 수는 두 실행이 같다 — 마지막 평가에서 수렴했거나, 한 번 더 부르려다 멈췄다
pair("완료 행의 평가 수", J.folder, lambda: J.folder(tweak=one(140, lambda r: r.update(J.heard(70), n_eval=70, nfev=70))))
pair("완료 행의 점이 허용 안인가 (증인인가)", lambda: J.folder(tweak=one(141, J.out_of_budget)), lambda: J.folder(tweak=one(141, J.over_the_gap)))      # 처음 아홉 점이 모두 간격 제약을 어긴 시작점 — 아니면 어긴 점을 돌려받지 않는다
pair("완료 행의 값이 유한한가", lambda: J.folder(tweak=one(141, lambda r: (J.out_of_budget(r), J.at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])))), lambda: J.folder(tweak=one(141, lambda r: J.no_value(r, n=J.MAXFEV))))
pair("완료 행의 다시 계산한 값 (분모가 아닌 행)", J.folder, lambda: J.folder(tweak=valued(396, 5.0)))      # 같은 점을 돌려준 행이 없는 것 — 있으면 아래의 짝이다
# 두 전극의 수는 서로를 정하지 않는다 — 한쪽만 다른 실행도 있다
pair("완료 행의 외삽 라벨 — 양극 (밖으로 나간 점의 수)", J.folder, lambda: J.folder(tweak=one(396, lambda r: r.update(n_out_PE=1))))
pair("완료 행의 외삽 라벨 — 음극 (밖으로 나간 점의 수)", J.folder, lambda: J.folder(tweak=one(396, lambda r: r.update(n_out_NE=2))))
pair("ρ 의 분모의 값", J.folder, lambda: J.folder(tweak=valued(256, 1.5)))
pair("ρ 행의 값", J.folder, lambda: J.folder(tweak=one(RHO2, better_rho)))
pair("ρ 행의 두 성분 가운데 값을 정하지 않은 쪽", J.folder, lambda: J.folder(tweak=one(RHO2, lower_part)))
pair("ρ 를 돌렸는가 (J_D 의 증인이 하나라도 있는가)", lambda: J.folder(tweak=only(lambda r: r["unit"] == "J_D|A0|2" and r["run_id"], lambda r: J.solver_error(r, 12))),
     lambda: J.folder({"rho|A0|2": J.PRE}, tweak=J.no_witness(2)))
# 여러 행이 함께 말하는 것 — 최적화기의 처음 아홉 평가는 시작점과 상자만 보고 (cobyqa/models.py:22–91), util 은 같은 자료의 같은 점에서 같은 것을 낸다
pair("처음 아홉 평가 안에서 오류가 났는가 (자료 행 · 상자 · run 이 같은 행 셋)", lambda: J.folder(tweak=only(lambda r: r["region"] == "A0" and r["row"] == 1 and r["run_id"] == 7, lambda r: J.solver_error(r, 12))),
     lambda: J.folder(tweak=J.failed_early_together))
pair("완료 행의 오류가 난 곳 — util 인가, 최적화기 자신인가", *(lambda e=e: J.folder(tweak=one(140, lambda r: (J.solver_error(r, 12), r["error"].update(e)))) for e in ({}, {"origin": "optimizer", "traceback": list(J.IN_THE_OPTIMIZER)})))
pair("멈춘 오류가 난 곳 — 우리 코드인가, util 인가", J.NORMAL["stopped"], J.NORMAL["stopped_in_util"])
pair("최적화기가 목적함수를 불렀는가 (상자 · run 이 같은 모든 행)", lambda: J.folder(tweak=only(lambda r: r["region"] == "A0" and r["run_id"] == 7, lambda r: J.solver_error(r, 12))), J.NORMAL["no_call_row"], CLUES)
pair("같은 점을 돌려준 두 행의 값", *(lambda v=v: J.folder(tweak=only(lambda r: r["task_id"] in (391, 392), lambda r: (J.at_point(r, [J.SHAPE["one"]["x"][0] + 5e-4, *r["x"][1:]]), r.update(value=v, fun=v)))) for v in (5.0, 6.0)))
pair("완료 행의 경고 (한 번 난 다른 경고)", J.folder, lambda: J.folder(tweak=one(140, lambda r: r.update(warnings=[*r["warnings"], "합성"], warnings_n_total=r["warnings_n_total"] + 1, warnings_n_distinct=r["warnings_n_distinct"] + 1))))
pair("경고의 글을 240 B 에서 잘랐는가 (남은 글은 같다)", *(lambda cut=cut: J.folder(tweak=one(140, lambda r: r.update(warnings=[*r["warnings"], "하" * 80], warnings_n_total=r["warnings_n_total"] + 1,
                                                                                    warnings_n_distinct=r["warnings_n_distinct"] + 1, warnings_n_truncated=cut, warnings_distinct_exact=not cut))) for cut in (0, 1)))
pair("멈추면서 큐를 끝까지 비웠는가", lambda: J.halt(J.memory), lambda: J.halt(J.broken_queue))
pair("마지막 작업의 끝 시각과 걸린 시간", J.folder, lambda: J.folder(happens={3: ends_later(0.0007)}), ("t_stop", "cpu", "worker_end", "closed_at", "ticks", "rss"))
pair("unit 을 닫은 tick 의 시각 (끝 통지를 읽은 때)", J.folder, lambda: J.folder(happens={3: ends_later(0.0007)}), ("t_stop", "cpu"), back=("t_end", "wall", "last_end_rel", "span_s", "worker_end"))
# ---------------------------------------------------------------- 사후 검사와 실행의 유효성
pair("행의 시각이 맞는가 (P4)", J.folder, lambda: J.folder(tweak=one(RHO2, lambda r: r.update(wall=0.5))))
pair("작업자가 남았는가 (P1)", J.folder, lambda: J.folder(happens={3: J.leftover_process}), back=("exitcodes",))   # 남은 수를 센 뒤에 종료 코드를 읽는다 — 그 사이에 끝났을 수 있다
pair("wave 뒤에 다시 잰 여유가 하한 위인가 (P6)", J.folder, lambda: J.folder(p6={4: lambda p6, new: dict(p6, new=new, free=J.LIMITS["disk_free"] - 4096)}))
# 산출의 크기가 상한을 1 바이트 넘었는가 — 두 실행은 행과 무관한 글 1 바이트가 재기 바로 앞에 적혔는가 바로 뒤에 적혔는가만 다르다 (그 뒤에 잰 것은 모두 같다)
pair("산출 용량이 상한 안인가 — wave 뒤에 다시 잰 것 (P6)", lambda: J.filled((4, "p6"), 0, words={4: (0, 1)}), lambda: J.filled((4, "p6"), 1, words={4: (1, 0)}))
pair("산출 용량이 상한 안인가 — 끝 기록을 쓰기 전", *(lambda w=w: J.filled("before", 1, odd={"words": w}) for w in ((0, 1, 0), (1, 0, 0))), same=("stderr_bytes",))      # 그 1 바이트는 어느 쪽이든 끝내 파일에 들어 있다
pair("산출 용량이 상한 안인가 — 끝 기록을 쓴 뒤", lambda: J.filled("after", 0, odd={"words": (0, 0, 1)}), lambda: J.filled("after", 1, odd={"words": (0, 1, 0)}))
pair("산출 용량이 상한 안인가 — launcher 의 확인", lambda: J.filled("check4", 0), lambda: J.filled("check4", 1, odd={"words": (0, 0, 1)}), back=("stderr_bytes",))      # 그 1 바이트는 증거 폴더의 다른 파일에 적혔을 수도 있다
pair("정리 마감 안에 돌아왔는가 (D_clean)", J.folder, J.NORMAL["invalid_returned_too_late"], own=("t_return", "t_rec0", "final_snapshot"))      # 인계한 실행에서는 마지막 wave 가 돌아온 뒤 60 s 안에 다 쓴다 — 마감을 넘긴 실행은 그보다 훨씬 늦다
pair("끝에서 입력이 달라졌는가", J.folder, J.NORMAL["invalid_input_changed_at_the_end"])
pair("run/ 에 모르는 파일이 있는가", J.folder, lambda: J.folder(odd={"stray": "memo.txt"}), back=("run_files",))   # launcher 의 목록은 나중의 것이다 — 그 사이에 없어졌을 수 있다
pair("끝 기록을 기록 한도 안에 다 썼는가", J.folder, J.NORMAL["invalid_too_late_after_the_end_record"], own=("final_snapshot",))
pair("launcher 의 사후 대조가 통과했는가", J.folder, J.NORMAL["launcher_postcheck_failed"])
pair("launcher 자신의 오류가 없는가", J.folder, lambda: J.changed_after(J.folder(), J.launcher_error))
# ---------------------------------------------------------------- 시각과 표본 — 이 기록만으로는 맞는 값을 알 수 없는 것
DONE_AT = 10.0                                                         # 아래에서 옮기는 시각의 크기가 다른 시각들과 겹치지 않게 하는 여유 (초)


def moved_deadlines(dt):
    """측정을 시작한 시각만 dt 만큼 — 첫 wave 를 시작한 시각은 그대로 둔다."""
    dl = J.deadlines()
    return dict({k: v + dt if k in ("t_run0", "D_meas", "D_clean", "D_rec") else v for k, v in dl.items()}, t_first=dl["t_run0"] + 0.1142)


def returned(dt):
    dl = J.folder()["END_RECORD"]["deadlines"]
    return dict(J.deadlines(), t_rec0=dl["t_rec0"] + dt)


def rewritten(test, fn):
    """기록을 다 지은 뒤 조건에 맞는 칸을 모두 같은 규칙으로 바꾼 것."""
    def change(rec):
        for path, v in where(rec, lambda v: True):
            if test(path):
                put(rec, path, fn(v))
    return lambda: J.changed_after(J.folder(), change)


def one_sample(key, i, j, dv, base=J.folder):
    """둘째 wave 의 표본 하나의 값 — 요약 두 곳까지. i = 요약에 쓰이는 것을 고르는 함수."""
    def change(rec):
        xs = rec["SUPERVISOR_A"][1]["samples"][key]
        x = i(xs, key=lambda x: x["value"] if j is None else x["value"][j])
        if j is None:
            x["value"] += dv
        else:
            x["value"][j] += dv
        J.sums(rec, 1)
    return lambda: J.changed_after(base(), change)


def tick_time(rec):
    """둘째 wave 의 셋째 tick 의 시각을 1 µs 뒤로 — 규칙 기록의 두 사본. 앞뒤 표본의 사이에 있고 unit 을 닫은 tick 이 아니다."""
    for r in J.rules_of(rec, 1):
        assert r["ticks"][2][0] not in r["closed_at"].values() and r["ticks"][2][7] is None or r["ticks"][2][5] is not None
        t, par = r["ticks"][2], r["params"]
        t[0] += 0.000001
        if t[7] is not None:
            t[7] = t[0] + (t[6] * par["maxfev"] * t[5]) / par["n_workers"]


def one_round_fewer(rec):
    """둘째 wave 의 한 바퀴 — 메모리 표본 하나와 그 tick — 가 없었다. unit 을 닫은 tick 도 디스크 표본이 있던 바퀴도 아니다. 다음 표본의 공백은 그 앞의 표본부터다."""
    ln, ones = rec["SUPERVISOR_A"][1], J.rules_of(rec, 1)
    xs, ds = ln["samples"]["rss"], ln["samples"]["disk"]
    i = next(i for i in range(2, len(xs) - 2) if ones[0]["ticks"][i][0] not in ones[0]["closed_at"].values() and not any(xs[i]["t_after"] <= d["t_before"] <= xs[i + 1]["t_before"] for d in ds))
    xs[i + 1]["gap_since_valid"] = xs[i + 1]["t_after"] - xs[i - 1]["t_after"]
    xs.pop(i)
    for r in ones:
        r["ticks"].pop(i)
        r["n_calls"] -= 1
    J.sums(rec, 1)


pair("단계의 시작 시각", J.folder, lambda: J.folder(dl={k: v + (0.5 if k in ("t_a0", "D_prep") else 0.0) for k, v in J.deadlines().items()}))
pair("측정을 시작한 시각 (마감 시각의 기준)", J.folder, lambda: J.folder(dl=moved_deadlines(-0.0625)))
pair("마지막 wave 가 돌아온 시각", J.folder, lambda: J.folder(dl=returned(1.0)), own=("t_return", "t_rec0"))
pair("wave 의 시작 시각과 남은 시간", lambda: J.folder(rest=1000.0), lambda: J.folder(rest=1001.0))
pair("wave 의 시작 시각 (UTC 의 글)", J.folder, rewritten(lambda p: p[-1] == "t0_utc" and 1 in p, lambda v: "합성 — 다른 때"), own=("t0_utc",))
pair("wave 가 돌아온 시각", J.folder, rewritten(lambda p: p[-1] == "t_return" and 1 in p, lambda v: v + 0.0009765625), own=("t_return",))
pair("비용 규칙의 tick 하나의 시각 (표본 사이)", J.folder, lambda: J.changed_after(J.folder(), tick_time))
pair("감시가 한 바퀴를 더 돌았는가", J.folder, lambda: J.changed_after(J.folder(), one_round_fewer))
pair("메모리 표본의 값 (상한 안)", J.folder, one_sample("rss", max, None, 4096))
said_at = lambda *w: lambda: J.folder(words={2: w})                   # noqa: E731 — 행과 무관한 글 512 바이트가 언제 적혔는가 (봐주는 1,024 바이트 안)
pair("디스크 표본의 새 산출 (상한 안)", said_at(512, 0), one_sample("disk", max, 0, 512, said_at(512, 0)))
pair("디스크 표본의 여유 (하한 위)", J.folder, one_sample("disk", min, 1, -4096))
pair("wave 뒤에 다시 잰 새 산출 (상한 안)", said_at(0, 512), said_at(512, 0))
pair("wave 뒤에 다시 잰 여유 (하한 위)", J.folder, lambda: J.folder(p6={2: lambda p6, new: dict(p6, new=new, free=p6["free"] - 4096)}))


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


timed_out = functools.partial(J.child_timed_out, rc=0)                 # 대기 시간이 지난 바로 뒤, 신호가 닿기 앞에 자식이 스스로 끝났다 — 종료 코드는 0 이다


def refused_before_the_start(rec):
    """launcher 의 사전 대조가 떨어졌다고 적은 기록 — 그러면 자식을 띄우지 않으므로 이 실행 기록이 있을 수 없다."""
    return [((f, k), v) for f, k, v in (("PRECHECK", "ok", False), ("PRECHECK", "problems", ["합성"]), ("PRECHECK", "approval_problems", ["합성"]), ("META", "precheck_ok", False), ("META", "precheck_problems", ["합성"]),
                                        ("META", "handoff_allowed", False))] + [(("META", "stage", "terms", "precheck_ok"), False), (("META", "stage", "complete"), False)]


def into(other):
    """그 사실이 달라진 기록 (실행기의 규칙대로 지은 것) 과 다른 모든 칸 — 그 기록은 앞뒤가 맞아도 두 항목이 받지 않는다."""
    return lambda rec: [(p, v) for p, _, v in diff(rec, other())]


pinned("봉인 MANIFEST 의 sha256", swapped(J.PIN["seal"], "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"))
pinned("옵션 표의 sha256", swapped(J.PIN["options"], "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14"))
pinned("배열 MANIFEST 의 sha256", swapped(J.PIN["arrays"], "0" * 64))
pinned("옵션의 세대", swapped(J.GEN, "cobyqa-opts-v1"))
pinned("initial_tr_radius 의 값", keyed("initial_tr_radius", 1.0))
pinned("최적화기가 모른다고 한 옵션이 있는가", into(lambda: J.changed_after(J.folder(), J.reword(J.SHAPE["one"]["warnings"][0], f"OptimizeWarning: {J.UNKNOWN_OPTION}: 합성"))), J.folder)
pinned("부분 기록에서 최적화기가 모른다고 한 옵션이 있는가", into(J.stopped_by_a_warning), "stopped_in_reevaluation")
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
pinned("첫 셀의 끝점의 첫 전압", into(gate(first=2.0)), J.folder)
pinned("첫 셀의 끝점의 마지막 전압", into(gate(last=3.5)), J.folder)
pinned("첫 셀의 끝점 관문의 판정", into(gate(2.0, 3.6)), J.folder)
pinned("준비 마감을 넘겼는가", keyed("prep_exceeded", True))
pinned("메모리 상한", keyed("rss", 2 * J.LIMITS["rss"], J.LIMITS["rss"]))
pinned("측정 시간", keyed("measure", 2 * J.TIMES["measure"], J.TIMES["measure"]))
pinned("사전 대조가 통과했는가", refused_before_the_start)
pinned("STORE_A 의 게시가 성공했는가", into(lambda: J.folder(odd={"publish": "OSError: 합성"})), J.folder)
pair("끝에서 입력을 다시 읽었는가", J.folder, J.NORMAL["invalid_inputs_not_read_again_at_the_end"])
pinned("끝에서 옵션을 다시 읽었는가", into(lambda: J.folder(odd={"options": "OSError: 합성"})), J.folder)
pinned("필수 증거 (P2) 의 실패가 적혔는가", into(lambda: J.folder(told={4: [("P2", "missing_key", None, None, {"key": "drain_ok"})]})), J.folder)
pinned("행 신원 (P3) 의 실패가 적혔는가", into(lambda: J.folder(told={4: [("P3", "duplicate", RHO2, "rho|A0|2", {"count": 2})]})), J.folder)
pinned("감시 호출이 예외로 끝났는가", into(lambda: J.folder(odd={"supervise": "RuntimeError: 합성"})), J.folder)
pinned("감시 줄 쓰기가 실패했는가", into(lambda: J.folder(odd={"line": "OSError: 합성"})), J.folder)
pinned("단계가 예외로 끝났는가", into(lambda: J.folder(odd={"stage": "RuntimeError: 합성"})), J.folder)
pair("launcher 가 시간 초과로 적었는가 (자식은 스스로 끝남)", J.folder, lambda: J.changed_after(J.folder(), timed_out))
pair("자식이 신호로 끝났는가 (대기 한도를 넘긴 뒤)", lambda: J.changed_after(J.folder(), timed_out), lambda: J.changed_after(J.folder(), J.child_timed_out))
pinned("자식의 종료 코드 (대기 한도 안에 끝난 자식)", into(lambda: J.changed_after(J.folder(), J.ended_with(-9))), J.folder)
# 최적화기의 코드로는 하나뿐인 것 — 돌려준 점은 상자 안의 수이고, 값을 얻은 점이라 다시 계산해도 오류가 없다
pinned("완료 행의 점이 상자 안인가", into(lambda: J.folder(tweak=one(384, lambda r: J.at_point(r, [1.1 + 5e-11, *r["x"][1:]])))), J.folder)
pinned("완료 행의 점이 유한한가", lambda rec: [c for c in into(lambda: J.folder(tweak=one(141, J.no_point)))(rec) if c[0][-1] not in ("n_out_PE", "n_out_NE")],      # 외삽 라벨은 유한한 점에서도 '미확인' 일 수 있다
       lambda: J.folder(tweak=one(141, J.no_value)))
pinned("완료 행을 다시 계산했는가 (재평가의 오류)", into(lambda: J.folder(tweak=one(140, J.not_reevaluated))), J.folder)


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
pinned("옵션 식별이 전체 대조를 하지 않았다는 표시", fixed((("HEADER", "identity", "full_c6_check"), "CREDITED — 합성")))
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
# ---------------------------------------------------------------- v5 에서 견주기 시작한 것 — 한 곳 또는 두 곳에만 적히고, 맞는 값이 코드나 다른 칸에서 정해진다
def ticks(j):
    """둘째 wave 의 모든 tick 에서 열 하나를 1 만큼 — 규칙 기록의 두 사본."""
    def find(rec):
        return [((*head, i, j), t[j] + 1) for k, w in enumerate(rec["RULE_A"]["waves"]) if w["wave"] == 2 for head, one in
                ((("RULE_A", "waves", k, "stop_rule", "ticks"), w["stop_rule"]), (("RULE_A", "rules", k, "ticks"), rec["RULE_A"]["rules"][k])) for i, t in enumerate(one["ticks"])]
    return find


def bumped(*paths):
    """칸마다 칸 표와 같은 방법으로 '다른 값' 을 넣는다."""
    return lambda rec: [(p, FT.change(FT.at(rec, p), "값")) for p in paths]


def under(*heads, but=()):
    """그 아래의 모든 끝 칸."""
    def find(rec):
        out = []
        for path, v in where(rec, lambda v: True, dict.fromkeys(h[0] for h in heads)):
            if any(path[:len(h)] == h for h in heads) and not set(path) & set(but):
                out.append((path, FT.change(v, "값")))
        return out
    return find


for n, name in ((1, "완료 수"), (2, "적격 표본 수"), (3, "뺀 표본 수"), (4, "형식 오류 수"), (6, "남은 작업 수")):
    pinned(f"비용 규칙의 tick — {name}", ticks(n), J.folder)
pinned("launcher 가 기다리는 한도", bumped(("META", "child_wait_s"), ("META", "kill_wait_s"), ("META", "group_grace_s"), ("META", "cleanup_deadline_s"), ("META", "child", "cleanup_deadline_s")), J.folder)
pinned("launcher 가 확인한 자식의 끝", both(bumped(("META", "launched"), ("META", "child", "started"), ("META", "child", "group", "status"), ("META", "child", "group", "alive"), ("META", "child", "group", "errors"),
                                            ("META", "child", "deadline_hit"), ("META", "child", "errors"), ("META", "child", "group_first"), ("META", "child", "emergency"), ("META", "check4", "errors")),
                                     fixed((("META", "child", "group", "observations"), 0))), J.folder)
pinned("launcher 가 정한 환경 변수", under(("META", "env_set"), ("HEADER", "blas_env")), J.folder)
pinned("해석기의 표지", bumped(*(("PRECHECK", "probe", k) for k in ("isolated", "ignore_environment", "no_user_site", "safe_path", "dont_write_bytecode"))), J.folder)
pinned("모듈을 찾은 방법", both(under(("PRECHECK", "probe", "specs"), but=("origin", "locations")),
                          bumped(("PRECHECK", "probe", "specs", "scripts", "origin"), ("PRECHECK", "probe", "specs", "scripts", "locations", 0))), J.folder)
# 커밋의 값은 이 기록만으로는 알 수 없다 — 시작과 끝을 똑같이 바꾸면 앞뒤가 맞는 기록이다 (copies_v6.py). 여기서는 꼴이 틀린 값 (줄여 적은 것) 으로 바꾼다
pinned("저장소의 기록", both(under(("META", "records"), but=("err", "out")), lambda rec: [(("META", "records", f"head_{w}", "out"), rec["META"]["records"]["head_start"]["out"][:12]) for w in ("start", "end")]), J.folder)
pinned("중지 없이 끝난 wave 의 종료 코드", fixed((("SUPERVISOR_A", 1, "exitcodes", "2"), 1)), J.folder)
pinned("단계의 이름", bumped(("META", "step"), ("META", "name"), ("PRECHECK", "step")), J.folder)
pinned("다른 단계의 셈", both(under(("COUNTS", "plan_counts", "unresolved")), bumped(("COUNTS", "plan_counts", "phase_b"), ("COUNTS", "plan_counts", "not_run_b_units"))), J.folder)
pinned("원장과 구현 기준 문서의 이름", bumped(("HEADER", "ledger"), ("HEADER", "implementation_basis", "path"), ("HEADER", "implementation_basis", "opts_path")), J.folder)
pinned("실행기가 읽은 자료의 지문 (반쪽 전지 · 모형 열하나)", under(("HEADER", "consumed")), J.folder)
pinned("P0 와 견준 수", under(("HEADER", "p0_binding")), J.folder)
# 맞는 값은 모르지만 넘을 수 없는 끝이나 꼴이 정해진 것 — 그 끝을 넘긴다
pinned("준비에 걸린 시간의 위쪽 끝", lambda rec: [(("HEADER", "prepare_elapsed_s"), rec["HEADER"]["deadlines"]["t_run0"] - rec["HEADER"]["deadlines"]["t_a0"] + 1.0)], J.folder)
pinned("launcher 가 자식을 기다리기로 한 시간의 아래쪽 끝", fixed((("META", "child", "timeout_s"), 20000.0)), J.folder)
pinned("가장 컸던 프로세스의 메모리의 아래쪽 끝", fixed((("META", "child_maxrss_kib"), 1024)), J.folder)
pinned("사전 대조가 읽은 원장의 sha256 의 꼴", fixed((("PRECHECK", "approval", "ledger_sha256"), "0")), J.folder)
pinned("끝의 stderr 의 크기와 종류", fixed((("END_RECORD", "stderr_bytes_at_end", "bytes"), 0), (("END_RECORD", "stderr_bytes_at_end", "regular_file"), False)), J.folder)
pinned("봉인의 환경 표의 sha256", bumped(("HEADER", "identity", "record", "profile_sha256_now")), J.folder)
pinned("경고 집계의 상한", bumped(("WARNINGS", "max_keys")), J.folder)
# ---------------------------------------------------------------- 여러 곳에 글자까지 같게 적히지만 실행기의 코드가 값을 정해 둔 것 — 모두 함께 바꿔도 맞지 않는다
def elsewhere(name, up=0):
    """그 파일의 자리를 다른 폴더로 — 이름은 그대로. up = 작업 폴더에서 몇 층 위를 기준으로 하는 이름인가."""
    def find(rec):
        root = rec["HEADER"]["cwd"].rsplit("/", up)[0]
        return swapped(f"{root}/{name}", f"/home/user/other/{name}")(rec)
    return find


for n, v in J.INPUTS.items():
    pinned(f"입력의 기대 sha256 — {n}", swapped(v["sha256"], "0" * 64), J.folder)
for n in ("LFP_Data.xlsx", "util_LFP.py"):
    pinned(f"자료 파일의 크기 — {n}", lambda rec, size=J.INPUTS[n]["bytes"]: [(p, v + 1) for p, v in where(rec, lambda v: type(v) is int) if v == size and p[-1] == "bytes"], J.folder)
for n, v in J.EXTRA.items():
    pinned(f"소스 목록 밖 파일의 sha256 — {n.rsplit('/', 1)[1]}", swapped(v["sha256"], "0" * 64), J.folder)
    pinned(f"소스 목록 밖 파일의 크기 — {n.rsplit('/', 1)[1]}", lambda rec, size=v["bytes"]: [(p, v + 1) for p, v in where(rec, lambda v: type(v) is int) if v == size and p[-1] == "bytes"], J.folder)
for n, v in J.LOOP.RULE_TEXT.items():
    pinned(f"비용 규칙의 설명 글 — {n}", swapped(v, "다른 규칙"), J.folder)
pinned("비용 규칙의 tick 의 칸 이름", lambda rec: [(p, v + "_") for p, v in where(rec, lambda v: isinstance(v, str)) if "tick_fields" in p], J.folder)
pinned("구조 사건의 종류", keyed("kind", "solver_error", "structural"), "stopped")
for name, n, up in (("모듈", "scripts/reil_c4_h.py", 0), ("launcher", "scripts/reil_c4a_launch.py", 0), ("저장소 안의 입력", J.INPUT_AT["P0_RESULT.json"], 0), ("다른 하위 프로젝트의 모듈", "degradation-degeneracy/tools/env_profile.py", 1)):
    pinned(f"파일의 자리 — {name}", elsewhere(n, up), J.folder)


# ================================================================ 4. 계산
STATE = {}                                                             # 사실 → (기록들, 다른 칸들, 고정값). 기록은 지금 보는 사실의 것만 있다


def trial(job):
    """(사실, 방향, 칸 번호들) → 판정의 글. 방향 0 = A 에서 B 의 값으로 · 1 = B 에서 A 의 값으로."""
    fact, way, ids = job
    recs, changes, pin = STATE[fact]
    saved = [put(recs[way], changes[i][0], changes[i][2 - way]) for i in ids]
    try:
        return judged(recs[way], pin, itself(fact[1]))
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


ROW, END, RUNNER = "STORE_A.phase_a.<unit>[].", "END_RECORD.", "RUN_A.record."
TELLS = (                                                              # 사실의 이름이 이렇게 시작하면 → 그 사실을 적는 칸. 두 기록이 거기서 갈리지 않으면 그 짝은 이름과 다른 것을 견준 것이다
    ("중지의 까닭 — ", "SUPERVISOR_A[].global_stop"), ("마감을 ", "SUPERVISOR_A[].global_stop"), ("멈춘 시각", "SUPERVISOR_A[].t_stop"),
    ("마지막 wave 가 중지 없이 끝났는가", "SUPERVISOR_A[].global_stop"), ("마지막 wave 를 불렀는가", "SUPERVISOR_A[].supervise_called"), ("wave 를 하나라도 불렀는가", "SUPERVISOR_A"), ("부른 wave 가 시작했는가", "SUPERVISOR_A[].workers.<번호>"),
    ("작업의 시작 통지가 왔는가", ROW + "state"), ("작업이 끝났는가", ROW + "state"), ("작업 넷이 마감 바로 뒤에 끝났는가", ROW + "state"),
    ("unit 이 다 끝났는가", "SUPERVISOR_A[].units.<unit>.p5"), ("unit 이 900 s 를 넘겼는가", "RULE_A.rules[].unit_reasons.<unit>"),
    ("부분 기록을 돌려받았는가", ROW + "structural_partial"), ("부분 기록이 첫 평가를 했는가", ROW + "structural_partial.n_eval"), ("완료 행이 첫 평가를 했는가", ROW + "n_eval"),
    ("완료 행이 오류로 끝났는가", ROW + "termination"), ("완료 행이 수렴했는가", ROW + "termination"), ("완료 행의 평가 수", ROW + "n_eval"), ("완료 행의 점이 허용 안인가", ROW + "feasibility_class"),
    ("완료 행의 값이 유한한가", ROW + "value"), ("완료 행의 다시 계산한 값", ROW + "value"), ("완료 행의 외삽 라벨 — 양극", ROW + "n_out_PE"), ("완료 행의 외삽 라벨 — 음극", ROW + "n_out_NE"),
    ("처음 아홉 평가 안에서 오류가 났는가", ROW + "n_eval"), ("완료 행의 오류가 난 곳", ROW + "error.origin"), ("멈춘 오류가 난 곳", "SUPERVISOR_A[].structural[].origin"), ("최적화기가 목적함수를 불렀는가", ROW + "x_first_note"), ("같은 점을 돌려준 두 행의 값", ROW + "value"),
    ("ρ 의 분모의 값", "STORE_A.rho_denominators.<unit>[]"), ("ρ 행의 값", ROW + "value"), ("ρ 행의 두 성분", ROW + "components.J_D"), ("ρ 를 돌렸는가", "STORE_A.not_run.<unit>"),
    ("완료 행의 경고", ROW + "warnings"), ("경고의 글을 240 B 에서 잘랐는가", ROW + "warnings_n_truncated"), ("멈추면서 큐를 끝까지 비웠는가", "SUPERVISOR_A[].drain_ok"), ("마지막 작업의 끝 시각과 걸린 시간", ROW + "t_end"), ("unit 을 닫은 tick", "RULE_A.rules[].closed_at.<unit>"),
    ("행의 시각이 맞는가", ROW + "wall"), ("작업자가 남았는가", "SUPERVISOR_A[].owned_alive_after"), ("wave 뒤에 다시 잰 여유가 하한 위인가", "RESOURCES.waves[].resources.p6.free"),
    ("산출 용량이 상한 안인가 — wave 뒤에", "RESOURCES.waves[].resources.p6.new"), ("산출 용량이 상한 안인가 — 끝 기록을 쓰기 전", END + "records_before_end.record_state"),
    ("산출 용량이 상한 안인가 — 끝 기록을 쓴 뒤", RUNNER + "output_bytes_after"), ("산출 용량이 상한 안인가 — launcher", "META.check4.bytes"), ("정리 마감 안에 돌아왔는가", END + "deadlines.t_rec0"),
    ("끝에서 입력이 달라졌는가", "IDENTITY.changed"), ("run/ 에 모르는 파일이 있는가", END + "records_before_end.file_set_ok"), ("끝 기록을 기록 한도 안에 다 썼는가", RUNNER + "final_snapshot"),
    ("launcher 의 사후 대조가 통과했는가", "META.postcheck.ok"), ("launcher 자신의 오류가 없는가", "META.errors"), ("단계의 시작 시각", "HEADER.t_a0"), ("측정을 시작한 시각", "HEADER.deadlines.t_run0"),
    ("마지막 wave 가 돌아온 시각", END + "deadlines.t_rec0"), ("wave 의 시작 시각과 남은 시간", "SUPERVISOR_A[].t0"), ("wave 의 시작 시각 (UTC", "SUPERVISOR_A[].t0_utc"), ("wave 가 돌아온 시각", "SUPERVISOR_A[].t_return"),
    ("비용 규칙의 tick 하나의 시각", "RULE_A.rules[].ticks"), ("감시가 한 바퀴를 더 돌았는가", "RULE_A.rules[].n_calls"), ("메모리 표본의 값", "SUPERVISOR_A[].samples.rss"),
    ("디스크 표본의 ", "SUPERVISOR_A[].samples.disk"), ("wave 뒤에 다시 잰 새 산출", "RESOURCES.waves[].resources.p6.new"), ("wave 뒤에 다시 잰 여유 (하한 위)", "RESOURCES.waves[].resources.p6.free"),
    ("끝에서 입력을 다시 읽었는가", "IDENTITY.rehash_error"), ("launcher 가 시간 초과로 적었는가", "META.child.timed_out"), ("자식이 신호로 끝났는가", "META.child.rc"))


def told_by(name):
    """그 사실을 적는 칸의 이름 — 앞에서 맞는 것 하나."""
    return next(cell for start, cell in TELLS if name.startswith(start))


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


def evened_cells(recs, rules):
    """맞추는 칸 → [(이름, 경로, (A 의 값, B 의 값), 함께 쓸 값)]. 한쪽에만 있는 시각은 그 사실을 따라간다 (부르지 않은 wave 에는 돌아온 시각이 없다)."""
    return [(k, path, (x, y), evened(rules[k], x, y)) for path, x, y in diff(*recs) for k in [next((k for k in path if rules.get(k)), None)]
            if k and (rules[k] in "AB" or GONE not in (x, y) and not far_apart(k, x, y, recs, rules))]


def made(fact):
    """→ (기록들, 다른 칸들) — 갈리는 사실은 기록이 둘, 고정한 사실은 하나."""
    part, name = fact
    if part == "가":
        _, a, b, rules = next(row for row in PAIRS if row[0] == name)
        recs = [shared("folder") if a is J.folder else a(), b()]
        away = evened_cells(recs, rules)
        if away and a is J.folder:                                     # 함께 쓰는 기록은 그대로 둔다
            recs[0] = a()
        for _, path, had, v in away:
            for rec, x in zip(recs, had):
                if x is not v:
                    put(rec, path, v if v is GONE else J.clone(v))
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
        assert k[0] == "나" or told_by(k[1]) in places_of(k), ("짝이 이름과 다른 것을 견준다", k[1], told_by(k[1]), list(places_of(k)))
        jobs = [(k, way, ids) for ids in [(i,) for i in some_of(k)] + mixes(k, rng) for way in ways]
        if k[0] == "나":
            whole.append((k, 0, tuple(range(len(STATE[k][1])))))
            jobs.append(whole[-1])
        record.update((j, once(j)) for j in jobs)
        with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
            base = {j: v for j, v in run(pool, [(k, way, ()) for way in ways]).items() if v != "받음"}
            assert not base, ("앞뒤가 맞지 않는 바탕", [(j[0], j[1], v[:200]) for j, v in base.items()])
            assert all({(i, *at) for i, (_, some) in FT.caught(J.judge(r, J.PIN_SMALL)).items() for at in some} == want for r, want in zip(STATE[k][0], ITSELF.get(k[1], ()))), k
            seen.update(run(pool, dict.fromkeys(record[j] for j in jobs)))
    got = {j: seen[r] for j, r in record.items()}
    if "마" in which:
        every_trace(doc)
    if not set(which) & set("가나다"):
        return
    if set(which) & set("가나"):
        report(got, record, doc)
    bad = [(j[0][1], j[1], [pattern(STATE[j[0]][1][i][0]) for i in j[2]][:12]) for j, v in got.items() if v == "받음"]
    tally = {part: {k: sum(FT.kind(v) == k for v in some) for k in ("거부", "보류", "받음")} for some, part in
             (([v for j, v in seen.items() if len(j[2]) < len(STATE[j[0]][1]) or j[0][0] == "가"], "일부만"), ([got[j] for j in whole], "모두"))}
    print(f"일부만 바꾼 기록 {len(seen) - len(whole)} = " + " + ".join(f"{k} {n}" for k, n in tally["일부만"].items()) + f" · 등록한 값을 모두 바꾼 기록 {len(whole)} = " + " + ".join(f"{k} {n}" for k, n in tally["모두"].items()))
    assert sum(tally["일부만"].values()) == len(seen) - len(whole) and (tally["일부만"]["받음"] + tally["모두"]["받음"] == 0) is (not bad)
    test = for_test(STATE)
    assert set(test) <= set(seen)
    print("등록 시험이 쓰는 것 " + " · ".join(f"{title} {sum(j[0][0] == part for j in test)}" for part, title in (("가", "갈리는 사실"), ("나", "고정한 사실")) if part in which) + " (모두 위에 들어 있다)")
    if "다" in which:
        doc["사실에 들지 않은 칸"] = left = uncovered()
        print(f"다. 한 칸만 바꿔도 받지 않는 칸 가운데 어느 사실에도 들지 않은 것 {len(left)}", *left, sep="\n   ")
    if "--write" in sys.argv:
        TABLE.write_text(json.dumps(doc, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    assert not bad, bad[:8]


def report(got, record, doc):
    doc["그대로 두어도 걸리는 보류"] = {name: [sorted(f"{item} {no} {check} ({where})" for item, no, check, where in some) for some in both] for name, both in ITSELF.items()}
    for name, both in doc["그대로 두어도 걸리는 보류"].items():
        print(f"그대로 두어도 보류인 바탕 기록이 있는 사실 — {name}: " + " / ".join(f"{k} 기록 " + (" + ".join(some) or "없음") for k, some in zip(("첫", "둘째"), both)) + ". 이 확인만 걸린 기록은 받은 것으로 센다")
    for part, title in (("가", "갈리는 사실"), ("나", "고정한 사실")):
        if not any(k[0] == part for k in STATE):
            continue
        doc[title] = {}
        print(f"{part}. {title} — 자리 = 이름 (칸 수) · 받지 않음 = 하나씩 + 여럿씩 바꾼 기록 가운데 거부이거나 보류인 수 / 만든 수 (같은 기록은 한 번만 센다)" +
              (" · 적는 칸 = 그 사실을 적는 칸 (짝마다 두 기록이 거기서 갈리는지 먼저 본다)" if part == "가" else ""))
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
                  f"받지 않음 {sum(v != '받음' for v in few.values())}/{len(few)} + {sum(v != '받음' for v in many.values())}/{len(many)}" + (f" (보류만 {n_held})" if (n_held := sum(FT.kind(v) == "보류" for v in (*few.values(), *many.values()))) else "") + (f" · 모두 함께 → {got[k, 0, all_of]}" if part == "나" else f" · 적는 칸 {told_by(k[1])}"))


# ================================================================ 5. 목록이 빠짐없는가
def uncovered():
    """칸 표에서 한 칸만 바꿔도 받지 않는 칸 가운데, 이름이 사실의 자리와 같지도 그 위 · 아래에 있지도 않은 것."""
    copies = json.loads(COPIES.read_text(encoding="utf-8"))
    inside = {pattern(c[0]) for _, changes, _ in STATE.values() for c in changes} | {k for part in ("묶음", "우연히 같기 쉬운 값의 묶음") for g in copies[part] for k in g["견줌"]}
    out = []
    table = json.loads(FT.TABLE.read_text(encoding="utf-8"))
    for key in [*table["본다"], *table["일부만 본다"]]:
        name = key.split("|", 2)[0] + ("" if key.split("|", 2)[2].startswith("[") else ".") + key.split("|", 2)[2]
        parts = re.split(r"(?=\.|\[)", name)
        up = {"".join(parts[:i]) for i in range(2, len(parts) + 1)}
        if not up & inside and not any(p.startswith(name) and p[len(name)] in ".[" for p in inside if len(p) > len(name)):
            out.append(key)
    return out


# ================================================================ 6. 맞춘 칸에 그 사실의 자국이 남는가
def left_over(name):
    """한 사실의 맞추기 전의 두 기록에서 — 이야기는 한쪽 (way) 것으로 적고 맞추는 칸에만 다른 쪽에서 본 값을 남긴 기록의 판정 → [(이름, 칸의 수, 방향, 판정, 남긴 값 − 이야기의 값의 끝 둘)]."""
    _, a, b, rules = next(row for row in PAIRS if row[0] == name)
    recs, cells, out, always = [a(), b()], {}, [], itself(name)
    bad = [v for v in (judged(r, J.PIN_SMALL, always) for r in recs) if v != "받음"]
    assert not bad, ("맞추기 전의 기록이 앞뒤가 맞지 않는다", name, bad)
    for path, x, y in diff(*recs):                                     # 한쪽에만 있는 것까지 — 맞추지 않는 그 사실 자체 (own) 는 뺀다
        k = next((k for k in path if rules.get(k)), None)
        if k:
            cells.setdefault(k, []).append((path, (x, y)))
    late = (*CLOCKS, *AFTERWARDS, "wait_s")
    groups = {k: [k] for k in cells} | {title: ks for title, ks in ((TIMES, [k for k in cells if k in late]), (HERE_ONLY, [k for k in cells if k not in (*late, *PREPARED, *OUTSIDE)]), (EVERY, list(cells)))
                                        if len(ks) > 1}
    for title, ks in groups.items():
        some = [c for k in ks for c in cells[k]]
        for way in (0, 1):
            saved = [put(recs[way], path, had[1 - way] if had[1 - way] is GONE else J.clone(had[1 - way])) for path, had in some]
            try:
                got = judged(recs[way], J.PIN_SMALL, always)
            finally:
                undo(saved)
            apart = [had[1 - way] - had[way] for _, had in some if all(type(v) in (int, float) for v in had)] if title == ks[0] else []
            out.append((title, ks, way, got, (min(apart), max(apart)) if apart else None))
    return name, out


TIMES, HERE_ONLY, EVERY = GROUPS = "(끝난 뒤의 시각 모두)", "(그 짝에서만 맞춘 칸 모두)", "(맞춘 칸 모두)"


def every_trace(doc):
    """마. 받은 것마다 까닭이 있는가 — 이름마다 모아 찍는다."""
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        got = pool.map(left_over, [row[0] for row in PAIRS], chunksize=1)
    names, rows = {}, [(fact, *v) for fact, out in got for v in out]
    for fact, title, ks, way, v, apart in rows:
        names.setdefault(title, []).append((fact, way, v == "받음", apart))
        assert v != "받음" or set(ks) <= set(WHY), (fact, title, set(ks) - set(WHY))
    print(f"마. 맞춘 칸에 다른 쪽의 값을 남긴 기록 {len(rows)} (사실 {sum(bool(out) for _, out in got)}) — 거부 {sum(FT.kind(v[4]) == '거부' for v in rows)} · 보류 {sum(FT.kind(v[4]) == '보류' for v in rows)} · 받음 {sum(v[4] == '받음' for v in rows)}. 받은 것은 이름마다 까닭이 있다")
    doc["맞춘 칸"] = table = {}
    for title in sorted(names, key=lambda t: (GROUPS.index(t) + 1 if t in GROUPS else 0, t)):
        ones = names[title]
        yes, facts = [v for v in ones if v[2]], {v[0] for v in ones}
        both = [f for f in facts if all(v[2] for v in ones if v[0] == f)]
        wide = [x for v in yes if v[3] for x in v[3]]
        table[title] = {"사실": len(facts), "받지 않음": len(ones) - len(yes), "받음": {f: [w for g, w, ok, _ in ones if g == f and ok] for f in sorted(facts) if any(v[2] for v in ones if v[0] == f)},
                        "남긴 값 − 이야기의 값": [min(wide), max(wide)] if wide else None, "까닭": WHY.get(title)}
        print(f"   {title}: 사실 {len(facts)} · 받지 않음 {len(ones) - len(yes)}/{len(ones)} · 두 방향 모두 받은 사실 {len(both)}" + (f" · 받은 것의 차이 {min(wide):+.6g} … {max(wide):+.6g}" if wide else "")
              + (f" · 까닭 — {WHY[title]}" if yes and title in WHY else ""))
    assert set(WHY) <= set(names), ("맞출 일이 없던 이름", set(WHY) - set(names))
    for title in (HERE_ONLY, EVERY):
        whole = sorted(f for f in {v[0] for v in names[title]} if all(v[2] for v in names[title] if v[0] == f))
        print(f"   {title} 를 다른 쪽의 것으로 남겨도 두 방향 모두 받는 사실 {len(whole)} — 그 칸들은 그 사실을 말하지 않는다: " + (" · ".join(whole) or "없음"))


# ================================================================ 7. 확인을 하나씩 뺄 때 쓰는 것 (field_table_v6.py --checks 가 부른다)
def one_changes(fact):
    """한 칸만 바꾼 기록의 목록."""
    return [(fact, way, i) for way in range(len(STATE[fact][0])) for i in some_of(fact)]


def refused(job, skip=frozenset()):
    """한 칸만 바꾼 기록의 판정 (칸 표의 `caught` 의 꼴)."""
    fact, way, i = job
    recs, changes, pin = STATE[fact]
    saved = [put(recs[way], changes[i][0], changes[i][2 - way])]
    try:
        return FT.caught(J.judge(recs[way], pin, skip))
    finally:
        undo(saved)


# ================================================================ 8. 한 사실로 적은 자리들 가운데 따로 바뀔 수 있는 것이 있는가
class Told(set):
    """판정기에 '빼는 확인' 으로 준다 — 깨진 확인에서 그치지 않고 모두 모으며 끝까지 본다."""
    __hash__ = object.__hash__

    def __contains__(self, key):
        self.add(key)
        return True


HEARD = {}                                                             # 판정기가 본 내용 → (결과, 거기서 깨진 확인들)


def once_told(self, what, content, look):
    """판정기의 기억 (`Need.once`) 대신 쓴다 — 지난 것만이 아니라 깨진 확인까지 기억한다."""
    if (what, content) not in HEARD:
        kept = set(self.skip)
        self.skip.clear()
        try:
            got = look()
        finally:
            broken = frozenset(self.skip)
            self.skip.update(kept)
        if len(HEARD) > 60000:
            HEARD.clear()
        HEARD[what, content] = got, broken
    got, broken = HEARD[what, content]
    self.skip.update(broken)
    return got


def pieces(fact):
    """한 사실의 자리 가운데 모두가 아닌 일부만 바꿔도 받는 것을, 깨진 확인을 따라가며 찾는다 → (자리의 수, 판정한 기록의 수, [자리들의 이름]).
    ① 자리 하나만 바꿨을 때 같은 확인을 깨는 자리끼리 이어 묶고, 묶음이 둘 이상이면 하나씩 바꿔 본다. ② 다른 사실마다 그 자리와 겹치는 것만 바꿔 본다 (`WHERE`). ③ 자리 하나에서 시작해, 깨진 확인
    하나를 고치는 데 꼭 필요한 자리들을 더해 간다 — 어느 확인을 고를지와 어느 자리부터 덜어 낼지는 섞는다. 모두를 바꾸기 전에 깨진 확인이 없어지면 그것이 조각이다. 한 사실에서 기록 `ENOUGH` 까지 본다."""
    recs, changes, pin = STATE[fact]
    rng, always = random.Random(fact[1]), itself(fact[1])
    names, cells = zip(*places_of(fact).items())
    whole, ways, known, near, found, walked = frozenset(range(len(names))), range(len(recs)), {}, {}, {}, set()

    def broken(way, some):
        """그 자리들만 바꾼 기록에서 깨지는 확인 전부. A 에서 이 자리들만 바꾼 것은 B 에서 나머지를 바꾼 것과 같다."""
        key = (way, frozenset(some))
        if len(recs) == 2:
            key = min(key, (1 - way, whole - key[1]), key=lambda k: (len(k[1]), k[0]))
        if key not in known:
            told, rec = Told(), recs[key[0]]
            saved = [put(rec, changes[i][0], changes[i][2 - key[0]]) for i in sorted(i for p in key[1] for i in cells[p])]
            try:
                got = J.judge(rec, pin, told)
            finally:
                undo(saved)
            known[key] = (frozenset(told) | {(item, *map(str, at)) for item, (_, held) in FT.caught(got).items() for at in held}) - always      # 뒤의 것은 확인을 하다 난 예외
        return known[key]

    def mixed(these, key=None):
        these = sorted(these, key=key)
        rng.shuffle(these)
        return these

    def mend(way, some):
        """깨진 확인 하나를 고치는 자리들. 그 확인을 깨는 자리가 적으면 하나나 둘로 고쳐지는지부터 보고, 아니면 모두 더한 뒤 없어도 되는 것을 반씩 덜어 낸다. 고칠 수 있는 것이 없으면 None."""
        for c in mixed(broken(way, some), key=repr):
            left = mixed(near.get(c, whole) - some)
            for more in itertools.chain(itertools.combinations(left, 1) if len(left) <= 24 else (), itertools.combinations(left, 2) if len(left) <= 10 else ()):
                if c not in broken(way, some | set(more)):
                    return set(more)
            for more in (near.get(c, whole) - some, whole - some):
                if more and c not in broken(way, some | more):
                    size = len(more) // 2
                    while size:
                        order = mixed(more)
                        for i in range(0, len(order), size):
                            rest = more - set(order[i:i + size])
                            if rest and c not in broken(way, some | rest):
                                more = rest
                        size //= 2
                    return more
        return None

    def note(way, some):
        """받는 조각이면 적는다 — A 에서 이것만 바꾼 것과 B 에서 나머지만 바꾼 것은 하나로."""
        if some != whole and not broken(way, some):
            small = min(some, whole - some, key=len) if len(recs) == 2 else some
            found[frozenset(small)] = [names[p] for p in sorted(small)]
    for way in ways:
        for p in whole:
            for c in broken(way, {p}):
                near[c] = near.get(c, frozenset()) | {p}
    lumps = []
    for ps in near.values():
        lumps = [g for g in lumps if not g & ps] + [ps.union(*(g for g in lumps if g & ps))]
    shared_with = {frozenset(p for p in whole if names[p] in other) for f, two in WHERE.items() if f != fact for other in two} - {frozenset()}
    for way in ways:
        for g in [*lumps, *sorted(shared_with, key=sorted)]:
            note(way, g)
    for way, p in mixed((way, p) for way in ways for p in whole):
        some = frozenset({p})
        while (way, some) not in walked and len(known) < ENOUGH:
            walked.add((way, some))
            more = mend(way, some) if broken(way, some) else None
            if more is None:
                note(way, some)
                break
            some |= more
    return len(names), len(known), [found[k] for k in sorted(found, key=sorted)]


WHERE = {}                                                             # 사실 → (그 자리의 이름들, 맞춘 칸까지 더한 것)
ENOUGH = 2500


def where_of(fact):
    """→ (사실, 그 자리의 이름들과, 그 짝에서 같게 맞춘 칸까지 더한 이름들). 다른 줄에 묶여 들어 있을 때는 맞춘 시계들도 함께 움직인다."""
    for _ in prepare([fact]):
        mine = frozenset(places_of(fact))
    if fact[0] == "나":
        return fact, (mine,)
    _, a, b, rules = next(row for row in PAIRS if row[0] == fact[1])
    return fact, (mine, mine | {pattern(path) for _, path, *_ in evened_cells([a(), b()], rules)})


# 산출의 크기를 적은 칸 — 같은 때에 잰 것끼리: 감시의 표본 · wave 뒤에 다시 잰 것 · 끝 기록을 쓴 뒤 · launcher. 모두 그 폴더에 실행 전부터 있던 것까지 든 수다
SIZES = (("SUPERVISOR_A[].samples.disk", "RESOURCES.waves[].resources.disk_new_max", "OPERATION.waves[].resources.disk_new_max"),
         ("RESOURCES.waves[].resources.p6.new", "OPERATION.waves[].resources.p6.new"), ("RUN_A.record.output_bytes_after",), ("META.check4.bytes",))
IN_A_SIZE = {c for g in SIZES for c in g}


def only_sizes(fact):
    """산출의 크기를 적은 칸만 바꿔 본다 — 묶음 넷의 모든 조합 → (판정한 기록의 수, [받은 자리들의 이름]). 다른 것이 모두 그대로인데 받으면, 먼저 있던 것이 다르거나 첫 표본을 잴 때 하던 행이 글을
    이미 적은 실행이다. 돌려준 행의 수는 그 늘어남과 stderr 의 크기가 말한다 (stderr 의 칸이 든 조각은 봐주지 않는다)."""
    recs, changes, pin = STATE[fact]
    cells, looked, out = places_of(fact), 0, []
    here = [g for g in ([c for c in g if c in cells] for g in SIZES) if g]
    for way in range(len(recs)):
        for some in (s for k in range(1, len(here) + 1) for s in itertools.combinations(here, k)):
            names = [c for g in some for c in g]
            if len(names) == len(cells):
                continue
            told, saved = Told(), [put(recs[way], changes[i][0], changes[i][2 - way]) for i in sorted(i for c in names for i in cells[c])]
            try:
                got, looked = J.judge(recs[way], pin, told), looked + 1
            finally:
                undo(saved)
            if not set(told) - itself(fact[1]) and not FT.caught(got) and names not in out:
                out.append(names)
    return looked, out


def pieces_of(fact):
    for _ in prepare([fact]):
        return fact, *pieces(fact), *only_sizes(fact)


def search():
    """라. 사실마다 조각을 찾는다. 이 방법이 찾을 줄 아는지는 두 사실을 일부러 한 줄로 묶은 짝에서 본다."""
    J.Need.once = once_told
    pair("(시험) 두 사실을 한 줄로 묶은 것 — 마지막 작업이 끝난 때와 그 통지를 읽은 때", J.folder, lambda: J.folder(happens={3: ends_later(0.0007)}), ("t_stop", "cpu"))
    lump, tally, alone, tried = ("가", PAIRS[-1][0]), {"가": [0, 0, 0], "나": [0, 0, 0]}, 0, 0
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        WHERE.update(v for v in pool.imap(where_of, facts_of(), chunksize=1) if v[0] != lump)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        for fact, n, looked, got, more, sizes in pool.imap(pieces_of, facts_of(), chunksize=1):
            assert all(sorted(names) in map(sorted, sizes) for names in got if set(names) <= IN_A_SIZE), (fact, got, sizes)
            got = [names for names in got if not set(names) <= IN_A_SIZE]
            print(f"   {fact[1]}: 자리 {n} · 판정한 기록 {looked} · 조각 {len(got)}", flush=True)
            for names in got:
                print("      따로 바뀔 수 있음:", " · ".join(names[:12]) + (f" 등 {len(names)}" if len(names) > 12 else ""), flush=True)
            for names in sizes:
                print("      산출의 크기를 적은 칸만:", " · ".join(names), flush=True)
            if fact != lump:
                tally[fact[0]] = [a + b for a, b in zip(tally[fact[0]], (1, looked, len(got)))]
                alone, tried = alone + bool(sizes), tried + more
            else:
                assert got, "두 사실을 묶은 짝에서 조각을 찾지 못했다"
    print("라. 한 사실로 적은 자리들 가운데 일부만 바꿔도 받는 조각 — " + " · ".join(f"{title} {tally[part][0]} 에서 {tally[part][2]} (판정한 기록 {tally[part][1]})" for part, title in (("가", "갈리는 사실"), ("나", "고정한 사실")))
          + " · 일부러 두 사실을 묶은 짝에서는 찾는다")
    print(f"   산출의 크기를 적은 칸만 (같은 때에 잰 것끼리 묶은 넷의 모든 조합 — 판정한 기록 {tried}) 바꿔도 받는 사실 {alone} — 위에 세지 않았다. 그 폴더에 실행 전부터 있던 것이 얼마였는지는 기록에 없다")
    assert not any(v[2] for v in tally.values())


if __name__ == "__main__":
    gc.disable()
    search() if "--pieces" in sys.argv else main("".join(a for a in sys.argv[1:] if a in ("가", "나", "다", "마")) or "가나다마")
