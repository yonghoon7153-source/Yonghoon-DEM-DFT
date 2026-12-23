"""2b 구현 요청서의 설계 계산 — 구현이 아니다. 표준 라이브러리만 쓰고, 저장소에 커밋된 파일만 읽는다
(옛 C6 봉인 `reil_c6_rebuild_20261124/` · Phase A 배열 `reil_c4_arrays_20261013/`). venv · numpy · COBYQA · REIL 자료를 부르거나 읽지 않는다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_20261223/design_calc.py [--write]
  --write : 이 폴더에 사전 등록 바이트 둘 (expected_v2_COBYQA_OPTIONS.json · expected_v2_MANIFEST.json) 을 쓴다 (이미 있으면 쓰지 않고 견준다)."""
import ast
import hashlib
import json
import math
import struct
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[1]
NS = BMS / "reil_c6_rebuild_20261124"
ARR = BMS / "reil_c4_arrays_20261013"
NS_MANIFEST = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
ARR_MANIFEST = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"
MODELS_REL = "scipy/_lib/cobyqa/models.py"
MODELS_SHA = "2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520"   # 재구축 venv 의 파일 50,694 B 를 읽어 잰 값
REGION_ARRAY = {"A0": "A0_their_box", "A1·A2": "A1_A2_wide_box"}
EPS = 2.0 ** -52                                                                  # numpy.finfo(float).eps


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dump(o):
    """scripts/reil_c6_profile.py `_dump` 와 같은 글자."""
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


class Unsupported(Exception):
    pass


# ---------------------------------------------------------------- 요청서 §4-3 의 식
def shift_one(z, r, low=-1, high=1):
    """COBYQA `models.py` :45–67 의 옮김 — 정규화 좌표 하나 · 네 갈래를 위에서부터 차례로. float 와 Fraction 에 같은 식을 쓴다."""
    h = r / 2
    if z <= low + h:
        z = low
    if low + h < z <= low + r:
        z = min(low + r, high)
    if z >= high - h:
        z = high
    if high - r <= z < high - h:
        z = max(high - r, low)
    return z


def predict_start(x0, lo, hi, *, radius, scale):
    x0, lo, hi = [float(v) for v in x0], [float(v) for v in lo], [float(v) for v in hi]
    n = len(x0)
    if not n or len(lo) != n or len(hi) != n:
        raise Unsupported("차원")
    if scale is not True:
        raise Unsupported("scale")
    if not all(math.isfinite(v) for v in x0 + lo + hi) or any(a > b for a, b in zip(lo, hi)):
        raise Unsupported("비유한 · 뒤집힌 경계")
    if isinstance(radius, bool) or not isinstance(radius, float) or not (math.isfinite(radius) and radius > 0.0):
        raise Unsupported("반경")
    tol = 10.0 * EPS * max(float(n), 1.0) * max([1.0] + [abs(v) for v in lo + hi])          # problem.py :689–701
    fixed = [j for j in range(n) if abs(lo[j] - hi[j]) < tol]
    if len(fixed) == n:
        raise Unsupported("전부 고정")
    projected = [j for j in range(n) if x0[j] < lo[j] or x0[j] > hi[j]]
    r = min(radius, 1.0)                                                                    # models.py :33–43 — 정규화 상자의 최대 반경 1
    x_base, moved, z = [], [], []
    for j in range(n):
        a, b = lo[j], hi[j]
        if j in fixed:
            x_base.append(min(max(0.5 * (a + b), a), b))
            moved.append(False)
            z.append((None, None))
            continue
        x = min(max(x0[j], a), b)                                                           # problem.py :703–710
        f, s = 0.5 * (b - a), 0.5 * (b + a)                                                 # problem.py :728–760
        z0 = (x - s) / f
        zb = float(shift_one(z0, r))
        on_bound = (x == a and zb == -1.0) or (x == b and zb == 1.0)
        x_base.append(min(max((zb + 0.0) * f + s, a), b))                                   # problem.py :1144–1150
        moved.append(zb != z0 and not on_bound)
        z.append((z0, zb))
    return {"x_base": x_base, "start_moved": moved, "start_moved_any": any(moved), "start_fixed": fixed, "start_projected": projected, "_z": z}


# ---------------------------------------------------------------- 읽기
def npy(b):
    assert b[:6] == b"\x93NUMPY" and b[6] == 1
    n = struct.unpack("<H", b[8:10])[0]
    h = ast.literal_eval(b[10:10 + n].decode("latin1"))
    assert h["descr"] == "<f8" and h["fortran_order"] is False and h["shape"] == (64, 4), h
    v = struct.unpack("<256d", b[10 + n:])
    return [list(v[i * 4:(i + 1) * 4]) for i in range(64)]


