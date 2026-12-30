"""표 3 · 4 의 고침을, 최적화기가 점을 거르고 고르는 자리를 옮긴 계산 (요청서 v6 의 `filter_v6.py`) 에 넣어 본다 — 나올 수 있는 행을 거부하지 않는가 · 받는 것은 나올 수 있는가. 최적화기는 부르지 않는다.
`filter_v6.py` 의 '뒤의 평가' 에 둘을 더했다: 처음 아홉의 한 점과 d_P · d_N 이 같고 나머지 두 좌표가 다른 점, 그리고 그 두 좌표의 z 를 끝자리에서 조금 흔든 것. 되돌리면 같은 수가 되는 z 가 여럿이면 어긴 만큼이 끝자리에서 다를 수
있고, 하나뿐이면 똑같다. 여기서는 이웃한 z 를 되돌려 보아 그것을 정한다 (고침이 쓰는 이진 탐색을 빌려 쓰지 않는다).
쓰는 법: python3 -I -B filter_fixed_v6.py <rows|sets|values> <v6|fixed|strict> <몇째 조각> <조각의 수>   (한 프로세스 · 하나에 1 분 안)
  strict = 일부러 틀리게 고친 것 (되돌리면 같은 수가 되는 z 가 여럿이어도 똑같이 어겼다고 봄) — 이 견줌이 틀린 고침을 알아채는지 본다
  rows 무작위 평가열에서 나온 행을 거부하는가 · sets 행 하나에서 나올 수 있는 결과의 모임과 받는 결과의 모임이 같은가 · values 아는 값 하나와 견주는 것이 벌점을 훑어 본 것과 같은가"""
import functools
import itertools
import math
import random
import sys
import types
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_v6 as X                                       # noqa: E402
from harness_v6 import TOOLS, model_with                   # noqa: E402

WHAT, WHICH, PART, OF = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FIXED = {"v6": False, "fixed": True, "strict": True}[WHICH]
EDITS = {e[0]: e for e in (X.B1 + X.B2 + X.NAN + X.IF1 if FIXED else [])}
if WHICH == "strict":
    EDITS[X.SOLE[0]] = (X.SOLE[0], X.SOLE[0].replace("on_the_edge(p, (lo, hi)), ", "on_the_edge(p, (lo, hi)), True, "))
J = sys.modules["judge_model_v6"] = model_with(*EDITS.values())


def load_filter():
    text, old = (TOOLS / "filter_v6.py").read_text(encoding="utf-8"), 'J = load("judge_model_v6")\n'
    assert text.count(old) == 1
    m = sys.modules["filter_v6"] = types.ModuleType("filter_v6")
    m.__file__ = str(TOOLS / "filter_v6.py")
    exec(compile(text.replace(old, 'J = sys.modules["judge_model_v6"]\n'), "filter_v6", "exec"), m.__dict__)
    return m


L = load_filter()
INF, NAN, HAIR = L.INF, L.NAN, L.HAIR
of = functools.lru_cache(maxsize=None)(L.of)


def alone(p, z):
    """d_P · d_N 을 내는 z 가 저마다 그것 하나뿐이고 상자의 끝에 붙어 있지 않은가 — 이웃한 z 를 되돌려 본다 (되돌리는 식은 차례를 지킨다)."""
    def back(j, v):
        return p.build([v if k == j else 0.0 for k in range(4)])[j]
    return all(-1 < z[j] < 1 and back(j, math.nextafter(z[j], -2.0)) != back(j, z[j]) != back(j, math.nextafter(z[j], 2.0)) for j in (2, 3))


@functools.lru_cache(maxsize=None)
def soles(region, run):
    return tuple(alone(L.problem(region), z) for z in of(region, run)[2])


# ── rows

