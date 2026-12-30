"""2b 구현 요청서 v6 의 정정 — 등록한 정상 기록의 행이 정말 나올 수 있는가. 구현이 아니고, 최적화기는 부르지 않는다 (COBYQA 의 셈을 글로 읽고 옮겼다).

판정 모형은 어긋남이 실수의 끝자리에서만 갈리는 두 점을 '모른다' 고 본다 (`HAIR`). 그래서 정상 기록에 나올 수 없는 행이 있어도 받을 수 있다. 여기서는 그 폭을 쓰지 않는다 — 최적화기가 제약을 재는 셈을 축척한 좌표에서 그대로 하고
(cobyqa/problem.py:736–749 · :809 · :1130–1190), 뒤에 평가한 점은 되돌리면 그 비트가 되는 축척한 좌표의 양끝에서 잰다. 곱과 더하기의 차례는 셋을 따로 본다 (둘을 따로 반올림한 뒤 더하기 · 한쪽 곱을 더하기와 함께 반올림하기 둘) — 선형대수 꾸러미가
어느 것을 쓰는지는 원문에 없다. 그 어긋남으로 `asked` 를 바꿔 정상 기록을 모두 다시 판정하고, 답이 등록한 것과 달라지는 기록을 적는다.

usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/possible_v6.py"""
import importlib.util
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SENT = HERE.parent / "reil_opts2_impl_request_v6_20261228"
ORDERS = ("둘을 따로 반올림한 뒤 더하기", "d_N 의 곱을 더하기와 함께", "d_P 의 곱을 더하기와 함께")