def sealed(folder, want):
    b = (folder / "MANIFEST.json").read_bytes()
    assert sha(b) == want, folder
    man = json.loads(b)
    for name, h in man.items():
        assert sha((folder / name).read_bytes()) == h, name
    return man


ns_man, arr_man = sealed(NS, NS_MANIFEST), sealed(ARR, ARR_MANIFEST)
sob = json.loads((NS / "SOBOL_PHASE_A.json").read_bytes())
START = {}
for region, key in REGION_ARRAY.items():
    for seed in (0, 1):
        name = f"sobol_{key}_seed{seed}.npy"
        assert arr_man[name] == sob["arrays"][f"{key}_seed{seed}"]["npy_sha256"] == ns_man[name]
        START[region, seed] = npy((ARR / name).read_bytes())
print("1. 봉인 — 옛 C6 봉인 MANIFEST 와 항목 10 · 배열 폴더 MANIFEST 와 항목 5 가 모두 맞고, 배열 넷은 두 폴더에서 같은 sha256")

print("2. 봉인 시작점 (영역 상자마다 seed 0 · 1 의 128 점)")
for region, key in REGION_ARRAY.items():
    lo, hi = sob["boxes"][key]
    inside = all(a <= v <= b for s in (0, 1) for x in START[region, s] for a, v, b in zip(lo, x, hi))
    print(f"  {region} 상자 {lo} – {hi} · 시작점이 모두 상자 안 {inside}")
    for r in (1.0, 0.2, 0.1):
        P = {s: [predict_start(x, lo, hi, radius=r, scale=True) for x in START[region, s]] for s in (0, 1)}
        U = {s: {tuple(p["x_base"]) for p in P[s]} for s in (0, 1)}
        allp = P[0] + P[1]
        x0s = START[region, 0] + START[region, 1]
        literal = sum(not any(a != b for a, b in p["_z"]) for p in allp)
        d = [abs(a - b) for p in allp for a, b in p["_z"] if a != b]
        off = [abs(p["x_base"][j] - x[j]) for p, x in zip(allp, x0s) for j in range(4) if not p["start_moved"][j] and p["x_base"][j] != x[j]]
        free = sum(not m for p in allp for m in p["start_moved"])
        print(f"    r {r}: 고유 x_base {len(U[0] | U[1])} / 128 · 무이동 행 {sum(not p['start_moved_any'] for p in allp)} / 128 (정규화 값의 글자 그대로 비교로도 {literal})"
              f" · 두 seed 에 같이 있는 점 {len(U[0] & U[1])} · 옮긴 좌표 {len(d)} (정규화 거리 {min(d):.6g} – {max(d):.6g})"
              f" · 무이동 좌표 {free} 가운데 원 단위 값이 다른 것 {len(off)} (최대 {max(off, default=0.0):.3g})")

print("3. 경계에 정확히 놓은 시작점 (좌표마다 하한 · 상한 · 다른 좌표는 상자 중앙 · r 0.1)")
tot = lit = flag = same = 0
for region, key in REGION_ARRAY.items():
    lo, hi = sob["boxes"][key]
    for j in range(4):
        for tag, v in (("하한", lo[j]), ("상한", hi[j])):
            x0 = [0.5 * (a + b) for a, b in zip(lo, hi)]
            x0[j] = v
            p = predict_start(x0, lo, hi, radius=0.1, scale=True)
            z0, zb = p["_z"][j]
            tot, lit, flag, same = tot + 1, lit + (z0 != zb), flag + p["start_moved"][j], same + (p["x_base"][j] == v)
            if z0 != zb:
                print(f"    {region} 좌표 {j} {tag} {v!r}: 정규화 {z0!r} → {zb!r} (차 {abs(z0 - zb):.3g}) · x_base {p['x_base'][j]!r}")
print(f"  {tot} 점 가운데 — 정규화 값의 글자 그대로 비교면 '옮김' {lit} · 요청서 §4-3 의 규칙이면 '옮김' {flag} · x_base 가 경계값과 같은 것 {same}")