def later(g, p, nine, was=L.later):
    z = was(g, p, nine)
    if g.random() < 0.5:                                                  # 아홉의 한 점과 d_P · d_N 이 같은 점
        q = g.choice(nine)
        z = [*(q[:2] if g.random() < 0.3 else z[:2]), *q[2:]]
    if g.random() < 0.4:                                                  # 그 두 좌표를 끝자리에서 흔든다
        for j in (2, 3):
            for _ in range(g.randrange(4)):
                z[j] = math.nextafter(z[j], g.choice((-2.0, 2.0)))
    return [min(max(v, L.BELOW), 1.0) for v in z]


def rows_part(n, seed):
    L.later = later
    g, seen, C = random.Random(seed), Counter(), Counter()
    for _ in range(n):
        pa, back, told, returned = L.rows(g, seen)
        done = [(u, run, r, *J.finished(r, nine)) for u, run, r, nine in back]
        C["돌려받은 행"] += len(returned)
        C["'수와 점' 에 걸린 행"] += sum(not J.returned_ok(r, box) for r, box in returned)
        C["'돌려준 점' 에 걸린 행"] += sum(not J.best_of_nine(r, box) for r, box in returned)
        C["'처음 아홉 점' 에 걸린 묶음"] += not J.nine_agree(pa, done, told, *[True] * FIXED)
        C["'넘친 비' 에 걸린 묶음"] += FIXED and not J.nine_agree(pa, done, told)
        for u, run, r, nine in back:
            if r.get("x") and r["region"] != "A2" and r["nfev"] > J.POINTS and J.over_by(r) > 2 * J.KEPT:
                same = [k for k, q in enumerate(nine) if q[0][2:] == r["x"][2:]]
                C["뒤의 평가가 있고 간격을 어긴 채 돌려받은 행"] += 1
                C["  그 가운데 아홉의 한 점과 두 좌표가 같은 것"] += bool(same)
                C["    또 그 가운데 z 가 하나뿐인 것 — 표 4 의 고침이 닿는 행"] += any(soles(r["region"], run)[k] for k in same)
    return C


# ── sets · values

@functools.lru_cache(maxsize=None)
def spots_of(region, run):
    """`filter_v6.around` 의 뒤의 점에 '아홉의 한 점과 두 좌표가 같은 다른 점' 을 더한 것. 어긴 만큼은 그 점의 것을 따르고, z 가 여럿인 좌표면 조금 덜 어긴 것도 둔다. z 가 하나뿐인 점에는 '덜 어김' 이 없다."""
    (tilts, spots), (_, _, scaled, nine), p, sole, seen = L.around(region, run), of(region, run), L.problem(region), soles(region, run), []
    spots = {name: v for name, v in spots.items() if not (type(name) is tuple and len(name) == 3 and sole[name[1]])}
    for k, z in enumerate(scaled):
        if p.maxcv(z) and nine[k][0][2:] not in seen:
            seen.append(nine[k][0][2:])
            x = p.build([*L.GOOD[:2], *(min(max(v, -1.0), 1.0) for v in z[2:])])
            assert x[2:] == nine[k][0][2:] and x not in [q[0] for q in nine]
            spots[f"같은 두 좌표 {k}"] = ("따름", k, 0.0), x
            if not sole[k]:
                spots["덜", f"같은 두 좌표 {k}"] = ("따름", k, 3 * HAIR), x
    return tilts, spots, sole


