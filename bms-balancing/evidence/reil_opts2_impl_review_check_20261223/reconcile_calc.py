"""REIL-COBYQA-OPTS-IMPL-v1 두 창 회신의 숫자 주장을 다시 계산한다 (표준 라이브러리만 · 저장소의 봉인 배열과 상자만 읽는다).

쓰는 법: python3 -I reconcile_calc.py <bms-balancing 폴더>
검토자가 보낸 코드 · 계산 결과는 읽지 않는다. 식은 요청서 v1 §4-3 을 이 파일에 따로 적은 것이다.
"""
import ast
import copy
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

BMS = Path(sys.argv[1]).resolve()
NS, ARR = BMS / "reil_c6_rebuild_20261124", BMS / "reil_c4_arrays_20261013"
NS_MANIFEST = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
ARR_MANIFEST = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"
KEY = {"A0": "A0_their_box", "A1": "A1_A2_wide_box", "A2": "A1_A2_wide_box"}
EPS = 2.0 ** -52
R = 0.1


def sha(b):
    return hashlib.sha256(b).hexdigest()


def folder(d, want):
    b = (d / "MANIFEST.json").read_bytes()
    assert sha(b) == want
    man = json.loads(b)
    for n, h in man.items():
        assert sha((d / n).read_bytes()) == h, n
    return man


def npy(b):
    assert b[:8] == b"\x93NUMPY\x01\x00"
    n = struct.unpack("<H", b[8:10])[0]
    h = ast.literal_eval(b[10:10 + n].decode("latin1"))
    assert h == {"descr": "<f8", "fortran_order": False, "shape": (64, 4)}
    v = struct.unpack("<256d", b[10 + n:])
    return [list(v[4 * i:4 * i + 4]) for i in range(64)]


def tol(lo, hi):
    return 10.0 * EPS * max(float(len(lo)), 1.0) * max([1.0] + [abs(v) for v in lo + hi])


def norm(x, a, b):
    return (min(max(x, a), b) - 0.5 * (b + a)) / (0.5 * (b - a))


def shift(z, r):
    h = r / 2
    if z <= -1 + h:
        z = -1.0
    if -1 + h < z <= -1 + r:
        z = -1 + r
    if z >= 1 - h:
        z = 1.0
    if 1 - r <= z < 1 - h:
        z = 1 - r
    return z


def back(zb, a, b):
    return min(max((zb + 0.0) * (0.5 * (b - a)) + 0.5 * (b + a), a), b)


def predict(x0, lo, hi, r=R):
    z = [norm(x, a, b) for x, a, b in zip(x0, lo, hi)]
    zb = [shift(v, r) for v in z]
    base = [back(v, a, b) for v, a, b in zip(zb, lo, hi)]
    edge = [(x == a and q == -1) or (x == b and q == 1) for x, a, b, q in zip(x0, lo, hi, zb)]
    moved = [p != q and not e for p, q, e in zip(z, zb, edge)]
    return {"x_base": base, "start_moved": moved, "start_moved_any": any(moved), "start_fixed": [], "start_projected": []}, z, zb


def ulps(a, b):
    """같은 부호의 두 float 사이에 있는 표현 가능한 값의 칸 수."""
    i, j = (struct.unpack("<q", struct.pack("<d", v))[0] for v in (a, b))
    return abs(i - j)


man, aman = folder(NS, NS_MANIFEST), folder(ARR, ARR_MANIFEST)
BOX = json.loads((NS / "SOBOL_PHASE_A.json").read_bytes())["boxes"]
A = {(reg, s): npy((ARR / f"sobol_{KEY[reg]}_seed{s}.npy").read_bytes()) for reg in KEY for s in (0, 1)}
REG2 = ("A0", "A1")                                  # A2 는 A1 과 같은 상자 · 같은 배열

print("1. 두 task 의 번호와 시작점 묶음을 맞바꾼 기록 ([Codex] CJ-B1)")


def plan(units, start=0):
    out, tid = [], start
    for u in units:
        reg = u.split("|")[1]
        for s in (0, 1):
            for i in range(64):
                out.append({"task_id": tid, "unit": u, "region": reg, "seed": s, "start_index": i, "run_id": 64 * s + i, "x0": A[reg, s][i]})
                tid += 1
    return out


def rows_of(pl):
    out = []
    for t in pl:
        lo, hi = BOX[KEY[t["region"]]]
        p = predict(t["x0"], lo, hi)[0]
        out.append({**{k: t[k] for k in ("task_id", "unit", "region", "seed", "run_id")}, "x0": list(t["x0"]), **p,
                    "x_first": list(p["x_base"]), "value": 0.1 + 0.001 * t["run_id"]})
    return out


FIVE = ("x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected")


def judge_v1(rows):
    """요청서 v1 §4-7 의 start_match — 시작점을 그 행이 적은 run_id 로 찾는다."""
    for r in rows:
        s, i = divmod(r["run_id"], 64)
        x0 = A[r["region"], s][i]
        lo, hi = BOX[KEY[r["region"]]]
        p = predict(x0, lo, hi)[0]
        if r["x0"] != x0 or any(r[k] != p[k] for k in FIVE) or r["x_first"] != r["x_base"]:
            return False
    return sorted(r["run_id"] for r in rows) == list(range(128))


def judge_plan(rows, pl):
    """고친 규칙 — task_id 로 계획을 찾아 번호 · 영역 · seed · 시작점을 먼저 맞춘다."""
    by = {t["task_id"]: t for t in pl}
    if [r["task_id"] for r in rows] != [t["task_id"] for t in pl]:
        return False
    return judge_v1(rows) and all(r[k] == by[r["task_id"]][k] for r in rows for k in ("unit", "region", "seed", "run_id", "x0"))