print("4. 갈림값과 그 양옆 (원 단위 표현 가능 값 · r 0.1)")
for region, key in REGION_ARRAY.items():
    lo, hi = sob["boxes"][key]
    seen, n, conv = {}, 0, 0
    for j in range(4):
        f, s = 0.5 * (hi[j] - lo[j]), 0.5 * (hi[j] + lo[j])
        for t in (-0.95, -0.9, 0.9, 0.95):
            x = t * f + s
            for v in (math.nextafter(x, -math.inf), x, math.nextafter(x, math.inf)):
                x0 = [0.5 * (a + b) for a, b in zip(lo, hi)]
                x0[j] = v
                p = predict_start(x0, lo, hi, radius=0.1, scale=True)
                seen.setdefault((t, p["_z"][j][1]), 0)
                seen[t, p["_z"][j][1]] += 1
                n += 1
                conv += p["_z"][j][0] == t
    print(f"  {region}: 점 {n} (좌표 4 × 갈림값 4 × 셋) · 정규화 뒤 갈림값과 정확히 같은 것 {conv} · (갈림값, 옮긴 뒤) 별 수 "
          + ", ".join(f"({t}, {z!r}) {c}" for (t, z), c in sorted(seen.items())))

print("5. 1 차원 · 정확한 유리수 격자 −1 + i/100 (i 0–200) · r 1/10")
G = [Fraction(-1) + Fraction(i, 100) for i in range(201)]
for r in (Fraction(1), Fraction(1, 10)):
    im = [shift_one(z, r) for z in G]
    print(f"  r {r}: 서로 다른 상 {len(set(im))} · 그대로인 점 {sum(a == b for a, b in zip(G, im))} · 양 끝 {im[0]} · {im[-1]} · 중앙 {im[100]}")
for z in ("-0.99", "-0.96", "-0.95", "-0.94", "-0.9", "-0.37", "0.23"):
    print(f"  {z} → {float(shift_one(Fraction(z), Fraction(1, 10)))} (유리수) · {float(shift_one(float(z), 0.1))!r} (binary64)")

print("6. 사전 등록 — 옛 봉인에서 의도한 차이 둘만 바꾼 새 봉인의 바이트")
cob_b, man_b = (NS / "COBYQA_OPTIONS.json").read_bytes(), (NS / "MANIFEST.json").read_bytes()
cob = json.loads(cob_b)
assert dump(cob) == cob_b and dump(json.loads(man_b)) == man_b, "되쓰기가 원문과 다르다"
print(f"  옛 COBYQA_OPTIONS.json {len(cob_b)} B {sha(cob_b)} · 옛 MANIFEST.json {len(man_b)} B {sha(man_b)} — 읽고 되쓰면 원문과 같다")
assert cob["options"]["initial_tr_radius"]["planned"] == "1.0" and len(cob["implementation_files_sha256"]) == 4 and cob["accepted"] is True
cob["options"]["initial_tr_radius"]["planned"] = repr(0.1)
cob["implementation_files_sha256"][MODELS_REL] = MODELS_SHA
new_cob = dump(cob)
new_man = dump(dict(ns_man, **{"COBYQA_OPTIONS.json": sha(new_cob)}))
for name, b in (("COBYQA_OPTIONS.json", new_cob), ("MANIFEST.json", new_man)):
    print(f"  새 {name} {len(b)} B {sha(b)}")
    out = HERE / f"expected_v2_{name}"
    if "--write" in sys.argv[1:] and not out.exists():
        out.write_bytes(b)
    if out.exists():
        print(f"    {out.name} 의 바이트와 같음: {out.read_bytes() == b}")
print(f"  MANIFEST 항목 {len(ns_man)} · 봉인 폴더 파일 {len(ns_man) + 1} · 옛 봉인과 다른 파일 = COBYQA_OPTIONS.json · MANIFEST.json 둘")

print("7. 행이 커지는 양 (봉인 시작점 256 의 평균 · Phase A 7,040 행)")
def dumpb(o):
    """scripts/reil_c4a_run.py `_dumpb` 와 같은 꼴."""
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


for label, wrap in (("STORE_A (phase_a → unit → 행)", lambda row: {"phase_a": {"u": [row]}}), ("ROWS_A (unit → 행)", lambda row: {"u": [row]})):
    d = []
    for (region, seed), pts in START.items():
        lo, hi = sob["boxes"][REGION_ARRAY[region]]
        for x in pts:
            p = {k: v for k, v in predict_start(x, lo, hi, radius=0.1, scale=True).items() if k != "_z"}
            d.append(len(dumpb(wrap(dict(p, a=1, x_first=p["x_base"], x_first_note=None)))) - len(dumpb(wrap({"a": 1}))))
    m = sum(d) / len(d)
    print(f"  {label}: 행마다 평균 {m:.1f} B ({min(d)}–{max(d)}) · 7,040 행이면 약 {m * 7040 / 1e6:.2f} MB")