def load(name, folder):
    spec = importlib.util.spec_from_file_location(name, folder / "judge_model_v6.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MODELS = {"요청서 v6": load("judge_model_as_sent", SENT), "이 폴더": load("judge_model_v6", HERE)}


def axes(J, region):
    lo, hi = J.box_of(region)
    return lo, hi, [0.5 * (b - a) for a, b in zip(lo, hi)], [0.5 * (b + a) for a, b in zip(lo, hi)]


def measured(J, region, z_P, z_N, order):
    """최적화기가 축척한 두 좌표에서 재는 어긋남."""
    _, _, f, m = axes(J, region)
    p, q, limit = -f[2] * z_P, f[3] * z_N, -1e-4 - (-m[2] + m[3])
    return (p + q, float(Fraction(p) + Fraction(f[3]) * Fraction(z_N)), float(-Fraction(f[2]) * Fraction(z_P) + Fraction(q)))[order] - limit


def back(v, a, b, f, m):
    """축척한 좌표 하나를 되돌린 것 — [−1, 1] 에 넣고 · 되돌리고 · 상자에 넣는다."""
    return min(max(min(max(v, -1.0), 1.0) * f + m, a), b)


def ends(v, near, *axis):
    """되돌리면 v 가 되는 축척한 좌표의 양끝 — near 에서 한 칸씩 넓힌다."""
    out = []
    for way in (-math.inf, math.inf):
        z = near
        while abs(math.nextafter(z, way)) <= 1.0 + 2 ** -50 and back(math.nextafter(z, way), *axis) == v:
            z = math.nextafter(z, way)
        out.append(z)
    return out


def scaled_nine(J, x0, region):
    """처음 아홉 점의 축척한 좌표 (cobyqa/models.py:33–91)."""
    lo, hi, f, m = axes(J, region)
    r = min(J.RADIUS, 1.0)
    was = [(min(max(v, a), b) - s) / g for v, a, b, g, s in zip(x0, lo, hi, f, m)]
    base = [float(J.shift_one(z, r)) for z in was]
    ups, downs = [-r if z == 1.0 else r for z in base], [2.0 * r if w <= -1.0 + 0.5 * r else -2.0 * r if z == 1.0 else -r for w, z in zip(was, base)]
    return [[v + (step if k == j else 0.0) for k, v in enumerate(base)] for j, step in ((0, 0.0), *enumerate(ups), *enumerate(downs))]


def late(J, r, order):
    """뒤에 평가한 점이 이 비트로 돌아왔을 때 최적화기가 쟀을 수 있는 어긋남들 — 되돌릴 축척한 좌표가 없으면 빈 것."""
    two = []
    for j in (2, 3):
        axis = [v[j] for v in axes(J, r["region"])]
        z = min(max((r["x"][j] - axis[3]) / axis[2], -1.0), 1.0)
        near = [z, *(moved(z, way, k) for way in (-math.inf, math.inf) for k in range(1, 41))]
        z = next((v for v in near if back(v, *axis) == r["x"][j]), None)
        if z is None:
            return []
        two.append(ends(r["x"][j], z, *axis))
    return sorted({max(0.0, measured(J, r["region"], p, n, order)) for p in two[0] for n in two[1]})


def moved(z, way, k):
    for _ in range(k):
        z = math.nextafter(z, way)
    return z


def strict(J, own, order, slots):
    """`asked` 와 같은 물음을, 어긋남을 위의 셈으로 재서. 어긋남이 수로 정해지므로 목록에 처음 드는 값의 식 (R11) 은 저절로 지켜진다. slots = 그 모형의 `step` 이 읽는 꼴이 새것인가."""
    kept = float(J.KEPT)

    def asked(which, r, nine, known=(), more=None):
        if more is not None or r["region"] == "A2":
            return own(which, r, nine, known, more)
        size, n, fun = len(nine), r["n_nonfinite"], r["fun"]
        cv = [max(0.0, measured(J, r["region"], z[2], z[3], order)) for z in scaled_nine(J, r["x0"], r["region"])[:size]]
        c, after, first = J.branch(fun), r["nfev"] - size, [all(cv[k] < v for v in cv[:k]) for k in range(size)]
        here, ways = next((k for k, (p, *_) in enumerate(nine) if p == r["x"]), size), []

        def beats(k, b, at, far):
            out = far > kept
            if c == 2:
                return b < 2
            if b == 2 or cv[k] > kept and not out:
                return False
            if out and not cv[k] > kept or b == 0 and c == 1:
                return True
            v = math.inf if b else known[k] if known else None
            near = 0 if not out or cv[k] == far else 1 if cv[k] < far else -1
            return v is not None and (v < fun and near in (0, 1) or v == fun and near in ((0, 1) if k < at else (1,)))

        for at in [here] * (here < size) + [size] * (after > 0):
            for far in late(J, r, order) if at == size else [cv[at]]:
                steps = []
                for k in range(size):
                    may = (c,) if k == at or k == here and not nine[k][2] else J.ANY_VALUE
                    blocked, taken = () if k == at and c < 2 else may, tuple(b for b in may if not beats(k, b, at, far))
                    steps.append((tuple(b for b in blocked if b == 2 or not first[k]), tuple(b for b in taken if b < 2 and first[k]), taken) if slots else (blocked, taken, first[k]))
                bare = min(cv) > kept and (far < min(cv) or c == 0 and after > 1) if at == size else first[at] and True not in first[at + 1:]
                some = n - after + (at == size and c == 0), n - (at == size and c > 0)
                ways.append((which, tuple(steps), (some if bare else None, (some[0], some[0]) if c == 1 and far > kept else some)))
        return ways
    return asked


def again(job):
    """(모형, 셈의 차례, 전체 크기인가, 기록) → 등록한 답과 달라졌으면 그 답."""
    which, order, full, name = job
    J = MODELS[which]
    own, J.asked = J.asked, strict(J, J.asked, order, which == "이 폴더")
    try:
        got = J.judge((J.FULL if full else J.NORMAL)[name](), J.PIN if full else J.PIN_SMALL)
    finally:
        J.asked = own
    return None if J.holds(J.wanted_of(name), got) else J.show(got)


def main():
    for which, J in MODELS.items():
        jobs = [(which, order, full, name) for order in range(3) for full, some in ((False, J.NORMAL), (True, J.FULL)) for name in some]
        odd = {}
        for (_, order, _, name), got in zip(jobs, J.pooled(again, jobs)):
            if got:
                odd.setdefault((name, got), []).append(ORDERS[order])
        print(f"== {which} 의 정상 기록 {len(J.NORMAL)} 과 전체 크기의 것 {len(J.FULL)} — 셈의 차례 셋에서 다시 판정한 것 {len(jobs)} · 답이 달라진 기록 {len({k for k, _ in odd})}")
        for (name, got), orders in odd.items():
            print(f"   {name}: {got} ({len(orders)} 차례 — {' · '.join(orders)})")
        assert which != "이 폴더" or not odd


if __name__ == "__main__":
    main()
