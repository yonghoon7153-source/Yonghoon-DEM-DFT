"""The closure of a cell (registration v7.2, L399) counted with 60-digit decimals, against `open_cells`.   usage: closure_exact.py <tree> <seed> <cells>

A cell of six faces along one axis (areas A five times one way, B once the other way, plus a pair along the two other axes), tuned so that
|sum A n| / sum A is within a few 1e-16 of the limit 1e-12.  The text: 10^12 |sum A n_k| <= sum A is closed, equality included, exact fractions.
"""
import random
import sys
from decimal import Decimal as D
from decimal import getcontext

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] + "/scripts")
import req04_weak_boundary as wb  # noqa: E402

getcontext().prec = 60
rng = random.Random(int(sys.argv[2]))
count, wrong, closed, floats, equal = int(sys.argv[3]), 0, 0, 0, 0
for m in range(count):
    axis = rng.randrange(3)
    digits = rng.choice((2, 4, 6))
    a = D(rng.randrange(10 ** (digits - 1), 10 ** digits)).scaleb(-digits)
    # five faces of area a against one of area 5a + e: ratio e / (10a + e) = 1e-12 at e = 10a / (1e12 - 1)
    e = 10 * a / (D(10) ** 12 - 1)
    shift = D(rng.choice((-3, -2, -1, 0, 0, 1, 2, 3))) * D(10) ** -16
    b = (5 * a + e).quantize(D(10) ** -rng.choice((15, 16, 17, 25))) + shift
    if m % 50 == 0:                                            # the exact equality: one area 1, one 1 + 2/(1e12 - 1) cannot be written; take 10^12 - 1 and 10^12 + 1
        faces = [(1, 2, "999999999999", axis, 1), (3, 1, "1000000000001", axis, 1)]
    else:
        faces = [(1, 10 + q, str(a), axis, 1) for q in range(5)] + [(1, 20, str(b), axis, -1)] if rng.random() < 0.5 else \
                [(10 + q, 1, str(a), axis, -1) for q in range(5)] + [(1, 20, str(b), axis, -1)]
    faces = [(i, j, wb.canon(float(A)), k, s) for i, j, A, k, s in faces]      # the text of a double, as the registration writes areas
    rows = []
    for i, j, A, k, s in faces:
        n = ["0", "0", "0"]
        n[k] = str(s)
        rows.append((i, j, A, tuple(n)))
    total, area, f_total, f_area = [D(0)] * 3, D(0), [0.0] * 3, 0.0
    for i, j, A, n in rows:
        sign = 1 if i == 1 else -1
        area += D(A)
        f_area += float(A)
        for k in range(3):
            total[k] += sign * D(A) * D(n[k])
            f_total[k] += sign * float(A) * float(n[k])
    board = rng.random() < 0.3                                 # a cell at a plate: x and y only
    use = (0, 1) if board else (0, 1, 2)
    want = any(D(10) ** 12 * abs(total[k]) > area for k in use)
    as_float = any(abs(f_total[k]) / f_area > 1e-12 for k in use)
    others = {p: True for r in rows for p in r[:2] if p != 1}
    got = 1 in wb.open_cells({1: board, **others}, rows)
    wrong += got != want
    closed += not want
    floats += as_float != want
    equal += any(D(10) ** 12 * abs(total[k]) == area for k in use)
print(f"cells {count} · closed {closed} · open {count - closed} · exactly at the limit {equal} · module differs from the decimals {wrong} · doubles would differ {floats}")
sys.exit(bool(wrong))
