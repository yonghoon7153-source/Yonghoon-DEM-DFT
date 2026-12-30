"""2b 구현 요청서 v6 의 계산 근거 7 — 무작위 실행 기록. 구현이 아니다.

judge_model_v6.py 와 facts_v6.py 의 기록은 일어난 일을 손으로 고른 것이다. 여기서는 일어난 일을 번호 (seed) 마다 무작위로 정해 셋을 본다.
  A. 정상 실행 — 거부가 없어야 한다 (보류는 걸린 확인마다 세어 적는다). 섞는 것: 멈추지 않음 · 감시와 규칙이 멈추는 까닭들 · 시작하지 않은 마지막 wave / 작업자마다 다른 진도 / 평가 하나의 시간 · 표본에 걸린 시간 ·
     늦게 온 시작 통지 · 읽는 것보다 빨리 쌓이는 통지 · 끝내라는 신호를 듣지 않거나 끝나지 않는 작업자 · 끝까지 비우지 못한 큐 · 죽으며 남긴 긴 글 / 평가가 없는 행 · 평가 뒤 오류로 끝난 행 · 허용을 넘은 점 / 증인이 없거나 분모가 0 이라 건너뛴 ρ / 멈춘 바로 뒤에 온 구조 오류 · 첫 통지가 실패한 부분 기록 /
     끝에서 달라진 입력 · 늦은 반환 · 끝 기록을 쓴 뒤에 넘긴 시각 · 처음의 산출 크기 · 상한을 넘은 산출 (wave 뒤 · 끝 기록의 앞과 뒤 · launcher) · 행과 무관하게 적힌 몇 마디
  B. 같은 실행에 변조 하나 — 적힌 항목이 거부이거나, 바탕에 없던 확인이 걸린 보류여야 한다. 변조는 기록의 사본끼리 (STORE_A · ROWS_A · 감시 줄) 맞춰 바꾼다
  C. 일어난 일 하나만 다른 두 실행의 칸을 섞은 기록 — '받음' 이 되지 않아야 한다 (둘 가운데 하나라도 그대로 보류인 짝은 쓰지 않는다)

기록은 모두 `folder` 가 짓는다. 멈춘 까닭과 시각은 여기서 정하지 않고 감시 루프의 모사 (loop_v6.py) 가 낸 것을 센다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/random_runs_v6.py [실행 수 — 없으면 600 [첫 번호]]"""
import functools
import gc
import importlib.util
import multiprocessing
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = load("judge_model_v6")
F = load("facts_v6")
LOOP = J.LOOP
FIRST = [u for u in J.SMALL if u.split("|")[0] in ("J_V", "J_D")]
RHO = [u for u in J.SMALL if u.startswith("rho|")]
MIX = ("행", "첫 wave 에서 멈춘 실행", "ρ 를 하나라도 건너뛴 실행", "평가가 없는 행이 든 실행", "돌려받은 부분 기록", "돌려받지 못한 행", "인계할 unit 이 없는 실행", "끝 기록을 쓴 뒤에 무효가 된 실행",
       "통지를 5 s 넘게 뒤에 읽었거나 잃은 실행", "큐가 통지를 잃은 실행", "신호를 듣지 않은 작업자를 기다린 실행", "끝나지 않은 작업자가 남은 실행", "큐를 끝까지 비우지 못한 실행", "산출이 상한을 넘은 실행")


def crashed(s, n=9216):
    """작업자 1 이 잡지 못한 예외로 죽으며 stderr 에 글을 적는다."""
    return {"died": {1: (s.at, 1)}, "others": ((s.at - 0.002, n, True),)}


STOPS = {"nothing": J.nothing_else, "memory": J.memory, "late": J.late_sample, "failed": J.failed_sample, "slow_disk": J.slow_disk, "disk": J.disk, "died": J.worker_died, "crashed": crashed,
         "broke": J.worker_broke, "raised": J.rule_raised, "error": J.rule_error}                             # 네 작업자가 다음 작업을 하던 wave 에서 일어난 일


def astray(what, seed):
    """큐가 통지를 잃었다 (작업자도 감시도 모른다) — 어느 것인지는 wave 의 작업 가운데서 고른다. "silent" 는 통지를 보내는 가닥이 뜨지 못한 작업자다."""
    def f(s):
        g = random.Random(f"{seed} 잃음 {s.k}")
        w, tid = str(g.randrange(4)), g.choice([x["task_id"] for x in s.tasks])
        return J.silent(s) if what == "silent" else {"lose": {"worker_start": {("worker_start", w)}, "worker_end": {("worker_end", w)}, "returned": {("returned", tid)}, "done": {("done", tid)},
                                                             "both": {("start", tid), ("done", tid)}}[what]}
    f.astray = what
    return f


GOES_ON, ENDS_IT = ("worker_start", "returned", "done", "both"), ("worker_end", "silent")      # 잃어도 wave 를 끝까지 도는 것 · 말없이 끝난 작업자로 보여 멈추는 것
HAPPENS = {"slow": J.slow_evaluations, "over": J.just_over, "unseen": J.seen_too_late, "left": J.leftover_process}      # 작업이 모두 끝나는 (또는 비용 규칙이 멈추는) wave 에서 일어난 일
TOLD = (("구조 오류: .*\\(ours · stop_rule\\)", "규칙이 던진 예외"), ("구조 오류: .*\\(worker ", "작업자 자신의 예외"), ("구조 오류: ", "작업의 구조 오류"), ("메모리 표본 ", "메모리 상한"),
        ("메모리 (늦은|첫) ", "늦은 메모리 표본"), ("메모리 감시 실패", "메모리 표본의 예외"), ("(메모리|디스크) 공백", "확인한 공백"), ("디스크 표본: ", "디스크 한도"), ("작업자 [0-3] ", "비정상 종료"),
        ("비용 중단", "비용 투영"), ("StopRule_A 내부", "규칙 안의 예외"), ("unit .* 초과 \\(진행 중\\)", "진행 중 900 s 초과"), ("unit .* 초과 \\(완료 하한\\)", "완료 하한 900 s 초과"),
        ("unit .* 미확인", "늦게 본 900 s"), ("단계 경계 — 남은 ", "마지막 wave 를 부르지 않음"), ("단계 경계 — .*전에 시작하지", "시작하지 못한 wave"), ("단계 경계", "측정 마감"),
        ("runner_a 사후 검사", "사후 검사"))


