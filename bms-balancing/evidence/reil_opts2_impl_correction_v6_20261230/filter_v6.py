"""2b 구현 요청서 v6 의 계산 근거 — 거부 확인 둘 (§4-7 의 6 `row_result` 의 '돌려준 점' · 7 `twin_rows` 의 '처음 아홉 점') 은 "처음 아홉 점의 값이 무엇이었든 이 행들은 함께 나올 수 없다" 고 말한다.
그 말이 양쪽으로 맞는가 — 나올 수 있는 행을 거부하지 않고, 받는 것은 나올 수 있는가. 그리고 그 식의 조각마다 그것이 틀렸을 때 알아채는 시험이 등록돼 있는가. 구현이 아니다.

두 확인은 최적화기의 원문을 읽고 세웠다. 여기서는 원문의 두 자리를 순수 파이썬으로 글자대로 옮긴다 — 평가한 점을 목록에 거르는 것 (cobyqa/problem.py:819–873) 과 목록에서 돌려줄 점을 고르는 것 (:1192–1296).
  하나. 나올 수 있는 것을 거부하지 않는가 — 무작위로 지은 평가열을 옮긴 거름에 넣고, 나온 행을 모형 (judge_model_v6.py) 의 `best_of_nine` 과 `nine_agree` 에 넣는다. 처음 아홉 점은 봉인 시작점 128 과 상자 둘에서 구한
    것 그대로고, 그 뒤의 점은 상자 안 아무 데나다 (상자의 끝과 그 끝자리 바로 밖 · 간격 제약의 경계 바로 위아래 · 아홉 점 자신도 섞는다). 값에는 NaN · 무한대 · 같은 값을 섞는다. J_V · J_D · ρ 의 행은 처음 아홉 점을 함께
    평가하고 ρ 의 값은 두 성분에서 나온다 (reil_c4_h.py:474–480). 반복을 시작하기 앞에 돌아온 행 (아홉 안의 평가나 아홉 뒤의 모형 짓기에서 난 선형 계산 오류를 최적화기가 받은 것 — 벌점 0 으로 고른다 · main.py:525–576) 과, 아홉 안이나 뒤에서 오류로 끊겨 돌려준 것이 없는 행
    (평가 안에서 · 평가를 마친 뒤 · 어디서인지 적지 못하고 · 작업이 util 안에서 멈춰) 도 섞는다 — 그런 행은 마친 점까지의 비유한의 수만 말한다 (`finished`).
  둘. 행 하나에서는 양쪽이 같은가 — 시작점의 꼴마다 아홉 점의 값의 갈래 (유한 · 무한대 · NaN) 를 놓고 거기에 뒤의 평가를 붙여, 나올 수 있는 결과 (돌려준 점 · 그 값의 갈래 · 평가 수 · 비유한의 수) 를 옮긴 거름으로 모두 낸다.
    그 모임이 식 (`asked` · `some_way`) 이 받는 결과의 모임과 같아야 한다. 뒤의 점은 간격 제약을 지킨 것 · 최적화기의 폭 안에서만 어긴 것 · 가장 어긴 것 · 아홉 점의 어긴 만큼 사이마다의 것 · 아홉 점 자신을 다시 평가한 것이다. 그리고 값이 알려진 점 하나와
    견주는 것 (`beats`) 은 두 점만 놓고 본다 — 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가 (반복을 시작하기 앞에 돌아온 행이면 0 하나다). 값이 알려진 어긴 점이 셋 이상이면 하나하나와만 견주고 함께는 보지 않는다 (요청서 §4-10 의 한계 3).
  셋. 여러 행을 함께 놓는 계산 (`some_way`) 을, 갈래를 빠짐없이 놓아 본 것과 작은 크기에서 견준다. 행마다 갈래만 정해지면 따로 지을 수 있으므로 (아홉 뒤의 점은 행마다 다르다), 둘과 셋이 맞으면 함께 놓은 것도 맞다.
  넷. 식의 한 조각씩을 틀리게 바꾼 판정기로 등록한 기록 하나씩을 다시 판정한다 — 조각마다 적어 둔 그 기록의 답이 등록한 것과 달라져야 한다. 두 확인과 거기에 넣는 행을 고르는 자리 (`returned_ok` · `finished` · `twin_rows` ·
    `stays_in_a_row`) 의 조각도 함께 본다.
**COBYQA 와 numpy 를 부르지 않는다.** 옮긴 글이 원문과 같은지는 두 글을 읽어 견준 것이지, 돌려서 보인 것이 아니다.

usage (저장소 뿌리에서): python3 -I -B …/filter_v6.py [묶음의 수 [씨]]"""
import contextlib
import importlib.util
import inspect
import itertools
import marshal
import math
import random
import sys
from collections import Counter
from pathlib import Path


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = load("judge_model_v6")
NAN, INF, TOL, isnan = float("nan"), float("inf"), float(J.OPT["feasibility_tol"]), math.isnan
KINDS = tuple((o, r) for o, r in J.KINDS if o != "J_Vs")                  # J_Vs 는 끝점 관문이 막아 평가가 다르다 (모형의 `twin_rows` 도 뺀다)
BELOW = math.nextafter(-1.0, -2.0)                                        # 상자의 아래 끝 바로 밖 — 되돌리면 끝 자신이 된다 (problem.py:1146–1148)


# ── 원문에서 옮긴 두 자리

def let_in(kept, cv, v, point):
    """평가한 점 하나를 목록에 넣을지 · 무엇을 밀어낼지 (cobyqa/problem.py:819–873 · 목록의 크기에는 끝이 없다). kept = (값들, 어긴 만큼들, 점들). 어긴 만큼은 늘 유한하다 (제약이 하나뿐이고 선형이다)."""
    funs, cvs, points = kept
    if isnan(v):
        take = all(isnan(f) and cv < c for f, c in zip(funs, cvs))
    else:
        take = all(v < f or cv < c for f, c in zip(funs, cvs))
    if take:
        funs.append(v), cvs.append(cv), points.append(point)
        for k in range(len(funs) - 2, -1, -1):
            if isnan(funs[k]) if isnan(v) else isnan(funs[k]) or v <= funs[k] and cv <= cvs[k]:
                funs.pop(k), cvs.pop(k), points.pop(k)


def chosen(kept, penalty):
    """목록에서 돌려줄 것의 자리 (:1192–1296)."""
    funs, cvs, _ = kept
    fits = [c <= TOL for c in cvs]
    if any(fits) and not all(isnan(f) for f, ok in zip(funs, fits) if ok):
        low = min(f for f, ok in zip(funs, fits) if ok and not isnan(f))
        at = [ok and f <= low for f, ok in zip(funs, fits)]
        if sum(at) > 1:
            least = min(c for c, a in zip(cvs, at) if a)
            at = [a and c <= least for a, c in zip(at, cvs)]
    elif any(fits):
        at = fits
    else:
        merit = [f + penalty * c for f, c in zip(funs, cvs)]
        if all(map(isnan, merit)):
            at = [c <= min(cvs) for c in cvs]
        else:
            low = min(m for m in merit if not isnan(m))
            at = [m <= low for m in merit]
            if sum(at) > 1:
                least = min(c for c, a in zip(cvs, at) if a)
                at = [a and c <= least for a, c in zip(at, cvs)]
            if sum(at) > 1:
                least = min(f for f, a in zip(funs, at) if a)
                at = [a and f <= least for a, f in zip(at, funs)]
    return max(k for k, a in enumerate(at) if a)


class Problem:
    """축척한 좌표 [−1, 1] 에서 본 문제 하나 (cobyqa/problem.py:728–751 · :1130–1148)."""

    def __init__(self, lo, hi, gap):
        self.lo, self.hi, self.gap = lo, hi, gap                          # gap = 간격 제약 d_P − d_N ≥ 1e-4 가 있는 영역 (A0 · A1)
        self.factor, self.shift = [0.5 * (b - a) for a, b in zip(lo, hi)], [0.5 * (b + a) for a, b in zip(lo, hi)]

    def build(self, z):
        return [min(max(v * f + s, a), b) for v, f, s, a, b in zip(z, self.factor, self.shift, self.lo, self.hi)]

    def excess(self, z):
        """제약 −d_P + d_N ≤ −1e-4 를 축척한 좌표로 옮겨 잰 것 — 0 보다 크면 그만큼 어겼다."""
        return -self.factor[2] * z[2] + self.factor[3] * z[3] - (-1e-4 - (-self.shift[2] + self.shift[3]))

    def maxcv(self, z):
        return max(self.excess(z), 0.0) if self.gap else 0.0


def problem(region):
    return Problem(*J.box_of(region), region != "A2")


def nine_scaled(x0, p):
    """축척한 좌표의 시작점 (옮기기 앞) 과 처음 아홉 점 (cobyqa/models.py:33–91)."""
    r = min(J.RADIUS, 1.0)
    was = [(min(max(v, a), b) - s) / f for v, a, b, f, s in zip(x0, p.lo, p.hi, p.factor, p.shift)]
    base = [float(J.shift_one(z, r)) for z in was]
    ups = [-r if z == 1.0 else r for z in base]
    downs = [2.0 * r if w <= -1.0 + 0.5 * r else -2.0 * r if z == 1.0 else -r for w, z in zip(was, base)]
    return was, [[v + (step if k == j else 0.0) for k, v in enumerate(base)] for j, step in ((0, 0.0), *enumerate(ups), *enumerate(downs))]


STARTS = {(J.BOX_OF[r["region"]], r["run_id"]): r["x0"] for r in J.rows_of(J.NORMAL["complete"]())[0]}      # 봉인 시작점 — 상자 둘 × 128 (A1 과 A2 는 상자가 같다)


def of(region, run):
    """→ (시작점, 옮기기 앞의 축척한 시작점, 축척한 아홉 점, 모형의 아홉 점)"""
    p, x0 = problem(region), STARTS[J.BOX_OF[region], run]
    return x0, *nine_scaled(x0, p), J.first_nine(x0, p.lo, p.hi)


# ── 하나. 나올 수 있는 것을 거부하지 않는가

def later(g, p, nine):
    """아홉째 뒤에 평가하는 점 하나 — 상자 안 아무 데나."""
    z, where = [g.choice((-1.0, 1.0)) if g.random() < 0.15 else g.uniform(-1, 1) for _ in range(4)], g.random()
    if where < 0.25:                                                      # 간격 제약의 경계 바로 위아래
        x = p.build(z)
        x[2] = x[3] + 1e-4 + g.choice((0.0, 1e-17, -1e-17, 5e-13, -5e-13, 9e-13, -9e-13, 1.1e-12, -1.1e-12, 1e-9, -1e-9))
        if p.lo[2] <= x[2] <= p.hi[2]:
            z = [(v - s) / f for v, s, f in zip(x, p.shift, p.factor)]
    elif where < 0.6:
        z = list(g.choice(nine))
        if g.random() < 0.5:                                              # 아홉의 한 점과 두 어긋남 (d_P · d_N) 만 같은 점
            z[:2] = [g.uniform(-1, 1) for _ in range(2)]
        if g.random() < 0.4:                                              # 그 두 좌표를 조금 옮긴다 — 끝자리 몇 칸이거나 1e-12 까지
            for j in (2, 3):
                if g.random() < 0.5:
                    z[j] += g.choice((-1, 1)) * 10 ** g.uniform(-16, -12)
                else:
                    for _ in range(g.randrange(4)):
                        z[j] = math.nextafter(z[j], g.choice((-2.0, 2.0)))
    z = [min(max(v, -1.0), 1.0) for v in z]
    return [BELOW if v == -1.0 and where > 0.35 else v for v in z]        # 끝에 놓인 좌표는 끝자리 하나만큼 밖일 수도 있다 — 평가한 점은 상자의 끝 자신이고, 돌려준 점은 축척에서 되돌린 것이다


def farthest(p, z, j, end):
    """j 째 축척한 좌표를 end (±1) 쪽으로 옮겨도 되돌린 수가 같은 가장 먼 것 — 반씩 좁혀 찾는다 (되돌리는 셈은 수의 차례를 지킨다)."""
    def back(v):
        return p.build([v if k == j else 0.0 for k in range(4)])[j]
    near, far = z[j], end
    if back(far) == back(near):
        return far
    while (mid := near + (far - near) / 2) not in (near, far):
        near, far = (mid, far) if back(mid) == back(z[j]) else (near, mid)
    return near


def easier(p, z):
    """축척한 좌표 z 의 d_P 와 d_N 이 그보다 덜 어긴 좌표에서도 나오는가 — 모형의 `closer` 는 바로 옆의 수만 되돌려 보고, 여기서는 같은 수가 나오는 끝까지 찾는다. 끝에 닿으면 그 바로 바깥을 평가했을 수도 있다."""
    return tuple(far == end or far != z[j] for j, end in ((2, 1.0), (3, -1.0)) for far in [farthest(p, z, j, end)])


CUT = ("아홉 안에서", "아홉을 마친 뒤", "작업이 util 안에서 멈춤")        # 오류로 끊긴 행의 자리 — 마지막 것은 부분 기록이고, 하던 평가를 마치지 못했다


