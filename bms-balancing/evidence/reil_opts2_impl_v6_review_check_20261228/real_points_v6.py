"""2026-12-08 실제 기록의 돌려준 좌표가 최적화기의 식 (z 를 [−1, 1] 에 넣고 × 반폭 + 중심 → 상자) 에서 나올 수 있는 수인가 — 그리고 좌표를 끝자리만 흔들면 몇 % 가 걸리는가.
[C] CP-B1 의 확인이 실제 실행을 거부하지 않는지와, 무엇을 얼마나 잡는지를 본다. 커밋된 기록만 읽고 모형을 부르지 않는다. 파이썬 표준 라이브러리만."""
import functools
import json
import math
import random
import struct
import sys
from collections import Counter
from pathlib import Path

EVIDENCE = "bms-balancing/evidence/reil_c4a_20261208/run/STORE_A.json"
REPO = next(p for q in (Path(__file__).resolve(), Path.cwd() / "x") for p in q.parents if (p / EVIDENCE).is_file())
BOX = {"A0": ([0.6, 0.5, 0.005, 0.0], [1.1, 1.1, 0.5, 1.0]), "A1": ([0.3, 0.3, -0.5, -0.5], [1.5, 1.5, 1.5, 1.5])}
BOX["A2"], VARS = BOX["A1"], ("m_P", "m_N", "d_P", "d_N")
ONE = struct.unpack("<q", struct.pack("<d", 1.0))[0]


def z_of(n):
    z = struct.unpack("<d", struct.pack("<q", abs(n)))[0]
    return z if n >= 0 else -z


@functools.lru_cache(maxsize=None)
def ways_to(v, a, b):
    half, mid = 0.5 * (b - a), 0.5 * (b + a)

    def first(past):
        lo, hi = -ONE, ONE + 1
        while lo < hi:
            m = (lo + hi) // 2
            lo, hi = (lo, m) if past(min(max(z_of(m) * half + mid, a), b)) else (m + 1, hi)
        return lo
    return first(lambda y: y > v) - first(lambda y: y >= v)


def main():
    pa = json.loads((REPO / EVIDENCE).read_text(encoding="utf-8"))["phase_a"]
    back = [r for rs in pa.values() for r in rs if r.get("state") == "COMPLETED" and r.get("x") is not None]
    print("돌아온 행", len(back), "· status", dict(Counter(r["status"] for r in back)), "· fun 과 value 가 비트까지 같음", sum(r["fun"].hex() == r["value"].hex() for r in back))
    none = Counter((r["region"], VARS[j]) for r in back for j, (v, a, b) in enumerate(zip(r["x"], *BOX[r["region"]])) if not ways_to(v, a, b))
    print("나올 수 없는 좌표가 있는 행", sum(any(not ways_to(v, a, b) for v, a, b in zip(r["x"], *BOX[r["region"]])) for r in back), "· 좌표", dict(none))
    one = Counter((r["region"], VARS[j], "하나" if ways_to(v, a, b) == 1 else "여럿") for r in back for j, (v, a, b) in enumerate(zip(r["x"], *BOX[r["region"]])))
    print("z 가 하나뿐인 좌표와 여럿인 좌표:")
    for reg in ("A0", "A1", "A2"):
        print("   ", reg, " · ".join(f"{n} 하나 {one[reg, n, '하나']} / 여럿 {one[reg, n, '여럿']}" for n in VARS))
    rng, caught, tried = random.Random(20261230), Counter(), Counter()
    for r in back:
        lo, hi = BOX[r["region"]]
        shifts = {"한 끝자리 위": lambda v: math.nextafter(v, math.inf), "한 끝자리 아래": lambda v: math.nextafter(v, -math.inf), "1e-9 를 더함": lambda v: v + 1e-9,
                  "상대 1e-6 의 아무 수": lambda v: v * (1 + rng.uniform(-1e-6, 1e-6)) if v else rng.uniform(0, 1e-6)}
        for how, f in shifts.items():
            new = [f(v) for v in r["x"]]
            if all(a <= v <= b for v, a, b in zip(new, lo, hi)):
                tried[how] += 1
                caught[how] += any(not ways_to(v, a, b) for v, a, b in zip(new, lo, hi))
    print("네 좌표를 모두 흔든 기록 가운데 걸리는 것 (상자를 벗어난 것은 뺌):", " · ".join(f"{k} {caught[k]}/{tried[k]} ({100 * caught[k] / tried[k]:.0f} %)" for k in tried))
    low = Counter((reg, VARS[j]) for reg in ("A0", "A1") for j, (a, b) in enumerate(zip(*BOX[reg])) if not ways_to(a, a, b))
    print("상자의 아래 끝 자신을 돌려줄 수 없는 좌표:", ", ".join(f"{a} {b}" for a, b in low))


if __name__ == "__main__":
    sys.exit(main())
