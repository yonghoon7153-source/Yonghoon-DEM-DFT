"""[A] CP-IF1 의 전제 — `_finite` (scripts/reil_c4a_run.py:172–181) 안에서 메모리 부족 예외가 삼켜져 False 가 될 수 있는가.

실행기 · 시험 · 재구축 환경은 부르지 않는다. 다섯 자리의 식을 여기 직접 쓰고, 그것이 실행기의 글과 같은지는 구문 나무로 견준다 (글로만 읽는다).
메모리 할당은 CPython 의 시험 도구 (_testcapi.set_nomemory) 로 실패시킨다 — (가) n 째부터 모두 · (나) n 째 하나만. n 을 0 부터 올려 가며 나온 답을 모두 모은다.
쓰는 법: /usr/bin/python3.11 -I -B memory_v6.py <reil_c4a_run.py 의 경로>"""
import ast
import math
import sys
from pathlib import Path

import _testcapi

SOURCE = Path(sys.argv[1])
UPTO = 120


def _finite(v) -> bool:
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except Exception:
        return False


def _n3(v) -> str:
    try:
        return f"{v:.3f}" if _finite(v) else repr(v)
    except Exception:
        return f"<{type(v).__name__}>"


def _wall_ok(d) -> bool:
    w = d.get("wall") if isinstance(d, dict) else None
    return _finite(w) and w >= 0


def tree(text, name):
    """함수 하나의 구문 나무 — 설명 글은 뺀다."""
    f = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == name)
    if isinstance(f.body[0], ast.Expr) and isinstance(f.body[0].value, ast.Constant):
        f.body = f.body[1:]
    return ast.dump(f)


def said(text, words):
    """그 식이 실행기의 글에 그대로 있는가 (빈칸은 하나로 본다)."""
    return " ".join(words.split()) in " ".join(text.split())


def answers(work):
    """할당을 실패시켜 가며 나온 답의 모음 → {답: 횟수}. 답은 할당이 다시 되는 때에 글로 바꾼다."""
    out = {}
    for only_one in (False, True):
        for n in range(UPTO):
            held = [i + 0.25 for i in range(400)]                       # 쓰고 버린 실수의 자리를 다시 쓰지 못하게 비운다
            r = None
            try:
                _testcapi.set_nomemory(n, n + 1) if only_one else _testcapi.set_nomemory(n)
                r = work()
            except MemoryError:
                r = MemoryError
            finally:
                _testcapi.remove_mem_hooks()
            k = "예외가 그 자리 밖으로 나감" if r is MemoryError else repr(r)
            out[k] = out.get(k, 0) + 1
            del held
    return out


text = SOURCE.read_text(encoding="utf-8")
me = Path(__file__).read_text(encoding="utf-8")
print("파이썬", sys.version.split()[0])
for name in ("_finite", "_n3", "_wall_ok"):
    print(f"  {name}: 실행기의 글과 같은 식 {tree(text, name) == tree(me, name)}")
LINES = {"적격의 c": 'if j.get("class") == "eligible" and not _finite(j.get("c")):',
         "첫 시작": "starts = [started[t] for t in tids if t in started and _finite(started[t])]",
         "하한": 'bounds = [started[t] + done[t]["wall"] for t in tids if t in started and _finite(started[t]) and _wall_ok(done[t])]',
         "용량 표본": "if not (isinstance(d, (list, tuple)) and len(d) == 2 and _finite(d[0]) and _finite(d[1])):"}
for name, words in LINES.items():
    print(f"  {name}: 실행기에 그 줄이 있다 {said(text, words)}")

started, done, tids = {1: 0.011718, 2: 12.5, 3: 40.25}, {1: {"wall": 61.125}, 2: {"wall": 30.0625}, 3: {"wall": 900.5}}, [1, 2, 3]
j = {"class": "eligible", "c": 61.125 / 300}
limits = {"disk_new": 5_000_000_000, "disk_free": 2_000_000_000}
pair = (123_456_789, 1_000_000_000)                                     # 정수 둘 (reil_c4_monitor.py:112–130) — 빈 자리가 한도보다 작다


def disk_counted():
    d, n = pair, 0
    if not (isinstance(d, (list, tuple)) and len(d) == 2 and _finite(d[0]) and _finite(d[1])):
        return 0
    if d[0] > limits["disk_new"] or d[1] < limits["disk_free"]:
        n = 1
    return n


CASES = [("(1) `_n3` :201 — 남은 시간 (실수)", lambda: _n3(12.006123456789)),
         ("(2) `_judgment` :324 — 평가 하나의 초 (실수)", lambda: "형식 오류로 바뀜" if j.get("class") == "eligible" and not _finite(j.get("c")) else "적격 그대로"),
         ("(3) `_unit_tick` :800 — 첫 시작 (실수)", lambda: [started[t] for t in tids if t in started and _finite(started[t])]),
         ("(4) `_unit_tick` :815 · `_wall_ok` :338 — 하한 (실수)", lambda: [started[t] + done[t]["wall"] for t in tids if t in started and _finite(started[t]) and _wall_ok(done[t])]),
         ("(5) `_check1_disk` :964 — 한도를 넘은 용량 표본의 수 (정수)", disk_counted)]
for warm in (False, True):
    print("\n" + ("같은 함수를 5,000 번 부른 뒤" if warm else "처음부터"))
    if warm:
        for _ in range(5000):
            _finite(1.5), _finite(7)
    for name, work in CASES:
        print(f"  {name}")
        for k, c in sorted(answers(work).items(), key=lambda p: -p[1]):
            print(f"      {c:4d} 번  {k}")