def rows(g, seen):
    """자료 행 하나의 시작점 셋 — 목적함수와 영역 다섯의 행. → (분모 둘, 처음 아홉 점을 말하는 행, 점마다 아는 값, 돌려받은 행)"""
    den, back, told, returned, memo = {"J_V": g.choice((0.01, 0.5, 1.0, 1e-160)), "J_D": g.choice((0.01, 0.5, 1.0))}, [], {}, [], {}
    nans, infs = g.choice((0, 0, 0.05, 0.3, 0.8)), g.choice((0, 0, 0.03, 0.2))

    def pieces(x):
        """util 은 점과 자료 행만 본다 — 같은 점이면 J_V 와 J_D 도 같다. 분모가 1e-160 이면 나눈 값이 넘치는 점도 있다."""
        key = marshal.dumps(x, 2)
        if key not in memo:
            memo[key] = [NAN if g.random() < nans else INF if g.random() < infs else 1e150 if den[d] < 1e-154 and g.random() < 0.3
                         else den[d] * (1 + g.choice((0, 0.1, 0.5, 1, 3)) + g.choice((0, g.random()))) for d in ("J_V", "J_D")]
        return memo[key]

    def value(o, x):
        v = pieces(x)
        return v[o == "J_D"] if o != "rho" else max(v[0] / den["J_V"], v[1] / den["J_D"]) if all(map(math.isfinite, v)) else NAN

    for run in g.sample(range(128), 3):
        for o, region in KINDS:
            (x0, was, scaled, nine), p = of(region, run), problem(region)
            total = g.randrange(J.POINTS) if g.random() < 0.08 else J.POINTS + g.choice((0, 0, 1, 2, 5, 20))      # 마친 평가의 수 — 아홉보다 적으면 그다음 평가에서 선형 계산 오류가 났다
            soon = total < J.POINTS or total == J.POINTS and g.random() < 0.3      # 반복을 시작하기 앞에 돌아왔다 — 아홉을 다 마치고 모형을 짓다가도 그럴 수 있다 (cobyqa/main.py:525–576)
            kept, lost = ([], [], []), 0
            for z in scaled[:total] + [later(g, p, scaled) for _ in range(total - J.POINTS)]:
                v = value(o, p.build(z))
                lost += not math.isfinite(v)
                let_in(kept, p.maxcv(z), v, z)
            r = {"region": region, "x0": x0, "n_eval": total + (total < J.POINTS), "nfev": total, "n_nonfinite": lost, "nit": 0 if soon else total - J.POINTS + 1,
                 **dict(zip(("status", "message"), J.NO_SOLUTION if soon else [0, J.ENDED[0][1]]))}
            if g.random() < 0.12:                                         # 오류로 끊겼다
                how = g.choice(("평가 안에서", "평가를 마친 뒤", "적지 못함", CUT[2]))
                r.update(n_eval=total + (how in ("평가 안에서", CUT[2]) or how == "적지 못함" and g.random() < 0.5), nfev=None, stop_error={"origin": "util" if how == CUT[2] else "ours", "stage": "optimize"},
                         error=None if how in ("적지 못함", CUT[2]) else {"origin": "util" if how == "평가 안에서" else "optimizer", "stage": "optimize", "traceback": []})
                if r["n_eval"]:
                    back.append((f"{o}|{region}|0", run, r, nine))
                    seen[CUT[2] if how == CUT[2] else CUT[total >= J.POINTS]] += 1
                continue
            if total:
                k = chosen(kept, 0.0 if soon else g.choice((0.0, 1e-3, 1.0, 1e3, 1e8)))      # 반복을 시작하기 앞에 돌아올 때의 벌점은 0 이다
                r["x"], r["fun"] = p.build([min(max(v, -1.0), 1.0) for v in kept[2][k]]), kept[0][k]
            else:                                                         # 첫 평가가 실패했다 — 목록이 비어, 옮기기 앞의 시작점을 새로 평가해 돌려준다 (:1213–1215)
                r["x"], r["n_eval"], r["nfev"] = p.build(was), 2, 1
                r["fun"] = value(o, r["x"])
                r["n_nonfinite"] = int(not math.isfinite(r["fun"]))
            returned.append((r, (p.lo, p.hi)))
            began, far = region != "A2" and nine[0][-1] > 0, J.over_by(r) > 0
            late_out = region != "A2" and total > J.POINTS and J.over_by(r) > J.KEPT + J.HAIR
            beside = [ways for x, _, _, ways, *_ in nine if x[2:] == r["x"][2:]] if late_out else []
            next_to = late_out and any(x[2:] != r["x"][2:] and abs(J.over_by(r) - gap) <= 2 * J.KEPT for x, *_, gap in nine if gap)
            for k, yes in (("시작점이 간격 제약을 지킴", not began), ("시작점이 어겼고 지킨 점을 돌려받음", began and not far), ("시작점이 어겼고 어긴 점을 돌려받음", began and far),
                           ("값이 유한하지 않은 채 돌려받음", not math.isfinite(r["fun"])), ("아홉을 마치기 앞에 돌아와 다른 행과 함께 놓음", 1 < total < J.POINTS), ("하나만 마치고 돌아옴", total == 1), ("첫 평가가 실패함", total == 0), ("아홉을 다 마치고 반복 앞에 돌아옴", soon and total == J.POINTS),
                           ("나눈 값이 넘침", o == "rho" and r["fun"] == INF), ("뒤의 평가가 있고 어긴 채 아홉의 한 점과 두 어긋남이 같음", bool(beside)), ("그 가운데 그 수가 덜 어긴 좌표에서 나오지 않음", (False, False) in beside),
                           ("뒤의 평가가 있고 어긴 만큼이 아홉의 한 점과 2e-12 안에서 다름", next_to), ("평가한 점과 돌려받은 점이 끝자리에서 다름", total > 0 and r["x"] in [x for x, _, edge, *_ in nine if edge]
                                                                 and not J.eq(r["fun"], value(o, r["x"])))):
                seen[k] += yes
            says = dict(zip(("J_V", "J_D"), pieces(r["x"]))) if o == "rho" else {o: value(o, r["x"])}      # 완료 행은 그 점에서 다시 계산한 값을 말한다
            if g.random() < 0.2:                                          # 돌려받은 뒤에 작업이 멈췄다 — 부분 기록은 최적화기가 적은 값만 말한다 (ρ 면 그 비만 · 끝자리가 갈리는 좌표에 놓인 점이면, 아홉 뒤에 평가한 것이 있을 때는 아무것도)
                says = {} if r["nfev"] > J.POINTS and J.on_the_edge(r["x"], (p.lo, p.hi)) else {o: r["fun"]}
                seen["돌려받은 뒤에 멈춘 ρ 의 작업이 그 비만 말함"] += "rho" in says
                seen["그 점의 성분을 다른 행도 말함"] += "rho" in says and any(("0", marshal.dumps(r["x"], 2), d) in told for d in ("J_V", "J_D"))
                if g.random() < 0.3:                                      # 여덟 칸을 적다가 끊겨 반복 수부터는 없다 — 반복 앞에 돌아왔는지는 평가 수로만 안다. 그 칸들을 보는 확인은 끊긴 칸의 보류로 끝나므로 '처음 아홉 점' 에만 넣는다
                    r = {k: v for k, v in r.items() if k != "nit"}
                    seen["반복 수를 적기 앞에 끊김"] += 1
            for k, v in says.items():
                told.setdefault(("0", marshal.dumps(r["x"], 2), k), []).append(v)
            if r["nfev"] > 1:                                             # 하나만 마치고 돌아온 것은 넣지 않는다 (`twin_rows`)
                back.append((f"{o}|{region}|0", run, r, nine))
    return [den["J_V"], den["J_D"]], back, told, returned


