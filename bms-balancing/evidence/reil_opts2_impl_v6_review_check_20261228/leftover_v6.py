"""표 4 를 고친 뒤에도 남는 것 — 어긴 만큼이 실수의 끝자리에서만 갈리는 두 점이 있을 때, 판정기는 두 비교를 따로따로 '모른다' 고 본다. 둘을 함께 놓으면 나올 수 없는 결과를 얼마나 받는가 (고친 모형 · 최적화기는 부르지 않는다).
그런 짝이 있는 시작점의 꼴마다, 뒤에 얻었다고 적은 점 (짝의 한 점과 두 좌표가 같은 점 · 짝의 한 점 자신) · 아홉의 갈래 · 아는 값 하나 (짝의 한 점 또는 없음) · 유한하지 않은 값의 수를 훑어, 판정기가 받는 것마다 평가열을 지어 본다.
쓰는 법: python3 -I -B leftover_v6.py <몇째 조각> <조각의 수>"""
import itertools
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
PART, OF = int(sys.argv[1]), int(sys.argv[2])
sys.argv = ["filter_fixed_v6.py", "sets", "fixed", "0", "1"]
import filter_fixed_v6 as Z                                # noqa: E402

L, J, INF, NAN, HAIR = Z.L, Z.J, Z.INF, Z.NAN, Z.HAIR
size, g = J.POINTS, random.Random(20261230)
CLASSES = sorted({(2,) * k + (c,) * (size - k) for k in range(size + 1) for c in (0, 1)} | {tuple(g.choice((0, 1, 2)) for _ in range(size)) for _ in range(6)})
PENALTIES = (0.0, 1.0, 1e18)


def comes(tilts, sole, classes, worth, j, tag, fun, m, n):
    """이 결과가 나오는 평가열이 있는가. worth = 아홉 가운데 값을 정해 둔 점. 돌려받는 점은 뒤에서 평가했거나, 아홉의 그 점 자신이면 아홉에서 온 것일 수도 있다. 뒤에서 평가한 것의 어긴 만큼은 j 째 점의 것이고,
    그 두 좌표를 내는 z 가 여럿이면 끝자리에서 다를 수 있다. 뒤의 다른 평가에는 지킨 것 · 아홉의 어느 것보다 덜 어긴 것 · j 째 점보다 덜 · 똑같이 · 더 어긴 것에 좋은 값 · 나쁜 값 · 무한 · NaN 을 놓아 본다."""
    lost = sum(c > 0 for c in classes)
    spare = [(cv, v, "다른 점") for cv in ((j, 0.0), (j, 3 * HAIR), (j, -3 * HAIR), "가장 덜", (j, 1e-3), 9.0, 0.0) for v in (0.75, 1e300, INF, NAN)]
    late = [[*some[:at], None, *some[at:]] for some in itertools.combinations_with_replacement(spare, m - 1) for at in range(m)]      # None = 돌려받는 점
    own = [list(some) for some in itertools.combinations_with_replacement(spare, m)] if tag == j and J.branch(fun) == classes[j] else []
    for tail in late + own:
        if lost + sum(not J.num(fun if q is None else q[1]) for q in tail) != n:
            continue
        from_nine = None not in tail                                      # 아홉에서 온 것이면 거기서의 값이 돌려받은 값이다
        for cvs, other, hair in itertools.product(tilts, (1e300, 2.0), (0.0,) if sole[j] or from_nine else (0.0, 3 * HAIR, -3 * HAIR)):
            order = [(cvs[k], fun if from_nine and k == j else worth.get(k, (other, INF, NAN)[c]), k) for k, c in enumerate(classes)]
            order += [(cvs[j] - hair, fun, tag) if q is None else (q[0] if type(q[0]) is float else min(cvs) - 1e-3 if type(q[0]) is str else cvs[q[0][0]] - q[0][1], *q[1:]) for q in tail]
            if any(J.eq([*L.play(order, penalty)], [tag, fun]) for penalty in PENALTIES):
                return True
    return False


def main():
    C, where, shown, kinds = Counter(), Counter(), 0, 0
    tied = []
    for region, run in Z.kinds_of():
        x0, _, _, nine = Z.of(region, run)
        ties = [(k, j) for k, j in itertools.combinations(range(size), 2) if region != "A2" and nine[k][-1] and nine[j][-1] and nine[k][0][2:] != nine[j][0][2:] and abs(nine[k][-1] - nine[j][-1]) <= 2 * J.KEPT]
        if ties:
            tied.append((region, run, sorted({k for pair in ties for k in pair})))
    for region, run, near in tied[PART::OF]:
        kinds += 1
        (tilts, spots, sole), (x0, _, _, nine) = Z.spots_of(region, run), Z.of(region, run)
        points = [(j, f"같은 두 좌표 {j}", x) for name, (cv, x) in spots.items() if type(name) is str and type(cv) is tuple for j in (cv[1],) if any(nine[j][0][2:] == nine[k][0][2:] for k in near)] + [(j, j, nine[j][0]) for j in near]
        for (j, tag, x), classes, fun, m in itertools.product(points, CLASSES, (1.0, INF), (1, 2)):
            if tag == j and J.branch(fun) != classes[j] and not nine[j][2]:
                continue                                                  # 아홉의 그 점 자신이면 언제 평가했든 값이 같다
            lost = sum(c > 0 for c in classes)
            for known in [None] + [(k, v) for k in near if classes[k] == 0 and nine[k][0][2:] != nine[j][0][2:] for v in (0.5, 1.0)]:
                worth = dict([known] if known else [])
                if tag == j and classes[j] == 0 and not nine[j][2]:
                    worth[j] = fun
                knows, there = [worth.get(k) for k in range(size)], tuple(((c,),) for c in classes)
                for n in range(lost, lost + m + 1):
                    r = {"region": region, "x0": x0, "x": x, "fun": fun, "nfev": size + m, "n_eval": size + m, "n_nonfinite": n}
                    key = f"평가 {size + m} 번", "값 무한" if fun == INF else "값 유한"
                    C[key + ("견준 것",)] += 1
                    takes = any(J.some_way((way,), there) for way in J.asked(0, r, nine, knows))
                    C[key + ("받는 것",)] += takes
                    if takes and not comes(tilts, sole, classes, worth, j, tag, fun, m, n):
                        C[key + ("받는데 지어 본 평가열에서 나오지 않는 것",)] += 1
                        where[key + ("아홉의 점 자신" if tag == j else "두 좌표가 같은 다른 점", f"처음 아홉 가운데 유한하지 않은 값 {lost}", "아는 값 " + ("없음" if known is None else "있음"), "뒤의 평가 가운데 유한한 것 " + str(m - (n - lost)))] += 1
                        if m == 2 and shown < 6:
                            shown += 1
                            print("   열한 번의 보기", region, run, tag, classes, worth, fun, n, flush=True)
    print(f"조각 {PART + 1}/{OF} · 짝이 있는 꼴 {kinds}/{len(tied)}")
    for k, v in sorted(C.items()):
        print("  ", " · ".join(k), f"{v:,}")
    for k, v in sorted(where.items()):
        print("     ", " · ".join(k), f"{v:,}")


if __name__ == "__main__":
    main()