def comes_out(cvs, spots, sole, classes, more):
    """`filter_v6.comes_out` 와 같다 — 다른 것은 둘: z 가 하나뿐인 점을 다시 평가하면 어긴 만큼이 똑같고, 새로 더한 점의 어긴 만큼은 아홉의 그 점을 따른다."""
    size, lost, out = len(classes), sum(c > 0 for c in classes), set()
    every = [(k, None) for k in range(size)] + [(-1 - k, None) for k in range(size) if cvs[k] and not sole[k]] + [(name, c) for name in spots for c in L.WORTH]
    for m in range(more + 1):
        for after in itertools.product(every, repeat=m):
            for best in {k for k, c in enumerate(classes) if not c} | {name for name, c in after if c == 0} or {None}:
                nine, tail, n = [(cvs[k], L.WORTH[c] if c or k == best else 2.0 + k / 100, k) for k, c in enumerate(classes)], [], lost
                for name, c in after:
                    if c is None:
                        cv, v, k = nine[max(name, -1 - name)]
                        tail.append((cv - 3 * HAIR * (name < 0), v, k))
                        n += classes[k] > 0
                    else:
                        cv = spots[name][0]
                        tail.append((cvs[cv[1]] - cv[2] if type(cv) is tuple else cv, L.WORTH[c] if c or name == best else 1e9, name))
                        n += c > 0
                who, v = L.play(nine + tail)
                out.add((who[1] if type(who) is tuple else who, J.branch(v), m, n))
    return out


def sets_of(region, run, some, more):
    (tilts, spots, sole), (x0, _, _, nine), got, odd = spots_of(region, run), of(region, run), Counter(), Counter()
    points = [(k, q[0]) for k, q in enumerate(nine)] + [(name, x) for name, (_, x) in spots.items() if type(name) is str]
    wants = [((name, c, m, n), J.asked(0, {"region": region, "x0": x0, "x": x, "fun": L.WORTH[c], "nfev": len(nine) + m, "n_eval": len(nine) + m, "n_nonfinite": n}, nine))
             for name, x in points for c in L.WORTH for m in range(more + 1) for n in range(len(nine) + m + 1)]
    for classes in some:
        there, lost = tuple(((k,),) for k in classes), sum(k > 0 for k in classes)
        out = set().union(*(comes_out(cvs, spots, sole, classes, more) for cvs in tilts))
        takes = {want for want, ways in wants if lost <= want[3] <= lost + want[2] and any(J.some_way((one,), there) for one in ways)}
        got.update({"나올 수 있는 결과": len(out), "받는 결과": len(takes), "나오는데 거부한 것": len(out - takes), "받는데 나오지 않는 것": len(takes - out)})
        for name, *_ in takes ^ out:
            j = name if type(name) is int else int(name.split()[-1]) if name.startswith("같은") else None
            odd["z 가 하나뿐인 두 좌표의 점" if j is not None and sole[j] else "그 밖의 점"] += 1
    return got, odd