def batch(job):
    """(씨, 수) → 돌려받은 행 · 거기서 '돌려준 점' 이나 '수와 점' 의 나올 수 있는 수에 걸린 것 · '처음 아홉 점' 과 '넘친 비' 에 걸린 묶음 (뒤의 것이 더 좁다) · '같은 점의 값' 의 비에 걸린 점 · 본 꼴의 수."""
    seed, n = job
    g, seen, got = random.Random(seed), Counter(), [0, 0, 0, 0]
    for _ in range(n):
        dens, back, told, returned = rows(g, seen)
        got[0] += len(returned)
        got[1] += sum(not (J.best_of_nine(r, box) and all(J.ways_to(v, a, b) for v, a, b in zip(r["x"], *box))) for r, box in returned)
        got[2] += not J.nine_agree(lambda row: dens, [(u, run, r, *J.finished(r, nine)) for u, run, r, nine in back], told, False)
        got[3] += sum(not J.rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")], v[0], dens) for (row, key, k), v in told.items() if k == "rho")
    return got, seen


# ── 둘. 행 하나에서는 양쪽이 같은가

GOOD, BAD = (0.123, -0.456, 1.0, -1.0), (0.321, 0.654, -1.0, 1.0)          # 뒤에 평가하는 점 — 간격 제약을 지킨 것과 가장 어긴 것 (축척한 좌표)
WORTH = {0: 1.0, 1: INF, 2: NAN}                                          # 돌려받은 값 — 다른 유한한 값은 모두 이보다 크다
HAIR = 1e-15                                                              # 어긴 만큼이 실수의 끝자리에서만 다르다


def play(points, penalty=0.0):
    """[(어긴 만큼, 값, 이름)] 을 차례로 거르고 고른다 → (이름, 값)."""
    kept = [], [], []
    for point in points:
        let_in(kept, *point)
    k = chosen(kept, penalty)
    return kept[2][k], kept[0][k]


def shape(region, run):
    """시작점의 꼴 — (제약이 있는가, 어긴 만큼이 차례로 몇째인가 (0 은 지킴), 끝자리가 갈리는 좌표에 놓인 점, 어긴 점마다 두 어긋남이 덜 어긴 좌표에서도 나오는가)."""
    nine = of(region, run)[-1]
    gaps = [region != "A2" and gap for *_, gap in nine]
    order = sorted({v for v in gaps if v})
    return region != "A2", tuple(order.index(v) + 1 if v else 0 for v in gaps), tuple(k for k, (_, _, edge, *_) in enumerate(nine) if edge), tuple((k, ways) for k, (_, _, _, ways, *_) in enumerate(nine) if gaps[k])


def stepped(p, z, j, end):
    """j 째 좌표를 end (±1) 쪽으로, 되돌린 수가 처음 바뀌는 데까지 옮긴 것 — 이미 끝이면 그대로."""
    def moved(v):
        return [v if i == j else w for i, w in enumerate(z)]
    v = z[j] if p.build(moved(end))[j] != p.build(z)[j] else None
    while v is not None and p.build(moved(v))[j] == p.build(z)[j]:
        v = math.nextafter(v, end)
    return z if v is None else moved(v)


CLOSE = ("같은 어긋남", "한 칸 더", "한 칸 덜", "조금 더", "조금 덜")         # 아홉의 한 점의 곁 — 뒤의 넷은 뒤의 평가 한 번까지만 놓아 본다


def beside(p, k, z, less):
    """아홉의 k 째 점의 곁에서 뒤에 평가하는 점 {이름: (어긴 만큼, 되돌린 점)} — 어긴 만큼은 (k, 그 점보다 덜 어긴 만큼) 으로 적는다 (`broke`). 되돌린 점은 같은데 어긴 만큼이 끝자리에서 다를 수 있으면 이름을 하나 더 둔다.
    두 어긋남이 같은 점은 똑같이 어겼거나, 그 수가 덜 어긴 좌표에서도 나오면 (less = 좌표마다 그런가) 조금 덜 어겼다. 두 수가 한 칸씩 더 (덜) 어긴 쪽이면 끝자리만큼 더 (덜) 어겼거나, 반올림에 묻혀 똑같다. 둘을 같은 쪽으로 2e-13 과 1e-13 옮기면
    어긴 만큼은 1e-13 다르다 — 반올림이 가르지 못한다 (상자를 벗어나면 1e-13 과 2e-13 을 바꿔 반대쪽으로)."""
    z = [*GOOD[:2], *(min(max(v, -1.0), 1.0) for v in z[2:])]
    more, fewer = stepped(p, stepped(p, z, 2, -1.0), 3, 1.0), stepped(p, stepped(p, z, 2, 1.0), 3, -1.0)
    near = [next(at for a, b in ((2 * by, by), (-by, -2 * by)) for at in [[*z[:2], z[2] + a / p.factor[2], z[3] + b / p.factor[3]]] if max(map(abs, at)) <= 1) for by in (-1e-13, 1e-13)]
    x = {name: p.build(at) for name, at in zip(CLOSE, (z, more, fewer, *near))}
    cv = p.maxcv(z)
    assert p.maxcv(more) >= cv >= p.maxcv(fewer) and all(abs(abs(float(J.over(x[name]) - J.over(x["같은 어긋남"]))) - 1e-13) < 1e-15 for name in CLOSE[3:])
    out = {f"{name} {k}": ((k, by), x[name]) for name, by in zip(CLOSE, (0.0, 0.0, 0.0, -1e-13, 1e-13))}
    out["더", f"한 칸 더 {k}"], out["덜", f"한 칸 덜 {k}"] = ((k, -3 * HAIR), x["한 칸 더"]), ((k, 3 * HAIR), x["한 칸 덜"])
    for name in ("같은 어긋남", "한 칸 더"):                              # 한 칸 더 어긴 쪽으로 옮길 수 없던 좌표 (상자의 끝) 는 수가 같다 — 그 수가 덜 어긴 좌표에서도 나오면 그 점도 덜 어겼을 수 있다
        if any(slack and x[name][j] == x["같은 어긋남"][j] for slack, j in zip(less, (2, 3))):
            out["덜", f"{name} {k}"] = (k, 3 * HAIR), x[name]
    return out


def broke(cv, cvs):
    """뒤의 점의 어긴 만큼 — 아홉의 k 째 점의 곁이면 (k, 그 점보다 덜 어긴 만큼) 으로 적혀 있다."""
    return cvs[cv[0]] - cv[1] if type(cv) is tuple else cv


def around(region, run):
    """→ (아홉 점의 어긴 만큼을 놓는 법들, 뒤에 평가하는 점 {이름: (어긴 만큼, 되돌린 점)}). 어긴 만큼이 실수의 끝자리에서만 갈리는 점들은 어느 쪽이 덜 어겼다고도 놓아 본다 — 식도 어느 쪽인지 모른다고 본다.
    끝자리가 갈리는 좌표에 놓인 점은 뒤에서 상자의 끝 자신을 평가하고도 돌아온다 (이름 = ("끝", 그 번호) · 다른 좌표의 끝자리까지 달라
    그보다 조금 덜 어긴 것은 ("끝", 그 번호, "덜 어김")). 어긴 점마다 첫 두 좌표가 다르고 두 어긋남이 그 점의 곁인 점 다섯도 둔다 (`beside`)."""
    _, _, scaled, nine = of(region, run)
    p = problem(region)
    cvs, spots = [p.maxcv(z) for z in scaled], {"지킨 점": GOOD}
    if p.gap:
        levels = sorted({0.0, p.maxcv(BAD), *cvs})
        for a, b in zip(levels, levels[1:]):
            if b - a > 1e-9:                                              # 지킨 점과 가장 어긴 점을 잇는 곧은 선 위에서, 어긴 만큼이 그 사이인 점
                t = ((a + b) / 2 - p.excess(GOOD)) / (p.excess(BAD) - p.excess(GOOD))
                spots[f"사이 {len(spots)}"] = [u + t * (v - u) for u, v in zip(GOOD, BAD)]
        spots["가장 어긴 점"] = BAD
        x = [*p.build(GOOD)[:2], 0.25, 0.25 - 1e-4 + 5e-13]
        spots["경계의 점"] = [(v - s) / f for v, s, f in zip(x, p.shift, p.factor)]      # 어기기는 했지만 최적화기의 폭 안이라 지킨 것으로 친다
    spots = {name: (p.maxcv(z), p.build(z)) for name, z in spots.items()}
    assert not p.gap or 0 < spots["경계의 점"][0] <= TOL and 0 < J.over(spots["경계의 점"][1]) <= J.KEPT
    assert spots["지킨 점"][0] == 0 and not {marshal.dumps(x, 2) for _, x in spots.values()} & {key for _, key, *_ in nine}
    for k, z in enumerate(scaled):
        if nine[k][2]:
            y = [BELOW if v == -1.0 and a != b else v for v, a, b in zip(z, p.lo, p.build([-1.0] * 4))]
            assert p.build(y) != nine[k][0] and p.build([max(v, -1.0) for v in y]) == nine[k][0]
            spots["끝", k] = (k, cvs[k] - p.maxcv(y)), nine[k][0]
            if p.maxcv(y) and any(nine[k][3]):                            # 되돌리면 같은 점이 되는 옮긴 점은 여럿이다
                spots["끝", k, "덜 어김"] = (k, 3 * HAIR), nine[k][0]
    for k, z in enumerate(scaled):
        if cvs[k] and nine[k][0][2:] not in [nine[j][0][2:] for j in range(k)]:
            spots.update(beside(p, k, z, nine[k][3]))
    assert len({marshal.dumps(x, 2) for name, (_, x) in spots.items() if type(name) is str} | {key for _, key, *_ in nine}) == len(nine) + sum(type(name) is str for name in spots)
    ties = [(k, j) for k, j in itertools.combinations(range(len(nine)), 2) if p.gap and nine[k][-1] and nine[j][-1] and nine[k][0][2:] != nine[j][0][2:] and abs(nine[k][-1] - nine[j][-1]) <= J.HAIR]
    near, ways = sorted({k for pair in ties for k in pair}), {}
    for tilt in itertools.product((0.0, HAIR, -HAIR), repeat=len(near)):
        v = [cv + dict(zip(near, tilt)).get(k, 0.0) for k, cv in enumerate(cvs)]
        ways.setdefault(tuple((v[k] > v[j]) - (v[k] < v[j]) for k, j in ties), v)
    return list(ways.values()), spots


def comes_out(cvs, spots, classes, more, less):
    """그 갈래에서 나올 수 있는 결과 {(돌려준 점, 값의 갈래, 뒤의 평가의 수, 비유한의 수)} — 뒤의 평가는 more 번까지, 유한한 것 가운데 가장 나은 점도 하나씩 바꿔 가며. 같은 점을 다시 평가하면 값은 같고 어긴 만큼은 끝자리에서 덜할 수 있다
    (less = 두 어긋남이 덜 어긴 좌표에서도 나와 그럴 수 있는 점들)."""
    size, lost, out = len(classes), sum(c > 0 for c in classes), set()
    every = [(k, None) for k in range(size)] + [(-1 - k, None) for k in range(size) if k in less] + [(name, c) for name in spots for c in WORTH]
    for m in range(more + 1):
        for after in itertools.product(every, repeat=m):
            for best in {k for k, c in enumerate(classes) if not c} | {name for name, c in after if c == 0} or {None}:
                nine, tail, n = [(cvs[k], WORTH[c] if c or k == best else 2.0 + k / 100, k) for k, c in enumerate(classes)], [], lost
                for name, c in after:
                    if c is None:                                         # 아홉 가운데 하나를 다시
                        cv, v, k = nine[max(name, -1 - name)]
                        tail.append((cv - 3 * HAIR * (name < 0), v, k))
                        n += classes[k] > 0
                    else:
                        tail.append((broke(spots[name][0], cvs), WORTH[c] if c or name == best else 1e9, name))
                        n += c > 0
                who, v = play(nine + tail)
                out.add((who[1] if type(who) is tuple else who, J.branch(v), m, n))
    return out


def asked_for(region, run, more, spots):
    """식이 받는 꼴 — [(결과, 그 결과가 처음 아홉 점에 요구하는 것)]."""
    x0, _, _, nine = of(region, run)
    points = [(k, p) for k, (p, *_) in enumerate(nine)] + [(name, x) for name, (_, x) in spots.items() if type(name) is str]
    return [((name, c, m, n), J.asked(0, {"region": region, "x0": x0, "x": x, "fun": WORTH[c], "nfev": len(nine) + m, "n_eval": len(nine) + m, "nit": m + 1, "n_nonfinite": n}, nine))
            for name, x in points for c in WORTH for m in range(more + 1) for n in range(len(nine) + m + 1)]


def both_ways(job):
    """(영역, run, 갈래들, 뒤의 평가의 위) → [나올 수 있는 결과, 식이 받는 결과, 나오는데 거부한 것, 받는데 나오지 않는 것]."""
    region, run, some, more = job
    (tilts, spots), got, (*_, ways) = around(region, run), [0, 0, 0, 0], shape(region, run)
    if more > 1:
        spots = {name: v for name, v in spots.items() if not (name if type(name) is str else str(name[-1])).startswith(CLOSE[1:])}
    wants, less = asked_for(region, run, more, spots), [k for k, w in ways if any(w)]
    for classes in some:
        there, lost = tuple(((k,),) for k in classes), sum(k > 0 for k in classes)
        out = set().union(*(comes_out(cvs, spots, classes, more, less) for cvs in tilts))
        takes = {want for want, ways in wants if lost <= want[3] <= lost + want[2] and any(J.some_way((one,), there) for one in ways)}
        for k, v in enumerate((out, takes, out - takes, takes - out)):
            got[k] += len(v)
    return got


def against_one(job):
    """아는 값 하나와 견주는 것 → [받는 것, 거부하는 것, 어긋난 것] — 두 점만 놓고, 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가 (반복을 시작하기 앞에 돌아온 행이면 벌점은 0 하나다). 아홉의 한 점이나 그 곁의 점을 뒤에서 얻은 것은 `against_one_again` 이 본다."""
    region, run = job
    (x0, _, _, nine), (tilts, spots), got = of(region, run), around(region, run), [0, 0, 0]
    size = len(nine)
    late = {name: v for name, v in spots.items() if type(name) is str and type(v[0]) is not tuple}
    for soon, at, k, f, v in ((soon, at, k, f, v) for soon in (False, True) for at in (*range(size), *(() if soon else late)) for k in range(size) if k != at for f in (1.0, INF) for v in (0.5, 1.0, 2.0, INF)):
        r = {"region": region, "x0": x0, "x": late[at][1] if at in late else nine[at][0], "fun": f, "nfev": size + (at in late), "n_eval": size + (at in late), "nit": 0 if soon else 1, "n_nonfinite": 0}
        (_, steps, _), *_ = J.asked(0, r, nine, [v if j == k else None for j in range(size)])
        takes = J.branch(v) in steps[k][2]
        can = any(play(sorted([(cvs[k], v, k), (late[at][0] if at in late else cvs[at], f, at)], key=lambda q: size if q[2] in late else q[2]), penalty)[0] == at for cvs in tilts for penalty in ((0.0,) if soon else (0.0, 1.0, 1e3, 1e6, 1e18)))
        got[not takes] += 1
        got[2] += takes is not can
    return got


def against_one_again(job):
    """평가 열 번의 행이 아홉의 한 점이나 그 곁의 점 (`beside`) 을 돌려받았을 때, 아홉의 다른 점 하나의 아는 값과 견주는 것 → [받는 것, 거부하는 것, 나오는데 거부한 것, 받는데 나오지 않는 것].
    거부한 것은 식 전체 (나머지 점의 값과 비유한의 수는 무엇이든) 로 세고, 그런 것마다 아홉 점을 모두 놓은 평가열 가운데 그 결과가 나오는 것을 찾는다 — 하나라도 있으면 잘못 거부한 것이다. 받는 것은 목록이 값을 받은 뒤의
    몫을 두 점과 뒤의 평가만 놓고 벌점을 훑어 본 것과 견준다 (목록이 NaN 뿐인 동안의 몫은 `both_ways` 가 견준다)."""
    region, run = job
    (x0, _, _, nine), (tilts, spots), got = of(region, run), around(region, run), [0, 0, 0, 0]
    size = len(nine)
    others = [lambda i, k, a=a, b=b: a if i < k else b for a, b in ((NAN, NAN), (1e9, 1e9), (INF, INF), (NAN, 1e9), (1e9, NAN))]
    for at in (*range(size), *(name for name, (cv, _) in spots.items() if type(name) is str and type(cv) is tuple)):
        x = nine[at][0] if type(at) is int else spots[at][1]
        early = [None] if type(at) is str else ["같음", 0.25, 3.0, INF, NAN] if nine[at][2] else ["같음"]      # 아홉에서 그 점의 값 — 끝자리가 갈리는 좌표면 뒤의 것과 다를 수 있다
        for k, f, v in itertools.product([k for k in range(size) if k != at], (1.0, INF), (0.5, 1.0, 2.0, INF)):
            r, knows = {"region": region, "x0": x0, "x": x, "fun": f, "nfev": size + 1, "n_eval": size + 1, "nit": 1}, [v if i == k else None for i in range(size)]
            held = any(J.branch(v) in steps[k][2] for _, steps, _ in J.asked(0, dict(r, n_nonfinite=0), nine, knows))
            there = tuple(((J.branch(v),),) if i == k else ((0,), (1,), (2,)) for i in range(size))
            takes = any(J.some_way((way,), there) for n in range(size + 2) for way in J.asked(0, dict(r, n_nonfinite=n), nine, knows))
            two = whole = False
            for cvs in tilts:
                if type(at) is int:
                    ends = [cvs[at]] + [cvs[at] - 3 * HAIR] * (cvs[at] > 0 and any(nine[at][3])) + [broke(spots[name][0], cvs) for name in (("끝", at), ("끝", at, "덜 어김")) if name in spots]
                else:
                    ends = [broke(cv, cvs) for name, (cv, _) in spots.items() if name == at or type(name) is tuple and name[1] == at]
                for w in early:
                    w = f if w == "같음" else w
                    if w is None or not isnan(w):
                        before = sorted([(cvs[k], v, k)] + ([] if w is None else [(cvs[at], w, at)]), key=lambda q: q[2])
                        for order in ([] if w is None else [before]) + [before + [(cv, f, at)] for cv in ends]:
                            two = two or any(J.eq([*play(order, penalty)], [at, f]) for penalty in (0.0, 1.0, 1e3, 1e6, 1e18))
                    if not takes:
                        for other in others:
                            nine_first = [(cvs[i], v if i == k else w if i == at else other(i, k), i) for i in range(size)]
                            whole = whole or any(J.eq([*play(nine_first + [late], penalty)], [at, f]) for late in [(cv, f, at) for cv in ends] + [(cvs[0] + 9.0, NAN, "뒤")] for penalty in (0.0, 1.0, 1e18))
            got[not held] += 1
            got[2] += whole
            got[3] += held and not two
    return got


def rounding(job):
    """(씨, 수) → 두 점의 어긴 만큼의 차이가, 최적화기가 축척한 좌표에서 잰 것 (곱과 더하기를 하나씩 · 곱과 더하기를 한 번에 반올림하는 두 차례) 과 되돌린 좌표에서 정확히 잰 것 사이에서 달라질 수 있는 끝을 상자마다 → [A0, A1]."""
    (seed, n), out = job, []
    g, F = random.Random(seed), J.Fraction
    for region in ("A0", "A1"):
        p, off = problem(region), [[], [], []]
        (f, h), ub = p.factor[2:], p.excess([0.0] * 4)
        for _ in range(n):
            z = [0.0, 0.0, *(g.choice((-1.0, 1.0, BELOW, -BELOW)) if g.random() < 0.1 else g.uniform(-1, 1) for _ in range(2))]
            exact = J.GAP - F(p.build([min(max(v, -1.0), 1.0) for v in z])[2]) + F(p.build([min(max(v, -1.0), 1.0) for v in z])[3])
            for k, ev in enumerate((-f * z[2] + h * z[3], float(-F(f) * F(z[2]) + F(h * z[3])), float(F(h) * F(z[3]) - F(f * z[2])))):
                off[k].append(F(ev + ub) - exact)
        out.append(max(float(max(v) - min(v)) for v in off))
    return out


# ── 셋. 여러 행을 함께 놓는 계산

def by_hand(rows, there):
    """갈래를 빠짐없이 놓아 본다 — 행마다, 제 점 가운데 어느 것이 처음 값을 넣었는지 (끝까지 NaN 뿐이었는지) 도 하나하나 놓고."""
    def fits(o, steps, ends, way):
        got = [c[o] for c in way[:len(steps)]]
        return any(all(c in was for c, (was, *_) in zip(got[:e], steps)) and (e == len(steps) or got[e] in steps[e][1]) and all(c in then for c, (*_, then) in zip(got[e + 1:], steps[e + 1:]))
                   and bool(end := ends[e < len(steps)]) and end[0] <= sum(c > 0 for c in got) <= end[1] for e in range(len(steps) + 1))
    return any(all(fits(*row, way) for row in rows) for way in itertools.product(*there))


def placed(job):
    """(씨, 수) → [놓을 수 있는 것, 없는 것, 어긋난 것]."""
    seed, n = job
    g, got, every = random.Random(seed), [0, 0, 0], list(itertools.product((0, 1, 2), repeat=3))
    kinds = [(0, 1, 2)] * 4 + [(1, 2), (2,), (0,), (1,), (0, 1), ()]
    for _ in range(n):
        size = g.randint(2, 5)
        there = tuple(tuple(g.sample(every, g.randint(1, 4))) for _ in range(size))
        rows = tuple((g.randrange(3), tuple((g.choice(kinds), g.choice(kinds), g.choice(kinds)) for _ in range(own)),
                      tuple(None if g.random() < 0.2 else (least := g.randrange(3), least + g.randrange(size)) for _ in range(2)))
                     for own in [g.choice((size, size, g.randint(0, size))) for _ in range(g.randint(1, 4))])
        want = by_hand(rows, there)
        got[not want] += 1
        got[2] += J.some_way(rows, there) is not want
    return got


# ── 넷. 식의 조각마다 그것을 알아채는 기록

NINE_RULE, INPUTS = ("first_nine", "ways_to", "closer", "nearer", "asked", "step", "some_way"), ("nine_agree", "finished", "best_of_nine", "returned_ok", "stays_in_a_row", "failed_at", "twin_rows", "rated_ok", "at_most")
PIECES = (                                                                # (바꾼 것, 함수, 그 글, 바꾼 글, 알아채는 기록)
    ('앞의 점보다 덜 어겼는가 — 같은 것도 덜 어긴 것으로', 'first_nine', 'False if near & {-1, 0} else', 'False if near & {-1} else', 'start_without_a_value_left_by_the_ratio'),
    ('앞의 점보다 덜 어겼는가 — 더 어긴 것을 놓침', 'first_nine', 'False if near & {-1, 0} else', 'False if near & {0} else', 'values_lost_among_the_nine_by_one_objective'),
    ('끝자리가 가르는 것을 덜 어긴 것으로', 'first_nine', 'else None if None in near else True', 'else True', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('끝자리가 가르는 것을 아닌 것으로', 'first_nine', 'else None if None in near else True', 'else None not in near', 'a1_infinite_value_left_after_nine_evaluations'),
    ('바로 앞의 점과만 견줌', 'first_nine', 'for q, *_, gap in NINE[key]}', 'for q, *_, gap in NINE[key][-1:]}', 'values_lost_among_the_nine_by_one_objective'),
    ('위 끝에서 되돌아가지 않음', 'first_nine', 'ups = [-r if z == 1.0 else r for z in base]', 'ups = [r for z in base]', 'value_lost_after_the_nine_with_one_loss_too_few'),
    ('아래 끝에서 두 배로 가지 않음', 'first_nine', '2.0 * r if w <= -1.0 + 0.5 * r else', '', 'infinite_value_beside_three_finite_ones'),
    ('위 끝에서 두 배로 가지 않음', 'first_nine', '-2.0 * r if z == 1.0 else -r', '-r', 'ratio_left_at_a_point_worse_than_the_ninth'),
    ('내린 점을 먼저', 'first_nine', '*enumerate(ups), *enumerate(downs)', '*enumerate(downs), *enumerate(ups)', 'value_lost_after_the_nine_with_one_loss_too_few'),
    ('두 배로 가는 폭을 반경까지', 'first_nine', 'w <= -1.0 + 0.5 * r else', 'w <= -1.0 + r else', 'rows_that_came_back_in_rare_ways'),
    ('덜 어긴 좌표에서도 늘 나온다고', 'first_nine', 'closer(z, lo, hi), False if', '(True, True), False if', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('덜 어긴 좌표에서는 늘 나오지 않는다고', 'first_nine', 'closer(z, lo, hi), False if', '(False, False), False if', 'evaluated_again_a_little_closer'),
    ('끝자리 좌표를 모름', 'first_nine', 'on_the_edge(p, (lo, hi)), closer', 'False, closer', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('어긴 만큼을 모두 0 으로', 'first_nine', 'else True, over(p)))', 'else True, Fraction(0)))', 'gap_broken_beside_both_lost_values_of_one_objective'),
    ('나올 수 있는 수를 하나 적게 셈', 'ways_to', 'return first(lambda y: y > v) - first(lambda y: y >= v)', 'return max(0, first(lambda y: y > v) - first(lambda y: y >= v) - 1)', 'returned_beside_a_number_that_nothing_gives'),
    ('이웃한 수까지 셈', 'ways_to', 'first(lambda y: y >= v)', 'first(lambda y: y >= math.nextafter(v, -math.inf))', 'returned_number_that_nothing_gives'),
    ('축척한 좌표를 0 이상에서만 찾음', 'ways_to', 'low, top = -ONE_BITS, ONE_BITS + 1', 'low, top = 0, ONE_BITS + 1', 'complete'),
    ('더 어긴 쪽의 좌표를 봄', 'closer', '(math.inf, -math.inf)', '(-math.inf, math.inf)', 'value_lost_where_the_ninth_was_already_the_closest'),
    ('둘 다 지켰으면 같다 — 를 뺌', 'nearer', 'g == h == 0 or p and p == q', 'p and p == q', 'value_lost_at_the_fourth_of_nine_that_kept_the_gap'),
    ('좌표가 같으면 같다 — 를 뺌', 'nearer', 'g == h == 0 or p and p == q', 'g == h == 0', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('끝자리가 가르는 폭을 뺌', 'nearer', 'None if abs(g - h) <= HAIR else 1 if g < h else -1', '1 if g < h else -1', 'a1_infinite_value_left_after_nine_evaluations'),
    ('덜 어김과 더 어김을 뒤집음', 'nearer', '1 if g < h else -1', '-1 if g < h else 1', 'values_lost_among_the_nine_by_one_objective'),
    ('끝자리가 가르는 폭을 최적화기의 폭으로', 'nearer', 'abs(g - h) <= HAIR', 'abs(g - h) <= 2 * KEPT', 'value_a_little_beyond_the_ninth_that_was_smaller'),
    ('끝자리가 가르는 폭을 크게', 'nearer', 'abs(g - h) <= HAIR', 'abs(g - h) <= Fraction(1, 20)', 'value_lost_after_the_nine_with_one_loss_too_few'),
    ('돌려받지 못한 행 — 수의 아래를 안 봄', 'asked', '((n - more, n), None))]', '((0, n), None))]', 'values_lost_by_a_row_that_failed_later'),
    ('돌려받지 못한 행 — 수의 위를 안 봄', 'asked', '((n - more, n), None))]', '((n - more, size), None))]', 'values_lost_by_one_of_the_rows_that_failed_together'),
    ('A2 에도 간격 제약을 봄', 'asked', 'free, far, fun, c, after = r["region"] == "A2",', 'free, far, fun, c, after = False,', 'a1_worse_than_a_point_that_broke_the_gap_less'),
    ('간격 제약을 안 봄', 'asked', 'free, far, fun, c, after = r["region"] == "A2",', 'free, far, fun, c, after = True,', 'ratio_never_finite_while_its_parts_were'),
    ('어김 — 폭을 두 배로', 'asked', 'far > KEPT + HAIR', 'far > 2 * KEPT', 'gap_broken_a_little_from_a_start_that_kept_it'),
    ('어김 — 끝자리를 안 봐줌', 'asked', 'far > KEPT + HAIR', 'far > KEPT', 'converged_a_hair_over_the_tolerance'),
    ('어김을 안 봄', 'asked', 'out, here, ways = far > KEPT + HAIR,', 'out, here, ways = False,', 'gap_broken_from_a_start_that_kept_it'),
    ('어김 = 0 넘으면', 'asked', 'out, here, ways = far > KEPT + HAIR,', 'out, here, ways = far > 0,', 'many_starts_with_one_point_on_an_edge'),
    ('아홉 가운데 하나인지 안 봄', 'asked', 'if p == r["x"]), size)', 'if False), size)', 'start_without_a_value_left_by_the_ratio'),
    ('A2 — 어긴 만큼을 제약대로', 'asked', '[0 if free else gap for', '[gap for', 'a1_worse_than_a_point_that_broke_the_gap_less'),
    ('덜 어겼는지 모른다고 봄', 'asked', 'k == 0 if free else f for', 'None for', 'gap_broken_beside_one_lost_value'),
    ('A2 — 뒤의 점도 들 수 있다고', 'asked', 'k == 0 if free else f for', 'None if free else f for', 'a1_worse_than_a_point_that_broke_the_gap_less'),
    ('어긴 점의 값도 지킨 점을 이김', 'asked', 'if b == 2 or gaps[k] and not out:', 'if b == 2:', 'rows_that_came_back_in_rare_ways'),
    ('NaN 도 이김', 'asked', 'if b == 2 or gaps[k] and not out:', 'if gaps[k] and not out:', 'gap_broken_beside_both_lost_values_of_one_objective'),
    ('지킨 점이 어긴 점을 이김 — 을 뺌', 'asked', 'if out and not gaps[k] or b == 0 and c == 1:', 'if b == 0 and c == 1:', 'gap_broken_from_a_start_that_kept_it'),
    ('유한한 값이 무한대를 이김 — 을 뺌', 'asked', 'if out and not gaps[k] or b == 0 and c == 1:', 'if out and not gaps[k]:', 'infinite_value_away_from_the_start'),
    ('어긴 점끼리는 안 견줌', 'asked', 'return v is not None and (', 'return v is not None and not out and (', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('같은 값을 안 봄', 'asked', ' or v == fun and near in ((0, 1) if k < at else (1,)))', ')', 'equal_value_at_an_earlier_point'),
    ('같은 값 — 뒤의 것도 이김', 'asked', '((0, 1) if k < at else (1,))', '(0, 1)', 'a1_infinite_value_left_after_nine_evaluations'),
    ('같은 값 — 덜 어긴 것만', 'asked', '((0, 1) if k < at else (1,))', '(1,)', 'equal_value_at_an_earlier_point'),
    ('같은 값 — 먼저인 것만', 'asked', '((0, 1) if k < at else (1,))', '((0, 1) if k < at else ())', 'equal_value_at_a_point_that_broke_the_gap_less'),
    ('뒤에서 다시 평가한 것을 모름', 'asked', '[here] * (here < size) + [size] * (after > 0)', '[here] * (here < size) + [size] * (after > 0 and here == size)', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('아홉에서 들었음을 모름', 'asked', '[here] * (here < size) + [size] * (after > 0)', '[size] * (after > 0)', 'start_without_a_value_left_by_the_ratio'),
    ('뒤의 평가가 없어도 뒤에서', 'asked', '[here] * (here < size) + [size] * (after > 0)', '[here] * (here < size) + [size]', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('뒤에서 — 지킨 점이 없었는지 안 봄', 'asked', 'bare = low > 0 and (', 'bare = (', 'value_lost_away_from_the_start'),
    ('뒤에서 — 덜 어겼을 수 없는 점을 모름', 'asked', ' and True not in no_less', '', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('뒤에서 — 폭을 최적화기의 폭으로', 'asked', 'far <= low + HAIR', 'far <= low + 2 * KEPT', 'value_lost_a_little_beyond_the_ninth'),
    ('뒤에서 — 폭을 뺌', 'asked', 'far <= low + HAIR', 'far < low', 'evaluated_again_a_little_closer'),
    ('d_P 가 덜 어긴 쪽이어도', 'asked', '(x_P < p[2] or x_P == p[2] and not up) and ', '', 'evaluated_again_a_little_closer'),
    ('d_N 이 덜 어긴 쪽이어도', 'asked', ' and (x_N > p[3] or x_N == p[3] and not down)', '', 'evaluated_again_a_little_closer'),
    ('d_P 가 더 어긴 쪽인 것을 모름', 'asked', 'x_P < p[2] or x_P == p[2] and not up', 'x_P == p[2] and not up', 'value_lost_one_step_beyond_the_ninth'),
    ('d_N 이 더 어긴 쪽인 것을 모름', 'asked', 'x_N > p[3] or x_N == p[3] and not down', 'x_N == p[3] and not down', 'value_lost_one_step_beyond_the_ninth'),
    ('d_P 가 같은 것을 모름', 'asked', 'x_P < p[2] or x_P == p[2] and not up', 'x_P < p[2]', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('d_N 이 같은 것을 모름', 'asked', 'x_N > p[3] or x_N == p[3] and not down', 'x_N > p[3]', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('같은 d_P — 덜 어긴 좌표에서도 나오는지 안 봄', 'asked', 'x_P == p[2] and not up', 'x_P == p[2]', 'evaluated_again_a_little_closer'),
    ('같은 d_N — 덜 어긴 좌표에서도 나오는지 안 봄', 'asked', 'x_N == p[3] and not down', 'x_N == p[3]', 'evaluated_again_a_little_closer'),
    ('뒤에서 — 덜 어겼는지 안 봄', 'asked', '(far <= low + HAIR and True not in no_less or c == 0 and after > 1)', 'True', 'value_lost_at_a_point_worse_than_the_start'),
    ('뒤에서 — 하나뿐이어도', 'asked', 'c == 0 and after > 1)', 'c == 0)', 'ratio_left_at_a_point_worse_than_the_ninth'),
    ('뒤에서 — 유한한지 안 봄', 'asked', 'c == 0 and after > 1)', 'after > 1)', 'value_lost_at_a_point_worse_than_the_start'),
    ('뒤에서 — 앞의 다른 점을 모름', 'asked', '(far <= low + HAIR and True not in no_less or c == 0 and after > 1)', 'far <= low + HAIR and True not in no_less', 'rows_that_came_back_in_rare_ways'),
    ('뒤에서 — 아홉이 NaN 뿐이면 언제나 안 됨', 'asked', 'bare = low > 0 and (far', 'bare = False and (far', 'ratio_never_finite_while_its_parts_were'),
    ('NaN 을 돌려받았는데 목록에 값이', 'asked', '        if c == 2:\n            return b < 2\n', '', 'value_lost_away_from_the_start'),
    ('NaN — 앞의 점보다 덜 어겼는지 안 봄', 'asked', 'bare = first[at] is not False and True not in first[at + 1:]', 'bare = True not in first[at + 1:]', 'value_lost_at_the_fourth_of_nine_that_kept_the_gap'),
    ('NaN — 뒤에 덜 어긴 점이 있는지 안 봄', 'asked', ' and True not in first[at + 1:]', '', 'value_lost_at_a_start_worse_than_its_fourth_point'),
    ('NaN — 바로 뒤의 점만', 'asked', 'True not in first[at + 1:]', 'True not in first[at + 1:at + 2]', 'value_lost_at_a_start_worse_than_its_fourth_point'),
    ('NaN — 바로 뒤의 점을 빠뜨림', 'asked', 'first[at + 1:]', 'first[at + 2:]', 'value_lost_at_its_eighth_point_beside_a_ninth_that_broke_the_gap_less'),
    ('NaN — 끝자리가 가르는 것을 안 받음', 'asked', 'first[at] is not False and True not in first[at + 1:]', 'first[at] and not any(f is not False for f in first[at + 1:])', 'rows_that_came_back_in_rare_ways'),
    ('같은 점을 다시 평가해도 값이 다를 수 있다고', 'asked', 'if k == at or k == here and not nine[k][2] else ANY_VALUE', 'if k == at else ANY_VALUE', 'infinite_value_at_the_fourth_point_beside_finite_ones'),
    ('끝자리 좌표에서도 값이 같다고', 'asked', 'if k == at or k == here and not nine[k][2] else ANY_VALUE', 'if k == at or k == here else ANY_VALUE', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('돌려받은 점의 갈래를 안 봄', 'asked', 'may = (c,) if k == at or k == here and not nine[k][2] else ANY_VALUE', 'may = ANY_VALUE', 'infinite_value_at_the_fourth_point_beside_finite_ones'),
    ('뒤의 유한한 값을 안 셈', 'asked', 'some = n - after + (late and c == 0),', 'some = n - after,', 'ratio_at_a_point_that_the_lost_start_shut_out'),
    ('뒤의 유한하지 않은 값을 안 셈', 'asked', 'n - (late and c > 0)', 'n', 'value_lost_after_the_nine_with_one_loss_too_few'),
    ('수의 아래를 안 봄', 'asked', 'some = n - after + (late and c == 0),', 'some = 0,', 'one_ratio_not_finite_among_nine_evaluations'),
    ('수의 위를 안 봄', 'asked', 'n - (late and c > 0)', 'size', 'gap_broken_although_the_fourth_point_kept_it'),
    ('무한대 — 뒤도 유한하지 않았음을 뺌', 'asked', '(some[0], some[0]) if c == 1 and (out or free) else some', 'some', 'infinite_value_beside_three_finite_ones'),
    ('무한대 — A2 만', 'asked', 'c == 1 and (out or free)', 'c == 1 and free', 'infinite_value_beside_three_finite_ones'),
    ('무한대 — 어긴 점만', 'asked', 'c == 1 and (out or free)', 'c == 1 and out', 'a2_infinite_beside_finite_evaluations'),
    ('무한대 — 언제나', 'asked', 'c == 1 and (out or free)', 'c == 1', 'rows_that_came_back_in_rare_ways'),
    ('끝의 아래를 안 봄', 'some_way', 'ends[held][0] <= n <= ends[held][1]', 'n <= ends[held][1]', 'one_ratio_not_finite_among_nine_evaluations'),
    ('끝의 위를 안 봄', 'some_way', 'ends[held][0] <= n <= ends[held][1]', 'ends[held][0] <= n', 'gap_broken_although_the_fourth_point_kept_it'),
    ('끝에 값이 있는지 안 가림', 'some_way', 'ends[held] and ends[held][0] <= n <= ends[held][1]', 'any(e and e[0] <= n <= e[1] for e in ends)', 'value_lost_away_from_the_start'),
    ('아는 값을 안 넘김', 'nine_agree', '[v[o] for v in known], more) for o', '(), more) for o', 'better_value_at_its_seventh_point'),
    ('아는 값 — 언제나 J_V 의 것', 'nine_agree', '[v[o] for v in known], more) for o', '[v[0] for v in known], more) for o', 'equal_value_of_the_second_objective_at_the_start'),
    ('점의 값을 가장 짧은 행에서 읽음', 'nine_agree', 'max((nine for _, _, nine, _ in rows), key=len)', 'min((nine for _, _, nine, _ in rows), key=len)', 'later_partial_options'),
    ('돌려준 점이 나올 수 있는지 안 봄', 'best_of_nine', 'return any(some_way((one,), (((0,), (1,), (2,)),) * len(one[1])) for one in asked(0, r, first_nine(r["x0"], *box)[:r["nfev"]]))', 'return True', 'value_lost_away_from_the_start'),
    ('상자가 아니라 영역으로 묶음', 'nine_agree', '(row, BOX_OF[region], run)', '(row, region, run)', 'a1_worse_than_a_point_that_broke_the_gap_less'),
    ('자료 행을 안 가림', 'nine_agree', 'groups.setdefault((row, BOX_OF[region], run)', "groups.setdefault((min(row, '0'), BOX_OF[region], run)", 'rows_that_came_back_in_rare_ways'),
    ('run 을 안 가림', 'nine_agree', 'groups.setdefault((row, BOX_OF[region], run)', 'groups.setdefault((row, BOX_OF[region], 0)', 'rows_that_came_back_in_rare_ways'),
    ('함께 놓는 것을 안 봄', 'nine_agree', 'if not any(some_way(way, tuple(there)) for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows))):', 'if False:', 'start_without_a_value_for_one_objective_only'),
    ('앞의 두 행만 함께 놓음', 'nine_agree', 'for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows))', 'for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows[:2]))', 'start_without_a_value_for_one_objective_only'),
    ('돌려받은 행만 함께 놓음', 'nine_agree', 'for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows))', 'for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows if more is None))', 'values_lost_by_a_row_that_failed_later'),
    ('평가 안에서 끊긴 것도 마쳤다고 봄', 'finished', '(not e or called_by(e))', '(not e)', 'value_lost_by_a_row_that_failed_in_the_tenth_evaluation'),
    ('마친 뒤에 끊긴 것도 못 마쳤다고 봄', 'finished', '(not e or called_by(e))', '1', 'values_lost_before_the_failures'),
    ('적지 못한 부분 기록 — 센 수 그대로 마침', 'finished', '(not e or called_by(e))', 'bool(e and called_by(e))', 'values_lost_in_a_partial_before_its_fourth_point'),
    ('첫 평가가 실패한 꼴을 모름', 'best_of_nine', 'or [r["nfev"], r["n_eval"]] == [1, 2] and r["n_nonfinite"] < 2 and r["x"] == unmoved(r["x0"], *box):', ':', 'linear_algebra_failed_in_the_first_evaluation'),
    ('그 꼴 — 비유한의 수를 안 봄', 'best_of_nine', 'and r["n_nonfinite"] < 2 and', 'and', 'linear_algebra_failure_counted_among_the_lost_values'),
    ('그 꼴 — 점을 안 봄', 'best_of_nine', 'and r["n_nonfinite"] < 2 and r["x"] == unmoved(r["x0"], *box):', 'and r["n_nonfinite"] < 2:', 'linear_algebra_failure_with_another_point'),
    ('마친 것까지만이 아니라 아홉 모두', 'best_of_nine', 'first_nine(r["x0"], *box)[:r["nfev"]]', 'first_nine(r["x0"], *box)', 'linear_algebra_failure_that_the_other_rows_passed'),
    ('그 꼴 — 적힌 시작점과 견줌', 'best_of_nine', 'r["x"] == unmoved(r["x0"], *box)', 'r["x"] == r["x0"]', 'linear_algebra_failed_in_the_first_evaluation'),
    ('그 꼴 — 평가 수를 안 봄', 'best_of_nine', '[r["nfev"], r["n_eval"]] == [1, 2] and ', '', 'infinite_value_at_the_start_and_no_other'),
    ('나올 수 없는 수를 안 봄', 'returned_ok', ' and ways_to(v, a, b) > 0', '', 'returned_number_that_nothing_gives'),
    ('끊긴 채 돌아온 꼴 — 반복 수를 안 봄', 'returned_ok', 'and r["nit"] == 0 and not same', 'and not same', 'linear_algebra_failure_after_three_iterations'),
    ('끊긴 채 돌아온 꼴 — 아홉까지', 'returned_ok', '1 <= r["nfev"] < POINTS if short', '1 <= r["nfev"] <= POINTS if short', 'linear_algebra_failure_in_the_tenth_evaluation'),
    ('둘의 차이를 안 봄', 'returned_ok', 'same(r, "nfev", r["n_eval"] - short)', 'type(r["nfev"]) is int', 'stop_in_the_reevaluation_with_another_count'),
    ('평가 수의 아래를 안 봄', 'returned_ok', 'else POINTS <= r["nfev"] <= POINTS + 2 * r["nit"])', 'else r["nfev"] <= POINTS + 2 * r["nit"])', 'returned_after_too_few_evaluations'),
    ('평가 수의 위를 안 봄', 'returned_ok', 'else POINTS <= r["nfev"] <= POINTS + 2 * r["nit"])', 'else POINTS <= r["nfev"])', 'budget_spent_in_too_few_iterations'),
    ('유한한데 모두 비유한', 'returned_ok', 'r["n_nonfinite"] < r["nfev"] if num', 'r["n_nonfinite"] <= r["nfev"] if num', 'value_finite_though_no_evaluation_was'),
    ('유한하지 않은데 비유한 0', 'returned_ok', 'else r["n_nonfinite"] > 0', 'else True', 'value_not_finite_without_such_an_evaluation'),
    ('선형 계산 오류를 안 봄', 'stays_in_a_row', 'and not (e["type"] == "LinAlgError" and early and not (n == 2 and called_by(e)))', '', 'linear_algebra_failure_inside_the_nine_left_in_the_rows'),
    ('아홉째 평가의 안은 뺌', 'stays_in_a_row', 'early = n < POINTS or n == POINTS and called_by(e)', 'early = n < POINTS', 'linear_algebra_failure_in_the_ninth_evaluation_left_in_the_rows'),
    ('아홉째를 마친 뒤도', 'stays_in_a_row', 'early = n < POINTS or n == POINTS and called_by(e)', 'early = n <= POINTS', 'failures_in_linear_algebra_left_in_the_rows'),
    ('둘째 평가의 예외를 뺌', 'stays_in_a_row', 'and not (n == 2 and called_by(e))', '', 'failures_in_linear_algebra_left_in_the_rows'),
    ('둘째 평가면 누구의 오류든', 'stays_in_a_row', 'not (n == 2 and called_by(e))', 'not n == 2', 'linear_algebra_failure_of_the_optimizer_after_two_evaluations'),
    ('첫 평가도 봐줌', 'stays_in_a_row', 'not (n == 2 and called_by(e))', 'not (n <= 2 and called_by(e))', 'linear_algebra_failure_in_the_first_evaluation_left_in_the_rows'),
    ('전체를 멈추는 이름을 안 봄', 'stays_in_a_row', 'not stops_all(e["type"]) and not', 'not', 'memory_error_kept_as_the_failure_of_a_row'),
    ('처음 아홉 평가 — 지나온 자리를 안 봄', 'twin_rows', 'all(passed[at] < v[0][0] and all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items())', 'all(all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items())', 'early_failure_in_one_objective_only'),
    ('처음 아홉 평가 — 서로 같은지 안 봄', 'twin_rows', 'all(passed[at] < v[0][0] and all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items())', 'all(passed[at] < v[0][0] for at, v in fell.items())', 'early_failures_of_two_kinds'),
    ('처음 아홉 평가 — 자리만', 'twin_rows', 'all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items())', 'all(w[0] == v[0][0] for w in v[1:]) for at, v in fell.items())', 'early_failures_of_two_kinds'),
    ('처음 아홉 평가 — 평가 안과 뒤를 안 가림', 'twin_rows', '[n + (not called_by(e)) / 2, e]', '[n, e]', 'linear_algebra_failure_of_the_optimizer_after_two_evaluations'),
    ('처음 아홉 평가 — 마친 자리도 하던 것으로', 'twin_rows', 'n if e and not called_by(e) else n - 0.5)', 'n - 0.5)', 'failures_in_the_ninth_evaluation_that_the_ratio_finished'),
    ('처음 아홉 평가 — 하던 평가의 자리를 하나 더', 'twin_rows', 'else n - 0.5)', 'else n)', 'rows_that_failed_early_together'),
    ('처음 아홉 평가 — 하던 평가의 자리를 하나 덜', 'twin_rows', 'else n - 0.5)', 'else n - 1)', 'early_failure_before_an_evaluation_already_begun'),
    ('처음 아홉 평가 — 아홉째 안의 것은 뺌', 'twin_rows', '(n < POINTS or n == POINTS and called_by(e))', '(n < POINTS)', 'failure_in_the_ninth_evaluation_alone'),
    ('처음 아홉 평가 — 끊긴 채 돌아온 것을 안 봄', 'twin_rows', 'if early or e and n and', 'if e and n and', 'linear_algebra_failure_that_the_other_rows_passed'),
    ('불리지 않음 — 불린 행을 안 봄', 'twin_rows', 'not called & set(silent) and all(', 'all(', 'row_never_called_alone'),
    ('불리지 않음 — 서로 같은지 안 봄', 'twin_rows', 'not called & set(silent) and all(eq(w, v[0]) for v in silent.values() for w in v[1:])', 'not called & set(silent)', 'rows_never_called_for_two_reasons'),
    ('둘째 평가의 오류가 난 점의 값 — 안 봄', 'twin_rows', 'not broke[True] & valued', 'True', 'value_at_a_second_point_that_failed'),
    ('오류가 난 점 — 하나 뒤의 점으로 봄', 'failed_at', 'return {nine[n - 1]}', 'return {nine[n % POINTS]}', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점 — 하나 앞의 점으로 봄', 'failed_at', 'return {nine[n - 1]}', 'return {nine[n - 2]}', 'linear_algebra_failure_in_the_ninth_evaluation_left_in_the_rows'),
    ('오류가 난 점 — 그 뒤의 점도 모두', 'failed_at', 'return {nine[n - 1]}', 'return set(nine[n - 1:])', 'values_beside_the_points_that_failed'),
    ('오류가 난 점 — 그 앞의 점도 모두', 'failed_at', 'return {nine[n - 1]}', 'return set(nine[:n])', 'values_beside_the_points_that_failed'),
    ('오류가 난 점 — 첫 점을 적힌 시작점으로', 'failed_at', 'return {nine[n - 1]}', 'return {marshal.dumps(x0, 2) if n == 1 else nine[n - 1]}', 'value_at_a_start_that_failed'),
    ('오류가 난 점 — 첫 점을 옮기기 앞의 시작점으로', 'failed_at', 'return {nine[n - 1]}', 'return {marshal.dumps(unmoved(x0, *box), 2) if n == 1 else nine[n - 1]}', 'value_at_a_start_that_failed'),
    ('오류가 난 점 — 좌표마다 올리고 내린 차례로', 'failed_at', 'return {nine[n - 1]}', 'return {nine[(0, 1, 5, 2, 6, 3, 7, 4, 8)[n - 1]]}', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점 — 둘째의 선형 계산 오류도 둘째 점의 것으로', 'failed_at', 'return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}', 'return {nine[1]}', 'values_beside_the_points_that_failed'),
    ('오류가 난 점 — 둘째면 언제나 세 점', 'failed_at', 'return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}', 'return {nine[0], nine[1], marshal.dumps(unmoved(x0, *box), 2)}', 'values_beside_the_points_that_failed'),
    ('오류가 난 점 — 옮기기 앞의 시작점을 안 봄', 'failed_at', '{nine[0], marshal.dumps(unmoved(x0, *box), 2)}', '{nine[0]}', 'value_at_an_unmoved_start_that_failed_in_linear_algebra'),
    ('오류가 난 점 — 옮기기 앞의 시작점만 봄', 'failed_at', '{nine[0], marshal.dumps(unmoved(x0, *box), 2)}', '{marshal.dumps(unmoved(x0, *box), 2)}', 'value_at_a_start_that_failed_in_linear_algebra'),
    ('오류가 난 점 — 옮기기 앞의 시작점을 적힌 시작점으로', 'failed_at', '{nine[0], marshal.dumps(unmoved(x0, *box), 2)}', '{nine[0], marshal.dumps(x0, 2)}', 'value_at_an_unmoved_start_that_failed_in_linear_algebra'),
    ('오류가 난 점 — 둘째의 다른 오류도 첫 점의 것으로', 'failed_at', ' if e["type"] == "LinAlgError" else {nine[1]}', '', 'value_at_a_second_point_that_failed'),
    ('오류가 난 점 — 끊긴 채 돌아온 것은 늘 첫 점에서', 'failed_at', 'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}', 'return {nine[0]}', 'linear_algebra_failed_in_the_second_evaluation'),
    ('오류가 난 점 — 끊긴 채 돌아온 것은 늘 둘째 점에서', 'failed_at', 'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}', 'return {nine[1]}', 'value_at_a_start_where_a_partial_failed_in_linear_algebra'),
    ('오류가 난 점 — 돌려받은 점을 옮기기 앞의 시작점과 견줌', 'failed_at', 'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}', 'return {nine[0] if marshal.dumps(x, 2) == marshal.dumps(unmoved(x0, *box), 2) else nine[1]}', 'linear_algebra_failed_in_the_second_evaluation'),
    ('오류가 난 점 — 돌려받은 점을 적힌 시작점과 견줌', 'failed_at', 'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}', 'return {nine[0] if marshal.dumps(x, 2) == marshal.dumps([float(v) for v in x0], 2) else nine[1]}', 'linear_algebra_failed_in_the_second_evaluation'),
    ('오류가 난 점의 값 — 완료 행의 오류만', 'twin_rows', '                    if early or called_by(e):\n', '                    if whole and called_by(e):\n', 'value_at_a_point_where_a_partial_failed_in_linear_algebra'),
    ('오류가 난 점의 값 — 부분 기록의 오류를 안 봄', 'twin_rows', '                    if early or called_by(e):\n', '                    if early or whole and called_by(e):\n', 'value_at_a_point_where_a_partial_had_failed'),
    ('오류가 난 점의 값 — 완료 행의 오류를 안 봄', 'twin_rows', '                    if early or called_by(e):\n', '                    if early or not whole and called_by(e):\n', 'value_at_a_second_point_that_failed'),
    ('오류가 난 점의 값 — 끊긴 채 돌아온 것을 안 봄', 'twin_rows', '                    if early or called_by(e):\n', '                    if not early and called_by(e):\n', 'value_at_a_point_where_a_partial_failed_in_linear_algebra'),
    ('오류가 난 점의 값 — 최적화기 자신의 오류도 그 점의 것으로', 'twin_rows', '                    if early or called_by(e):\n', '                    if True:\n', 'values_beside_the_points_that_failed'),
    ('오류가 난 점의 값 — 아홉째는 뺌', 'twin_rows', '                    if early or called_by(e):\n', '                    if early or n < POINTS and called_by(e):\n', 'ratio_at_a_ninth_point_that_failed'),
    ('오류가 난 점의 값 — 영역 A0 의 오류만', 'twin_rows', '                    if early or called_by(e):\n', '                    if (early or called_by(e)) and region == "A0":\n', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 이름이 ValueError 인 것만', 'twin_rows', '                    if early or called_by(e):\n', '                    if early or called_by(e) and e["type"] in ("ValueError", "LinAlgError"):\n', 'value_of_the_second_objective_at_a_fifth_point_that_failed'),
    ('오류가 난 점의 값 — 아홉 뒤의 오류도 아홉째 점의 것으로', 'twin_rows', ('                    if early or called_by(e):\n', 'failed_at(k, e,'), ('                    pass\n                if early or e and n and called_by(e):\n                    if True:\n', 'failed_at(min(k, POINTS), e,'), 'values_beside_the_points_that_failed'),
    ('오류가 난 점의 값 — 작업을 멈춘 오류도 그 점의 것으로', 'twin_rows', '                    if early or called_by(e):\n', '                    pass\n                w = q.get("stop_error")\n                if early or e and n and (n < POINTS or n == POINTS and called_by(e)) or w and 0 < n <= POINTS and called_by(w) and q.get("nfev") is None:\n                    e = e or (None if early else w)\n                    if early or called_by(e):\n', 'values_lost_in_a_partial_before_its_fourth_point'),
    ('오류가 난 점의 값 — 끊긴 채 돌아온 것은 마지막에 마친 점의 것으로', 'twin_rows', 'k = told_by["nfev"] + 1 if early else n', 'k = told_by["nfev"] if early else n', 'linear_algebra_failed_in_the_second_evaluation'),
    ('오류가 난 점의 값 — 둘째 평가의 것도 거부', 'twin_rows', 'broke[k == 2].update(', 'broke[False].update(', 'value_at_a_second_point_that_failed'),
    ('오류가 난 점의 값 — 첫째 평가의 것도 보류', 'twin_rows', 'broke[k == 2].update(', 'broke[k <= 2].update(', 'value_at_a_start_that_failed'),
    ('오류가 난 점의 값 — 둘째의 다른 이름은 거부', 'twin_rows', 'broke[k == 2].update(', 'broke[k == 2 and (early or e["type"] == "LinAlgError")].update(', 'value_at_a_second_point_that_failed'),
    ('오류가 난 점의 값 — 부분 기록이 만난 오류는 보류', 'twin_rows', 'broke[k == 2].update(', 'broke[k == 2 or not whole].update(', 'value_at_a_point_where_a_partial_failed_in_linear_algebra'),
    ('오류가 난 점의 값 — 처음 본 행의 것만', 'twin_rows', 'broke[k == 2].update(', 'broke[k == 2] or broke[k == 2].update(', 'value_of_the_second_objective_at_a_fifth_point_that_failed'),
    ('오류가 난 점의 값 — 마지막에 본 행의 것만', 'twin_rows', 'broke[k == 2].update(', 'broke[k == 2].clear() or broke[k == 2].update(', 'value_at_a_start_that_failed'),
    ('오류가 난 점의 값 — 상자를 늘 A0 의 것으로', 'twin_rows', 'task[r["task_id"]]["x0"], boxes[region]))', 'task[r["task_id"]]["x0"], boxes["A0"]))', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 자료 행을 안 가림', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('("", p) for p in failed_at(', 'valued.add(("", key))', 'valued.update(("", p) for _, p, *_ in nine)', 'broke[False].add(("", key))'), 'failures_in_linear_algebra_left_in_the_rows'),
    ('오류가 난 점의 값 — 같은 unit 안에서만', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('(u, p) for p in failed_at(', 'valued.add((u, key))', 'valued.update((u, p) for _, p, *_ in nine)', 'broke[False].add((u, key))'), 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 같은 영역에서만', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('((row, region), p) for p in failed_at(', 'valued.add(((row, region), key))', 'valued.update(((row, region), p) for _, p, *_ in nine)', 'broke[False].add(((row, region), key))'), 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 같은 목적함수에서만', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('((row, kind), p) for p in failed_at(', 'valued.add(((row, kind), key))', 'valued.update(((row, kind), p) for _, p, *_ in nine)', 'broke[False].add(((row, kind), key))'), 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 같은 상자에서만', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('((row, BOX_OF[region]), p) for p in failed_at(', 'valued.add(((row, BOX_OF[region]), key))', 'valued.update(((row, BOX_OF[region]), p) for _, p, *_ in nine)', 'broke[False].add(((row, BOX_OF[region]), key))'), 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('오류가 난 점의 값 — 소수 열두 자리로 견줌', 'twin_rows', ('(row, p) for p in failed_at(', 'valued.add((row, key))', 'valued.update((row, p) for _, p, *_ in nine)', 'broke[False].add((row, key))'), ('(row, tuple(round(v, 12) for v in marshal.loads(p))) for p in failed_at(', 'valued.add((row, tuple(round(v, 12) for v in told_by["x"])))', 'valued.update((row, tuple(round(v, 12) for v in marshal.loads(p))) for _, p, *_ in nine)', 'broke[False].add((row, tuple(round(v, 12) for v in told_by["x"])))'), 'values_beside_the_points_that_failed'),
    ('오류가 난 점의 값 — 견주지 않음', 'twin_rows', 'not broke[False] & valued', 'True', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('둘째 평가의 오류가 난 점의 값 — 견주지 않음', 'twin_rows', 'not broke[True] & valued', 'True', 'value_at_a_second_point_that_failed'),
    ('값이 있는 점 — 재평가가 실패한 행도', 'twin_rows', 'if seen and kind != "J_Vs":', 'if (seen or whole) and kind != "J_Vs":', 'reevaluation_failed_at_a_point_that_had_failed'),
    ('값이 있는 점 — 증인인 행만', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind != "J_Vs" and (not whole or r["witness"] == "valid"):', 'value_lost_at_a_fourth_point_that_failed'),
    ('값이 있는 점 — 값이 유한한 행만', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind != "J_Vs" and num(told_by["fun"]):', 'value_lost_at_a_fourth_point_that_failed'),
    ('값이 있는 점 — 수렴한 행만', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind != "J_Vs" and told_by["termination"] == "converged":', 'value_lost_at_a_fourth_point_that_failed'),
    ('값이 있는 점 — ρ 의 행을 뺌', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind in ("J_V", "J_D"):', 'ratio_at_a_ninth_point_that_failed'),
    ('값이 있는 점 — J_D 의 행을 뺌', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind in ("J_V", "rho"):', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('값이 있는 점 — J_V 의 행을 뺌', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind in ("J_D", "rho"):', 'value_at_a_second_point_that_failed'),
    ('값이 있는 점 — 영역 A2 의 행을 뺌', 'twin_rows', 'if seen and kind != "J_Vs":', 'if seen and kind != "J_Vs" and region != "A2":', 'a2_value_at_a_point_that_failed'),
    ('값이 있는 점 — 돌려준 점 대신 시작점', 'twin_rows', 'valued.add((row, key))', 'valued.add((row, marshal.dumps(told_by["x_base"], 2)))', 'linear_algebra_failed_in_the_first_evaluation'),
    ('값이 있는 점 — 오류를 먼저 본 것만', 'twin_rows', 'valued.add((row, key))', 'valued.add((row, key)) if (row, key) in broke[False] | broke[True] else None', 'value_at_a_third_point_that_failed_in_the_other_region'),
    ('부분 기록의 값 — 안 봄', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = []', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('부분 기록의 값 — 오류가 난 점과 안 견줌', 'twin_rows', 'if seen and kind != "J_Vs":', 'if whole and seen and kind != "J_Vs":', 'recalculation_of_a_partial_failed_where_it_had_a_value'),
    ('부분 기록의 값 — 다른 행의 값과 안 견줌', 'twin_rows', 'for k, v in seen:', 'for k, v in seen if whole else ():', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('부분 기록의 값 — 끝자리가 갈리는 좌표에서도', 'twin_rows', 'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]', 'q["fun"]', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('부분 기록의 값 — 비를 J_V 의 값으로', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = [("J_V" if k == "rho" else k, v) for k, v in said if v is not None]', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('부분 기록의 값 — 비를 J_D 의 값으로', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = [("J_D" if k == "rho" else k, v) for k, v in said if v is not None]', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('부분 기록의 값 — J_V 의 값을 안 봄', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = [(k, v) for k, v in said if v is not None and kind != "J_V"]', 'recalculation_of_a_partial_failed_where_it_had_a_value'),
    ('부분 기록의 값 — J_D 의 값을 안 봄', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = [(k, v) for k, v in said if v is not None and kind != "J_D"]', 'value_of_a_partial_unlike_the_second_part_at_the_same_point'),
    ('부분 기록의 값 — 다시 계산한 값을 안 봄', 'twin_rows', '(kind, q.get("value")), ', '', 'value_of_a_partial_unlike_its_own_recalculation'),
    ('부분 기록의 값 — 두 성분을 안 봄', 'twin_rows', ', *(q.get("components") or {}).items()', '', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('부분 기록의 값 — 두 성분 가운데 J_V 만', 'twin_rows', '*(q.get("components") or {}).items()', '*list((q.get("components") or {}).items())[:1]', 'second_part_told_by_a_partial_unlike_the_value_at_the_same_point'),
    ('부분 기록의 값 — 두 성분 가운데 J_D 만', 'twin_rows', '*(q.get("components") or {}).items()', '*list((q.get("components") or {}).items())[1:]', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('부분 기록의 값 — 다시 계산한 것도 끝자리가 갈리는 좌표에서는 안 봄', 'twin_rows', 'seen = [(k, v) for k, v in said if v is not None]', 'seen = [(k, v) for k, v in said if v is not None and not on_the_edge(q["x"], boxes[region])]', 'part_told_by_a_partial_on_an_edge_unlike_the_value_there'),
    ('부분 기록의 값 — 다시 계산한 값이 있으면 최적화기의 것은 안 봄', 'twin_rows', 'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]', 'None if q.get("value") is not None or q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]', 'value_of_a_partial_unlike_its_own_recalculation'),
    ('부분 기록의 값 — 아홉 안에서 돌아온 것도 끝자리가 갈리는 좌표에서는 안 봄', 'twin_rows', 'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]', 'None if on_the_edge(q["x"], boxes[region]) else q["fun"]', 'value_returned_early_on_an_edge_unlike_the_value_there'),
    ('지나온 점 — 안 봄', 'twin_rows', 'valued.update((row, p) for _, p, *_ in nine)', 'pass', 'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed'),
    ('지나온 점 — 하나만 마친 것도', 'twin_rows', 'if len(nine) > 1:', 'if nine:', 'failures_in_linear_algebra_left_in_the_rows'),
    ('지나온 점 — 완료 행의 것만', 'twin_rows', 'if len(nine) > 1:', 'if whole and len(nine) > 1:', 'recalculation_of_a_partial_failed_at_a_point_it_had_passed'),
    ('지나온 점 — 부분 기록의 것만', 'twin_rows', 'if len(nine) > 1:', 'if not whole and len(nine) > 1:', 'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed'),
    ('지나온 점 — 아홉을 다 마친 행의 것만', 'twin_rows', 'if len(nine) > 1:', 'if len(nine) == POINTS:', 'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed'),
    ('지나온 점 — 마지막에 마친 점은 뺌', 'twin_rows', 'valued.update((row, p) for _, p, *_ in nine)', 'valued.update((row, p) for _, p, *_ in nine[:-1])', 'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed'),
    ('지나온 점 — 돌려받은 행의 것만', 'twin_rows', 'if len(nine) > 1:', 'if returned and len(nine) > 1:', 'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed'),
    ('더 작은 값 — 반복 앞에 돌아온 것도 벌점을 모른다고', 'asked', 'v < fun and (soon or near in (0, 1))', 'v < fun and near in (0, 1)', 'value_returned_before_the_first_turn_where_a_point_further_out_was_better'),
    ('더 작은 값 — 아홉을 다 마쳤으면 반복 앞이어도 벌점을 모른다고', 'asked', 'soon = r["nfev"] < POINTS or r.get("nit") == 0', 'soon = r["nfev"] < POINTS', 'value_returned_before_the_first_turn_where_a_point_further_out_was_better'),
    ('더 작은 값 — 반복 수가 0 이라고 적은 것만 벌점 0 으로', 'asked', 'soon = r["nfev"] < POINTS or r.get("nit") == 0', 'soon = r.get("nit") == 0', 'value_returned_early_in_cells_cut_before_the_turns'),
    ('더 작은 값 — 반복 수가 없으면 벌점 0 으로', 'asked', 'soon = r["nfev"] < POINTS or r.get("nit") == 0', 'soon = r["nfev"] < POINTS or not r.get("nit")', 'value_returned_late_in_cells_cut_before_the_turns'),
    ('처음 아홉 점 — 아홉을 마치기 앞에 돌아온 것을 안 봄', 'twin_rows', 'not (early and told_by["nfev"] == 1)', 'not early', 'value_returned_early_where_the_third_was_better'),
    ('처음 아홉 점 — 하나만 마치고 돌아온 것도', 'twin_rows', 'not (early and told_by["nfev"] == 1)', 'True', 'linear_algebra_failed_in_the_first_evaluation'),
    ('처음 아홉 점 — 이른 것도 아홉을 다 마친 것으로', 'finished', 'return nine[:r["nfev"]], None', 'return nine, None', 'value_at_a_point_where_a_partial_failed_in_linear_algebra'),
    ('처음 아홉 점 — 이른 것은 하나 더 마친 것으로', 'finished', 'return nine[:r["nfev"]], None', 'return nine[:r["n_eval"]], None', 'value_at_a_point_where_a_partial_failed_in_linear_algebra'),
    ('오류가 난 점의 값 — 다시 계산하다 난 오류를 안 봄', 'twin_rows', 'if told_by.get("reeval_error") and kind != "J_Vs":', 'if False:', 'recalculation_of_a_partial_failed_where_it_had_a_value'),
    ('오류가 난 점의 값 — 다시 계산하다 난 것은 부분 기록의 것만', 'twin_rows', 'if told_by.get("reeval_error") and kind != "J_Vs":', 'if not whole and told_by.get("reeval_error") and kind != "J_Vs":', 'recalculation_failed_where_another_objective_had_a_value'),
    ('오류가 난 점의 값 — 다시 계산하다 난 것은 완료 행의 것만', 'twin_rows', 'if told_by.get("reeval_error") and kind != "J_Vs":', 'if whole and told_by.get("reeval_error") and kind != "J_Vs":', 'recalculation_of_a_partial_failed_where_it_had_a_value'),
    ('오류가 난 점의 값 — 다시 계산하다 난 것은 보류', 'twin_rows', 'broke[False].add((row, key))', 'broke[True].add((row, key))', 'recalculation_of_a_partial_failed_where_it_had_a_value'),
    ('적지 못한 부분 기록 — util 안에서 멈췄어도 모른다고', 'finished', 'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")', 'unsure = not e', 'value_lost_in_the_evaluation_that_stopped_inside_util'),
    ('적지 못한 부분 기록 — 우리 코드에서 멈췄어도 안다고', 'finished', 'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")', 'unsure = not e and stop.get("stage") != "optimize"', 'stopped_just_after_a_value_was_lost'),
    ('같은 점의 값 — 멈춘 작업의 비를 두 성분과 안 견줌', 'twin_rows', 'for (row, key, k), v in told.items() if k == "rho"', 'for (row, key, k), v in told.items() if False', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('같은 점의 값 — 분모를 J_V 의 것 하나로', 'twin_rows', 'v[0], dens(row))', 'v[0], [dens(row)[0]] * 2)', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('같은 점의 값 — 분모를 J_D 의 것 하나로', 'twin_rows', 'v[0], dens(row))', 'v[0], [dens(row)[1]] * 2)', 'stopped_where_other_rows_had_a_value'),
    ('같은 점의 값 — 분모 둘을 바꿔', 'twin_rows', 'v[0], dens(row))', 'v[0], dens(row)[::-1])', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('같은 점의 값 — 성분이 J_V 뿐이라고', 'twin_rows', 'rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]', 'rated_ok([told.get((row, key, "J_V"), (None,))[0], None]', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('같은 점의 값 — 성분이 J_D 뿐이라고', 'twin_rows', 'rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]', 'rated_ok([None, told.get((row, key, "J_D"), (None,))[0]]', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('비가 맞는가 — NaN 이면 언제나', 'rated_ok', 'return len(have) < 2 or not all(num(v) for v, _ in have)', 'return True', 'ratio_of_a_partial_lost_where_its_parts_were_not'),
    ('비가 맞는가 — NaN 이면 한 성분만 유한해도 틀리다고', 'rated_ok', 'return len(have) < 2 or not all(num(v) for v, _ in have)', 'return not have or not all(num(v) for v, _ in have)', 'stopped_where_other_rows_had_a_value'),
    ('비가 맞는가 — NaN 을 따로 안 봄', 'rated_ok', 'if ratio != ratio:', 'if False:', 'stopped_where_other_rows_had_a_value'),
    ('비가 맞는가 — 성분보다 꼭 커야 한다고', 'rated_ok', 'v / d <= ratio', 'v / d < ratio', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('비가 맞는가 — 성분보다 작아도', 'rated_ok', 'num(v) and v / d <= ratio', 'num(v)', 'ratio_of_a_partial_below_its_first_part'),
    ('비가 맞는가 — 유한하지 않은 성분도', 'rated_ok', 'num(v) and v / d <= ratio', 'v / d <= ratio', 'infinite_ratio_of_a_partial_where_a_part_was_infinite'),
    ('비가 맞는가 — 나누지 않고', 'rated_ok', 'num(v) and v / d <= ratio', 'num(v) and v <= ratio', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('비가 맞는가 — 두 성분을 알 때만', 'rated_ok', 'return all(num(v) and v / d <= ratio for v, d in have) and (len(have) < 2 or ratio in [v / d for v, d in have])', 'return len(have) < 2 or max(v / d if num(v) else math.inf for v, d in have) == ratio', 'infinite_ratio_of_a_partial_where_a_part_was_infinite'),
    ('비가 맞는가 — 큰 쪽과 같은지 안 봄', 'rated_ok', '(len(have) < 2 or ratio in [v / d for v, d in have])', 'True', 'ratio_of_a_partial_unlike_its_own_parts'),
    ('비가 맞는가 — 하나만 알아도 같아야 한다고', 'rated_ok', '(len(have) < 2 or ratio in [v / d for v, d in have])', '(not have or ratio in [v / d for v, d in have])', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('비가 맞는가 — 큰 쪽은 언제나 J_V 라고', 'rated_ok', 'ratio in [v / d for v, d in have])', 'ratio == have[0][0] / have[0][1])', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('비가 맞는가 — 큰 쪽은 언제나 J_D 라고', 'rated_ok', 'ratio in [v / d for v, d in have])', 'ratio == have[-1][0] / have[-1][1])', 'stopped_where_other_rows_had_a_value'),
    ('멈춘 작업의 비 — 아홉 점에서 안 봄', 'nine_agree', '*two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "rho"))', '*two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "없음"))', 'infinite_ratio_of_a_partial_where_both_parts_were_finite'),
    ('멈춘 작업의 비 — ρ 의 행이 함께 있을 때만', 'nine_agree', 'den = dens(row) if rated or said is not None else ()', 'said = said if rated else None\n            den = dens(row) if rated or said is not None else ()', 'infinite_ratio_of_a_partial_where_both_parts_were_finite'),
    ('멈춘 작업의 비 — 모르는 성분의 위를 안 봄', 'nine_agree', '[at_most(said, d) if v is None else v for v, d in zip(two, den)]', 'two', 'first_part_worse_than_the_ratio_of_a_partial_allows'),
    ('멈춘 작업의 비 — 모르는 성분이 바로 그 위라고', 'nine_agree', 'both = [ANY_VALUE if v is None else (branch(v),) for v in two]', 'two = two if said is None else [at_most(said, d) if v is None else v for v, d in zip(two, den)]\n            both = [ANY_VALUE if v is None else (branch(v),) for v in two]', 'infinite_ratio_of_a_partial_where_both_parts_were_finite'),
    ('멈춘 작업의 비 — 분모로 안 곱함', 'nine_agree', 'at_most(said, d) if v is None', 'said if v is None', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('멈춘 작업의 비 — 분모 둘을 바꿔 곱함', 'nine_agree', 'else v for v, d in zip(two, den)]', 'else v for v, d in zip(two, den[::-1])]', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('멈춘 작업의 비 — 갈래를 안 봄', 'nine_agree', ' if said is None or c == branch(said)))', '))', 'infinite_ratio_of_a_partial_where_both_parts_were_finite'),
    ('멈춘 작업의 비 — 넘친 비를 그대로 받음', 'nine_agree', '(branch(ratio),) if said is None and ratio is not None else', '(branch(ratio),) if ratio is not None else', 'infinite_ratio_of_a_partial_where_both_parts_were_finite'),
    ('멈춘 작업의 비 — ρ 의 행이 그 값을 모른다고', 'nine_agree', 'ratio = said if said is not None else None if', 'ratio = None if said is not None or', 'ratio_worse_than_the_ratio_of_a_partial_allows'),
    ('비가 허락하는 위 — 바로 그 값으로', 'at_most', 'math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)', 'ratio * den', 'ratio_of_a_partial_that_multiplies_back_to_less_than_its_part'),
    ('비가 허락하는 위 — 나누기로', 'at_most', 'math.nextafter(ratio, math.inf) * den', 'math.nextafter(ratio, math.inf) / den', 'partials_that_came_back_to_the_points_of_other_rows'),
    ('ρ 의 값을 모른다고', 'nine_agree', 'for v, d in zip(two, den)]), ratio))', 'for v, d in zip(two, den)]), None))', 'ratio_worse_than_the_ratio_of_a_partial_allows'),
    ('ρ 의 값을 성분 하나만으로', 'nine_agree', 'or None in two else max(v / d for v, d in zip(two, den)) if all(map(num, two)) else math.nan', 'or two == [None, None] else max(v / d for v, d in zip(two, den) if v is not None) if all(v is None or num(v) for v in two) else math.nan', 'rows_that_came_back_in_rare_ways'),
    ('ρ 의 아는 갈래를 안 씀', 'nine_agree', '(branch(ratio),) if said is None and ratio is not None else', '', 'ratio_that_never_overflowed'),
    ('다른 칸이 말한 값을 안 봄', 'nine_agree', 'den = dens(row) if rated', 'two = [None, None]\n            den = dens(row) if rated', 'better_value_at_its_seventh_point'),
    ('다른 칸 — J_V 만', 'nine_agree', 'den = dens(row) if rated', 'two = [two[0], None]\n            den = dens(row) if rated', 'equal_value_of_the_second_objective_at_the_start'),
    ('다른 칸 — J_D 만', 'nine_agree', 'den = dens(row) if rated', 'two = [None, two[1]]\n            den = dens(row) if rated', 'better_value_at_its_seventh_point'),
    ('ρ 의 값을 작은 쪽으로', 'nine_agree', 'max(v / d for v, d in zip(two, den))', 'min(v / d for v, d in zip(two, den))', 'one_ratio_not_finite_among_nine_evaluations'),
    ('ρ 의 값을 나누지 않고', 'nine_agree', 'max(v / d for v, d in zip(two, den))', 'max(two)', 'worse_ratio_than_its_parts_gave_at_the_start'),
    ('분모 둘을 바꿔', 'nine_agree', 'max(v / d for v, d in zip(two, den))', 'max(v / d for v, d in zip(two, den[::-1]))', 'rows_that_came_back_in_rare_ways'),
    ('ρ 가 넘칠 수 있음을 뺌', 'nine_agree', '(0, 1) if den and (wide or min(den) < 1e-154) else (0,)', '(0,)', 'one_ratio_not_finite_among_nine_evaluations'),
    ('넘친 비를 보류하지 않고 거부함', 'nine_agree', '(wide or min(den) < 1e-154)', 'min(den) < 1e-154', 'one_ratio_not_finite_among_nine_evaluations'),
    ('ρ 가 언제나 넘칠 수 있음', 'nine_agree', '(0, 1) if den and (wide or min(den) < 1e-154) else (0,)', '(0, 1)', 'one_ratio_not_finite_among_nine_evaluations'),
    ('분모 — J_V 만 봄', 'nine_agree', 'min(den) < 1e-154', 'den[0] < 1e-154', 'ratio_over_a_denominator_near_zero'),
    ('분모 — J_D 만 봄', 'nine_agree', 'min(den) < 1e-154', 'den[1] < 1e-154', 'ratio_over_a_denominator_near_zero'),
    ('아는 값의 갈래를 안 씀', 'nine_agree', 'both = [ANY_VALUE if v is None else (branch(v),) for v in two]', 'both = [ANY_VALUE for v in two]', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('ρ 의 갈래가 성분을 안 따름', 'nine_agree', 'for c in (ONLY_NAN if a or b else', 'for c in (ANY_VALUE if a or b else', 'gap_broken_beside_both_lost_values_of_one_objective'),
    ('끊긴 행을 안 넣음', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and returned:', 'value_lost_by_a_row_that_failed_in_the_tenth_evaluation'),
    ('끊긴 행은 아홉을 마친 것만', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and (returned or n > POINTS):', 'values_lost_by_one_of_the_rows_that_failed_together'),
    ('부분 기록을 안 넣음', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):', 'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and whole:', 'ratio_left_at_a_point_worse_than_the_ninth'),
    ('적지 못한 마지막 하나를 안 봐줌', 'finished', 'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")', 'unsure = 0', 'stopped_just_after_a_value_was_lost'),
    ('언제나 하나를 봐줌', 'finished', 'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")', 'unsure = 1', 'value_lost_by_a_row_that_failed_in_the_tenth_evaluation'),
    ('아홉에서 끊긴 것을 못 봄', 'finished', 'return nine[:done], done + unsure - len(nine[:done])', 'return nine, max(0, done + unsure - len(nine))', 'values_lost_in_a_partial_before_its_fourth_point'),
    ('같은 점의 값 — 재평가의 오류를 안 봄', 'twin_rows', 'seen.append((f"{kind} 의 재평가", r["reeval_error"]))', 'pass', 'one_point_that_failed_again_in_one_row_only'),
    ('같은 점의 값 — 성분을 안 봄', 'twin_rows', '*(r["components"].items() if kind == "rho" else', '*([] if kind == "rho" else', 'better_value_at_its_seventh_point'),
    ('같은 점의 값 — 라벨을 안 봄', 'twin_rows', ', ("라벨", [r["n_out_PE"], r["n_out_NE"], r.get("label_error")])]', ']', 'one_point_with_two_labels'),
    ('더 작은 값 — 덜 어긴 점만', 'asked', 'v < fun and (soon or near in (0, 1))', 'v < fun and (soon or near == 1)', 'better_value_at_its_seventh_point'),
    ('더 작은 값 — 똑같이 어긴 점만', 'asked', 'v < fun and (soon or near in (0, 1))', 'v < fun and (soon or near == 0)', 'value_a_little_beyond_the_ninth_that_was_smaller'),
    ('더 작은 값 — 더 어긴 점도', 'asked', 'v < fun and (soon or near in (0, 1))', 'v < fun', 'evaluated_again_a_little_closer'),
    ('더 작은 값 — 분명히 더 어긴 점도', 'asked', 'v < fun and (soon or near in (0, 1))', 'v < fun and (soon or near is not None)', 'rows_that_came_back_in_rare_ways'),
    ('더 작은 값을 안 봄', 'asked', 'v < fun and (soon or near in (0, 1)) or ', '', 'better_value_at_its_seventh_point'),
    ('처음 드는 값 — 앞의 점들을 안 봄', 'asked', 'return first[k] is not False and not (v is not None and v <= fun and any(to(i, at) in (0, 1) for i in range(k)))', 'return first[k] is not False', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 더 나쁜 값이어도 앞의 점들을 봄', 'asked', 'not (v is not None and v <= fun and any(', 'not (v is not None and any(', 'better_value_than_the_ninth_that_was_closer'),
    ('처음 드는 값 — 모르는 값이어도 앞의 점들을 봄', 'asked', 'not (v is not None and v <= fun and any(', 'not (any(', 'better_value_than_the_ninth_that_was_closer'),
    ('처음 드는 값 — 같은 값이면 앞의 점들을 안 봄', 'asked', 'v <= fun and any(', 'v < fun and any(', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 바로 앞의 점만', 'asked', 'for i in range(k)))', 'for i in range(max(0, k - 1), k)))', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 첫 점만', 'asked', 'for i in range(k)))', 'for i in range(min(k, 1))))', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 그 점 자신까지', 'asked', 'for i in range(k)))', 'for i in range(k + 1)))', 'a1_infinite_value_left_after_nine_evaluations'),
    ('처음 드는 값 — 앞의 점이 덜 어겼을 때만', 'asked', 'to(i, at) in (0, 1) for i', 'to(i, at) == 1 for i', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 앞의 점이 똑같이 어겼을 때만', 'asked', 'to(i, at) in (0, 1) for i', 'to(i, at) == 0 for i', 'infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth'),
    ('처음 드는 값 — 앞의 점과 끝자리에서 갈려도', 'asked', 'to(i, at) in (0, 1) for i', 'to(i, at) != -1 for i', 'a1_infinite_value_left_after_nine_evaluations'),
    ('처음 드는 값 — 무한대는 안 봄', 'asked', 'v = math.inf if b else known[k] if known else None\n        return first[k]', 'v = None if b else known[k] if known else None\n        return first[k]', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('처음 드는 값 — 아는 값은 안 봄', 'asked', 'v = math.inf if b else known[k] if known else None\n        return first[k]', 'v = math.inf if b else None\n        return first[k]', 'value_that_the_ninth_beat_or_shut_out'),
    ('처음 드는 값 — 앞의 점보다 더 어겨도', 'asked', 'return first[k] is not False and not (', 'return not (', 'infinite_value_beside_three_finite_ones'),
    ('처음 드는 값 — 끝자리가 가르는 점은 못 듦', 'asked', 'return first[k] is not False and not (', 'return first[k] and not (', 'a1_infinite_value_left_after_nine_evaluations'),
    ('무한대끼리 안 견줌', 'asked', 'v = math.inf if b else known[k] if known else None\n        near =', 'v = None if b else known[k] if known else None\n        near =', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('아는 값과 안 견줌', 'asked', 'v = math.inf if b else known[k] if known else None\n        near =', 'v = math.inf if b else None\n        near =', 'better_value_at_its_seventh_point'),
    ('어긴 점끼리 — 어긴 만큼을 안 봄', 'asked', 'near = to(k, at) if out else 0', 'near = 0', 'equal_value_at_a_point_that_broke_the_gap_less'),
    ('경계의 점도 어긴 만큼을 견줌', 'asked', 'near = to(k, at) if out else 0', 'near = to(k, at)', 'worse_value_a_hair_beyond_the_edge_of_the_gap'),
    ('견줄 때 — 덜 어겼을 수 없는 점을 모름', 'asked', 'return 0 if at == size and no_less[k] else nearer(', 'return nearer(', 'infinite_value_that_broke_the_gap_as_much_as_the_fourth'),
    ('견줄 때 — 아홉에서 든 점에도', 'asked', '0 if at == size and no_less[k] else', '0 if no_less[k] else', 'equal_value_at_the_eighth_point_that_broke_the_gap_more'),
    ('뒤의 점을 아홉의 것으로', 'asked', '(far, r["x"][2:] if at < size else None)', '(far, r["x"][2:])', 'evaluated_again_a_little_closer'),
    ('돌려받은 점이 못 들었어도', 'asked', '(() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True)', '(tuple(b for b in may if b == 2 or first[k] is not True)', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('못 들 때의 돌려받은 점', 'asked', '(() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True)', '(() if k == at and c < 2 else tuple(b for b in ANY_VALUE if b == 2 or first[k] is not True)', 'infinite_value_at_the_fourth_point_beside_finite_ones'),
    ('덜 어긴 점의 값이 못 들 수 있다고', 'asked', 'tuple(b for b in may if b == 2 or first[k] is not True)', 'may', 'equal_value_at_a_point_that_broke_the_gap_less'),
    ('끝자리가 가르는 점은 늘 듦', 'asked', 'b == 2 or first[k] is not True', 'b == 2 or first[k] is False', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('처음 들 때 — 돌려받은 점을 이기는지 안 봄', 'asked', 'opens(k, b, at) and not beats(k, b, at)), tuple(', 'opens(k, b, at)), tuple(', 'equal_value_of_the_second_objective_at_the_start'),
    ('처음 들 때 — 들 수 있는지 안 봄', 'asked', 'b < 2 and opens(k, b, at) and not beats', 'b < 2 and not beats', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('처음 들 때 — NaN 도 값으로', 'asked', 'if b < 2 and opens(k, b, at)', 'if opens(k, b, at)', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('값이 있을 때 — 돌려받은 점을 이기는지 안 봄', 'asked', 'tuple(b for b in may if not beats(k, b, at))))', 'may))', 'better_value_at_its_seventh_point'),
    ('NaN 만 셈', 'step', 'n += c > 0', 'n += c == 2', 'infinite_value_at_the_start_and_no_other'),
    ('값이 들어온 뒤의 갈래를 안 봄', 'step', 'return ((n, True),) * (c in taken)', 'return ((n, True),)', 'better_value_at_its_seventh_point'),
    ('못 들 때의 갈래를 안 봄', 'step', '((n, False),) * (c in blocked)', '((n, False),)', 'equal_value_at_a_point_that_broke_the_gap_less'),
    ('처음 들 때의 갈래를 안 봄', 'step', '((n, True),) * (c in entry)', '((n, True),) * (c < 2)', 'equal_value_of_the_second_objective_at_the_start'),
    ('처음 들 때를 값이 있을 때와 같게', 'step', '((n, True),) * (c in entry)', '((n, True),) * (c < 2 and c in taken)', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('첫 점과만 견줌', 'first_nine', 'for q, *_, gap in NINE[key]}', 'for q, *_, gap in NINE[key][:1]}', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('A2 — 덜 어긴 점을 제약대로', 'asked', 'k == 0 if free else f for', 'f for', 'a2_value_never_seen'),
    ('처음 아홉 평가 — 아홉째 뒤의 것도', 'twin_rows', '(n < POINTS or n == POINTS and called_by(e))', '(n <= POINTS)', 'ratio_that_went_on_after_the_ninth'),
)


@contextlib.contextmanager
def altered(piece):
    """그 조각만 바꾼 판정기 — 끝나면 되돌린다."""
    name, fn, was, now, _ = piece
    own, text = getattr(J, fn), inspect.getsource(getattr(J, fn))
    for a, b in zip(was, now) if type(was) is tuple else ((was, now),):   # 한 조각이 두 글을 함께 바꾸기도 한다
        assert text.count(a) == 1, (name, text.count(a))
        text = text.replace(a, b)
    exec(compile(text, fn, "exec"), vars(J))                              # noqa: S102 — 옆에 있는 우리 모형의 글이다
    forget()
    try:
        yield
    finally:
        setattr(J, fn, own)
        forget()


def forget():
    """식의 답과 이미 받은 행을 외워 둔 것을 비운다."""
    J.NINE.clear(), J.CALM.clear(), J.PASSED.clear(), J.some_way.cache_clear(), J.step.cache_clear(), J.ways_to.cache_clear()


def answer(got):
    return next((k for k in ("거부", "보류") if any(v[5] == k for v in got.values())), "받음")


CASES = {case[0]: case for case in J.EVERY}


def noticed(i):
    """조각 하나 → (등록한 답, 바꾼 판정기의 답, 등록한 것과 다른가, 바꾼 판정기가 든 까닭). 답이 같아도 걸린 확인이 다르면 다른 것이다."""
    who = PIECES[i][-1]
    want, (rec, pin) = (J.wanted_of(who), (J.NORMAL[who](), J.PIN_SMALL)) if who in J.NORMAL else (CASES[who][1], J.build(CASES[who]))      # 없는 이름이면 KeyError 다
    right = J.judge(rec, pin)
    assert J.holds(want, right), who
    with altered(PIECES[i]):
        got = J.judge(rec, pin)
    return answer(right), answer(got), not J.holds(want, got), next((J.why(v) for v in got.values() if v[5] != "받음"), "")


def enough(job):
    """(씨, 수) → 두 비 가운데 큰 것만 아는 점에서, 모르는 성분의 위라고 본 것 (`at_most`) 보다 그 성분이 큰 것의 수와, 그 위가 참값의 몇 배까지 넓은가."""
    (seed, n), out, wide = job, 0, 0.0
    g = random.Random(seed)
    for _ in range(n):
        v, d = (math.ldexp(g.uniform(0.5, 1.0), g.randrange(-200, 200)) for _ in range(2))
        top = J.at_most(v / d, d)
        out, wide = out + (top < v), max(wide, top / v - 1)
    return out, wide


def alone(job):
    """(영역, run) → 평가 2,000 번을 다 쓴 행 하나를 다른 행 없이 놓아 볼 때 받는 것 {(돌려받은 자리, 값, 유한하지 않던 평가의 수)}. 자리는 처음 아홉과, 그 가운데 간격 제약을 어긴 점의 바로 곁이다."""
    (x0, *_, nine), n, free = of(*job), J.MAXFEV, (((0,), (1,), (2,)),) * J.POINTS
    where = {**{k: p for k, (p, *_) in enumerate(nine)}, **{name: x for name, (_, x) in around(*job)[1].items() if type(name) is str}}
    return {(name, v, lost) for name, x in where.items() for v in (INF, 3.5) for lost in range(n - 10, n + 1)
            if any(J.some_way((one,), free) for one in J.asked(0, {"region": job[0], "x0": x0, "x": x, "fun": v, "nfev": n, "n_eval": n, "nit": n, "n_nonfinite": lost}, nine))}


def total(fn, jobs):
    return [sum(v) for v in zip(*J.pooled(fn, jobs))]


def main():
    n, seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000, int(sys.argv[2]) if len(sys.argv) > 2 else 20261229
    every = [(region, run) for region in ("A0", "A1", "A2") for run in range(128)]
    margin = min(abs(J.Fraction(x[2]) - J.Fraction(x[3]) - J.GAP) for region, run in every if region != "A2" for x, *_ in of(region, run)[-1])
    print(f"봉인 시작점 128 × 상자 둘의 처음 아홉 점 — 간격 제약의 경계에서 가장 가까운 것도 {float(margin):.3g} 떨어져 있다 (최적화기의 폭 {TOL:g})")
    assert margin > 10 ** 6 * J.KEPT                                      # 어겼는지를 실수의 끝자리가 가르는 점은 없다
    for region, run in every:                                             # 모형의 아홉 점과 옮기기 앞의 시작점이 옮긴 글이 평가하는 점과 비트까지 같고, 앞의 점보다 덜 어겼는지도 같다
        (x0, was, scaled, nine), p = of(region, run), problem(region)
        assert [marshal.dumps(p.build(z), 2) for z in scaled] == [key for _, key, *_ in nine] and p.build(was) == J.unmoved(x0, p.lo, p.hi)
        assert [easier(p, z) for z in scaled] == [ways for _, _, _, ways, *_ in nine]
        cvs = [p.maxcv(z) for z in scaled]
        assert region == "A2" or all(less is None and any(abs(cvs[k] - cv) <= HAIR for cv in cvs[:k]) or less is all(cvs[k] < cv for cv in cvs[:k]) for k, (*_, less, _) in enumerate(nine)), (region, run)

    ways = [(z, J.box_of(region), one[3]) for region, run in every for z, one in zip(*of(region, run)[2:])]
    with altered(("축척한 좌표를 넣지 않음", "closer", "min(max(v, -1.0), 1.0) * (0.5", "v * (0.5", "")):
        loose = sum(J.closer(z, *box) != was for z, box, was in ways)
    print(f"덜 어긴 좌표에서도 나오는가 (`closer`) — 같은 수가 나오는 끝까지 찾은 것과 아홉 점 {len(ways):,} 모두에서 같다. 그 셈에서 축척한 좌표를 −1 과 1 사이에 넣는 것을 빼면 답이 달라지는 점 {loose} (0 이면 어느 기록도 알아챌 수 없어 조각으로 세지 않는다)")
    ends = [max(v) for v in zip(*J.pooled(rounding, [(seed + 900 + k, 6_000) for k in range(16)]))]
    print(f"두 점의 어긴 만큼의 차이가 셈의 반올림으로 달라지는 끝 — A0 {ends[0]:.3g} · A1 {ends[1]:.3g} (무작위 96,000 점씩 · 곱과 더하기의 차례 셋) · 모형이 끝자리가 가른다고 보는 폭 {float(J.HAIR):.3g}")
    assert max(ends) < 2.0e-15 < J.HAIR

    parts = J.pooled(batch, [(seed + k, n // 200) for k in range(200)])
    (returned, one, nine, ratio), seen = [sum(v) for v in zip(*(got for got, _ in parts))], sum((v for _, v in parts), Counter())
    print(f"하나. 무작위 묶음 {n // 200 * 200:,} — 돌려받은 행 {returned:,} ({' · '.join(f'{k} {v:,}' for k, v in seen.items() if k not in CUT)})")
    print(f"   오류로 끊겨 돌려준 것이 없는 행 {sum(seen[k] for k in CUT):,} ({' · '.join(f'{k} {seen[k]:,}' for k in CUT)})")
    print(f"   '돌려준 점' 이나 나올 수 없는 수에 걸린 행 {one} · '처음 아홉 점' 이나 '넘친 비' 에 걸린 묶음 {nine} · 멈춘 작업의 비가 다른 행의 두 성분과 맞지 않는다고 본 점 {ratio}")
    assert not one and not nine and not ratio and len(seen) == 16 + len(CUT) and all(v > 0 for v in seen.values())

    kinds, g = {}, random.Random(seed)
    for region, run in every:
        kinds.setdefault(shape(region, run), (region, run))
    few = {shape(*at)[:-1]: at for at in kinds.values()}                  # 뒤의 평가 두 번까지 놓는 것은 어긋남의 차례와 끝자리 좌표만 다른 꼴마다 하나
    size = J.POINTS
    some = [(2,) * k + (c,) * (size - k) for k in range(size + 1) for c in (0, 1)][:-1] + [tuple(g.choice((0, 1, 2)) for _ in range(size)) for _ in range(FREE)]
    out, takes, refused, extra = total(both_ways, [(*at, some[k:k + 20], 1) for at in kinds.values() for k in range(0, len(some), 20)] + [(*at, some[k:k + 5], 2) for at in few.values() for k in range(0, TWICE, 5)])
    print(f"둘. 시작점 {len(every)} — 꼴 {len(kinds)}, 꼴마다 갈래 {len(some)} (뒤의 평가 한 번까지 · 어긋남의 차례와 끝자리 좌표만 다른 꼴 {len(few)} 에서는 갈래 {TWICE} 을 두 번까지도) — 나올 수 있는 결과 {out:,} · 식이 받는 결과 {takes:,} · "
          f"나오는데 거부한 것 {refused} · 받는데 나오지 않는 것 {extra}")
    assert not refused and not extra and out == takes > 0
    yes, no, wrong = total(against_one, list(kinds.values()))
    print(f"   아는 값 하나와 견주기 {yes + no:,} — 받는 것 {yes:,} · 거부하는 것 {no:,} · 벌점을 훑어 본 것과 어긋난 것 {wrong}")
    assert not wrong and min(yes, no) > 1000
    yes, no, refused, extra = total(against_one_again, list(kinds.values()))
    print(f"   뒤에서 다시 얻은 점과 그 곁의 점을 아는 값 하나와 견주기 {yes + no:,} — 받는 것 {yes:,} · 거부하는 것 {no:,} · 나오는데 거부한 것 {refused} · 받는데 나오지 않는 것 {extra}")
    assert not refused and not extra and min(yes, no) > 1000

    those = [at for at in every if at[0] != "A2"]
    tight = J.pooled(alone, those)
    with altered(next(p for p in PIECES if p[0] == "처음 드는 값 — 앞의 점들을 안 봄")):
        loose = J.pooled(alone, those)
    more = {(*at, name): sorted((v, lost) for spot, v, lost in b - a if spot == name) for at, a, b in zip(those, tight, loose) for name in {spot for spot, *_ in b - a}}
    lost = sorted({one[1] for v in more.values() for one in v})
    print(f"   처음 드는 값의 식 (정정 기록의 R11) 을 빼고 행을 하나씩 놓아 보면 — 더 받는 꼴 {len(more)} (영역 {' · '.join(sorted({k[0] for k in more}))} 의 시작점 {len({k[:2] for k in more})}) · 돌려받은 값 {' · '.join(sorted({repr(one[0]) for v in more.values() for one in v}))} · "
          f"평가 {J.MAXFEV:,} 번 가운데 유한하지 않은 것 {lost[0]:,} – {lost[-1]:,} 번 · 덜 받는 꼴 {sum(len(a - b) for a, b in zip(tight, loose))}")
    assert more and all(a <= b for a, b in zip(tight, loose))

    jobs = [(seed + 700 + k, 50_000) for k in range(16)]
    low, wide = zip(*J.pooled(enough, jobs))
    with altered(("비가 허락하는 위를 바로 그 값으로", "at_most", *TOP, "")):
        short = sum(v for v, _ in J.pooled(enough, jobs))
    print(f"   멈춘 작업의 비가 허락하는 성분의 위 (`at_most`) — 무작위 {16 * 50_000:,} 쌍에서 참값보다 작은 것 {sum(low)} · 참값보다 큰 만큼은 많아야 {max(wide):.2g} 배 · 반올림의 몫을 빼면 작은 것 {short:,}")
    assert not sum(low) and max(wide) < 1e-15 and short > 1000

    can, cannot, wrong = total(placed, [(seed + 500 + k, 1000) for k in range(40)])
    print(f"셋. 함께 놓기 {can + cannot:,} — 놓을 수 있는 것 {can:,} · 없는 것 {cannot:,} · 빠짐없이 놓아 본 것과 어긋난 것 {wrong}")
    assert not wrong and min(can, cannot) > 1000

    found = J.pooled(noticed, range(len(PIECES)))
    n = Counter((right, got) for right, got, *_ in found)
    missed = [name for (name, *_), (*_, other, _) in zip(PIECES, found) if not other]
    print(f"넷. 식의 조각 {len(PIECES)} — 조각을 하나씩 틀리게 바꾼 판정기로 등록한 기록 {len({p[-1] for p in PIECES})} 을 다시 판정했다: {' · '.join(f'{a} → {b} {v}' for (a, b), v in sorted(n.items()))}")
    for (name, fn, _, _, who), (right, got, other, why) in zip(PIECES, found):
        print(f"   {fn} — {name}: {who} {right} → {got}" + (f" ({why})" if right == got else ""))
    print(f"   알아채지 못한 조각 {len(missed)}")
    assert not missed, missed
    assert {p[1] for p in PIECES} == {*NINE_RULE, *INPUTS}


TOP = ('math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)', 'ratio * den')
FREE, TWICE = 200, 40                                                     # 꼴마다 무작위로 놓는 갈래의 수 · 뒤의 평가를 두 번까지 놓는 갈래의 수


if __name__ == "__main__":
    main()