pl = plan(["J_V|A0|0"])
good = rows_of(pl)
bad = copy.deepcopy(good)
for k in ("run_id", "x0", "x_first") + FIVE:
    bad[0][k], bad[1][k] = bad[1][k], bad[0][k]
print(f"  run 0 · 1 의 첫 좌표 {good[0]['x0'][0]!r} · {good[1]['x0'][0]!r}")
print(f"  정상 128 행: v1 규칙 {judge_v1(good)} · 고친 규칙 {judge_plan(good, pl)}")
print(f"  맞바꾼 기록: v1 규칙 {judge_v1(bad)} · 고친 규칙 {judge_plan(bad, pl)} · 결과값은 그대로 {[r['value'] for r in bad[:2]] == [r['value'] for r in good[:2]]}")

print("2. unit 순서 — 실행 순서와 이름순 ([Codex] CJ-B3)")
KINDS = (("J_V", "A0"), ("J_V", "A1"), ("J_V", "A2"), ("J_D", "A0"), ("rho", "A0"), ("J_Vs", "A0"), ("J_Vs", "A1"))
order = [f"{o}|{g}|{row}" for row in range(11) for o, g in KINDS if o != "rho"]
srt = sorted(order)
print(f"  1 파의 계획 unit 최대 {len(order)} · 이름순과 자리가 다른 것 {sum(a != b for a, b in zip(order, srt))} · 처음 셋 {order[:3]} 대 {srt[:3]}")
print(f"  한 셀의 둘 {['J_V|A0|0', 'J_D|A0|0']} 도 이름순으로는 {sorted(['J_V|A0|0', 'J_D|A0|0'])}")

print("3. 정확한 중앙에서 시작하는 봉인 행 ([Codex] CJ-B3)")
n = 0
for reg in REG2:
    lo, hi = BOX[KEY[reg]]
    n += sum(all(norm(v, a, b) == 0.0 for v, a, b in zip(x, lo, hi)) for s in (0, 1) for x in A[reg, s])
print(f"  두 상자 × 128 행 = 256 가운데 {n}")

print("4. 갈래 문턱의 원 단위 값과 양옆 ([Codex] CJ-B4)")
T = (-0.95, -0.9, 0.9, 0.95)
for reg in REG2:
    lo, hi = BOX[KEY[reg]]
    hit = {t: 0 for t in T}
    tot = 0
    for a, b in zip(lo, hi):
        for t in T:
            c = t * (0.5 * (b - a)) + 0.5 * (b + a)
            for x in (math.nextafter(c, -math.inf), c, math.nextafter(c, math.inf)):
                tot += 1
                hit[t] += norm(x, a, b) == t
    print(f"  {KEY[reg]}: 점 {tot} · 정규화 값이 문턱과 정확히 같은 것 {sum(hit.values())} · 문턱마다 {hit}")
print(f"  코드의 문턱 -1 + r/2 · -1 + r · 1 - r · 1 - r/2 = {-1 + R / 2!r} · {-1 + R!r} · {1 - R!r} · {1 - R / 2!r}")

print("5. 정확 경계 16 점 ([Codex] CJ-N1)")
zdiff, xdiff = [], []
for reg in REG2:
    lo, hi = BOX[KEY[reg]]
    for j, (a, b) in enumerate(zip(lo, hi)):
        for v in (a, b):
            z = norm(v, a, b)
            zb = shift(z, R)
            xb = back(zb, a, b)
            if z != zb:
                zdiff.append((reg, j, v))
            if xb != v:
                xdiff.append((reg, j, v, xb, ulps(v, xb)))
print(f"  정규화 값이 바뀌는 것 {len(zdiff)}: {zdiff}")
print(f"  원 단위 값이 달라지는 것 {len(xdiff)}: {xdiff}")

print("6. 고정 좌표 판별의 문턱 ([Codex] CJ-B4)")
t2 = tol([0.0, 0.0], [1.0, 1.0])
print(f"  두 차원 · 최대 절댓값 1 → tol = {t2!r} = 20 × 2^-52 {t2 == 20 * EPS} · 폭 tol 의 앞 · 같음 · 뒤가 고정인가 "
      f"{[w < t2 for w in (math.nextafter(t2, 0), t2, math.nextafter(t2, 1))]}")

print("7. 되돌림 반올림 ([agy] CJ-IF2 · CJ-N3)")
lo, hi = BOX[KEY["A0"]]
p, z, zb = predict([0.9, 0.8, 0.3, 0.1], lo, hi)
print(f"  기존 시험의 X0 [0.9, 0.8, 0.3, 0.1]: x_base {p['x_base']} · 옮김 {p['start_moved']}")
for box, x in ((("A0 m_P", lo[0], hi[0]), math.nextafter(0.6, 1.1)), (("[0, 1]", 0.0, 1.0), 5e-324), (("[0.005, 0.5]", 0.005, 0.5), 0.005000000000000001)):
    name, a, b = box
    z0 = norm(x, a, b)
    q = shift(z0, R)
    xb = back(q, a, b)
    print(f"  {name} 의 {x!r}: 정규화 {z0!r} → {q!r} · x_base {xb!r} · 옮김 {z0 != q and not ((x == a and q == -1) or (x == b and q == 1))} · 원 단위 차이 {ulps(x, xb)} ULP")