PILED = 0.25                                                           # 통지가 쌓이는 실행의 비율


def told(g):
    return "멈추지 않음" if g is None else next(name for head, name in TOLD if re.match(head, g))


# ================================================================ 1. 정상 실행
def noisy(cause, tasks_late, slow, seed, piled=(0.0, LOOP.INF), more=None):
    """그 wave 의 원인에 더한 여느 어긋남 — 표본마다 걸린 시간과, 몇 작업의 늦은 시작 통지. piled = (한 바퀴에 더 드는 시간, 큐의 관이 담는 통지의 수) · more = 멈춘 뒤의 작업자와 큐에서 일어난 일."""
    drag, pipe = piled

    def f(s):
        s.base = {**s.base, "pipe": pipe, "rss": lambda k, now: (870000000, 0.0002 + drag, None), "disk": lambda k, now: (LOOP.AS_IT_IS, 0.0002, None)}      # 원인이 때를 정하려고 먼저 돌려 보는 것도 같은 간격으로 돈다
        c, g = dict(cause(s)), random.Random(f"{seed} {s.k}")
        for key, big in (("rss", slow), ("disk", 2 * slow)):
            own, plain = c.get(key), {"rss": lambda k: 870000000 + 4096 * g.randrange(4000), "disk": lambda k: LOOP.AS_IT_IS}[key]
            least = 0.0002 + drag * (key == "rss")
            c[key] = lambda k, now, own=own, plain=plain, big=big, least=least: own and own(k, now) or (plain(k), least + big * g.random() ** 6, None)
        c.update(more or {})
        if g.random() < 0.1:                                           # 바깥 단계 실행기가 같은 폴더에 쓰는 두 파일
            c["others"] = (*c.get("others", ()), (s.t0 + g.random() * max(s.begins.values(), default=1.0), LOOP.WATCH_BYTES, False))
        c["late"] = {**{t: 0.002 + 3.0 * g.random() ** 4 for t in g.sample(sorted(s.begins), min(tasks_late, len(s.begins)))}, **c.get("late", {})}
        return c
    f.astray = getattr(cause, "astray", None)
    return f


LOST = ("J_V", "J_D")