def values_of(region, run):
    """돌려받은 점이 뒤에 얻은 것일 수 있을 때 (평가 열 번), 아홉의 다른 점 하나의 아는 값과 견주는 것 — 양쪽으로 본다.
    받는 것이 나올 수 있는가: 목록이 값을 받은 뒤의 몫 (`asked` 의 둘째 칸) 을, 두 점과 뒤의 평가만 놓고 벌점을 훑어 본 것과 견준다 (목록이 NaN 뿐인 동안의 몫은 sets 가 견준다).
    나오는 것을 거부하지 않는가: 규칙 전체 (나머지 점의 값과 비유한의 수는 무엇이든) 가 거부한 것마다, 아홉 점을 모두 놓은 평가열 가운데 그 결과가 나오는 것을 찾는다 — 하나라도 있으면 잘못 거부한 것이다."""
    (tilts, spots, sole), (x0, _, _, nine), got = spots_of(region, run), of(region, run), Counter()
    size, same = len(nine), {name: (cv[1], x) for name, (cv, x) in spots.items() if type(name) is str and type(cv) is tuple}
    others = [lambda i, k, a=a, b=b: a if i < k else b for a, b in ((NAN, NAN), (1e9, 1e9), (INF, INF), (NAN, 1e9), (1e9, NAN))]
    for at in (*range(size), *same):
        j, x = (at, nine[at][0]) if type(at) is int else same[at]
        early = [None] if type(at) is str else [f_ for f_ in ("같음", 0.25, 3.0, INF, NAN)] if nine[at][2] else ["같음"]      # 아홉에서 그 점의 값 — 끝자리가 갈리는 좌표면 뒤의 것과 다를 수 있다
        for k, f, v in itertools.product([k for k in range(size) if k != at], (1.0, INF), (0.5, 1.0, 2.0, INF)):
            r, knows = {"region": region, "x0": x0, "x": x, "fun": f, "nfev": size + 1, "n_eval": size + 1}, [v if i == k else None for i in range(size)]
            held = any(J.branch(v) in steps[k][1] for _, steps, _ in J.asked(0, dict(r, n_nonfinite=0), nine, knows))
            there = tuple(((J.branch(v),),) if i == k else ((0,), (1,), (2,)) for i in range(size))
            takes = any(J.some_way((way,), there) for n in range(size + 2) for way in J.asked(0, dict(r, n_nonfinite=n), nine, knows))
            two = nine_too = False
            for cvs in tilts:
                ends = [cvs[j]] + ([] if sole[j] else [cvs[j] - 3 * HAIR] * (cvs[j] > 0)) + [spots[name][0] for name in (("끝", at), ("끝", at, "덜 어김")) if name in spots]
                for w in early:
                    w = f if w == "같음" else w
                    if w is None or not math.isnan(w):
                        before = sorted([(cvs[k], v, k)] + ([] if w is None else [(cvs[at], w, at)]), key=lambda q: q[2])
                        for order in ([] if w is None else [before]) + [before + [(cv, f, at)] for cv in ends]:
                            two = two or any(J.eq([*L.play(order, penalty)], [at, f]) for penalty in (0.0, 1.0, 1e3, 1e6, 1e18))
                    if not takes:
                        for other in others:
                            whole = [(cvs[i], v if i == k else w if i == at else other(i, k), i) for i in range(size)]
                            nine_too = nine_too or any(J.eq([*L.play(whole + [late], penalty)], [at, f]) for late in [(cv, f, at) for cv in ends] + [(cvs[0] + 9.0, NAN, "뒤")] for penalty in (0.0, 1.0, 1e18))
            got.update({"견준 것": 1, "받는 것": held, "거부하는 것": not held, "나오는데 거부한 것": nine_too, "받는데 나오지 않는 것": held and not two})
    return got


def kinds_of():
    """시작점의 꼴마다 하나 — `filter_v6.shape` 에 '점마다 두 좌표의 z 가 하나뿐인가' 를 더해 가른다."""
    kinds = {}
    for region, run in itertools.product(("A0", "A1", "A2"), range(128)):
        kinds.setdefault((L.shape(region, run), soles(region, run)), (region, run))
    return list(kinds.values())


def show(name, C):
    print(name + " — " + " · ".join(f"{k.strip()} {v:,}" for k, v in C.items()), flush=True)


if __name__ == "__main__":
    label = f"{WHAT} · {dict(v6='v6 그대로', fixed='고친 모형', strict='일부러 틀리게 고친 모형')[WHICH]} · 조각 {PART + 1}/{OF}"
    if WHAT == "rows":
        C = rows_part(700, 20261230 + PART)
        print(label)
        for k, v in C.items():
            print(f"   {k}: {v:,}")
    else:
        kinds, C, odd, g = kinds_of(), Counter(), Counter(), random.Random(20261230)
        size = J.POINTS
        some = [(2,) * k + (c,) * (size - k) for k in range(size + 1) for c in (0, 1)][:-1] + [tuple(g.choice((0, 1, 2)) for _ in range(size)) for _ in range(20)]
        for region, run in kinds[PART::OF]:
            if WHAT == "values":
                C.update(values_of(region, run))
            else:
                for classes, more in ((some, 1), ([some[-1], (2,) * size], 2)):
                    a, b = sets_of(region, run, classes, more)
                    C.update(a)
                    odd.update(b)
        show(f"{label} · 꼴 {len(kinds[PART::OF])}/{len(kinds)}", C)
        if odd:
            show("   어긋난 결과의 점", odd)