def normal(g):
    """→ (built 의 인자, 돈 ρ). 실행기의 차례 (첫 wave → ρ 하나씩 · 멈추면 뒤의 ρ 는 미실행) 를 따른다."""
    hide, spoil = {}, {}
    for u in RHO:
        x, dep = g.random(), f"{g.choice(('J_V', 'J_D'))}|A0|{u.split('|')[2]}"
        if x < 0.24:                                                  # 이 ρ 는 선행 조건을 채우지 못한다
            hide[u] = J.PRE
            spoil[dep] = None if x < 0.12 else g.randrange(128)      # None = 유효한 증인이 하나도 없음 · 번호 = 그 행의 값이 0
    ran = [u for u in RHO if u not in hide]
    seed = g.random()
    never, early, failed, out = g.choice((0, 0.002, 0.05)), g.choice((0, 0.01, 0.1)), g.choice((0, 0.01, 0.2)), g.choice((0, 0.01))
    place = random.Random(f"{seed} 같은 곳")
    there, those = place.choice(FIRST), set(place.sample(range(1, 128), place.choice((0, 0, 2, 5, J.SAME_ENDS - 1))))      # 시작점이 다른데 비트까지 같은 점에서 끝난 행들
    corner, met = place.choice([u for u in FIRST if "|A0|" in u]), set(place.sample(range(1, 128), place.choice((0, 0, 0, 12, 60))))      # 꼭짓점 하나에서 함께 끝난 행들
    zero, held = {(int(u.split("|")[2]), n) for u, n in spoil.items() if n is not None}, set()      # held = 멈출 때 하던 작업의 (상자, run) — 불리지 않는 작업이면 곧바로 끝났을 것이다

    def luck(*key):
        """같은 일을 함께 겪는 행은 같은 수를 받는다 — 중지의 꼴을 바꿔도 같은 행은 같다."""
        return random.Random(f"{seed} {key}").random()

    def failed_together(r, n):
        """처음 아홉 안의 n 째 평가에서 끝난 행 — 자료 행 · 상자 · run 이 같은 셋이 함께 겪고, 앞의 점마다 어느 성분이 유한하지 않았는지도 함께 겪는다 (ρ 는 어느 하나라도 그러면 유한하지 않다)."""
        J.solver_error(r, n)
        same = (r["region"], r["row"], r["run_id"])
        if n == 2 and luck(*same, "두 번") < 0.5:                      # 첫 평가와 새로 평가한 시작점이 모두 선형 계산 오류였다 — 마친 평가가 없다
            r["error"].update(type="LinAlgError")
        else:
            lost = [[luck(*same, k, d) < 0.2 for d in LOST] for k in range(n - 1)]
            r["n_nonfinite"] = sum(any(two) if r["objective"] == "rho" else two[r["objective"] == "J_D"] for two in lost)

    def failed_alone(r, n):
        """아홉을 다 마친 뒤에 끝난 행 — 뒤의 평가에서 유한하지 않은 값을 몇 번 만났을 수 있다. 꼭 아홉에서 끝났으면 최적화기 자신의 오류다."""
        J.solver_error(r, n)
        r["n_nonfinite"] = int(luck(r["task_id"], "뒤") * max(1, n - J.POINTS))
        linear = luck(r["task_id"], "종류") < 0.3
        if n == J.POINTS:
            (J.while_iterating if linear else J.its_own_error)(r)
        if linear:
            r["error"].update(type="LinAlgError")

    def tweak(r):
        bad, run, x = spoil.get(r["unit"], -1), r["run_id"], luck(r["task_id"])
        shared, first9 = luck(r["region"], run), luck(r["region"], r["row"], run)      # 한 번도 불리지 않는 것은 상자와 run 이, 처음 아홉 평가의 오류는 거기에 자료 행까지 같은 행이 함께 겪는다
        if shared < never and run not in {n for _, n in zero} and (r["region"], run) not in held:
            J.solver_error(r, 0)
        elif first9 < early and (r["row"], run) not in zero and (r["region"], run) not in held:
            failed_together(r, 1 + int(first9 * 1e6) % J.POINTS)
        elif bad is None:
            J.solver_error(r, 12)
        elif bad == run:
            J.at_point(r, [r["x"][0] + 2e-3, *r["x"][1:]])
            r.update(value=0.0, fun=0.0)
        elif first9 > 1 - out / 2 and run and (r["row"], run) not in zero and (r["region"], run) not in held and r["objective"] in ("rho", LOST[int(first9 * 1e6) % 2]):
            J.no_value(r, LOST[int(first9 * 1e6) % 2])                 # 첫 평가부터 한 성분이 NaN 이던 시작점 — 그 성분의 행과 ρ 의 행이 함께 겪는다
            if r["components"]:                                        # 다른 성분은 거기서 값이 있었다 — 그 성분만 보는 행은 그보다 작은 값을 돌려받았어야 하므로 (같으면 시작점이 남는다) 어느 행의 값보다도 크게 적는다. 가장 큰 것은 꼭짓점의 3.0 이다
                r["components"][LOST[1 - int(first9 * 1e6) % 2]] = 4.0
        elif x < failed:
            failed_alone(r, J.POINTS + int(x * 1e6) % 41)
        elif x > 1 - out and run and J.never_inside(r):
            J.over_the_gap(r)
        elif r["unit"] == there and run in those:
            J.one_place(those, there)(r)
        elif r["unit"] == corner and run in met:
            J.at_the_corner(met, unit=corner)(r)

    tweak.held, tweak.zero = held, {n for _, n in zero}                # 두 실행을 섞을 때 건드리지 않을 행 (`neighbour`)
    dl, odd, y, z = J.deadlines(), {"words": tuple(g.randrange(240) for _ in range(3))}, g.random(), random.Random(f"{seed} 크기")
    if y < 0.04:
        dl["t_rec0"] = dl["D_clean"] + 900.0 * g.random()
    elif y < 0.08:
        odd["last_time"] = dl["D_rec"] + 60.0 * g.random()
    where = z.choice(("p6", "before", "after", "check4")) if z.random() < 0.08 else None      # 상한을 넘는 때 — 끝 기록은 14 KB 쯤, launcher 의 두 글은 3.7 KB 쯤이라 그 앞에서는 넘지 않는다
    sizes = {"full": (where, 1 + z.randrange({"p6": 6000, "before": 20_000_000, "after": 13000, "check4": 3000}[where]))} if where else {"first": J.CELLS * LOOP.BLOCK + z.choice((0, z.randrange(1_000_000), z.randrange(50_000_000)))}      # 처음의 stderr 는 이미 있다
    sizes["words"] = {n: (z.randrange(240), z.randrange(240)) for n in range(1, 9)}
    kind = g.choice(("none", "none", "none", "partials", "partials", "uncalled", "never", "short", "short", *STOPS, *HAPPENS))
    u = random.Random(f"{seed} 잃은 통지")
    away = u.choice(GOES_ON if kind == "none" else ENDS_IT) if kind in ("none", "slow") and u.random() < 0.4 else None      # 큐가 통지를 잃은 실행
    kind = "none" if kind in ("uncalled", "never", "short") and not ran else kind
    kw = {**sizes, "hide": hide, "tweak": tweak, "changed": ("scripts/reil_p0.py",) * (g.random() < 0.04), "dl": dl, "odd": odd, "wall": functools.partial(J.pace, c=g.choice((0.0006, 0.0039, 0.011)))}
    if kind == "unseen" or kind == "uncalled" and where == "p6":       # 900 s 까지 돌아야 하는 실행 (한도를 넘길 폴더에서는 디스크 표본이 먼저 멈춘다) · 남은 시간이 없어 다음 wave 를 부르지 않은 실행 (용량으로 멈췄으면 그것이 까닭이다)
        kw.pop("full", None)
    slow, late = g.choice((0.0, 0.3, 1.2)), g.choice((0, 0, 1, 7))
    q, piled, hasty = random.Random(f"{seed} 쌓임"), (0.0, LOOP.INF), {}
    if kind not in ("never", "slow", "over", "unseen") and q.random() < PILED:      # 작업이 0.01 – 0.13 s 에 끝나고 감시의 한 바퀴는 0.01 – 0.06 s 가 든다
        piled, hasty = (q.choice((0.012, 0.03, 0.06)), q.choice((6, 24, 90))), {"wall": functools.partial(J.pace, c=q.choice((0.0001, 0.00025, 0.0006)))}
    if kind in ("none", "uncalled"):
        if kind == "uncalled":
            kw.update(uncalled=True, rest=60.0 * g.random())
        k = g.randrange(1 + len(ran)) if kind == "none" else 0
        if away in ("done", "both") and k == 0:                        # 첫 wave 의 unit 하나가 다 끝나지 않으면 거기에 기대는 ρ 를 돌리지 못한다 — 뒤의 wave 에서 잃은 것으로 한다
            k, away = (u.randrange(1, 1 + len(ran)), away) if ran else (0, "returned")
        return dict(kw, happens={k: noisy(astray(away, seed) if away else J.nothing_else, late, slow, seed, piled)}, **{"wall": kw["wall"], **hasty}), ran
    k = g.randrange(kind in ("never", "short"), 1 + len(ran))          # 멈춘 wave — 0 이 첫 wave (거기서 하나도 시작하지 못하면 볼 시작점이 없어 거부한다 — 8 `nothing_checked`)
    ran, gone = ran[:k], ran[k:]
    hide.update(dict.fromkeys(gone, J.PRE))
    if kind == "never":
        return dict(kw, rest=60.0001 + 30.0 * g.random(), happens={k: J.never_ready}), ran
    if away:
        return dict(kw, happens={k: noisy(astray(away, seed), late, slow, seed, piled)}, **hasty), ran
    if kind in HAPPENS:                                                # 비용 규칙은 적격 표본 여덟부터 본다 — 오류로 끝난 행이 많아도 여덟은 넘는다
        return dict(kw, happens={k: noisy(HAPPENS[kind], late if kind == "left" else 0, slow if kind == "left" else 0.0, seed, piled)}, **{"wall": functools.partial(J.pace, c=0.0006), **hasty}), ran
    start = 128 * (len(FIRST) + k - 1) if k else 0
    counts = [g.randrange(1 + (128 * (1 if k else len(FIRST))) // 4) for _ in range(4)]       # 작업자마다 진도가 다르다 (다 끝낸 작업자도 있다)
    if min(counts) == 32 * (1 if k else len(FIRST)):
        counts[g.randrange(4)] = 0
    busy = [start + 4 * n + w for w, n in enumerate(counts) if n < 32 * (1 if k else len(FIRST))]
    held.update(((FIRST[t // 128] if not k else RHO[0]).split("|")[1], t % 128) for w, n in enumerate(counts) for t in (start + 4 * n + w, start + 4 * (n - 1) + w) if start <= t < start + 128 * (1 if k else len(FIRST)))
    g.shuffle(busy)
    n = g.randrange(1, len(busy) + 1) if kind == "partials" else g.choice((0, 0, 0, 1))
    if kind == "short":
        kw.update(rest=60.0001 + 60.0 * g.random(), wall=functools.partial(J.pace, c=0.0002))
    stop = g.choice((J.nothing_else, J.all_see_the_deadline)) if kind == "short" else STOPS.get(kind, J.nothing_else)
    if kind == "crashed":
        stop = functools.partial(crashed, n=z.randrange(16000))
    if kind in STOPS and kind not in ("nothing", "broke") and g.random() < 0.2 and 2 in {t % 4 for t in busy} and not n:
        stop = J.one_finishes_after(stop)
    if kind in ("broke", "died", "crashed") and 1 not in {t % 4 for t in busy}:
        stop = J.nothing_else                                          # 작업자 1 이 이미 끝났다
    w, end = z.choice(busy) % 4, z.random()                            # 하던 작업이 있어 감시가 끝내야 하는 작업자
    more = {**({"stubborn": (w,)} if end < 0.12 else {"lingers": (w,)} if end < 0.18 else {}), **({"garbled": True} if z.random() < 0.06 else {})}
    kw.update(stop_wave=k, stop=noisy(stop, late, slow, seed, piled, more), done_first=tuple(counts), **hasty)
    if stop is J.worker_broke:
        busy = [t for t in busy if t % 4 != 1]
        n = min(n, len(busy))
    if n:
        ps = {t: g.choice((0, 0, 1, 2, 30, 30)) for t in busy[:n]}
        kw.update(partials=ps, afterwards=kind != "partials" or g.random() < 0.15, errors={t: broken(g, m, not k or never_kept(t % 128)) for t, m in ps.items()})
    return kw, ran


def never_kept(run):
    """ρ (영역 A0) 의 그 시작점에서 처음 아홉 점이 모두 간격 제약을 어기는가."""
    seed, i = divmod(run, 64)
    return J.never_inside({"region": "A0", "x0": J.MAT["npy"][J.npy_name("A0", seed)][i]})


def broken(g, n, odd):
    """평가 n 번 뒤에 멈춘 구조 오류 — 최적화 중 · 재평가 · 라벨 · 우리 코드 · 분류하지 못한 종료 (odd 일 때만 — ρ 에서는 제약을 어긴 점을 돌려받은 것만 짓는다. 값을 잃은 것이면 J_V 나 J_D 의 행도 바뀌어야 한다. 최적화기는 아홉 번은 평가해야 돌아오므로 그보다 적으면 최적화 중이거나 세기 전이다). 모르는 옵션의 경고로 멈춘 것은
    정상이 아니라 거부하는 기록이다."""
    e = g.choice((J.STOP_ERROR, J.SHORT_OF_MEMORY, *[J.IN_UTIL] * (n > 0), *[J.IN_THE_SOLVER] * (n > J.POINTS)))
    more = [dict(e, stage="ours", origin="ours", traceback=[]), *([J.WHILE_COPYING, dict(e, stage="reeval", origin="ours", traceback=[]), dict(e, stage="label", origin="ours", traceback=[]), *([J.UNCLASSIFIED] * odd)] if n else [])]
    return e if g.random() < 0.6 or 0 < n < J.POINTS else g.choice(more)


def built(kw):
    """실행 기록 — `folder` 의 인자에 full = (어디를 잴 때, 상한을 넘는 바이트) 가 있으면 그만큼 찬 폴더에서 시작한 실행이다."""
    where, over = kw.get("full") or (None, 0)
    kw = {k: v for k, v in kw.items() if k != "full"}
    if where is None:
        return J.folder(**kw)
    sizes = J.sizes_of(J.folder(**kw))                                 # 얼마나 느는지는 끝난 행의 수로 정해진다
    return J.folder(**kw, first=LOOP.FIRST_SIZE + J.LIMITS["disk_new"] + over - sizes[where if where in sizes else max(k for k in sizes if k[1] == "p6")])


def finish(rec, kw, g):
    """folder 가 만들지 않는 것 — 마지막 평가를 알리다가 실패해 감시의 하한이 하나 적은 부분 기록."""
    back = {r["task_id"] for rs in rec["STORE_A"]["phase_a"].values() for r in rs if "structural_partial" in r}
    for t, n in dict(kw.get("partials", ())).items():
        if n and g.random() < 0.2 and t in back:
            J.on_row(rec, t, lambda r, n=n: r.__setitem__("n_eval_observed", f"≥ {n - 1} · 미확인"))
    return rec


def behind(rec):
    """통지를 5 s 넘게 뒤에 읽었거나, 읽지 못하고 멈춘 wave 가 있는가 — 멈춘 때보다 5 s 넘게 앞서 멈출 일이 났거나, 작업자의 마지막 일이 그보다 앞이다."""
    for ln in (ln for ln in rec["SUPERVISOR_A"] if ln["supervise_called"]):
        told = [e["t"] - ln["t0"] for e in ln["structural"]] + ([max(x["t"] for x in ln["worker_end"].values()) - ln["t0"]] if len(ln["worker_end"]) == 4 else [])
        rows = [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]]
        for w in {0, 1, 2, 3} - {int(w) for w in (*ln["worker_end"], *ln["worker_deadline"])}:
            mine = [r for r in rows if r["worker"] == w and r["state"] != "NOT_STARTED"]
            if mine and all(r["state"] == "COMPLETED" and LOOP.number(r["t_end"]) for r in mine) and len(mine) < sum(r["worker"] == w for r in rows):
                told.append(max(r["t_end"] for r in mine) - ln["t0"])
        if any(ln["t_stop"] - t > LOOP.WIDTH for t in told):
            return True
    return False


def lost_a_notice(kw):
    """큐가 통지를 잃은 실행인가 — `noisy` 가 감싼 원인에 적혀 있다."""
    return any(f.astray for f in (kw.get("happens") or {}).values() if hasattr(f, "astray"))


# ================================================================ 2. 변조 — f(기록, 인자, 멈춘 까닭, 돈 ρ, g) 는 고칠 자리가 없으면 None 을 돌려준다
def some(rec, g, pick):
    rs = [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if pick(r)]
    return g.choice(rs)["task_id"] if rs else None


def ended(r):
    return r["state"] == "COMPLETED"


def seen(r):
    return ended(r) and r["n_eval"] > 0


def unseen(r):
    return ended(r) and r["n_eval"] == 0


def returned(r):
    return ended(r) and r["termination"] != "solver_error"


def row(pick, fn):
    """고른 행 하나를 두 파일에서 함께 바꾼다."""
    def f(rec, kw, stop, ran, g):
        t = some(rec, g, pick)
        if t is None:
            return None
        s = g.random()
        J.on_row(rec, t, lambda r: fn(r, random.Random(s)))
        return rec
    return f


def part(fn, pick=lambda q: True):
    """돌려받은 부분 기록 하나를 세 곳에서 함께 바꾼다."""
    def f(rec, kw, stop, ran, g):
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


def units_swapped(rec, kw, stop, ran, g):
    a, b = g.sample(range(len(FIRST)), 2)
    pa, rows = rec["STORE_A"]["phase_a"], rec["ROWS_A"]["rows"]
    pa[FIRST[a]], pa[FIRST[b]] = pa[FIRST[b]], pa[FIRST[a]]
    x, y = rows[a * 128:(a + 1) * 128], rows[b * 128:(b + 1) * 128]
    rows[a * 128:(a + 1) * 128], rows[b * 128:(b + 1) * 128] = y, x
    return rec


def in_a_unit(fn):
    """첫 wave 의 unit 하나에서 완료 행이 둘 이상이면 그 행 묶음을 두 파일에서 함께 바꾼다."""
    def f(rec, kw, stop, ran, g):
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


def stop_erased(rec, kw, stop, ran, g):
    if stop is None:
        return None
    ln = rec["SUPERVISOR_A"][-1]
    ln["global_stop_returned"] = rec["END_RECORD"]["runner"]["persistent_stop"] = None
    if "global_stop" in ln:
        ln["global_stop"] = None
    return rec


def line_erased(rec, kw, stop, ran, g):
    if len(rec["SUPERVISOR_A"]) < 2:
        return None
    ln, run = rec["SUPERVISOR_A"].pop(), rec["END_RECORD"]["runner"]
    rec["END_RECORD"]["waves"] -= 1
    run.update(calls=run["calls"] - 1, supervisor_lines=run["supervisor_lines"] - 1, supervise_calls=run["supervise_calls"] - ln["supervise_called"])
    return rec


def handoff(source, to):
    def f(rec, kw, stop, ran, g):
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


def denominator(rec, kw, stop, ran, g):
    if not ran:
        return None
    d = rec["STORE_A"]["rho_denominators"][g.choice(ran)]
    d[g.randrange(2)] *= 1.5
    return rec


def rho_hidden(rec, kw, stop, ran, g):
    """까닭 없이 숨긴 ρ — 멈추지 않은 실행에서 돈 ρ 하나를 처음부터 미실행으로 적고 나머지를 모두 거기에 맞춘 기록."""
    return built(dict(kw, hide={**kw["hide"], g.choice(ran): J.PRE}, happens=None)) if stop is None and ran else None


def rho_forced(rec, kw, stop, ran, g):
    """앞 조건이 없는데 돌렸다고 적은 ρ."""
    if stop is not None or not kw["hide"]:
        return None
    u = g.choice(sorted(kw["hide"]))
    return built(dict(kw, hide={k: v for k, v in kw["hide"].items() if k != u}, happens=None))


def fewer(q, g):
    q["n_eval"] = 0


def set_at(*path, value):
    def f(rec, kw, stop, ran, g):
        J.put(*path, value=value)(rec)
        return rec
    return f


def old_options_in(rec, kw, stop, ran, g):
    rec[g.choice(("HEADER", "STORE_A", "END_RECORD"))]["options"]["passed"] = dict(J.OPT, initial_tr_radius="1.0")
    return rec


def rule_changed(rec, kw, stop, ran, g):
    if not rec["RULE_A"]["rules"]:
        return None
    g.choice(rec["RULE_A"]["rules"])["params"]["maxfev"] = 4000
    return rec


def rule_erased(rec, kw, stop, ran, g):
    rules = rec["RULE_A"]["rules"]
    if not rules:
        return None
    rules.pop(g.randrange(len(rules)))
    return rec


def old_radius(r, g):
    r["options_received"] = dict(J.OPT, initial_tr_radius="1.0")


def entry_erased(rec, kw, stop, ran, g):
    es = rec["SUPERVISOR_A"][-1].get("structural") or []
    ts = [e for e in es if e["task_id"] is not None]
    if not ts:
        return None
    es.remove(g.choice(ts))
    return rec


def loop_of(pick):
    """부른 wave 하나를 골라 그 감시 줄과 규칙 기록의 두 사본을 바꾼다."""
    def f(rec, kw, stop, ran, g):
        k = g.choice([i for i, ln in enumerate(rec["SUPERVISOR_A"]) if ln["supervise_called"]])
        return pick(rec, k, rec["SUPERVISOR_A"][k], J.rules_of(rec, k), g) and rec
    return f


def tick_changed(rec, k, ln, ones, g):
    """tick 하나의 수 하나를 1 만큼 — 규칙 기록의 두 사본에서 함께."""
    good = [i for i, t in enumerate(ones[0]["ticks"]) if t[0] is not None]
    if not good:
        return None
    i, j = g.choice(good), g.choice((1, 2, 3, 4, 6))
    for one in ones:
        one["ticks"][i][j] += 1
    return True


def tick_erased(rec, k, ln, ones, g):
    if len(ones[0]["ticks"]) < 3:
        return None
    i = g.randrange(1, len(ones[0]["ticks"]) - 1)
    for one in ones:
        one["ticks"].pop(i)
        one["n_calls"] -= 1
    return True


def sample_erased(rec, k, ln, ones, g):
    """메모리 표본 하나를 지우고 요약 두 곳을 맞춘다."""
    xs = ln["samples"]["rss"]
    if len(xs) < 3:
        return None
    xs.pop(g.randrange(1, len(xs) - 1))
    J.sums(rec, k)
    return True


def worker_renamed(rec, k, ln, ones, g):
    if not ln["worker_end"]:
        return None
    w = g.choice(sorted(ln["worker_end"]))
    ln["worker_end"]["4"] = ln["worker_end"].pop(w)
    return True


def stopped_later(rec, k, ln, ones, g):
    """멈춘 시각만 0.01 s 뒤로 — 중단 행의 지난 시간과 맞지 않는다."""
    if not any(r["state"] == "STARTED_INTERRUPTED" for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]):
        return None
    ln["t_stop"] += 0.01
    return True


def one_argument(rec, kw, stop, ran, g):
    """명령줄 인자 하나의 값을 — 자식과 launcher 의 기록에서 함께 (봉인의 해시를 준 인자는 옵션 항목의 몫이라 뺀다)."""
    J.argument(g.choice([f for f in J.FLAGS if f != "--seal-manifest-sha256"]), "0" * 64)(rec)
    return rec


def one_file_hash(rec, kw, stop, ran, g):
    """파일 하나의 sha256 을 표 하나에서만."""
    where = g.choice((rec["PRECHECK"]["modules"], rec["PRECHECK"]["extra_executed"], rec["PRECHECK"]["frame"]["rows"], rec["META"]["postcheck"]["modules"], rec["HEADER"]["sources"]["files"]))
    where[g.choice(sorted(where))]["sha256"] = "0" * 64
    return rec


def one_less_alive(rec, k, ln, ones, g):
    """끝나지 않은 작업자의 수를 하나 다르게 — 기다린 시간과 맞지 않는다."""
    ln["owned_alive_after"] += 1 if ln["owned_alive_after"] == 0 else -1
    return True


def smaller_in_the_end(rec, kw, stop, ran, g):
    """끝에서 잰 두 크기를 함께 줄임 — 쓴 파일의 길이보다 덜 늘었다."""
    n = 1 + g.randrange(5_000_000)
    rec["RUN_A"]["record"]["output_bytes_after"] -= 1100 + n
    rec["META"]["check4"]["bytes"] -= 1100 + n
    return rec


def another_stderr(rec, kw, stop, ran, g):
    """stderr 파일이 적힌 것보다 크거나 작다."""
    rec["mat"]["stderr_bytes"] += g.choice((-1, 1)) * (1100 + g.randrange(100_000))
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
    "멈추지 않은 실행에 시작 안 한 행": (START, lambda rec, kw, stop, ran, g: row(ended, not_started)(rec, kw, stop, ran, g) if stop is None else None),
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
    "부분 기록의 시작점과 첫 인자를 같이 옮김": (START, part(move("x_base", "x_first"), lambda q: q.get("n_eval", 0) > 0)),
    "부분 기록의 평가 수를 0 으로 적음": (START, part(fewer, lambda q: q.get("n_eval", 0) > 0)),
    "감시 줄의 부분 기록을 지움": (START, entry_erased),
    "행의 부분 기록을 지움": (START, row(lambda r: "structural_partial" in r, lambda r, g: r.pop("structural_partial") and None)),
    "한 행의 옵션을 옛 반경으로": (BIND, row(ended, old_radius)),
    "부분 기록의 옵션을 옛 반경으로": (BIND, part(old_radius)),
    "한 기록의 옵션을 옛 반경으로": (BIND, old_options_in),
    "비용 규칙 하나의 maxfev 를 바꿈": (BIND, rule_changed),
    "비용 규칙 하나를 지움": (BIND, rule_erased),
    "식별의 세대를 옛 이름으로": (BIND, set_at("HEADER", "identity", "options_generation", value="cobyqa-opts-v1")),
    "STORE_A 의 스키마를 v1 으로": (BIND, set_at("STORE_A", "schema", value="reil-c4a-store-a-v1")),
    "tick 하나의 수를 바꿈": (START, loop_of(tick_changed)),
    "tick 하나를 지우고 수를 맞춤": (START, loop_of(tick_erased)),
    "메모리 표본 하나를 지우고 요약을 맞춤": (START, loop_of(sample_erased)),
    "끝을 알린 작업자의 번호를 바꿈": (START, loop_of(worker_renamed)),
    "멈춘 시각만 옮김": (START, loop_of(stopped_later)),
    "명령줄 인자 하나를 두 기록에서 바꿈": (START, one_argument),
    "파일 하나의 해시를 표 하나에서 바꿈": (START, one_file_hash),
    "평가한 행의 경고를 하나 더 셈": (START, row(seen, lambda r, g: r.update(warnings_n_total=r["warnings_n_total"] + 1))),
    "프로세스 시간을 걸린 시간보다 길게 적음": (START, row(ended, lambda r, g: r.update(cpu=r["wall"] + 1.0 + 9.0 * g.random()))),
    "끝나지 않은 작업자의 수를 바꿈": (START, loop_of(one_less_alive)),
    "끝에서 잰 산출의 크기를 줄임": (START, smaller_in_the_end),
    "돌아온 행을 재평가의 오류로 적음": (START, row(returned, lambda r, g: J.not_reevaluated(r))),
    "돌려준 점을 상자 밖으로 옮김": (START, row(returned, lambda r, g: J.at_point(r, [J.box_of(r["region"])[1][0] + 1e-9, *r["x"][1:]]))),
    "stderr 파일의 크기가 적힌 것과 다름": (START, another_stderr),
}


RARE = {                                                               # 드문 실행에만 넣을 수 있는 변조 → 그런 실행인가. 그런 실행이 나오면 둘에 한 번은 이 가운데서 돌아가며 고른다
    "앞 조건이 없는 ρ 를 돌림": lambda kw, stop, ran, n: stop is None and kw["hide"],
    "ρ 를 까닭 없이 숨김": lambda kw, stop, ran, n: stop is None and ran,
    "멈추지 않은 실행에 시작 안 한 행": lambda kw, stop, ran, n: stop is None,
    **{k: lambda kw, stop, ran, n: n.get("partials") for k in ("부분 기록의 신원을 바꿈", "부분 기록의 시작점과 첫 인자를 같이 옮김", "부분 기록의 평가 수를 0 으로 적음", "감시 줄의 부분 기록을 지움",
                                                                "행의 부분 기록을 지움", "부분 기록의 옵션을 옛 반경으로")}}


# ================================================================ 3. 일어난 일 하나만 다른 두 실행을 섞기
def neighbour(kw, stop, ran, g):
    """그 실행에서 일어난 일 하나만 바꾼 실행 → (이름, folder 의 인자)."""
    ways, halted = [], kw.get("stop_wave") is not None
    if halted and not kw.get("partials") and "rest" not in kw:
        ways.append(("멈춘 까닭", dict(kw, stop=STOPS[g.choice([k for k in STOPS if k != "broke"])])))
    if halted:
        n = list(kw["done_first"])
        w = g.choice([w for w in range(4) if n[w]] or [0])
        if n[w] and not any(t % 4 == w for t in kw.get("partials") or ()):
            ways.append(("끝난 작업 하나", dict(kw, done_first=tuple(v - (i == w) for i, v in enumerate(n)))))
    if kw.get("partials"):
        t = g.choice(sorted(kw["partials"]))
        e, n = kw["errors"][t], kw["partials"][t]
        few = int(J.called_by(e))                                      # 목적함수 안에서 난 오류는 적어도 한 번은 센 뒤다
        if (e["stage"] == "optimize" or e["stage"] == "ours" and n) and e["type"] not in J.OWN_STOPS:      # 우리 코드의 오류는 한 번도 세기 전이거나 돌려받은 뒤다 — 한 번 평가한 뒤에는 나지 않는다
            ways.append(("부분 기록의 첫 평가", dict(kw, partials={**kw["partials"], t: few if n > few else few + 1})))
        if len(kw["partials"]) > 1:
            ways.append(("돌려받은 부분 기록 하나", dict(kw, partials={k: v for k, v in kw["partials"].items() if k != t})))
    if "t_rec0" not in kw["dl"]:
        ways.append(("늦은 반환", dict(kw, dl=dict(J.deadlines(), t_rec0=J.deadlines()["D_clean"] + 1.5))))
    if not kw["changed"]:
        ways.append(("끝에서 달라진 입력", dict(kw, changed=("scripts/reil_p0.py",))))
    if "full" not in kw and "last_time" not in kw["odd"]:
        ways.append(("끝 기록을 쓴 뒤에 넘긴 용량", dict({k: v for k, v in kw.items() if k != "first"}, full=("after", 1))))
    if halted and kw.get("rest") is None:
        w = g.choice([w for w, n in enumerate(kw["done_first"]) if n < 32 * (1 if kw["stop_wave"] else len(FIRST))])
        ways.append(("끝나지 않은 작업자", dict(kw, stop=lambda s: {**kw["stop"](s), "stubborn": (), "lingers": (w,)})))
        ways.append(("끝까지 비우지 못한 큐", dict(kw, stop=lambda s: {**kw["stop"](s), "garbled": True})))
    unit, run = g.choice(FIRST), g.randrange(1, 128)
    _, region, cell = unit.split("|")
    while (region, run) in kw["tweak"].held or run in kw["tweak"].zero:      # 멈출 때 하던 작업과 평가를 함께하는 행 (그 작업은 이미 여러 번 평가했다) 과, 값이 0 이어서 ρ 를 못 돌리게 만든 행은 두고 다음 run 을
        run = 1 + run % 127                                            # 고른다

    def more(n, *same):
        """그 행과 이 칸들이 같은 행이 모두 평가 n 번 뒤에 오류로 끝난다 — 이미 더 일찍 함께 끝난 행은 그대로 둔다."""
        here = {"unit": unit, "run_id": run, "region": region, "row": int(cell)}

        def tweak(r):
            was = J.clone(r)
            kw["tweak"](was)
            hit = all(r[k] == here[k] for k in same) and (n == 0 or was["n_eval"] > 0 and (n < J.POINTS or was["termination"] == "converged"))
            J.solver_error(r, n) if hit else kw["tweak"](r)
        return dict(kw, tweak=tweak)
    ways.append(("오류로 끝난 행 하나", more(J.POINTS + 3, "unit", "run_id")))
    ways.append(("처음 아홉 평가 안에서 함께 끝난 행들", more(3, "region", "row", "run_id")))
    ways.append(("한 번도 불리지 않은 행들", more(0, "region", "run_id")))
    return g.choice(ways)


def blended(kw, stop, ran, g):
    """→ [(일어난 일, 섞인 이름의 수, 판정)] — 두 실행의 다른 칸을 이름으로 묶어 일부만 옮긴 기록 셋."""
    name, other = neighbour(kw, stop, ran, g)
    try:
        a, b = built(kw), built(other)
    except (AssertionError, StopIteration, KeyError, IndexError):      # 만들 수 없는 짝 (멈춘 wave 의 뒤가 바뀌는 등)
        return []
    kinds = {v[5] for r in (a, b) for v in J.judge(r).values()}
    if "거부" in kinds:
        return [(name, 0, "앞뒤가 맞는 짝이 아니다", ())]
    if "보류" in kinds:
        return [(name, 0, HELD_PAIR, ())]
    names, out = {}, []
    for c in F.diff(a, b):
        names.setdefault(F.pattern(c[0]), []).append(c)
    bound = [n for n in names if not loose(n, stop)]
    for p in (0.2, 0.5, 0.8):
        some_of = [n for n in names if g.random() < p]
        left, moved = [n for n in bound if n not in some_of], [n for n in bound if n in some_of]
        if not left or not moved or all(".exitcodes." in n for n in left):      # 종료 코드는 남은 작업자를 센 뒤에 읽는다 (:362 · :367) — 그것만 그대로인 기록은 다른 정상 기록이다
            continue
        saved = [F.put(a, c[0], c[2]) for n in some_of for c in names[n]]
        said = F.judged(a, J.PIN_SMALL)
        if said == "받음" and any(all(says_nothing(n, names[n]) for n in part) for part in (left, moved)):      # 받아들였는데 그런 칸만 다르다 — 거짓이 아니라 다른 정상 기록이다
            F.undo(saved)
            continue
        out.append((name, len(some_of), said, tuple(some_of) if said == "받음" and len(some_of) < 20 else ()))
        F.undo(saved)
    return out


HELD_PAIR = "그대로 보류인 짝"


def says_nothing(name, changes):
    """그것만 달라도 다른 정상 기록인 칸 — 종료 코드 · 산출의 크기 (폴더에 먼저 있던 것이 들어 있다) · 0.1 ms 도 안 되게 어긋난 시각."""
    return ".exitcodes." in name or name in F.IN_A_SIZE or all(type(x) is type(y) is float and abs(x - y) < 1e-4 for _, x, y in changes)


def loose(name, stop):
    """한쪽으로만 말하는 칸 (오류가 지나온 자리 · 출처 · 글), 벽시계, launcher 가 밖에서 잰 것과 끝난 뒤의 시각 — 그것만 다른 기록은 다른 정상 기록이다 (facts_v6.py 의 `WHY` 에 까닭이 있다).
    멈춘 실행에서는 끝의 stderr 크기도 — 끝내진 작업자가 마지막 점을 다시 평가하던 중이었는지는 적히지 않는다."""
    free = {*F.CLUES, *F.CLOCKS, *F.OUTSIDE, *F.AFTERWARDS, *(F.END_SIZE if stop else [])}
    return bool(set(re.split(r"[.\[\]]+", name)) & free) and not name.endswith("[].message")


# ================================================================ 4. 돌리기
def one(seed):
    g = random.Random(seed)
    LOOP.SALT = 7919 * seed + 1                                        # 실행마다 다른 어긋남
    J.CALM.clear()
    kw, ran = normal(g)
    rec = finish(built(kw), kw, g)
    a = J.judge(rec)
    n = a[START][4] or {}
    stop, called = rec["END_RECORD"]["runner"]["persistent_stop"], [ln for ln in rec["SUPERVISOR_A"] if ln["supervise_called"]]
    mix = (sum(map(len, rec["STORE_A"]["phase_a"].values())), len(rec["SUPERVISOR_A"]) == 1 and stop is not None, any(u in kw["hide"] for u in RHO), bool(n.get("unobserved")),
           n.get("partials", 0), n.get("not_returned", 0), not rec["RUN_A"]["handoff"]["units"], rec["END_RECORD"]["validity"]["valid"] is not rec["RUN_A"]["validity"]["valid"], behind(rec), lost_a_notice(kw),
           any(ln["owned_alive_after"] == 0 and ln["t_return"] - ln["t0"] - ln["t_stop"] > LOOP.GRACE for ln in called), any(ln["owned_alive_after"] for ln in called),
           not all(ln["drain_ok"] for ln in called), rec["META"]["check4"]["bytes"] > J.LIMITS["disk_new"])
    names, rare = list(BREAK), [k for k, fits in RARE.items() if fits(kw, stop, ran, n)]
    first = rare[seed // 2 % len(rare)] if rare and seed % 2 == 0 else names[seed % len(names)]
    names.remove(first)                                                # 변조를 돌아가며 고르고, 바꿀 자리가 없으면 나머지에서 무작위로 고른다
    g.shuffle(names)
    for name in [first] + names:
        item, fn = BREAK[name]
        out = fn(rec, kw, stop, ran, g)
        if out is not None:
            b = J.judge(out)[item]
            break
    was, new = ({at for *_, held in [F.FT.caught({item: v}).get(item, ("받음", ()))] for at in held} for v in (a[item], b))
    noticed = b[5] == "거부" or b[5] == "보류" and bool(new - was)       # 바탕이 이미 보류면 새로 걸린 확인이 있어야 한다
    first = b[1:4] if b[5] == "거부" else next((at for at in b[6] if at not in was), (None, None, None))
    return seed, told(stop), "거부" not in {v[5] for v in a.values()}, mix, name, noticed, (item, b[5], *first[:2]), blended(kw, stop, ran, g) if seed % 2 else [], J.show(a), [at for v in a.values() for at in v[6]]


def safe(seed):
    try:
        return one(seed)
    except Exception as e:  # noqa: BLE001 — 어느 번호에서 났는지 적고 멈춘다
        raise RuntimeError(f"번호 {seed}: {type(e).__name__} {str(e)[:400]}") from e


def main():
    n, start = ([int(v) for v in sys.argv[1:3]] + [600, 0][len(sys.argv[1:3]):])[:2]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        got = pool.map(safe, range(start, start + n), chunksize=8)
    kinds, mix = Counter(r[1] for r in got), [sum(r[3][i] for r in got) for i in range(len(MIX))]
    held = [r for r in got if r[2] and r[9]]
    print(f"A. 무작위 정상 실행 {n} — 받음 {sum(r[2] for r in got) - len(held)} · 보류 {len(held)} · 잘못 거부 {sum(not r[2] for r in got)}")
    for at, k in Counter(at for r in held for at in r[9]).most_common():
        print(f"   보류 · {at[0]} {at[1]}" + (f" ({at[2]})" if at[2] else "") + f" {k}")
    print("   멈춘 꼴: " + " · ".join(f"{k} {v}" for k, v in kinds.most_common()))
    print("   섞인 것: " + " · ".join(f"{k} {v:,}" for k, v in zip(MIX, mix)))
    print(f"B. 같은 실행에 변조 하나씩 {n} (변조의 종류 {len(BREAK)}) — 알아챔 {sum(r[5] for r in got)} (거부 {sum(r[5] and r[6][1] == '거부' for r in got)} · 새로 걸린 보류 {sum(r[5] and r[6][1] == '보류' for r in got)}) · 놓침 {sum(not r[5] for r in got)}")
    for name, (item, _) in BREAK.items():
        hit = Counter(r[6] for r in got if r[4] == name)
        print(f"   {'시작점' if item == START else '옵션'} · {name} {sum(hit.values())}: " + " · ".join(f"{'보류 ' * (kind == '보류')}{no} {nm} {c}" for (_, kind, no, nm), c in sorted(hit.items(), key=str)))
    pairs, idle = ([x for r in got for x in r[7] if (x[2] == HELD_PAIR) is odd] for odd in (False, True))
    taken = [x for x in pairs if x[2] in ("받음", "앞뒤가 맞는 짝이 아니다")]
    print(f"C. 일어난 일 하나만 다른 두 실행을 섞은 기록 {len(pairs)} — 거부 {sum(F.FT.kind(x[2]) == '거부' for x in pairs if x not in taken)} · 보류 {sum(F.FT.kind(x[2]) == '보류' for x in pairs if x not in taken)} · 받음 {len(taken)} (그대로 보류라 쓰지 않은 짝 {len(idle)})")
    for name in dict.fromkeys(x[0] for x in pairs):
        rows = [x for x in pairs if x[0] == name]
        print(f"   {name} {len(rows)}: " + " · ".join(f"{k.replace('start_match ', '')} {v}" for k, v in Counter(x[2] for x in rows).most_common(6)))
    bad = [r for r in got if not r[2] or not r[5]]
    for r in bad[:10]:
        print("   문제:", r[:7], r[8])
    for r in got:
        for x in r[7]:
            if x in taken:
                print("   문제 (섞기):", r[0], r[1], x)
    assert not bad and not taken and all(any(r[4] == name for r in got) for name in BREAK)


if __name__ == "__main__":
    gc.disable()
    main()
