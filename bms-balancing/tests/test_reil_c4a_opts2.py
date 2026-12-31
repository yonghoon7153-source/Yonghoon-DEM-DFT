"""REIL COBYQA 옵션 v2 의 시험 — 구현 요청서 v6 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md`) §6-1 의 T1 – T8 · F1 – F8 을 정정 기록 둘
(`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md` · `…_CORRECTION2_20261231.md`) 로 고쳐 읽은 것 (원장 §239 · §241). 함수 57 · 이름 226.

자료는 모두 가짜다. 하나만 다르다 — `test_f8_the_judge_accepts_full_size_records` 의 `full_20261208` 은 커밋된 2026-12-08 실행의 행과 감시 줄을 넣는다.
REIL 원자료 · `util_LFP.py` · 보존된 util 사본은 어느 시험도 열지 않는다. 실제 COBYQA 를 부르는 것은 T2 의 둘과 T7 의 셋뿐이고, 그때도 목적함수는 가짜
util 이다 (이름마다의 상한은 64 · 56 · 1 — 허용표). 새 프로세스는 띄우지 않는다.

- 기대값은 시험에 글자로 적거나 따로 쓴 참조 계산 (`base._start` — COBYQA 원문의 넘파이 식) 으로 만든다. 구현 함수로 만들지 않는다.
- 가짜로 바꾼 함수 안에서는 단언하지 않는다 — 받은 것만 모으고 바깥에서 견준다.
- 거부를 보는 시험은 까닭의 이름까지 본다.
- 판정기 시험은 판정기 v4 파일을 가장 먼저 불러온다 — 구현 전의 실패는 그 파일이 없다는 것 하나다.
- 기록 · 등록한 경우 · 칸 표 · 사실 표 · 사본 표는 근거 폴더 (`evidence/reil_opts2_impl_correction2_v6_20261231/`) 의 파일을 sha256 을 맞춘 뒤 쓴다. 모형의 판정 함수를
  판정기 대신 쓰지 않는다 (`_answers` 가 그 자리에 판정기 v4 의 두 확인 함수를 넣는다). 정정 기록에서 더한 기록의 답은 여기에 글자로 적었다.
- 온전한 실행 폴더는 실행기 (`execute_a`) 가 쓴다. 가짜 감시가 돌려주는 줄과 행은 같은 이름의 정상 기록의 것이고, 그 줄은 모형의 감시 고리 (`loop_v6.supervise`)
  가 낸 것이다."""
from __future__ import annotations

import ast
import copy
import functools
import hashlib
import importlib.util
import inspect
import json
import math
import os
import queue
import re
import shutil
import sys
import types
from collections import Counter
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import scipy
import scipy.optimize as so
import test_reil_c4a as base

from scripts import reil_c4_e3a as e3a
from scripts import reil_c4_h as h
from scripts import reil_c4_hb as hb
from scripts import reil_c4_monitor as mon
from scripts import reil_c4a_launch as L
from scripts import reil_c4a_run as c4a
from scripts import reil_c5_pilot as c5

prof = c5.prof
BMS = Path(__file__).resolve().parents[1]
ARRAYS = BMS / "reil_c4_arrays_20261013"
ARRAYS_MANIFEST = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"
OLD_SEAL = BMS / "reil_c6_rebuild_20261124"                            # `NS` — 옛 세대의 봉인
OLD_SEAL_MANIFEST = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
NEW_SEAL = BMS / "reil_c6_opts2_20261223"                              # 후보 봉인 — M5 가 만든다
NEW_SEAL_MANIFEST = "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"
NEW_OPTIONS_SHA = "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff"
REGISTERED = BMS / "evidence" / "reil_opts2_impl_request_20261223"      # 등록한 바이트의 원문 (`expected_v2_*.json`)
JUDGE_V4 = BMS / "docs" / "REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt"
OUTER_V4 = BMS / "docs" / "REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt"
REQUEST_V6 = "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"
V1, V2 = "cobyqa-opts-v1", "cobyqa-opts-v2"
SEVEN = ("x_first", "x_first_note", "x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected")
NOT_CALLED = "fun 이 한 번도 불리지 않았다"
OLD_OPTIONS = {"disp": False, "f_target": -math.inf, "feasibility_tol": 1e-12, "final_tr_radius": 1e-06, "initial_tr_radius": 1.0, "maxfev": 2000, "maxiter": 4000,
               "scale": True}
NEW_OPTIONS = {"disp": False, "f_target": -math.inf, "feasibility_tol": 1e-12, "final_tr_radius": 1e-06, "initial_tr_radius": 0.1, "maxfev": 2000, "maxiter": 4000,
               "scale": True}
RECEIVED = {"disp": "False", "f_target": "-inf", "feasibility_tol": "1e-12", "final_tr_radius": "1e-06", "initial_tr_radius": "0.1", "maxfev": "2000", "maxiter": "4000",
            "scale": "True"}                                          # 새 세대를 행에 적는 꼴 (repr)
IMPL_V1 = ["framework.py", "main.py", "problem.py", "settings.py"]
IMPL_V2 = ["framework.py", "main.py", "models.py", "problem.py", "settings.py"]
BOXES = {"A0_their_box": ("A0",), "A1_A2_wide_box": ("A1", "A2")}       # 상자 → 그 상자를 쓰는 영역
VARS = ("m_P", "m_N", "d_P", "d_N")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _json(p) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _canon(v) -> str:
    """정본 글자 (요청서 §4-5) — 1 과 true, 1 과 1.0 을 가르고 NaN 은 NaN 과 같다."""
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


def _same(a, b) -> bool:
    """실수 목록이 정확히 같은가 — 형까지 (True 를 1.0 으로 받지 않는다)."""
    return type(a) is type(b) is list and len(a) == len(b) and all(type(x) is type(y) is float and x == y for x, y in zip(a, b))


@functools.cache
def _arrays():
    return h.load_phase_a_arrays(ARRAYS)


def _box(region) -> tuple:
    """봉인의 상자 (`SOBOL_PHASE_A.json`) — 영역이 쓰는 것."""
    boxes = _json(OLD_SEAL / "SOBOL_PHASE_A.json")["boxes"]
    return tuple(boxes[next(k for k, rs in BOXES.items() if region in rs)])


# ======================================================================== 가짜 util · 가짜 최적화기
UTIL = '''
import numpy as np

MODE = {"kind": "ok", "calls": 0}


def dVdQ_hc(V_PE_hc, q_PE_hc, V_NE_hc, q_NE_hc, m_P, m_N, d_P, d_N, interp_len=300):
    q = np.linspace(-0.5, 5.0, 50)
    return q, q, q, q, q, q, q, q


def objective_fun(x, Model, halfcell):
    MODE["calls"] += 1
    if MODE["kind"] == "fail":
        raise ValueError("합성 — 첫 평가의 오류")
    if MODE["kind"] == "none":
        return None
    d = np.asarray(x, dtype=float) - np.array([0.9, 0.8, 0.3, 0.1])
    return np.array([0.0, float(d @ d) + 1e-6, 0.0, float(np.abs(d).sum()) + 1e-6])
'''


@pytest.fixture
def lab(tmp_path):
    """가짜 util 을 파일로 써서 불러온 것과 Phase A 의 ctx (새 옵션은 구현의 `h.OPTIONS` 그대로)."""
    p = tmp_path / "fake_util_LFP_opts2.py"
    p.write_text(UTIL, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"fake_util_opts2_{tmp_path.name}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    model = lambda: {"Q_exp_interp": np.linspace(0.0, 3.0, 100), "V_exp_interp": np.linspace(2.0, 3.6, 100), "dVdQ_exp_interp": np.full(100, 0.2)}   # noqa: E731
    return SimpleNamespace(mod=mod, ctx={"util": mod, "util_file": str(p.resolve()), "models": {r: model() for r in range(11)}, "halfcell": [None] * 4,
                                         "options": dict(h.OPTIONS), "gates": {r: {"accepted": False} for r in range(11)}, "denominators": {}})


def _task(x0, region="A0", tid=0):
    return {"task_id": tid, "run_id": tid, "unit": f"J_V|{region}|0", "objective": "J_V", "region": region, "row": 0, "seed": 0, "start_index": tid, "x0": [float(v) for v in x0],
            "worker": 0}


def _returned(x, n=1):
    return SimpleNamespace(x=np.asarray(x, dtype=float), fun=0.5, status=0, success=True, message="합성", nfev=n, nit=1)


def _minimize(monkeypatch, fake):
    """`scipy.optimize.minimize` 를 통째로 가짜로 바꾼다 (실제 COBYQA 0). fake(fun, x0, **kw)."""
    monkeypatch.setattr(so, "minimize", fake)


def _heard(monkeypatch) -> list:
    """진짜 `minimize` 를 그대로 부르되, 그것이 `fun` 에 넘기는 인자를 시험이 따로 복사해 둔다."""
    real, seen = so.minimize, []

    def outer(fun, x0, **kw):
        def inner(x):
            seen.append([float(v) for v in x])
            return fun(x)
        return real(inner, x0, **kw)
    monkeypatch.setattr(so, "minimize", outer)
    return seen


def _scipy_fault(message="합성 — fun 을 부르기 전"):
    """SciPy 안에서 난 오류로 분류되는 함수 — 코드의 파일 이름을 SciPy 의 것으로 적어 만든다 (`h.classify` 는 추적의 파일 이름을 본다)."""
    space = {}
    exec(compile(f"def fault(fun, x0, **kw):\n    raise ValueError({message!r})\n", os.path.join(os.sep, "site", "scipy", "optimize", "_minimize.py"), "exec"), space)
    return space["fault"]


def _stopped(call):
    """부른 것이 구조 중지로 끝났으면 그 예외, 아니면 None — 바깥에서 먼저 볼 것이 있는 시험이 쓴다."""
    try:
        call()
    except mon.Structural as e:
        return e
    return None


# ======================================================================== T1 – T2 — 봉인 시작점 · 실제 첫 인자
@pytest.mark.parametrize("box", list(BOXES))
def test_t01_sealed_starts_have_the_registered_counts(box):
    """새 반경에서 봉인 시작점 128 이 모두 다른 점으로 남는다 — 옛 반경 1.0 에서는 59 로 줄었다."""
    man = (ARRAYS / "MANIFEST.json").read_bytes()
    assert _sha(man) == ARRAYS_MANIFEST and all(_sha((ARRAYS / n).read_bytes()) == v for n, v in json.loads(man).items())
    assert [[list(v) for v in h.region_bounds(region)] for region in BOXES[box]] == [[*_box(region)] for region in BOXES[box]]
    predict = h.predict_start
    for region in BOXES[box]:
        lo, hi = _box(region)
        starts = {seed: [[float(v) for v in row] for row in _arrays()[region, seed]] for seed in (0, 1)}
        for radius, want in ((0.1, (128, 88, 0)), (1.0, (59, 0, 23))):
            got = {seed: [predict(x0, lo, hi, radius=radius, scale=True) for x0 in rows] for seed, rows in starts.items()}
            points = {seed: {tuple(p["x_base"]) for p in ps} for seed, ps in got.items()}
            assert (len(points[0] | points[1]), sum(not p["start_moved_any"] for ps in got.values() for p in ps), len(points[0] & points[1])) == want, radius
            assert got == {seed: [base._start(x0, lo, hi, radius)[0] for x0 in rows] for seed, rows in starts.items()}


def _points(request, monkeypatch, lab, tasks) -> list:
    """작업마다 실제 최적화기를 한 번 부른다 — 가짜 util 이 첫 평가에서 오류를 내므로 평가는 하나뿐이다. 시험이 바깥에서 복사한 첫 인자 = 행의 `x_first` = 행의 `x_base` =
    참조 계산이어야 한다 (모두 정확히). 어긋난 것을 모두 모아 돌려준다. 근거 폴더가 주어진 실행에서는 점마다의 기록을 남긴다."""
    lab.mod.MODE["kind"], seen, wrong, kept = "fail", _heard(monkeypatch), [], []
    for k, task in enumerate(tasks):
        seen.clear()
        row = h.run_phase_a(task, lab.ctx)
        lo, hi = _box(task["region"])
        want, (z0, z, _) = base._start(task["x0"], lo, hi, 0.1)
        first = row["x_first"]
        if not (len(seen) == 1 and _same(first, seen[0]) and _same(row["x_base"], seen[0]) and _same(want["x_base"], seen[0]) and row["x_first_note"] is None
                and all(row[c] == want[c] for c in want) and row["n_eval"] == 1 and row["termination"] == "solver_error" and row["error"]["origin"] == "util"):
            wrong.append((k, seen[:2], {c: row.get(c) for c in SEVEN}, want))
        kept.append({"k": k, "region": task["region"], "given": task["x0"], "normalised": z0, "placed": z, "branch": [_branch(a, b) for a, b in zip(z0, z)],
                     "argument": seen[0] if seen else None, "x_first": first, "x_base": row["x_base"], "reference": want["x_base"]})
    out = os.environ.get("REIL_OPTS2_EVIDENCE")
    if out:
        name = re.sub("[^0-9A-Za-z_]+", "_", request.node.name).strip("_")
        with open(Path(out) / f"{name}.json", "x", encoding="utf-8") as f:
            json.dump({"id": request.node.nodeid, "points": kept}, f, ensure_ascii=False, indent=0)
    return wrong


def _branch(z0, z) -> str:
    """정규화 좌표가 어느 갈래로 갔는가."""
    return "그대로" if z == z0 else "아래 경계" if z == -1.0 else "위 경계" if z == 1.0 else "아래에서 반경만큼" if z < 0 else "위에서 반경만큼"


@pytest.mark.parametrize("seed", [0, 1], ids=["seed0", "seed1"])
@pytest.mark.parametrize("box", list(BOXES))
def test_t02_the_first_fun_argument_equals_the_prediction(request, monkeypatch, lab, box, seed):
    """봉인 시작점 64 — 실제 COBYQA 가 처음 평가하는 점이 예측과 비트까지 같다 (minimize 64 번). 넓은 상자는 A1 과 A2 를 번갈아 쓴다."""
    regions = BOXES[box]
    tasks = [_task(x0, regions[i % len(regions)], i) for i, x0 in enumerate(_arrays()[regions[0], seed])]
    assert len(tasks) == 64
    assert _points(request, monkeypatch, lab, tasks) == []


@pytest.mark.parametrize("box", list(BOXES))
def test_t02_branch_values_and_their_neighbours(request, monkeypatch, lab, box):
    """갈래의 문턱 (정규화 ±0.95 · ±0.9) 에 해당하는 원 단위 값과 그 양옆의 표현 가능 값 48, 정확한 경계 8 (minimize 56 번)."""
    region = BOXES[box][-1]
    lo, hi = _box(region)
    middle, starts = [0.5 * (a + b) for a, b in zip(lo, hi)], []
    for j in range(4):
        for t in (-0.95, -0.9, 0.9, 0.95):
            x = t * (0.5 * (hi[j] - lo[j])) + 0.5 * (hi[j] + lo[j])
            starts += [[*middle[:j], v, *middle[j + 1:]] for v in (math.nextafter(x, -math.inf), x, math.nextafter(x, math.inf))]
        starts += [[*middle[:j], v, *middle[j + 1:]] for v in (lo[j], hi[j])]
    assert len(starts) == 56
    assert _points(request, monkeypatch, lab, [_task(x0, region, i) for i, x0 in enumerate(starts)]) == []


def test_t02_a_reused_buffer_and_later_calls_keep_the_first_point(monkeypatch, lab):
    """가짜 최적화기가 예측과 다른 점 A 를 넘기고, 같은 버퍼를 B 로 바꿔 다시 부른다 — 적히는 것은 처음 받은 A 다."""
    A, B, x0 = [0.71, 0.82, 0.33, 0.14], [0.99, 0.6, 0.21, 0.07], [0.9, 0.8, 0.3, 0.1]

    def fake(fun, start, **kw):
        buffer = np.array(A)
        fun(buffer)
        buffer[:] = B
        fun(buffer)
        return _returned(B, 2)
    _minimize(monkeypatch, fake)
    row = h.run_phase_a(_task(x0), lab.ctx)
    assert _same(row["x_first"], A) and row["x_first_note"] is None and row["n_eval"] == 2
    assert _same(row["x_base"], base._start(x0, *_box("A0"), 0.1)[0]["x_base"]) and row["x_base"] != A


def test_t02_a_failed_first_progress_notice_keeps_x_first(monkeypatch, lab):
    """첫 진행 통지가 실패해 전체를 멈춰도 그 부분 기록에 첫 인자가 남는다."""
    A = [0.71, 0.82, 0.33, 0.14]
    _minimize(monkeypatch, lambda fun, x0, **kw: fun(np.array(A)))

    def broken(n):
        raise RuntimeError("합성 — 진행 통지")
    stop = _stopped(lambda: h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx, progress=broken))
    part = stop.partial
    assert _same(part["x_first"], A) and part["x_first_note"] is None and part["n_eval"] == 1
    assert part["stop_error"]["type"] == "RuntimeError" and part["stop_error"]["origin"] == "ours"


# ======================================================================== T3 – T4 — 옮김의 식 (산술만)
def test_t03_one_dimension_keeps_more_than_three_images():
    """유리수 격자 201 점 — 새 반경에서는 서로 다른 상이 183 이다. 옛 반경 1.0 이면 셋 (양 끝과 중앙) 뿐이다."""
    move, grid = h.shift_one, [Fraction(i - 100, 100) for i in range(201)]
    small, large = ([move(z, r) for z in grid] for r in (Fraction(1, 10), Fraction(1)))
    assert (len(set(small)), len(set(large))) == (183, 3)
    assert (small[0], small[100], small[200]) == (-1, 0, 1) and (large[0], large[100], large[200]) == (-1, 0, 1)
    assert small[63] == Fraction(-37, 100) and small[123] == Fraction(23, 100)
    assert sum(a == b for a, b in zip(small, grid)) == 183


@pytest.mark.parametrize("values", [
    [(-0.9500000000000001, -1.0), (-0.95, -1.0), (-0.9499999999999998, -0.9)],
    [(-0.9000000000000001, -0.9), (-0.9, -0.9), (-0.8999999999999999, -0.8999999999999999)],
    [(0.8999999999999999, 0.8999999999999999), (0.9, 0.9), (0.9000000000000001, 0.9)],
    [(0.9499999999999998, 0.9), (0.95, 1.0), (0.9500000000000001, 1.0)]], ids=["low_0.95", "low_0.9", "high_0.9", "high_0.95"])
def test_t03_thresholds_and_their_neighbours(values):
    """문턱과 그 양옆 — 요청서 §3-3 의 기대값 열둘."""
    move, predict = h.shift_one, h.predict_start
    assert [float(move(z, 0.1)) for z, _ in values] == [want for _, want in values]
    assert [predict([z], [-1.0], [1.0], radius=0.1, scale=True)["x_base"] for z, _ in values] == [[want] for _, want in values]


@pytest.mark.parametrize("width, fixed", [(4.440892098500625e-15, [1]), (4.440892098500626e-15, []), (4.440892098500627e-15, [])], ids=["just_below", "equal", "just_above"])
def test_t03_fixed_width_is_strict(width, fixed):
    """폭이 `tol` (2 차원 상자에서 20 · 2^-52) 보다 작을 때만 고정이다."""
    predict = h.predict_start
    assert 20.0 * 2.0 ** -52 == 4.440892098500626e-15
    got = predict([0.5, 0.0], [0.0, 0.0], [1.0, width], radius=0.1, scale=True)
    assert got["start_fixed"] == fixed and got["start_moved"][1] is False
    assert got == base._start([0.5, 0.0], [0.0, 0.0], [1.0, width], 0.1)[0]


def _free_problem(n):
    """자유 변수 n 개의 합성 문제 — 상자는 [−1, 1]."""
    return lambda task, ctx: {"x0": list(task["x0"]), "lo": [-1.0] * n, "hi": [1.0] * n, "cons": [], "full": lambda z: np.array([*z, *[0.0] * (4 - n)]), "residuals": None,
                              "active": None, "accept": (), "free": True}


@pytest.mark.parametrize("n", [3, 4], ids=["three", "four"])
def test_t04_three_and_four_dimensions(monkeypatch, lab, n):
    """안쪽의 좌표는 그대로 두고, −0.99 와 −0.96 은 둘 다 −1 이 된다. 같은 점에서 시작하게 된 두 행을 합치거나 빼지 않는다. 적히는 첫 인자는 `fun` 이 받은 자유 좌표다 (완전한 네 좌표가 아니다)."""
    predict, starts = h.predict_start, [[z, -0.37, 0.23, -0.37][:n] for z in (-0.99, -0.96)]
    want = [-1.0, -0.37, 0.23, -0.37][:n]
    got = [predict(x0, [-1.0] * n, [1.0] * n, radius=0.1, scale=True) for x0 in starts]
    assert [p["x_base"] for p in got] == [want, want] and [p["start_moved"] for p in got] == [[True] + [False] * (n - 1)] * 2
    lab.mod.MODE["kind"] = "fail"                                      # 첫 평가에서 util 의 오류로 끝난다
    _minimize(monkeypatch, lambda fun, x0, **kw: fun(np.asarray(x0, dtype=float)))
    rows = [h.run_local(_task(x0, tid=i), lab.ctx, _free_problem(n)) for i, x0 in enumerate(starts)]
    assert [r["x0_free"] for r in rows] == starts and [r["x_base"] for r in rows] == [want, want] and [r["run_id"] for r in rows] == [0, 1]
    assert [r["x_first"] for r in rows] == starts and [(r["n_eval"], r["error"]["origin"]) for r in rows] == [(1, "util")] * 2


def test_t04_clip_replacement_projection_and_fixed_stay_apart(tmp_path):
    """Phase B 의 시작점을 만들 때의 자르기 (`clip`) · 중복 대체 (`replaced`) 는 제 칸에 남고, 새 칸의 투영 · 고정과 섞이지 않는다."""
    predict = h.predict_start
    lo, hi = _box("A0")
    out_of_box = [lo[0] - 1e-12, 0.8, 0.3, 0.1]                         # 증인의 좌표가 상자를 반올림만큼 넘은 것
    W = [{"run_id": 5, "x": out_of_box}, {"run_id": 9, "x": [0.9, 0.7, 0.3, 0.1]}, {"run_id": 11, "x": [1.0, 0.7, 0.2, 0.1]}]
    inner = [{"grid_index": 5, "witness": {"run_id": 2, "x": list(out_of_box)}}]      # s1 과 같은 점 — 다음 증인으로 바뀐다
    st = hb.profile_starts(k="m_N", region="A0", t=0.8, max_q=Fraction(1), ranked=W, inner=inner, is_center=False, sobol2=[[0.7, 0.2, 0.05], [1.0, 0.4, 0.05]])
    slots = {s["slot"]: s for s in st["starts"]}
    assert slots["s1"]["clip"] and slots["s1"]["replaced"] == [] and slots["s2"]["replaced"] == [{"kind": "grid", "grid_index": 5, "run_id": 2}] and slots["s3"]["clip"] == []
    names, free_lo, free_hi = h.free_box("m_N", "A0")
    free_lo, free_hi = ([float(Fraction(v)) for v in side] for side in (free_lo, free_hi))
    sealed = hb.seal_starts(tmp_path / "seals", "opts2|t04", {"starts": st["starts"], "array": st["array"]})
    before = Path(sealed["path"]).read_bytes()
    for s in st["starts"]:
        p = predict(s["x_free"], free_lo, free_hi, radius=0.1, scale=True)
        assert p["start_projected"] == [] and p["start_fixed"] == [] and set(p) == set(SEVEN) - {"x_first", "x_first_note"}      # 이미 상자 안으로 잘린 점이다
        assert not {"clip", "replaced"} & set(p)
    raw = predict([out_of_box[VARS.index(n)] for n in names], free_lo, free_hi, radius=0.1, scale=True)
    assert raw["start_projected"] == [names.index("m_P")] and raw["x_base"][names.index("m_P")] == base._start([lo[0]], [lo[0]], [hi[0]], 0.1)[0]["x_base"][0]
    assert Path(sealed["path"]).read_bytes() == before and not any(k in json.loads(before)["starts"][0] for k in SEVEN)


# ======================================================================== T5 가 — 실행기의 행 무결성 · 감시 반환의 부분 기록
STOP = "구조 오류: RuntimeError (ours · ours) 합성"
U0, U2, K = "J_V|A0|0", "J_V|A2|0", 5                                   # 보는 unit 둘 (상자가 다르다) 과 고치는 행의 차례
COUNTED = ("checked", "observed", "unobserved", "partials", "partials_unobserved", "not_returned")


def _part(task, n=3, **over) -> dict:
    """작업자가 구조 오류와 함께 돌려준 부분 기록 — 우리 코드의 오류로 멈춘 것."""
    done = base._done(task, 0.0)
    part = {k: done[k] for k in ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker", "t_start", "options_received", *SEVEN)}
    part.update(n_eval=n, n_nonfinite=0, **{k: done[k] for k in base.SIX},
                stop_error={"kind": "structural", "origin": "ours", "stage": "ours", "type": "RuntimeError", "message": "합성", "traceback": []})
    if n == 0:
        part.update(x_first=None, x_first_note=NOT_CALLED)
    part.update(over)
    return part


def _failed(task, n) -> dict:
    """최적화 오류로 끝난 완료 행 — 평가 수가 0 이면 첫 인자를 보지 못했다."""
    row = base._done(task, 0.0, n_eval=n, termination="solver_error", witness="invalid:SOLVER_ERROR", x=None, value=None)
    if n == 0:
        row.update(x_first=None, x_first_note=NOT_CALLED)
    return row


def _cut(task, part=None) -> dict:
    """시작했지만 끝나지 않은 행."""
    row = dict(base._si(task, STOP), n_eval_observed="≥ 3 · 미확인")
    return row if part is None else dict(row, structural_partial=part)


def _nudged(points, j=2) -> list:
    return [math.nextafter(v, math.inf) if i == j else v for i, v in enumerate(points)]


def _both(r) -> dict:
    return {k: _nudged(r[k]) for k in ("x_base", "x_first")}


AT_ONE = [0.85, 0.8, 0.2525, 0.98]                                      # 넷째 좌표의 예측이 정확히 1.0 인 시작점 (A0)
CENTRE = [0.5 * (a + b) for a, b in zip((0.6, 0.5, 0.005, 0.0), (1.1, 1.1, 0.5, 1.0))]
ACCEPTED = {                                                           # 경우 → (고친 행, 그 unit 의 수 여섯)
    "normal": (lambda t, r: r, (128, 128, 0, 0, 0, 0)),
    "first_call_error": (lambda t, r: _failed(t, 1), (128, 128, 0, 0, 0, 0)),
    "no_call": (lambda t, r: _failed(t, 0), (128, 127, 1, 0, 0, 0)),
    "partial_normal": (lambda t, r: _cut(t, _part(t)), (127, 127, 0, 1, 0, 0)),
    "partial_no_call": (lambda t, r: _cut(t, _part(t, 0)), (127, 127, 0, 1, 1, 0)),
    "interrupted_not_returned": (lambda t, r: _cut(t), (127, 127, 0, 0, 0, 1)),
    "not_started": (lambda t, r: base._ns(t, STOP), (127, 127, 0, 0, 0, 0)),
}
NO_PREDICTION = SEVEN[2:]
REFUSED = {                                                            # 경우 → (고친 행 — 여럿이면 저마다 따로, 오류의 종류, 계획의 시작점을 바꿀 때 그 값)
    "x_first_length": (lambda t, r: dict(r, x_first=r["x_first"][:3]), "start_unobserved", None),
    "x_first_nonfinite": (lambda t, r: dict(r, x_first=[*r["x_first"][:3], math.nan]), "start_unobserved", None),
    "x_first_changed": (lambda t, r: dict(r, x_first=_nudged(r["x_first"])), "start_mismatch", None),
    "x_base_and_x_first_changed": (lambda t, r: dict(r, **_both(r)), "start_mismatch", None),
    "moved_flag_changed": ([lambda t, r: dict(r, start_moved=[not r["start_moved"][0], *r["start_moved"][1:]]), lambda t, r: dict(r, start_moved_any=not r["start_moved_any"]),
                            lambda t, r: dict(r, start_fixed=[0]), lambda t, r: dict(r, start_projected=[0])], "start_mismatch", None),
    "center_options_only": (lambda t, r: dict(r, options_received=dict(RECEIVED, initial_tr_radius="1.0")), "options_mismatch", CENTRE),
    "no_call_with_value": (lambda t, r: dict(_failed(t, 0), x_first=list(r["x_base"])), "start_unobserved", None),
    "no_call_without_note": ([lambda t, r: dict(_failed(t, 0), x_first_note=None), lambda t, r: dict(_failed(t, 0), x_first_note="")], "start_unobserved", None),
    "evaluated_without_value": (lambda t, r: dict(r, x_first=None), "start_unobserved", None),
    "evaluated_with_note": (lambda t, r: dict(r, x_first_note=NOT_CALLED), "start_unobserved", None),
    "bool_in_x_base": (lambda t, r: dict(r, x_base=[*r["x_base"][:3], True]), "start_mismatch", AT_ONE),
    "bool_in_x_first": (lambda t, r: dict(r, x_first=[*r["x_first"][:3], True]), "start_unobserved", AT_ONE),      # 온전한 점이 아니다 — 좌표는 실수여야 한다 (§4-5 의 형)
    "moved_flag_as_int": (lambda t, r: dict(r, start_moved=[int(v) for v in r["start_moved"]]), "start_mismatch", None),
    "prediction_missing": (lambda t, r: {k: v for k, v in r.items() if k not in NO_PREDICTION}, "start_mismatch", None),
    "partial_not_dict": (lambda t, r: _cut(t, "글"), "start_mismatch", None),
    "partial_x_base_and_x_first_changed": (lambda t, r: _cut(t, dict(_part(t), **_both(_part(t)))), "start_mismatch", None),
    "partial_options_changed": (lambda t, r: _cut(t, _part(t, options_received=dict(RECEIVED, initial_tr_radius="1.0"))), "options_mismatch", None),
    "partial_no_call_with_value": (lambda t, r: _cut(t, _part(t, 0, x_first=_part(t)["x_first"])), "start_unobserved", None),
    "partial_prediction_missing": (lambda t, r: _cut(t, {k: v for k, v in _part(t, 0).items() if k not in NO_PREDICTION}), "start_mismatch", None),
}


@pytest.mark.parametrize("case", [*ACCEPTED, *REFUSED])
def test_t05_row_integrity(case):
    """실행기의 행 무결성이 실제 시작점과 받은 옵션을 본다 — 받아들이는 것은 세는 수까지, 거부하는 것은 오류의 종류까지."""
    changes, want, start = (*ACCEPTED[case], None) if case in ACCEPTED else REFUSED[case]
    for change in changes if isinstance(changes, list) else [changes]:
        tasks = base._tasks([U0, U2], _arrays())
        if start is not None:
            tasks[K]["x0"] = list(start)
        rows = {u: [base._done(t, 0.0) for t in tasks if t["unit"] == u] for u in (U0, U2)}
        assert start is not AT_ONE or rows[U0][K]["x_base"][3] == 1.0
        rows[U0][K] = change(tasks[K], rows[U0][K])
        before = _canon(rows)
        got = c4a.row_integrity_a(base._store(rows), tasks)
        one, other = got["units"][U0], got["units"][U2]
        if case in ACCEPTED:
            assert (got["ok"], one["structural"], other["structural"]) == (True, [], [])
            assert one["start"] == dict(zip(COUNTED, want)) and other["start"] == dict(zip(COUNTED, (128, 128, 0, 0, 0, 0)))
        else:
            assert ({e["kind"] for e in one["structural"]}, {e["task_id"] for e in one["structural"]}) == ({want}, {tasks[K]["task_id"]})
            assert (got["ok"], one["integrity_ok"], other["integrity_ok"]) == (False, False, True)
            assert one["start"] == dict(zip(COUNTED, (127, 127, 0, 0, 0, 0)))      # 걸린 행은 어느 수에도 넣지 않는다
        assert _canon(rows) == before                                  # 행은 고치지 않는다


def _entry(part, tid=K) -> dict:
    """감시의 `structural[]` 의 항목 — 작업자가 보낸 오류와 부분 기록 (reil_c4_monitor.py:184)."""
    return {"task_id": tid, **part["stop_error"], "partial": copy.deepcopy(part), "t": 2.5}


def _event(origin="ours", stage="stop_rule", **more) -> dict:
    """작업에 매이지 않은 사건 — 비용 규칙의 예외 (:232) · 작업자 자체의 예외 (:189 — `stage` 가 없다)."""
    return {"task_id": None, "kind": "structural", "origin": origin, **({"stage": stage} if stage else {}), "type": "RuntimeError", "message": "합성", "t": 2.5, **more}


def _pairs(**by):
    """항목 이름 → 그것만 걸려야 하는 경우들."""
    return {name: item for item, names in by.items() for name in names.split()}


MAPPED = _pairs(
    partial_entry="entry_without_partial entry_for_an_unplanned_task boolean_task_number optimizer_event_without_a_number worker_event_with_a_stage "
                  "event_without_a_number_but_with_a_partial entry_is_not_a_dict",
    partial_pair="row_without_partial row_differs_from_entry row_partial_without_entry entry_twice copies_differ_in_type",
    partial_identity="identity_changed", partial_eval_bound="fewer_evaluations_than_observed malformed_lower_bound count_is_not_an_integer")
NINE = ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")


def _reported(tmp, structural, part=None, observed="≥ 3 · 미확인", whole=False):
    """가짜 감시가 그 목록과 부분 기록을 돌려준 wave 하나 → (P3 의 항목 이름들, 남은 감시 줄). whole = 부분 기록이 끝난 행에 붙어 있다."""
    tasks = base._tasks([U0], _arrays())
    rows = [base._done(t, 0.0) for t in tasks[:K]] + [_cut(t) for t in tasks[K:K + 4]] + [base._ns(t, STOP) for t in tasks[K + 4:]]
    rows[K] = base._done(tasks[K], 0.0) if whole else dict(rows[K], n_eval_observed=observed)
    if part is not None:
        rows[K]["structural_partial"] = part
    fake = base.FakeSupervise(lambda k, given, kw: dict(base._sup(rows, global_stop=STOP, measure=kw["limits"]["measure"]), structural=structural))
    tmp.mkdir()
    runner = base._runner(tmp, fake, base._Clock(0.0))
    back = runner(tasks, base._ctx(), None)
    (line,) = base._lines(tmp / "SUPERVISOR_A.jsonl")
    assert back["global_stop"] == STOP and len(fake.calls) == 1
    return [f["value"]["item"] for f in line["post_checks"] if f["check"] == "P3"], line


@pytest.mark.parametrize("case", ["normal", "event_without_a_number", "worker_event_without_a_number", "first_notice_failed", "partial_with_nan",
                                  "entry_without_partial", "row_without_partial", "row_differs_from_entry", "entry_for_an_unplanned_task", "row_partial_without_entry",
                                  "identity_changed", "fewer_evaluations_than_observed", "boolean_task_number", "entry_twice", "copies_differ_in_type",
                                  "optimizer_event_without_a_number", "worker_event_with_a_stage", "event_without_a_number_but_with_a_partial", "entry_is_not_a_dict",
                                  "malformed_lower_bound", "count_is_not_an_integer"])
def test_t05_structural_partials_are_mapped(tmp_path, case):
    """감시가 돌려준 구조 사건과 행의 부분 기록이 서로 맞는가 (P3) — 걸린 항목의 이름까지. 꼴이 다른 것에서도 예외가 나지 않고 감시 줄이 남는다."""
    task = base._tasks([U0], _arrays())[K]
    part, bound = _part(task), "≥ 3 · 미확인"
    given = {
        "normal": lambda: [([_entry(part)], part, bound)],
        "event_without_a_number": lambda: [([_event()], None, bound)],
        "worker_event_without_a_number": lambda: [([_event("worker", None)], None, bound)],
        "first_notice_failed": lambda: [([_entry(_part(task, 1))], _part(task, 1), "≥ 0 · 미확인")],
        "partial_with_nan": lambda: [([_entry(_part(task, fun=math.nan))], _part(task, fun=math.nan), bound)],
        "entry_without_partial": lambda: [([{k: v for k, v in _entry(part).items() if k != "partial"}], None, bound)],
        "row_without_partial": lambda: [([_entry(part)], None, bound)],
        "row_differs_from_entry": lambda: [([_entry(part)], dict(part, n_nonfinite=1), bound), ([_entry(part)], part, bound, True)],
        "entry_for_an_unplanned_task": lambda: [([_entry(part, 9999)], None, bound)],
        "row_partial_without_entry": lambda: [([], part, bound)],
        "identity_changed": lambda: [([_entry(q)], q, bound) for q in (dict(part, **{k: "다름"}) for k in NINE)],
        "fewer_evaluations_than_observed": lambda: [([_entry(part)], part, "≥ 4 · 미확인")],
        "boolean_task_number": lambda: [([e], None, bound) for e in (_entry(part, True), _entry(part, "5"), _entry(part, [5]), {k: v for k, v in _entry(part).items() if k != "task_id"})],
        "entry_twice": lambda: [([_entry(part), _entry(part)], part, bound)],
        "copies_differ_in_type": lambda: [([_entry(dict(part, n_nonfinite=1))], dict(part, n_nonfinite=True), bound)],
        "optimizer_event_without_a_number": lambda: [([_event(stage="optimize")], None, bound)],
        "worker_event_with_a_stage": lambda: [([_event("worker", "optimize")], None, bound)],
        "event_without_a_number_but_with_a_partial": lambda: [([_event(partial=part)], None, bound)],
        "entry_is_not_a_dict": lambda: [(v, None, bound) for v in (["글"], None, {})],      # 항목이 dict 가 아님 · 목록 자체가 목록이 아님
        "malformed_lower_bound": lambda: [([_entry(part)], part, "3 이상")],
        "count_is_not_an_integer": lambda: [([_entry(q)], q, bound) for q in (dict(part, n_eval=3.0), dict(part, n_eval=True))],
    }[case]()
    got = [_reported(tmp_path / str(i), *g) for i, g in enumerate(given)]
    assert [sorted(set(items)) for items, _ in got] == [[MAPPED[case]] if case in MAPPED else []] * len(given)
    assert all(line["wave"] == 1 and line["supervise_called"] is True and _canon(line["structural"]) == _canon(g[0]) for (_, line), g in zip(got, given))


# ======================================================================== 판정기 v4 와 근거 폴더의 모형
EVIDENCE = BMS / "evidence" / "reil_opts2_impl_correction2_v6_20261231"
PINNED = {                                                             # 정정 기록 2 의 표 — 이 바이트일 때만 쓴다
    "judge_model_v6.py": "7908e2c1723b8bd3ce7d04d2c1c9b48032c1f74c7a73ac1339951261cf2dce29",
    "loop_v6.py": "1892acf12eff9dd6f7a60d478679c373978882826ac8d34ef427f7d9dc02caed",
    "field_table_v6.py": "4d25f267e2a0b5c165d053f3e783faaa8a470d9149b5ee8e4d5eed8febb4fc4b",
    "FIELD_TABLE_v6.json": "d4377605770d7f32779a4e9814fad16861e48d90d3c791eee97634d1b234d2d8",
    "copies_v6.py": "86c2f22f8006ed289a8853e760d8ad91b7d2c1edb1a20b873bd501a315420ba9",
    "COPIES_v6.json": "fb4517c8f3cc670e146dde01f796cd3afa5529903774d81d31d686e3a926ffae",
    "facts_v6.py": "14a3e1ab44203819e593faedead7e577990133ee3c6d26ef2f9e85a642076cc7",
    "FACTS_v6.json": "b01555bab5d08db1f810188bc9a93b3e5df524e15e16297781b1696ad8bf1608",
    "CHECKS_v6.json": "265c61e011129f7bb018450244f5e25ed6c0ff756bde7d4dab711abc514e5c7e",
}
ITEMS = ("start_match", "options_binding")
RECORDS = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD", "RUN_A",
           "META", "PRECHECK")                                        # 두 새 항목이 읽는 파일 열다섯
READ_BY_OPTIONS = ("STORE_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "END_RECORD", "RULE_A", "META", "PRECHECK")      # 옵션 항목이 읽는 여덟 — 시작점 항목은 모두 읽는다


def _draft(path, name):
    """`docs/` 의 초안 (`.py.txt`) 을 모듈로 읽는다 — 구현 전에는 여기서 FileNotFoundError 다."""
    with open(path, "rb") as f:
        code = f.read()
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    exec(compile(code, str(path), "exec"), mod.__dict__)
    return mod


@functools.cache
def _judge_v4():
    return _draft(JUDGE_V4, "opts2_judge_v4")


def _pinned(name) -> bytes:
    b = (EVIDENCE / name).read_bytes()
    assert _sha(b) == PINNED[name], f"근거 파일의 바이트가 다르다: {name}"
    return b


@functools.cache
def _tool(name):
    """근거 폴더의 도구 — 바이트를 맞춘 뒤 불러온다. 도구끼리는 `sys.modules` 의 같은 모형을 나누어 쓴다."""
    needs = {"judge_model_v6": ("loop_v6",), "loop_v6": (), "field_table_v6": ("judge_model_v6",), "facts_v6": ("field_table_v6",), "copies_v6": ("field_table_v6",)}[name]
    for n in needs:
        _tool(n)
    _pinned(f"{name}.py")
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, EVIDENCE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def _model():
    return _tool("judge_model_v6")


def _set(V, J, pin):
    """판정기에 글자로 적힌 고정값 가운데 기록이 정하는 다섯 — unit 표 · 세 MANIFEST 와 옵션 표의 sha256 · 소스 목록 밖 파일의 기대값 (기록에는 2b 가 고치기 전의 것이 적혀 있다)."""
    V.UNITS_A, V.SEAL_MANIFEST_SHA256, V.SEAL_OPTIONS_SHA256, V.ARRAYS_MANIFEST_SHA256, V.EXTRA = tuple(pin["units"]), pin["seal"], pin["options"], pin["arrays"], J.EXTRA


@pytest.fixture
def fixed(monkeypatch):
    """판정기의 상수를 바꿔 쓰는 시험이 끝나면 되돌린다. fixed(V) 를 부른 뒤부터다."""
    def keep(V):
        for name in ("UNITS_A", "SEAL_MANIFEST_SHA256", "SEAL_OPTIONS_SHA256", "ARRAYS_MANIFEST_SHA256", "EXTRA", "BMS", "LAUNCHER_A", "LEDGER", "SEAL", "ARRAYS"):
            monkeypatch.setattr(V, name, getattr(V, name))
        return V
    return keep


def _answers(V, J, monkeypatch):
    """근거 폴더의 도구가 부르는 판정 함수의 자리에 판정기 v4 의 두 확인 함수를 넣는다 → judge(기록, 고정값, items=항목들).
    돌려주는 꼴은 도구가 읽는 것이다: {항목: (참 / 거짓, 번호, 이름, 자리, 세는 수, 답, 보류한 확인)}."""
    look = {"start_match": V.check_start_match, "options_binding": V.check_options_binding}

    def judge(rec, pin=J.PIN_SMALL, items=ITEMS, **_):
        _set(V, J, pin)
        out = {}
        for item in items:
            a = look[item](rec)
            out[item] = (a["ok"], a["failed_rule"], a["failed_check"], a["failed_where"], a["counts"], a["answer"], tuple((x["rule"], x["check"], x["where"]) for x in a["held"]))
        return out
    monkeypatch.setattr(J, "judge", judge)
    return judge


def _meets(want, got) -> bool:
    """등록한 답과 같은가 — want 는 {항목: (번호, 이름[, 자리]) = 거부 · ((번호, 이름, 자리), …) = 보류}. 적지 않은 항목은 받음이다. `ok` 는 답이 받음일 때만 참이다."""
    for item, (ok, n, name, where, _, answer, held) in got.items():
        w = want.get(item)
        if ok is not (answer == "받음"):
            return False
        if w is None:
            if answer != "받음" or held:
                return False
        elif isinstance(w[0], tuple):
            if answer != "보류" or held != tuple(w):
                return False
        elif answer != "거부" or (n, name, where)[:len(w)] != tuple(w):
            return False
    return True


def _said(got) -> str:
    """어긋난 것을 보일 글."""
    return " · ".join(f"{k} {v[5]} {v[1:4]} {v[6]}" for k, v in got.items())


def _written(want) -> str:
    """등록한 답을 시험에 적는 글자로 — '받음' · '거부 번호 이름 (자리)' · '보류 번호 이름 (자리) + …'."""
    def one(n, name, where=""):
        return f"{n} {name}" + (f" ({where})" if where else "")
    return " · ".join(f"보류 {' + '.join(one(*w) for w in v)}" if isinstance(v[0], tuple) else f"거부 {one(*v)}" for v in want.values()) or "받음"


# ======================================================================== 모형의 기록 하나를 실행기로 다시 돌린다
BY_THE_RUNNER = ("deadlines", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s", "units", "maxfev", "record_files")      # `_finish_a` 가 HEADER 에 더하는 칸


class _Done(dict):
    """비용 규칙이 보는 완료 표 — 지금 판정하는 작업을 적어 둔다 (at). late = unit 을 본 뒤, 그 부름의 셈을 적는 자리에서 낼 예외."""
    late = at = None

    def __bool__(self):
        return True

    def __len__(self):
        if self.late is not None:
            raise self.late
        return super().__len__()

    def items(self):
        for tid, d in super().items():
            self.at = tid
            yield tid, d
        self.at = None


class _Snap(dict):
    """비용 규칙에 넣는 것 — early = 시각을 읽는 자리에서 낼 예외."""
    early = None

    def __getitem__(self, k):
        if self.early is not None and k == "now_rel":
            raise self.early
        return super().__getitem__(k)


class _Forgetful(list):
    """규칙이 까닭을 적는 목록 — 적으려 하면 메모리가 모자라다."""

    def append(self, x):
        raise MemoryError()


class _Short:
    """실행기가 쓰는 `math` 의 자리 — 정해 둔 수 하나 (victim) 를 볼 때만 메모리가 모자라다. 실행기의 `_finite` 는 그것을 삼키고 '수가 아니다' 를 돌려준다."""
    victim = None

    def __getattr__(self, name):
        return getattr(math, name)

    def isfinite(self, v):
        if self.victim is not None and v == self.victim:
            raise MemoryError()
        return math.isfinite(v)


def _raised(text) -> Exception:
    """'이름: 글' → 그 예외."""
    name, _, said = text.partition(": ")
    return {"MemoryError": MemoryError, "ValueError": ValueError}[name](*[said] * bool(said))


class _Watch:
    """가짜 감시 — 모형의 감시 줄과 행을 그대로 돌려준다. 돌려주기 앞에, 모형이 남긴 부름 (`HEARD` — 언제 · 그때까지 들어온 시작과 완료 · 안에서 난 예외) 대로 실행기가 넘긴
    비용 규칙을 부른다. moved() = 디스크 표본에 더할 바이트 (폴더를 만들 때만)."""

    def __init__(self, rec, heard, typed, moved):
        self.lines, self.heard, self.rows, self.typed, self.moved = [ln for ln in rec["SUPERVISOR_A"] if ln["supervise_called"]], heard, rec["STORE_A"]["phase_a"], typed, moved
        self.calls, self.table, self.wrong, self.again, self.armed = [], None, set(), set(), False

    def __call__(self, tasks, ctx, task_fn, **kw):
        ln, heard = self.lines[len(self.calls)], self.heard[len(self.calls)]
        self.calls.append({"tasks": tasks, "ctx": ctx, "task_fn": task_fn, **kw})
        rows, extra = {r["task_id"]: r for u in dict.fromkeys(ln["task_unit"].values()) for r in self.rows[u]}, self.moved()
        rule, planned, started, done, s, d = kw["stop_rule"], [t["task_id"] for t in tasks], {}, _Done(), 0, 0
        self.table, given = done, {tid: {k: rows[tid].get(k) for k in ("wall", "n_eval", "termination")} for tid in heard["done"]}
        for i, (now, n_started, n_done, broken) in enumerate(heard["calls"]):
            started.update(heard["started"][s:n_started])
            fresh = heard["done"][d:n_done]
            done.update((tid, given[tid]) for tid in fresh)
            told = {tid for at, tid in heard["misread"] if at == i}
            self.wrong, self.again, s, d = told, told - {*fresh}, n_started, n_done
            snap, kept = _Snap(now_rel=now, started=started, done=done, progress={}, planned=planned), rule._errors
            if type(broken) is list:                                   # 규칙이 까닭을 적다가 한 번 더 — 예외가 감시까지 올라간다
                rule._errors = _Forgetful(kept)
                if broken[0]:
                    done.late = MemoryError()
                else:
                    snap.early = MemoryError()
            elif type(broken) is tuple:
                done.late = _raised(broken[0])
            elif broken:
                snap.early = _raised(broken)
            self.armed = self.typed and i == len(heard["calls"]) - 1 and ln["global_stop"] is not None
            try:
                rule(snap)
            except MemoryError:                                        # `apply_rule` 이 받는 자리 — 줄의 구조 사건은 모형이 이미 적었다
                self.calls[-1]["escaped"] = i
            rule._errors, done.late, self.armed, self.wrong, self.again = kept, None, False, set(), set()
        samples = {k: [dict(x, value=x["value"] and [x["value"][0] + extra, x["value"][1]]) if k == "disk" else x for x in v] for k, v in ln["samples"].items()}
        return {"states": [rows[t["task_id"]] for t in tasks], **{k: ln[k] for k in c4a.SUPERVISOR_KEYS}, "samples": samples}


def _times(rec):
    """`execute_a` 가 시계를 부르는 차례대로의 시각 — 시작 · wave 마다 (시작 · 돌아옴) · 마지막 반환 · 게시와 기록 아홉의 앞뒤 · 끝 기록을 다 쓴 뒤."""
    dl = rec["END_RECORD"]["deadlines"]
    yield dl["t_run0"]
    for ln in rec["SUPERVISOR_A"]:
        yield from (ln["t0"], ln["t_return"]) if ln["supervise_called"] else (ln["t0"],)
    yield from [dl["t_rec0"]] * (12 + (not rec["END_RECORD"]["prep_exceeded"]))
    yield rec["RUN_A"]["record"]["final_snapshot"]


def _replay(J, rec, heard, out, live=False, change=None) -> dict:
    """모형의 기록 하나 (rec) 가 말하는 실행을 실행기의 `execute_a` 로 다시 한다 → 그 반환. 시계 · 감시 · 용량 측정 · stderr 의 크기는 그 기록의 수를 차례로 준다.
    실행기가 메모리 부족 예외를 삼키는 기록에서는 그 자리의 함수가 그 예외를 내게 한다 — 시험 안에서만 바꿔 끼운다.
    live = 산출의 크기에서 파일이 차지하는 몫을 실제로 쓴 글의 길이로 바꾼다 (폴더를 만들 때). change(mp, prep) = 돌리기 앞에 더 바꿀 것."""
    end, lines, op, printed = rec["END_RECORD"], rec["SUPERVISOR_A"], rec["OPERATION"]["waves"], rec["RUN_A"]["record"]
    book, typed = out / "SUPERVISOR_A.jsonl", J.LOOP.TYPED in json.dumps(lines, ensure_ascii=False)
    fixed_part = printed["output_bytes_after"] - sum(J.SIZES[n] for n in (*J.RECORDED, "END_RECORD.json")) - J.LOOP.LINE_SIZE * len(lines)

    def moved():
        """지금까지 쓴 감시 줄이 모형이 적은 길이보다 얼마나 긴가."""
        return book.stat().st_size - J.LOOP.LINE_SIZE * len(book.read_bytes().splitlines()) if live and book.exists() else 0
    watch, short, clock = _Watch(rec, heard, typed, moved), _Short(), _times(rec)
    p6 = iter([w["resources"]["p6"] for w in op if w["supervise_called"]])
    first = [int(p.split()[4]) for p in printed["problems"] if p.startswith("최종 쓰기 뒤 산출 ")] if end["records_before_end"]["record_state"] != "COMPLETE" else [0]
    sizes = iter([first[0], printed["output_bytes_after"]])
    lost = [{u for u, why in rec[n]["handoff"]["excluded"].items() if any("완료 대조 예외 MemoryError" in w for w in why)} for n in ("END_RECORD", "RUN_A")]
    now = {"handoffs": 0, "comparing": False, "typing": False}
    judged, same_raw, numbered, compared, handed, summed, counted, not_started = (
        h.cost_sample_judgment, c4a._same_raw, c4a._n3, hb.phase_a_complete, c4a.handoff_a, c4a._resources, c4a._check1_disk, c4a.RunnerA._not_started)

    def disk(roots, free_path):
        v = next(p6)
        if v is None:
            raise OSError("합성")
        return v["new"] + moved(), v["free"]

    def rehash():
        if rec["IDENTITY"]["rehash_error"] is not None:
            raise OSError(rec["IDENTITY"]["rehash_error"].partition(": ")[2])
        return copy.deepcopy(rec["IDENTITY"]["end"])

    def options_now():
        if end["options_error"] is not None:
            raise OSError(end["options_error"].partition(": ")[2])
        return copy.deepcopy(end["options"])

    def judge_sample(row):
        if watch.table is not None and watch.table.at in watch.wrong:
            raise MemoryError()
        return judged(row)

    def still_same(a, b):
        return watch.table.at not in watch.again and same_raw(a, b)      # 견주다 난 예외를 스스로 삼키고 아니라고 답한다

    def as_text(v):
        if watch.armed or now["typing"]:
            watch.armed = now["typing"] = False
            return f"<{type(v).__name__}>"
        return numbered(v)

    def complete(rows, unit, arrays):
        if now["comparing"] and unit in lost[now["handoffs"] - 1]:
            raise MemoryError()
        return compared(rows, unit, arrays)

    def hand_over(**kw):
        now.update(handoffs=now["handoffs"] + 1, comparing=True)
        try:
            return handed(**kw)
        finally:
            now["comparing"] = False

    def summary(samples, value):
        seen = [x["value"][0] for x in samples["disk"] if x["value"] is not None]
        told = [w for w in op if w["supervise_called"]][len(watch.calls) - 1]["resources"]["disk_new_max"]
        short.victim = max(seen) if not live and told is not None and told != max(seen) else None      # 요약에서 가장 큰 표본이 빠진 기록
        try:
            return summed(samples, value)
        finally:
            short.victim = None

    def over_the_limit(stop, samples, limits):
        ln = watch.lines[len(watch.calls) - 1]
        over = [x["value"][1] for x in samples["disk"] if x["value"] is not None and (x["value"][0] > limits["disk_new"] or x["value"][1] < limits["disk_free"])]
        short.victim = over[0] if over and not any(f["value"]["item"] == "check_1_in_wave_sample" for f in ln["post_checks"]) else None
        try:
            return counted(stop, samples, limits)
        finally:
            short.victim = None

    def not_begun(self, *a):
        now["typing"] = typed and self._persistent is None
        return not_started(self, *a)
    stamps = iter([ln["t0_utc"] for ln in lines])
    prep = {"out": out, "evidence": out.parent, "arrays": _arrays(), "units": list(rec["HEADER"]["units"]), "maxfev": rec["HEADER"]["maxfev"],
            "header": {k: v for k, v in rec["HEADER"].items() if k not in BY_THE_RUNNER}, "pre": {"ok": True, "problems": []}, "id_start": copy.deepcopy(rec["IDENTITY"]["start"]),
            "rehash": rehash, "options_meta": copy.deepcopy(rec["STORE_A"]["options"]), "options_now": options_now, "ctx": base._ctx()}
    with pytest.MonkeyPatch.context() as mp:
        for where, name, new in ((h, "cost_sample_judgment", judge_sample), (c4a, "_same_raw", still_same), (c4a, "_n3", as_text), (hb, "phase_a_complete", complete),
                                 (c4a, "handoff_a", hand_over), (c4a, "_resources", summary), (c4a, "_check1_disk", over_the_limit), (c4a, "math", short),
                                 (c4a.RunnerA, "_not_started", not_begun), (c4a, "_utc", lambda: next(stamps)), (c4a, "_stderr_bytes", lambda: dict(end["stderr_bytes_at_end"])),
                                 (mon, "output_bytes", lambda roots: fixed_part + sum(p.stat().st_size for p in out.iterdir()) if live else next(sizes))):
            mp.setattr(where, name, new)
        if change is not None:
            change(mp, prep)
        got = c4a.execute_a(prep, t_a0=end["deadlines"]["t_a0"], clock=lambda: next(clock), supervise=watch, disk_sample=disk)
    assert ([*clock], [*p6], [*stamps], len(watch.calls)) == ([], [], [], len(watch.lines)), "실행기가 시계나 감시를 부른 수가 기록과 다르다"
    return got


WRITTEN = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD")      # 실행기가 계산해 쓰는 기록 열


def _comparable(name, doc):
    """견주지 않는 칸을 뺀 기록 — wave 마다의 `t0_utc` 와, 실제 파일을 쓴 뒤에야 정해지는 해시 · 크기 · 자리. 나머지는 모두 견준다."""
    doc = json.loads(json.dumps(doc))
    for w in doc if name == "SUPERVISOR_A" else doc["waves"] if name == "OPERATION" else ():
        del w["t0_utc"]
    pub = {"END_RECORD": lambda: doc["store_publish"], "RUN_A": lambda: doc["store_publish"]}.get(name, dict)()
    for k in ("sha256", "bytes", "path"):
        if k in pub:
            pub[k] = type(pub[k]).__name__
    for files in {"END_RECORD": lambda: [doc["records_before_end"]], "RUN_A": lambda: [doc["record"]]}.get(name, list)():
        files["files"] = sorted(files["files"])
    return doc


def _differs(a, b, at="") -> str | None:
    """처음 다른 자리 (모형의 값 ≠ 실행기의 값) — 같으면 None."""
    if type(a) is type(b) and isinstance(a, dict):
        if set(a) != set(b):
            return f"{at}: 모형에만 {sorted(set(a) - set(b))[:4]} · 실행기에만 {sorted(set(b) - set(a))[:4]}"
        return next((d for d in (_differs(a[k], b[k], f"{at}.{k}") for k in a) if d), None)
    if type(a) is type(b) and isinstance(a, list) and len(a) == len(b):
        return next((d for d in (_differs(x, y, f"{at}[{i}]") for i, (x, y) in enumerate(zip(a, b))) if d), None)
    return None if _canon(a) == _canon(b) else f"{at}: {str(a)[:160]} ≠ {str(b)[:160]}"


def _record(out, name):
    p = out / ("SUPERVISOR_A.jsonl" if name == "SUPERVISOR_A" else f"{name}.json")
    if name == "SUPERVISOR_A":
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
    return _json(p)


def _summary(res) -> dict:
    """run-a 가 출력의 마지막 줄에 찍는 요약 (reil_c4a_run.py 의 `main`)."""
    return json.loads(json.dumps(c4a._plain({"ok": res["validity"]["valid"], **{k: res[k] for k in ("validity", "record", "store_publish", "handoff")}})))


def _normal(J, name):
    """정상 기록 하나와, 그것을 지을 때 감시 고리가 비용 규칙을 부른 것."""
    J.HEARD.clear()
    rec = J.NORMAL[name]()
    return rec, copy.deepcopy(J.HEARD)


@pytest.mark.parametrize("kind", ["valid", "invalid"])
def test_t05_synthetic_records_match_the_runner(tmp_path, kind):
    """모형의 정상 기록이 실행기가 쓰는 것과 값까지 같은가 — 정상 기록마다 `execute_a` 를 한 번 돌려 기록 열과 출력 요약을 견준다. 이것이 떨어지면 모형의 기록을 넣는 나머지 시험의
    통과는 근거가 되지 않는다."""
    _judge_v4()
    J = _model()
    names = [n for n in J.NORMAL if (n == "waves_zero" or n.startswith("invalid_")) is (kind == "invalid")]
    assert len(names) == {"valid": 174, "invalid": 22}[kind]
    wrong = []
    for i, name in enumerate(names):
        rec, heard = _normal(J, name)
        out = tmp_path / str(i) / "run"
        out.mkdir(parents=True)
        res = _replay(J, rec, heard, out)
        made = {**{n: _record(out, n) for n in WRITTEN}, "RUN_A": _summary(res)}
        wrong += [(name, n, d) for n in (*WRITTEN, "RUN_A") for d in [_differs(_comparable(n, rec[n]), _comparable(n, made[n]))] if d]
        shutil.rmtree(out.parent)
    J.CALM.clear()
    assert wrong == []


# ======================================================================== 온전한 실행 폴더
SECTION, STEP_NAME, EVIDENCE_NAME = "§167", "07_phase_a", "reil_c4a_20261208"
LAUNCHED, OUTER_PID = 1796734354, 739
STATE_TEXT = " M docs/합성.md\n" * 40                                   # launcher 가 끝에서 적는 저장소 상태 글 — 판정기는 길이만 잰다
OLD_ITEMS = ("phase_a.frame", "phase_a.run_files", "phase_a.counts", "phase_a.row_integrity", "phase_a.store_a", "phase_a.warnings", "phase_a.supervisor_lines", "phase_a.cleanup",
             "phase_a.approval_binding", "phase_a.validity_separate", "phase_a.post_checks", "phase_a.check4", "phase_a.check5", "phase_a.section_unchanged", "phase_a.handoff")
NEW_ITEMS = ("phase_a.start_match", "phase_a.options_binding")


def _new_seal(dest) -> Path:
    """후보 봉인과 같은 폴더 — 옛 봉인의 아홉 파일과 등록한 바이트 둘 (저장소의 후보 봉인 폴더에 기대지 않는다)."""
    dest.mkdir(parents=True)
    old = _json(OLD_SEAL / "MANIFEST.json")
    for n in old:
        shutil.copyfile(OLD_SEAL / n, dest / n)
    for n, want in (("COBYQA_OPTIONS.json", NEW_OPTIONS_SHA), ("MANIFEST.json", NEW_SEAL_MANIFEST)):
        b = (REGISTERED / f"expected_v2_{n}").read_bytes()
        assert _sha(b) == want
        (dest / n).write_bytes(b)
    assert {n: _sha((dest / n).read_bytes()) for n in old} == _json(dest / "MANIFEST.json")
    return dest


def _bytes(doc) -> bytes:
    """실행기가 파일을 쓰는 꼴 그대로."""
    return (json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


def _lines(docs) -> bytes:
    return b"".join((json.dumps(d, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8") for d in docs)


class Shelf:
    """바탕 폴더 여덟을 한 번씩 만들어 두는 곳. 기록에 경로가 적혀 있으므로 폴더는 늘 같은 자리 (`repo`) 에 놓고, 쓸 때마다 간직한 사본으로 되돌린다."""

    def __init__(self, root, V, J):
        self.root, self.repo, self.V, self.J, self.moves, self.moved = root, root / "repo", V, J, [], {}
        self.bms = self.repo / "bms-balancing"
        self.ev = self.bms / "evidence" / EVIDENCE_NAME

    def _ground(self, rec):
        """저장소를 흉내 낸 폴더 — 네 외곽 파일 · 두 목록 · 실행 요청서 · 원장 · 봉인 · 배열. 기록에 적힌 자리와 해시를 이것들의 것으로 옮기는 짝을 함께 정한다."""
        V, bms = self.V, self.bms
        old, bind, given = rec["HEADER"]["cwd"].removesuffix("/bms-balancing"), rec["HEADER"]["approval"]["binding"], rec["HEADER"]["approval"]
        self.moves = [(old, str(self.repo))]
        for rel in V.FRAME_RELPATHS:
            (bms / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BMS / rel, bms / rel)
        self.moves.append((rec["META"]["launcher"]["sha256"], _sha((bms / V.FRAME_LAUNCHER).read_bytes())))
        lists = {k: Path(self._moved(bind[k]["path"])) for k in ("sources_a", "sources_a_frame")}
        lists["sources_a"].parent.mkdir(parents=True)
        shutil.copyfile(bind["sources_a"]["path"].replace(old, str(BMS.parent)), lists["sources_a"])
        frame = _bytes({"schema": V.FRAME_SCHEMA, "files": {rel: {"sha256": _sha((bms / rel).read_bytes()), "bytes": (bms / rel).stat().st_size} for rel in V.FRAME_RELPATHS}})
        lists["sources_a_frame"].write_bytes(frame)
        self.moves.append((bind["sources_a_frame"]["sha256"], _sha(frame)))
        self.request = Path(self._moved(rec["HEADER"]["execution_request"]["path"]))
        self.request.write_text(f"# 실행 요청서 (시험)\n\n```c4a-binding\n{json.dumps(self._moved(bind), ensure_ascii=False)}\n```\n", encoding="utf-8")
        self.moves.append((given["request_sha256"], _sha(self.request.read_bytes())))
        section = f"## {SECTION} 실행 승인 (시험)\n\n```c4a-approval\n{json.dumps(self._moved(given['approval']), ensure_ascii=False)}\n```\n\n"
        self.ledger = bms / V.LEDGER.relative_to(V.BMS)
        self.ledger.write_text(f"# 원장 (시험)\n\n{section}## §168 뒤의 절 (시험)\n", encoding="utf-8")
        self.moves += [(given["section_sha256"], _sha(section.encode("utf-8"))), (given["ledger_sha256"], _sha(self.ledger.read_bytes()))]
        _new_seal(bms / "reil_c6_opts2_20261223")
        shutil.copytree(ARRAYS, bms / "reil_c4_arrays_20261013")
        self.args = {"execution_request": {"path": str(self.request), "sha256": _sha(self.request.read_bytes())},
                     **{k: {"path": str(lists[k]), "sha256": _sha(lists[k].read_bytes())} for k in lists}}

    def _moved(self, doc):
        text = json.dumps(doc, ensure_ascii=False)
        for a, b in self.moves:
            assert a, "바꿀 것이 비어 있다"
            text = text.replace(a, b)
        return json.loads(text)

    def make(self, name, build, change=None):
        """바탕 폴더 하나를 짓는다 — `run/` 은 실행기가 쓰고, 바깥의 기록은 여기서 합성한다."""
        J, kept = self.J, self.root / "kept" / name
        if kept.exists():
            return
        rec, heard = build()
        shutil.rmtree(self.repo, ignore_errors=True)
        self.moves = []
        self._ground(rec)
        rec = {k: self._moved(v) for k, v in rec.items() if k != "mat"}
        run = self.ev / "run"
        run.mkdir(parents=True)
        res = _replay(J, rec, heard, run, live=True, change=change)
        docs = {"RUN_A": _summary(res), "META": rec["META"], "PRECHECK": rec["PRECHECK"]}
        self._outer(docs, _record(run, "END_RECORD")["stderr_bytes_at_end"]["bytes"])
        shutil.copytree(self.repo, kept)
        self.moved[name] = self.moves

    def _outer(self, docs, stderr):
        """외곽 실행기 · launcher · 감시 조각이 남기는 파일 — launcher 가 잰 크기는 지금 쓰는 글의 길이로 맞춘다."""
        V, ev = self.V, self.ev
        for copy_name, rel in V.FRAME_COPIES.items():
            shutil.copyfile(self.bms / rel, ev / copy_name)

        def put(name, b):
            b = b if isinstance(b, bytes) else _bytes(b)
            (ev / f"{STEP_NAME}.{name}").write_bytes(b)
            return _sha(b)
        overall = _bytes({"kind": "REIL_C4A_OVERALL", "section": SECTION, "T_a": LAUNCHED - 184, "T_end": LAUNCHED - 184 + 36000, "R": 1800, **self.args})
        (ev / "00_overall.json").write_bytes(overall)
        launcher = self.bms / "scripts" / "reil_c4a_launch.py"
        argv = ["/usr/bin/python3.11", "-I", str(launcher), "phase_a", "--evidence", str(ev), "--approval-section", SECTION]
        for k, flag in (("execution_request", "--execution-request"), ("sources_a", "--sources"), ("sources_a_frame", "--frame-sources")):
            argv += [flag, self.args[k]["path"], f"{flag}-sha256", self.args[k]["sha256"]]
        epoch, ended = LAUNCHED + 0.283499, LAUNCHED + 1044.297
        put("launch_epoch.txt", b"%d\n" % LAUNCHED)
        start = put("outer_start.json", {
            "kind": "REIL_E113_OUTER_START", "step": "phase_a", "name": STEP_NAME, "section": SECTION, "argv": argv, "launcher": {"path": str(launcher), "sha256": _sha(launcher.read_bytes())},
            "pid": OUTER_PID, "sid": OUTER_PID, "pgid": OUTER_PID, "allow_s": 28800.0, "epoch": epoch, "deadline_epoch": epoch + 28800.0, "launch_epoch": LAUNCHED,
            "T_a": LAUNCHED - 184, "T_end": LAUNCHED - 184 + 36000, "R": 1800, "overall_sha256": _sha(overall)})
        end = put("outer_end.json", {"kind": "REIL_E113_OUTER_END", "step": "phase_a", "name": STEP_NAME, "start_sha256": start, "rc": 0, "launcher_exit_epoch": ended,
                                     "end_snapshot_epoch": ended + 0.00006})
        put("outer_rc.txt", b"0\n")
        put("outer_stdout.txt", (json.dumps({"step": "phase_a", "launched": True, "complete": True, "rc": 0, "timed_out": False, "errors": 0, "handoff_allowed": True}) + "\n").encode())
        put("outer_stderr.txt", b"")
        put("wrapper_output.txt", b"")
        begin = put("watch_1.begin.json", {"kind": "REIL_E113_WATCH_BEGIN", "step": "phase_a", "name": STEP_NAME, "k": 1, "prev_sha256": None, "epoch": epoch + 7.6})
        put("watch.json", {"kind": "REIL_E113_WATCH", "step": "phase_a", "name": STEP_NAME, "state": "published", "k": 1, "begin_sha256": begin, "start_sha256": start, "end_sha256": end,
                           "rc": 0, "observed_epoch": ended + 3.7, "deadline_epoch": epoch + 28800.0})
        put("leftover_1.json", {"kind": "REIL_E113_LEFTOVER", "alive_count": 0, "errors": [], "sid": OUTER_PID, "sid_error": None, "round": "1"})
        put("porcelain_end.txt", STATE_TEXT.encode("utf-8"))
        put("stderr.log", b"\n" * stderr)
        put("precheck.json", docs["PRECHECK"])
        self._told(docs["RUN_A"], docs["META"])

    def _told(self, run_a, meta):
        """run-a 의 출력과 launcher 의 meta."""
        last, name = (json.dumps(run_a, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"), self.ev / STEP_NAME
        meta["check4"]["bytes"] = run_a["record"]["output_bytes_after"] + len(last) + len(STATE_TEXT.encode("utf-8"))
        Path(f"{name}.stdout.log").write_bytes(self.J.SAID_BEFORE.encode("utf-8") + last)
        Path(f"{name}.meta.json").write_bytes(_bytes(meta))

    def take(self, name) -> "Shelf":
        """간직한 바탕을 제자리에 다시 놓고 판정기의 상수가 이 폴더를 가리키게 한다."""
        V, J = self.V, self.J
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.copytree(self.root / "kept" / name, self.repo)
        self.moves = self.moved[name]
        _set(V, J, J.PIN_SMALL)
        V.BMS, V.LAUNCHER_A, V.LEDGER = self.bms, self.bms / "scripts" / "reil_c4a_launch.py", self.bms / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
        V.SEAL, V.ARRAYS = self.bms / "reil_c6_opts2_20261223", self.bms / "reil_c4_arrays_20261013"
        return self

    # ---- 사본에서 칸을 바꾸고 해시와 크기를 다시 적는 것
    def read(self) -> dict:
        """폴더의 기록 열다섯."""
        ev, run = self.ev, self.ev / "run"
        docs = {n: _record(run, n) for n in RECORDS[:12]}
        return {**docs, "RUN_A": json.loads((ev / f"{STEP_NAME}.stdout.log").read_text(encoding="utf-8").splitlines()[-1]),
                "META": _json(ev / f"{STEP_NAME}.meta.json"), "PRECHECK": _json(ev / f"{STEP_NAME}.precheck.json")}

    def write(self, docs):
        """바꾼 기록을 도로 쓰고, 그 파일들의 해시 · 크기가 적힌 자리를 모두 다시 적는다."""
        run, sizes = self.ev / "run", {n: (self.ev / "run" / n).stat().st_size for n in self._names()}
        lines = [len(x) for x in (run / "SUPERVISOR_A.jsonl").read_bytes().splitlines(keepends=True)] if "SUPERVISOR_A.jsonl" in sizes else []
        self._shift(docs, lines)
        end, told = docs["END_RECORD"], docs["RUN_A"]
        for name in RECORDS[:11]:
            file = "SUPERVISOR_A.jsonl" if name == "SUPERVISOR_A" else f"{name}.json"
            if file not in sizes:
                continue
            data = _lines(docs[name]) if name == "SUPERVISOR_A" else _bytes(docs[name])
            (run / file).write_bytes(data)
            if name != "SUPERVISOR_A":
                end["records_before_end"]["files"][file] = told["record"]["files"][file] = _sha(data)
            if name == "STORE_A":
                for pub in (end["store_publish"], told["store_publish"]):
                    pub.update(sha256=_sha(data), bytes=len(data))
        data = _bytes(end)
        (run / "END_RECORD.json").write_bytes(data)
        told["record"]["files"]["END_RECORD.json"] = _sha(data)
        told["record"]["output_bytes_after"] += sum((run / n).stat().st_size for n in sizes) - sum(sizes.values())
        (self.ev / f"{STEP_NAME}.precheck.json").write_bytes(_bytes(docs["PRECHECK"]))
        self._told(told, docs["META"])

    def _names(self):
        return sorted(p.name for p in (self.ev / "run").iterdir())

    @staticmethod
    def _shift(docs, lines):
        """감시 줄의 길이가 달라졌으면 그 뒤의 wave 에서 잰 산출의 크기도 그만큼 옮긴다."""
        extra = 0
        for i, ln in enumerate(docs["SUPERVISOR_A"]):
            if extra and ln["supervise_called"]:
                for x in ln["samples"]["disk"]:
                    if x["value"] is not None:
                        x["value"][0] += extra
                for rec in ("OPERATION", "RESOURCES"):
                    r = docs[rec]["waves"][i]["resources"]
                    r["disk_new_max"] += extra
                    r["p6"]["new"] += extra
            extra += len(_lines([ln])) - lines[i]

    def judged(self) -> dict:
        """이 폴더에 판정기를 돌린다 → 보고서와, 항목마다의 참 / 거짓."""
        res = self.V.judge(self.ev, "phase_a", SECTION)
        ids = [i["id"] for i in res["items"]]
        assert len(ids) == len(set(ids)) and [i for i in ids if i.startswith("phase_a.")].count("phase_a.frame") == 1
        return dict(res, ok={i["id"]: i["ok"] for i in res["items"]}, seen={i["id"]: i["observed"] for i in res["items"]})


@pytest.fixture(scope="module")
def shelf_root(tmp_path_factory):
    return tmp_path_factory.mktemp("shelf")


_SHELVES = {}


def _shelf(root, V, name, build=None, change=None) -> Shelf:
    """그 이름의 바탕 폴더를 제자리에 놓는다 — 처음이면 짓는다."""
    J = _model()
    shelf = _SHELVES.setdefault(str(root), Shelf(root, V, J))
    shelf.make(name, build or (lambda: _normal(J, name)), change)
    return shelf.take(name)


def _counts(checked, observed, unobserved=0, partials=0, partials_unobserved=0, not_returned=0, not_started=0) -> dict:
    return dict(zip((*COUNTED, "not_started"), (checked, observed, unobserved, partials, partials_unobserved, not_returned, not_started)))


UNITS_ON_THE_SHELF = ("J_V|A0|0", "J_V|A1|0", "J_D|A0|0", "rho|A0|0", "J_Vs|A0|0", "J_V|A0|1", "J_D|A0|1", "rho|A0|1", "J_V|A0|2", "J_D|A0|2", "rho|A0|2")      # 줄인 표 열하나
SINGLE = sorted(u for u in UNITS_ON_THE_SHELF if u[:4] in ("J_V|", "J_D|"))
FOLDERS = {                                                            # 온전한 폴더 → (wave 의 수, 인계하는 unit, 시작점 항목이 센 것)
    "complete": (4, SINGLE + ["rho|A0|0", "rho|A0|1", "rho|A0|2"], _counts(1280, 1280)),
    "stopped": (3, SINGLE + ["rho|A0|0"], _counts(1030, 1029, partials=1, not_returned=3, not_started=119)),
    "no_call_row": (4, SINGLE + ["rho|A0|0", "rho|A0|1", "rho|A0|2"], _counts(1280, 1271, unobserved=9)),
    "stopped_no_call_partial": (3, SINGLE + ["rho|A0|0"], _counts(1030, 1029, partials=1, partials_unobserved=1, not_returned=3, not_started=119)),
    "rho_precondition": (3, SINGLE + ["rho|A0|0", "rho|A0|2"], _counts(1152, 1152)),
    "last_wave_not_started": (4, SINGLE + ["rho|A0|0", "rho|A0|1"], _counts(1152, 1152, not_started=128)),
    "first_wave_stop_no_call": (1, [], _counts(1, 0, partials=1, partials_unobserved=1, not_returned=3, not_started=892)),
}


@pytest.mark.parametrize("name", list(FOLDERS))
def test_t05_judge_accepts_normal_folders(shelf_root, fixed, name):
    """온전한 실행 폴더 — `phase_a.` 항목 열일곱과 공통 항목이 모두 참이고, 인계 목록과 세는 수가 맞는다."""
    V = fixed(_judge_v4())
    shelf = _shelf(shelf_root, V, name)
    waves, handed, counts = FOLDERS[name]
    got, end = shelf.judged(), _json(shelf.ev / "run" / "END_RECORD.json")
    assert [i for i in got["ok"] if i.startswith("phase_a.")] == [*OLD_ITEMS, *NEW_ITEMS]
    assert [i for i, ok in got["ok"].items() if not ok] == [] and got["execution_validity"] is True
    assert end["waves"] == waves and got["handoff"] == sorted(handed) == end["handoff"]["units"]
    assert got["answers"] == dict.fromkeys(NEW_ITEMS, "받음") and got["held"] == []
    assert got["seen"]["phase_a.start_match"]["counts"] == counts


# ---- 폴더의 사본에서 칸을 바꾼 경우 40 (요청서 §6-1 의 두 표)
def _row(docs, tid, where=("STORE_A", "ROWS_A")) -> list:
    """그 작업의 행 — STORE_A 와 ROWS_A 의 것."""
    found = {"STORE_A": [r for rs in docs["STORE_A"]["phase_a"].values() for r in rs], "ROWS_A": docs["ROWS_A"]["rows"]}
    return [next(r for r in found[n] if r["task_id"] == tid) for n in where]


def _rows(fn, tid=140):
    return lambda docs: [r.update(fn(r)) for r in _row(docs, tid)]


CUT = 1029                                                             # 부분 기록이 있는 작업 (둘째 ρ 의 run 5)


def _partials(fn):
    """부분 기록의 세 사본 — 두 파일의 행과 감시 줄의 항목."""
    def change(docs):
        (entry,) = [e for e in docs["SUPERVISOR_A"][-1]["structural"] if e["task_id"] == CUT]
        for part in [r["structural_partial"] for r in _row(docs, CUT)] + [entry["partial"]]:
            part.update(fn(part))
    return change


def _unit_rows(unit, fn):
    """한 unit 의 행 목록을 STORE_A 와 ROWS_A 에서 같이 고친다."""
    def change(docs):
        docs["STORE_A"]["phase_a"][unit] = fn(docs["STORE_A"]["phase_a"][unit])
        all_rows = docs["ROWS_A"]["rows"]
        at = [i for i, r in enumerate(all_rows) if r["unit"] == unit]
        all_rows[at[0]:at[-1] + 1] = fn(all_rows[at[0]:at[-1] + 1])
    return change


def _swapped_units(docs):
    """두 unit 의 행을 통째로 맞바꾼다 (행은 저마다 제 이름과 번호를 그대로 갖는다)."""
    a, b, pa, rows = "J_V|A0|0", "J_V|A1|0", docs["STORE_A"]["phase_a"], docs["ROWS_A"]["rows"]
    pa[a], pa[b] = pa[b], pa[a]
    of = {u: [i for i, r in enumerate(rows) if r["unit"] == u] for u in (a, b)}
    for i, j in zip(of[a], of[b]):
        rows[i], rows[j] = rows[j], rows[i]


def _pair_swapped(rs):
    """이웃한 두 행의 번호와 시작점만 맞바꾼다."""
    x, y = rs[2], rs[3]
    return [*rs[:2], dict(x, run_id=y["run_id"], x0=y["x0"]), dict(y, run_id=x["run_id"], x0=x["x0"]), *rs[4:]]


def _never(fields):
    """평가 수 0 의 오류 행 — 최적화기가 `fun` 을 부르기 전에 끝난 것."""
    keep = ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker", "x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected",
            "options_received", "t_start_rel", "t_start", "t_end", "wall", "cpu", "state")

    def change(r):
        nulls = dict.fromkeys([k for k in r if k not in keep])
        return {**nulls, "termination": "solver_error", "witness": "invalid:SOLVER_ERROR", "n_eval": 0, "n_nonfinite": 0, "warnings": [], "warnings_n_total": 0, "warnings_n_distinct": 0,
                "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0, "x_first": None, "x_first_note": NOT_CALLED,
                "error": {"kind": "local", "origin": "optimizer", "stage": "optimize", "type": "ValueError", "message": "합성", "traceback": ["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize"]},
                **fields(r)}
    return change


def _another_byte(*rel):
    """재료 파일의 끝에 빈칸 하나 — JSON 이면 읽은 내용은 같고 바이트만 다르다."""
    def change(shelf):
        with open(shelf.bms.joinpath(*rel), "ab") as f:
            f.write(b" ")
    return change


def _line_x0(docs):
    x = docs["SUPERVISOR_A"][0]["task_run_x0"]["3"]
    x[1] = _nudged(x[1], 1)


def _popped(key):
    return lambda docs: [r.pop(key) for r in _row(docs, CUT)]


START_CASES = {                                                        # 이름 → (바탕, 걸리는 번호와 확인, 바꾸는 법) — '재료' 는 파일을, 나머지는 기록을 바꾼다
    "box_file": ("complete", (1, "box_file"), ("재료", _another_byte("reil_c6_opts2_20261223", "SOBOL_PHASE_A.json"))),
    "npy_file": ("complete", (1, "npy_files"), ("재료", _another_byte("reil_c4_arrays_20261013", "sobol_A0_their_box_seed0.npy"))),
    "arrays_manifest": ("complete", (1, "arrays_manifest"), ("재료", _another_byte("reil_c4_arrays_20261013", "MANIFEST.json"))),
    "unit_hidden_wrong_reason": (None, (2, "not_run_reason"), None),
    "unit_hidden_data_gate": (None, (2, "not_run_reason"), None),
    "rho_hidden": (None, (2, "rho_not_run_without_cause"), None),
    "rho_hidden_before_the_stop": (None, (2, "rho_not_run_without_cause"), None),
    "supervisor_x0": ("complete", (4, "line_plan"), ("기록", _line_x0)),
    "pair_swap": ("complete", (5, "row_identity"), ("기록", _unit_rows("J_V|A1|0", _pair_swapped))),
    "unit_swap": ("complete", (5, "task_order"), ("기록", _swapped_units)),
    "row_order_in_unit": ("complete", (5, "task_order"), ("기록", _unit_rows("rho|A0|2", lambda rs: [*rs[:5], rs[6], rs[5], *rs[7:]]))),
    "duplicate_row": ("complete", (5, "task_order"), ("기록", _unit_rows("J_V|A1|0", lambda rs: [*rs[:9], copy.deepcopy(rs[8]), *rs[10:]]))),
    "missing_row": ("complete", (5, "task_order"), ("기록", _unit_rows("J_V|A1|0", lambda rs: rs[:-1]))),
    "rows_a_only": ("complete", (5, "rows_copy"), ("기록", lambda docs: docs["ROWS_A"]["rows"][77].update(wall=0.5))),
    "x_base_and_x_first_changed": ("complete", (6, "start_value"), ("기록", _rows(_both))),
    "x_first_only": ("complete", (6, "first_call"), ("기록", _rows(lambda r: {"x_first": _nudged(r["x_first"])}))),
    "moved_flag_only": ("complete", (6, "start_value"), ("기록", _rows(lambda r: {"start_moved": [not r["start_moved"][0], *r["start_moved"][1:]]}))),
    "no_call_with_value": ("complete", (6, "no_call_value"), ("기록", _rows(_never(lambda r: {"x_first": list(r["x_base"])})))),
    "no_call_without_note": ("complete", (6, "no_call_note"), ("기록", _rows(_never(lambda r: {"x_first_note": None})))),
    "evaluated_without_value": ("complete", (6, "first_call"), ("기록", _rows(lambda r: {"x_first": None}))),
    "partial_x_base_and_x_first_changed": ("stopped", (7, "partial_start_value"), ("기록", _partials(_both))),
    "partial_missing_in_row": ("stopped", (7, "pair"), ("기록", _popped("structural_partial"))),
    "partial_missing_in_line": ("stopped", (7, "pair"), ("기록", lambda docs: docs["SUPERVISOR_A"][-1]["structural"].clear())),
    "partial_no_call_with_value": ("stopped_no_call_partial", (7, "partial_no_call_value"), ("기록", _partials(lambda q: {"x_first": list(q["x_base"])}))),
    "unit_never_observed": (None, ((8, "handoff_unobserved", ""),), None),
}


def _hidden(reason, *units):
    """미실행을 정하는 자리에 틀린 답을 넣는다 (`hb._not_run_a`)."""
    real = hb._not_run_a
    return lambda mp, prep: mp.setattr(hb, "_not_run_a", lambda u, ctx: (reason, "합성") if u["unit"] in units else real(u, ctx))


def _no_denominator(row):
    """앞 조건이 모두 맞는 ρ 의 분모를 '구하지 못함' 으로 답한다 (`h.rho_denominators`)."""
    real = h.rho_denominators
    return lambda mp, prep: mp.setattr(h, "rho_denominators", lambda sums, r: None if r == row else real(sums, r))


def _empty_mask(row):
    """그 자료 행의 J_D 마스크를 비운다 — J_D 와 ρ 가 함께 자료 관문으로 빠진다."""
    return lambda mp, prep: prep["ctx"]["models"][row].update(dVdQ_exp_interp=np.full(8, 0.5))


def _rebuilt(J, name):
    """실행기를 그 꼴로 다시 돌려 짓는 다섯 → (가짜 감시가 돌려줄 실행, 바꿔 끼울 것). 감시가 돌려주는 것은 모형의 같은 이름의 경우다."""
    case = next(c for c in J.FOLDER_REFUSE if c[0] == name)

    def build():
        J.HEARD.clear()
        rec, _ = J.build(case)
        return rec, copy.deepcopy(J.HEARD)
    return build, {"unit_hidden_wrong_reason": _hidden("NOT_RUN:ENDPOINT_GATE", "J_V|A1|0"), "unit_hidden_data_gate": _empty_mask(1), "rho_hidden": _no_denominator(1),
                   "rho_hidden_before_the_stop": _no_denominator(0), "unit_never_observed": None}[name]


def _changed(shelf_root, V, name, base_name, how) -> Shelf:
    """그 경우의 폴더 — 바탕의 사본을 고치고 해시를 다시 적거나, 실행기를 다시 돌려 짓는다."""
    if base_name is None:
        return _shelf(shelf_root, V, name, *_rebuilt(_model(), name))
    shelf, (kind, change) = _shelf(shelf_root, V, base_name), how
    if kind == "재료":
        change(shelf)
        return shelf
    docs = shelf.read()
    change(docs)
    shelf.write(docs)
    return shelf


def _only(got, item, want):
    """그 항목만 거짓이고, 답 · 번호 · 확인 이름이 적은 것과 같으며, 판정 전체가 거짓이고 인계가 0 인가."""
    held = isinstance(want[0], tuple)
    told = got["seen"][item]
    assert [i for i, ok in got["ok"].items() if not ok] == [item]
    if held:
        assert (told["answer"], [(x["rule"], x["check"], x["where"]) for x in told["held"]]) == ("보류", [*want])
    else:
        assert (told["answer"], told["failed_rule"], told["failed_check"]) == ("거부", *want)
    assert got["execution_validity"] is False and got["handoff"] == []


@pytest.mark.parametrize("name", list(START_CASES))
def test_t05_judge_start_match_refuses(shelf_root, fixed, name):
    """실제 시작점 · 행 · 인계를 봉인한 시작점과 계획에서 따라 나오지 않게 바꾼 폴더 25 — `start_match` 만 거짓이다 (하나는 보류)."""
    V = fixed(_judge_v4())
    base_name, want, how = START_CASES[name]
    got = _changed(shelf_root, V, name, base_name, how).judged()
    _only(got, "phase_a.start_match", want)


def test_t05_judge_reads_a_run_without_waves(shelf_root, fixed):
    """준비가 마감을 넘겨 wave 없이 끝난 실행 — 감시 파일이 없는 것이 정상이다. 정상 실행에서 그 파일만 없으면 두 항목 모두 거부다."""
    V = fixed(_judge_v4())
    shelf = _shelf(shelf_root, V, "waves_zero")
    assert not (shelf.ev / "run" / "SUPERVISOR_A.jsonl").exists()
    got = shelf.judged()
    assert got["answers"] == dict.fromkeys(NEW_ITEMS, "받음") and got["seen"]["phase_a.start_match"]["counts"] == dict(_counts(0, 0), note="볼 행 없음")
    assert got["ok"]["phase_a.counts"] is False and got["execution_validity"] is False and got["handoff"] == []
    shelf = _shelf(shelf_root, V, "complete")
    (shelf.ev / "run" / "SUPERVISOR_A.jsonl").unlink()
    got = shelf.judged()
    for item in NEW_ITEMS:
        assert [got["seen"][item][k] for k in ("answer", "failed_rule", "failed_check", "failed_where")] == ["거부", 1, "unreadable", "SUPERVISOR_A"]
    assert got["execution_validity"] is False and got["handoff"] == []


@pytest.mark.parametrize("name", list(RECORDS))
def test_t05_judge_reads_broken_files(shelf_root, fixed, name):
    """파일 하나가 `{` 한 글자다 — 예외 없이 보고서를 내고, 그 파일을 읽는 새 항목은 거부, 읽지 않는 새 항목은 받음이다."""
    V = fixed(_judge_v4())
    shelf = _shelf(shelf_root, V, "complete")
    ev, run, file = shelf.ev, shelf.ev / "run", "SUPERVISOR_A.jsonl" if name == "SUPERVISOR_A" else f"{name}.json"
    if name in ("META", "PRECHECK"):
        (ev / f"{STEP_NAME}.{name.lower()}.json").write_bytes(b"{")
    elif name == "RUN_A":
        (ev / f"{STEP_NAME}.stdout.log").write_bytes(shelf.J.SAID_BEFORE.encode("utf-8") + b"{\n")
    else:
        docs, broken = shelf.read(), b"{"
        (run / file).write_bytes(broken)
        end, told = docs["END_RECORD"], docs["RUN_A"]
        if name != "END_RECORD":
            if name != "SUPERVISOR_A":
                end["records_before_end"]["files"][file] = told["record"]["files"][file] = _sha(broken)
            if name == "STORE_A":
                for pub in (end["store_publish"], told["store_publish"]):
                    pub.update(sha256=_sha(broken), bytes=len(broken))
            (run / "END_RECORD.json").write_bytes(_bytes(end))
        told["record"]["files"]["END_RECORD.json"] = _sha((run / "END_RECORD.json").read_bytes())
        shelf._told(told, docs["META"])
    got = shelf.judged()
    for item, reads in zip(NEW_ITEMS, (RECORDS, READ_BY_OPTIONS)):
        told = got["seen"][item]
        assert [told[k] for k in ("answer", "failed_rule", "failed_check", "failed_where")] == (["거부", 1, "unreadable", name] if name in reads else ["받음", None, None, None]), item
    assert got["execution_validity"] is False and got["handoff"] == []


def _appended(name, data):
    def change(shelf):
        with open(shelf.ev / name, "ab") as f:
            f.write(data)
    return change


def _printed(shelf):
    p = shelf.ev / f"{STEP_NAME}.stdout.log"
    p.write_bytes("Starting the optimization procedure.\nInitial trust-region radius: 1.0.\n".encode() + p.read_bytes())


MEASURED = {                                                           # 이름 → (바꾸는 법, {항목: 등록한 답}) — 답은 근거 폴더의 같은 경우의 것이다
    "record_rewritten": (_appended("run/STORE_A.json", b" "), "record_file_changed_later", {i: (1, "record_files") for i in NEW_ITEMS}),
    "stderr_longer": (_appended(f"{STEP_NAME}.stderr.log", b"\n" * 2048), "stderr_file_larger_than_told", {NEW_ITEMS[0]: ((13, "output_size", "돌아온 행의 수"),)}),
    "stderr_missing": (lambda shelf: (shelf.ev / f"{STEP_NAME}.stderr.log").unlink(), "stderr_file_missing", {NEW_ITEMS[0]: ((13, "unreadable", "TypeError"),)}),
    "state_text_longer": (_appended(f"{STEP_NAME}.porcelain_end.txt", b" M x\n" * 819 + b"\n"), "state_text_longer_than_told", {NEW_ITEMS[0]: ((13, "output_size", "줄지 않음"), (13, "output_size", "돌아온 행의 수"))}),
    "stdout_with_the_radius": (_printed, "optimizer_printed_its_radius", {NEW_ITEMS[1]: (6, "printed_option")}),
}


@pytest.mark.parametrize("name", list(MEASURED))
def test_t05_judge_measures_the_files_itself(shelf_root, fixed, name):
    """기록의 내용은 그대로 두고 파일만 바꾼다 — 판정기가 재는 것이 정말 파일에서 오는가."""
    V = fixed(_judge_v4())
    J = _model()
    change, registered, want = MEASURED[name]
    assert {f"phase_a.{k}": v[:2] if type(v[0]) is int else v for k, v in next(c for c in J.EVERY if c[0] == registered)[1].items()} == want
    shelf = _shelf(shelf_root, V, "complete")
    before = shelf.judged()
    assert before["execution_validity"] is True
    size = sum(p.stat().st_size for p in shelf.ev.rglob("*") if p.is_file())
    change(shelf)
    assert sum(p.stat().st_size for p in shelf.ev.rglob("*") if p.is_file()) - size in {"record_rewritten": (1,), "stderr_longer": (2048,), "state_text_longer": (4096,)}.get(name, range(-10 ** 9, 10 ** 9))
    got = shelf.judged()
    wrong = [i for i, ok in got["ok"].items() if not ok]
    assert [i for i in wrong if i in NEW_ITEMS] == list(want) and [i for i in wrong if i not in NEW_ITEMS] == (["phase_a.store_a"] if name == "record_rewritten" else [])
    for item, w in want.items():
        told = got["seen"][item]
        if isinstance(w[0], tuple):
            assert (told["answer"], tuple((x["rule"], x["check"], x["where"]) for x in told["held"])) == ("보류", w)
        else:
            assert (told["answer"], told["failed_rule"], told["failed_check"]) == ("거부", *w)
    held_only = all(got["answers"].get(i) == "보류" for i in wrong)
    assert V.verdict_of(wrong, got["answers"]) == ("HOLD" if held_only else "STOP") and held_only is name.startswith(("stderr", "state"))
    assert got["execution_validity"] is False and got["handoff"] == []


# ======================================================================== 두 확인 함수를 바로 부르는 시험 — 근거 폴더의 기록과 등록한 답
NEW_NORMALS = {                                                        # 정정 기록 §5-1 의 정상 기록 열아홉 — 답 → 이름들. 모형에서 읽지 않고 글자로 적었다
    "받음":
        "returned_beside_a_number_that_nothing_gives start_returned_by_two_objectives evaluated_again_a_little_closer stopped_in_the_last_evaluation "
        "values_beside_the_points_that_failed converged_a_hair_over_the_tolerance stopped_a_hair_inside_the_tolerance "
        "partials_that_came_back_to_the_points_of_other_rows stopped_where_other_rows_had_a_value linear_algebra_failed_in_the_second_evaluation "
        "better_value_than_the_ninth_that_was_closer stopped_after_the_value_was_recalculated linear_algebra_failed_before_the_better_value "
        "linear_algebra_failed_where_a_closer_point_was_worse ratio_of_a_partial_that_multiplies_back_to_less_than_its_part",
    "보류 9 post_items (세지 않은 용량 표본) + 9 rule_record (멈춘 wave 의 unit)":
        "disk_sample_over_the_limit_left_uncounted",
    "보류 6 row_result (값이 없던 행)":
        "rows_that_never_saw_a_value",
    "보류 6 row_result (끝자리 좌표의 재평가 오류)":
        "reevaluation_failed_at_a_point_that_had_failed",
    "보류 7 twin_rows (둘째 평가의 오류가 난 점의 값)":
        "value_at_a_second_point_that_was_never_evaluated",
}
NEW_CASES = {                                                          # 정정 기록 §5-2 의 받지 않아야 하는 경우 116 — 답 → 이름들. 모형에서 읽지 않고 글자로 적었다
    "거부 6 row_type (수와 점)":
        "smallest_value_at_a_number_that_nothing_gives returned_number_that_nothing_gives a2_number_that_nothing_gives later_number_that_nothing_gives "
        "row_failed_again_beside_point_outside row_failed_again_beside_negative_value ratio_failed_again_beside_point_outside "
        "ratio_failed_again_beside_negative_value",
    "거부 7 partial_type (돌려받은 칸)":
        "returned_number_that_nothing_gives_in_a_partial partial_converged_beyond_the_tolerance unclassified_end_inside_the_tolerance",
    "거부 7 twin_rows (처음 아홉 점)":
        "ratio_at_the_start_that_broke_the_gap_as_much value_beside_the_ninth_that_was_already_the_closest value_a_little_beyond_the_ninth_that_was_smaller "
        "equal_value_at_the_eighth_point_that_broke_the_gap_more worse_value_a_hair_beyond_the_edge_of_the_gap "
        "infinite_value_on_another_edge_beside_finite_ones infinite_value_on_another_edge_at_the_fourth_point a1_worse_than_its_own_start_in_the_other_region "
        "gap_broken_a_little_beside_a_ratio_that_kept_it value_lost_in_the_evaluation_that_stopped_inside_util value_returned_early_where_the_third_was_better "
        "value_returned_early_where_a_point_further_out_was_better value_returned_before_the_first_turn_where_a_point_further_out_was_better "
        "value_returned_early_in_cells_cut_before_the_turns first_part_worse_than_the_ratio_of_a_partial_allows "
        "second_part_worse_than_the_ratio_of_a_partial_allows ratio_worse_than_the_ratio_of_a_partial_allows ratio_of_a_partial_at_a_start_that_lost_its_value "
        "value_that_the_ninth_beat_or_shut_out",
    "거부 6 row_result (돌려준 점)":
        "value_lost_where_the_ninth_broke_the_gap_as_much value_lost_where_the_ninth_was_already_the_closest value_lost_one_step_beyond_the_ninth "
        "value_lost_a_little_beyond_the_ninth gap_broken_a_little_from_a_start_that_kept_it infinite_value_that_broke_the_gap_as_much_as_the_fourth "
        "infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth",
    "거부 7 partial_eval_count":
        "partial_of_one_evaluation_too_many a2_partial_one_evaluation_too_many later_partial_one_evaluation_too_many",
    "거부 6 row_witness (잔차 · 등급 · 활성 경계)":
        "processor_time_held_beside_a_wrong_edge row_failed_again_beside_class ratio_failed_again_beside_class",
    "거부 9 post_items":
        "disk_stop_without_its_check",
    "거부 6 row_result (칸의 이름)":
        "row_without_one_of_its_labels row_failed_again_beside_one_label row_failed_again_beside_other_label row_failed_again_beside_no_label "
        "row_failed_again_beside_label_error ratio_failed_again_beside_one_label ratio_failed_again_beside_other_label ratio_failed_again_beside_no_label "
        "ratio_failed_again_beside_label_error",
    "거부 6 row_result (끝난 까닭)":
        "row_failed_again_beside_five_cells row_failed_again_beside_unknown_status ratio_failed_again_beside_five_cells "
        "ratio_failed_again_beside_unknown_status converged_beyond_the_tolerance",
    "거부 6 row_result (두 번 적힌 수)":
        "row_failed_again_beside_one_more_evaluation ratio_failed_again_beside_one_more_evaluation",
    "거부 6 row_witness (증인)":
        "row_failed_again_beside_witness ratio_failed_again_beside_witness",
    "보류 6 row_result (값이 없던 행)":
        "ratio_found_where_a_part_never_had_a_value two_ends_of_one_road two_ends_of_one_road_in_two_data_rows two_points_at_the_end_of_one_road "
        "ratio_that_went_on_where_a_part_failed ratio_that_went_on_after_the_ninth value_never_seen_before_a_stop a2_value_never_seen later_value_never_seen",
    "보류 6 row_type (제곱근의 크기)":
        "value_too_small_for_a_root value_too_large_for_a_root part_too_small_for_a_root value_between_two_roots part_too_small_for_a_root_before_a_stop "
        "a2_value_too_large_for_a_root later_part_too_small_for_a_root",
    "거부 7 twin_rows (오류가 난 점의 값)":
        "value_at_a_start_that_failed value_of_the_second_objective_at_a_fifth_point_that_failed ratio_at_a_ninth_point_that_failed "
        "value_at_a_third_point_that_failed_in_the_other_region value_at_a_point_where_a_partial_failed_in_linear_algebra "
        "value_at_a_point_where_a_partial_had_failed value_lost_at_a_fourth_point_that_failed a2_value_at_a_point_that_failed "
        "later_value_at_a_point_that_failed ratio_of_a_partial_at_a_fourth_point_that_failed recalculation_of_a_partial_failed_where_it_had_a_value "
        "recalculation_of_a_partial_failed_where_another_row_had_a_value recalculation_failed_where_another_objective_had_a_value "
        "recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed recalculation_of_a_partial_failed_at_a_point_it_had_passed "
        "recalculation_failed_at_a_point_it_had_passed",
    "보류 7 twin_rows (둘째 평가의 오류가 난 점의 값)":
        "value_at_a_second_point_that_failed value_at_a_start_that_failed_in_linear_algebra value_at_an_unmoved_start_that_failed_in_linear_algebra "
        "value_at_a_start_where_a_partial_failed_in_linear_algebra value_at_a_second_point_where_a_partial_failed_in_linear_algebra "
        "later_value_at_a_second_point_that_failed ratio_of_a_partial_at_a_second_point_that_failed",
    "거부 7 twin_rows (같은 점의 값)":
        "ratio_of_a_partial_below_its_first_part ratio_of_a_partial_below_its_second_part ratio_of_a_partial_above_both_of_its_parts "
        "ratio_of_a_partial_lost_where_its_parts_were_not infinite_ratio_of_a_partial_where_a_part_was_infinite "
        "value_of_a_partial_unlike_the_value_at_the_same_point value_of_a_partial_unlike_the_second_part_at_the_same_point "
        "first_part_told_by_a_partial_unlike_the_value_at_the_same_point second_part_told_by_a_partial_unlike_the_value_at_the_same_point "
        "part_told_by_a_partial_on_an_edge_unlike_the_value_there ratio_of_a_partial_unlike_its_own_parts value_of_a_partial_unlike_its_own_recalculation "
        "value_returned_early_on_an_edge_unlike_the_value_there",
    "보류 7 twin_rows (넘친 비)":
        "infinite_ratio_of_a_partial_where_both_parts_were_finite",
    "보류 7 partial_type (메모리 오류로 끊긴 칸)":
        "value_returned_late_in_cells_cut_before_the_turns",
}


def _by_name(groups) -> dict:
    out = {name: answer for answer, names in groups.items() for name in names.split()}
    assert len(out) == sum(len(names.split()) for names in groups.values())
    return out


def _registered(cases, new):
    """등록한 기대값이, 시험에 글자로 적은 답과 같은가 — 정정 기록에서 더한 것만."""
    return [(name, new[name], _written(want)) for name, want in cases if name in new and _written(want) != new[name]]


def _fits(want, said) -> bool:
    """칸 표의 답과 맞는가 — 표에 '읽지 못함' 으로 적힌 것은 받음이 아니기만 하면 되고, 이름이 적힌 것은 글자까지 같아야 한다 (그것을 '읽지 못함' 으로 답하면 틀린 것이다)."""
    return said != "받음" if "읽지 못함" in want else said == want


@pytest.mark.parametrize("part", ["accepts", "refuses", "unreadable"])
def test_t05_judge_direct_cases(monkeypatch, fixed, part):
    """정상 기록 196 · 받지 않아야 하는 경우 837 · 깨진 파일 75 를 두 확인 함수에 바로 넣는다. 답 · 번호 · 이름 (등록한 것은 자리까지) 이 등록한 것과 같다."""
    V = fixed(_judge_v4())
    J = _model()
    judge, wrong, answers = _answers(V, J, monkeypatch), [], Counter()
    if part == "accepts":
        new = _by_name(NEW_NORMALS)
        assert len(J.NORMAL) == 196 and len(new) == 19 and _registered([(n, J.wanted_of(n)) for n in J.NORMAL], new) == []
        for name in J.NORMAL:
            got, want = judge(J.NORMAL[name]()), J.wanted_of(name)
            answers[got["start_match"][5]] += 1
            wrong += [] if _meets(want, got) and got["options_binding"][5] == "받음" else [(name, _said(got))]
        assert (answers, wrong) == (Counter({"받음": 97, "보류": 99}), [])
    elif part == "refuses":
        cases, new = [c for c in J.EVERY if c not in J.WIDE_REFUSE], _by_name(NEW_CASES)
        assert len(cases) == 837 and len(new) == 116 and _registered([c[:2] for c in J.EVERY], new) == []
        for case in cases:
            rec, pin = J.build(case)
            got = judge(rec, pin)
            answers["거부" if any(v[5] == "거부" for v in got.values()) else "보류" if any(v[5] == "보류" for v in got.values()) else "받음"] += 1
            wrong += [] if _meets(case[1], got) else [(case[0], _said(got))]
            if case[0] == "processor_time_held_beside_a_wrong_edge" and got["start_match"][6] != ((6, "row_type", "프로세서 시간"),):      # 거부에서도 `held` 전부를 보는 하나
                wrong.append((case[0], got["start_match"][6]))
        assert (answers, wrong) == (Counter({"거부": 715, "보류": 122}), [])
    else:
        whole, n = J.NORMAL["complete"](), 0
        for name in RECORDS:
            for value in (None, {}, [], "글", 0):
                rec = {k: v for k, v in whole.items() if k != name} if value is None else dict(whole, **{name: value})
                got, n = judge(rec), n + 1
                readable = type(value) is list if name == "SUPERVISOR_A" else type(value) is dict
                for item, reads in zip(ITEMS, (RECORDS, READ_BY_OPTIONS)):
                    ok, no, check, where, _, answer, _ = got[item]
                    fine = answer == "받음" if name not in reads else answer != "받음" and (readable or (answer, no, check, where) == ("거부", 1, "unreadable", name))
                    wrong += [] if fine and ok is (answer == "받음") else [(name, value, item, got[item])]
        assert (n, wrong) == (75, [])
    J.BASE.clear()
    J.CALM.clear()


@pytest.mark.parametrize("part", ["accepts", "refuses", "fields"])
def test_t05_judge_on_a_longer_table(monkeypatch, fixed, part):
    """줄인 표에 없는 unit (A2 · 행 3 · 9 · 10) 과 다섯째 뒤의 wave 에서도 같은 확인이 도는가 — unit 스물둘 · wave 일곱인 표로 다시 지은 기록."""
    V = fixed(_judge_v4())
    J = _model()
    judge, wrong, n = _answers(V, J, monkeypatch), [], 0
    longer = {"last_row_of_a_slow_unit_made_up"}                       # 이 표에서만 확인 하나가 더 걸린다 (모형의 `ON_JOINED`)
    assert len(J.JOINED) == 22 and set(J.ON_JOINED) == longer
    if part == "accepts":
        for name, make in J.NORMAL.items():
            got, n = judge(J.on_table(J.JOINED, make), J.PIN_JOINED), n + 1
            wrong += [] if _meets(J.wanted_of(name), got) else [(name, _said(got))]
        assert (n, wrong) == (196, [])
    elif part == "refuses":
        for case in J.EVERY:
            if case in J.PARTIAL_REFUSE or case in J.WIDE_REFUSE:
                continue
            rec, pin = J.build(case, J.JOINED)
            got, n = judge(rec, pin), n + 1
            wrong += [] if _meets(J.ON_JOINED.get(case[0], case[1]), got) else [(case[0], _said(got))]
        assert (n, wrong) == (776, [])
    else:
        F, table = _tool("field_table_v6"), json.loads(_pinned("FIELD_TABLE_v6.json"))
        jobs, late = F.all_jobs(F.paths()), F.late_jobs()
        want = F.as_registered(F.registered(table, jobs), jobs, late)
        for _, job in late:
            said, n = F.text(F.on_joined(job, functools.partial(judge, pin=J.PIN_JOINED))), n + 1
            wrong += [] if _fits(want[job], said) else [(job, want[job], said)]
        assert (len({k for k, _ in late}), n, wrong) == (467, 934, [])
        F.BASE.clear()
    J.BASE.clear()
    J.CALM.clear()


def _canned(answer, rule=None, check=None, where=None, held=()) -> dict:
    """손으로 정한 답 하나."""
    return {"ok": answer == "받음", "answer": answer, "failed_rule": rule, "failed_check": check, "failed_where": where, "reason": None if answer == "받음" else "합성한 까닭",
            "held": [{"rule": n, "check": c, "where": w, "reason": "합성한 까닭"} for n, c, w in held], "counts": None}


def test_t05_judge_verdict_has_three_words(shelf_root, fixed, capsys):
    """판정의 말과 종료 코드 — 두 확인 함수의 답만 손으로 정한 것으로 바꾸고 `00_judge.py` 의 `main` 까지 돌린다. 그리고 판정기의 `HOLD` 가 등록한 보류 47 과 글자까지 같다."""
    V = fixed(_judge_v4())
    shelf = _shelf(shelf_root, V, "complete")
    W = _draft(shelf.ev / "00_judge.py", "opts2_judge_copy")
    _set(W, shelf.J, shelf.J.PIN_SMALL)
    for name in ("BMS", "LAUNCHER_A", "LEDGER", "SEAL", "ARRAYS"):
        setattr(W, name, getattr(V, name))
    real, report, stray = (W.check_start_match, W.check_options_binding), shelf.ev / f"{STEP_NAME}.judge.json", shelf.ev / "run" / "stray.txt"
    fine, one, two = _canned("받음"), _canned("보류", 8, "nothing_checked", "", [(8, "nothing_checked", "")]), _canned("보류", 6, "row_type", "x", [(6, "row_type", "x"), (7, "twin_rows", "y")])
    no = _canned("거부", 6, "row_options", "", [(1, "unreadable", "z")])
    names = ("phase_a.start_match", "phase_a.options_binding")
    handed = sorted(FOLDERS["complete"][1])
    for start, options, extra, want in ((None, None, False, ("MATCH", 0, [], handed)), (fine, fine, False, ("MATCH", 0, [], handed)), (one, fine, False, ("HOLD", 1, [names[0]], [])),
                                        (fine, two, False, ("HOLD", 1, [names[1]] * 2, [])), (one, two, False, ("HOLD", 1, [names[0], names[1], names[1]], [])),
                                        (one, no, False, ("STOP", 1, [names[0], names[1]], [])), (no, fine, False, ("STOP", 1, [names[0]], [])), (one, fine, True, ("STOP", 1, [names[0]], []))):
        W.check_start_match, W.check_options_binding = (real[i] if canned is None else functools.partial(lambda a, rec: copy.deepcopy(a), canned) for i, canned in enumerate((start, options)))
        if extra:
            stray.write_bytes(b"")                                     # 옛 항목 하나 (`phase_a.run_files`) 도 거짓
        rc, doc = W.main([str(shelf.ev), "phase_a", SECTION]), _json(report)
        report.unlink()
        assert (doc["verdict"], rc, [x["item"] for x in doc["held"]], doc["handoff"]) == want
        assert doc["execution_validity"] is (want[0] == "MATCH") and json.loads(capsys.readouterr().out.splitlines()[-1])["verdict"] == want[0]
        told = [(x["item"], x["rule"], x["check"], x["where"], x["reason"]) for x in doc["held"]]
        assert told == [(names[i], x["rule"], x["check"], x["where"], x["reason"]) for i, a in enumerate((start, options)) if a for x in a["held"]]
        assert ("phase_a.run_files" in doc["failed"]) is extra
    rows = json.loads(_pinned("CHECKS_v6.json"))["rows"]
    held = {(r["check"], where): r["why"] for r in rows if r["answer"] == "보류" for where in r["where"]}
    assert len(held) == 47 and V.HOLD == held


# ---- 등록한 표 셋
@functools.cache
def _cells():
    """칸 표의 일 — 파일마다 [(칸, 일)] 과 등록한 답 (보류가 되는 정상 기록에만 있는 칸까지)."""
    F, table = _tool("field_table_v6"), json.loads(_pinned("FIELD_TABLE_v6.json"))
    seen = F.paths()
    jobs, alone = F.all_jobs(seen), F.all_jobs(F.paths(F.HELD_BASES, seen))
    want = {**F.registered(table, jobs), **F.registered(table, alone)}
    kinds = Counter(F.kind(want[j]) for _, j in jobs)
    assert (len(jobs), len(alone), kinds) == (9701, 58, Counter({"거부": 8535, "보류": 651, "받음": 515}))
    by = {}
    for key, job in jobs + alone:
        by.setdefault(key[0], []).append(job)
    return by, want


@pytest.mark.parametrize("name", list(RECORDS))
def test_t05_judge_one_field_changes(monkeypatch, fixed, name):
    """파일 하나의 칸을 모두 하나씩 바꾼 기록 — 항목 · 답 · 번호 · 이름이 등록한 칸 표와 같다. 보지 않는 칸도 넣으므로 표보다 더 거부하는 판정기도 떨어진다."""
    V = fixed(_judge_v4())
    J, F = _model(), _tool("field_table_v6")
    judge = _answers(V, J, monkeypatch)
    by, want = _cells()
    assert set(by) <= set(RECORDS) and sum(map(len, by.values())) == 9759
    wrong = []
    for job in by.get(name, []):
        said = F.text(F.outcome(job, judge))
        if not _fits(want[job], said):
            wrong.append((job, want[job], said))
    assert wrong == []
    if name == RECORDS[-1]:
        F.BASE.clear()
        J.CALM.clear()


@pytest.mark.parametrize("part", ["diverging", "pinned"])
def test_t05_judge_partial_changes(monkeypatch, fixed, part):
    """여러 곳에 적힌 사실의 자리를 일부만 바꾼 기록 — 받음이 하나도 없고, 한 칸만 바꾼 것은 등록한 답 가운데 하나다. 그대로 두어도 보류인 사실에서는 늘 걸리는 그 확인만 걸린 것을 받은 것으로 본다
    (어느 확인인지는 표에서 읽는다 — `facts_v6.judged` 가 뺀다)."""
    V = fixed(_judge_v4())
    J, T = _model(), _tool("facts_v6")
    _answers(V, J, monkeypatch)
    table = json.loads(_pinned("FACTS_v6.json"))
    kind, title, n_facts, n_jobs = {"diverging": ("가", "갈리는 사실", 86, 4868), "pinned": ("나", "고정한 사실", 114, 1199)}[part]
    facts, seen, wrong = T.facts_of(kind), 0, []
    assert len(facts) == n_facts == len(table[title])
    for fact in T.prepare(facts):                                      # 사실 하나의 기록만 들고 있는다
        places = {i: name for name, ids in T.places_of(fact).items() for i in ids}
        for job in T.for_test([fact]):
            said, seen = T.trial(job), seen + 1
            one = table[title][fact[1]]["자리"][places[job[2][0]]][1:] if len(job[2]) == 1 else None
            if said == "받음" or one is not None and said not in one:
                wrong.append((job, one, said))
    assert (seen, wrong) == (n_jobs, [])
    T.shared.cache_clear()
    J.CALM.clear()


def test_t05_judge_copied_values(monkeypatch, fixed):
    """두 곳 이상에 적힌 값의 자리를 하나씩 바꾼 기록 — 견줌으로 등록한 자리는 등록한 답이고, 밝힘으로 등록한 자리는 받음이다. 먼저 뽑은 자리의 이름이 표의 것과 같은지 본다."""
    V = fixed(_judge_v4())
    J, C = _model(), _tool("copies_v6")
    _answers(V, J, monkeypatch)
    table = json.loads(_pinned("COPIES_v6.json"))
    rows = [{frozenset([*r["견줌"], *r["밝힘"]]): r for r in table[k]} for k in ("묶음", "우연히 같기 쉬운 값의 묶음")]
    seen, wrong, n = [set(), set()], [], 0
    for name in C.BASES:
        for easy, (_, _, found) in enumerate(C.groups(name)):
            for names, (v, at) in found.items():
                if names in seen[easy]:
                    continue
                seen[easy].add(names)
                row = rows[easy].get(frozenset(names))
                if row is None or row["기록"] != name:
                    wrong.append((name, names, "표에 없는 묶음"))
                    continue
                for x in names:
                    ends = list(dict.fromkeys((at[x][0], at[x][-1])))
                    said, n = [C.judged(C.record(name), [p], C.other(v)) for p in ends], n + len(ends)
                    want = row["견줌"].get(x, "받음")
                    if (said if isinstance(want, list) else [*dict.fromkeys(said)]) != (want if isinstance(want, list) else [want]):
                        wrong.append((name, x, want, said))
    assert ([len(s) for s in seen], [len(r) for r in rows], n, wrong) == ([278, 229], [278, 229], 3335, [])
    C.KEPT.clear()
    J.CALM.clear()


# ======================================================================== 지금 코드가 내는 감시 줄 — 진짜 감시 모듈 · 비용 규칙 · 실행기를 가상 시계와 대본 작업자로 돌린다
class _World:
    """감시의 바깥 세상 — 가상 시계 · 큐 · 작업자 넷. 새 프로세스는 없다 (`tests/test_reil_c4_0a_fix.py` 150–219 의 방법).
    작업자마다 보내는 글과 끝나는 때 (sent) 는 모형의 `loop_v6.crew` 가 쓴 대본이고, cause 는 그 wave 에서 일어난 일이다 (표본의 값 · 걸린 시간 · 죽은 작업자 …)."""

    def __init__(self, J, t0, sent, cause):
        self.J, self.t0, self.cause, self.now, self.begun = J, t0, cause, t0, False
        self.ends, self.codes = {w: v[1] for w, v in sent.items()}, {w: v[2] for w, v in sent.items()}
        mail = [(m[0] + 0.00012, w, m) for w, (ms, *_) in sent.items() for m in ms]
        self.inbox = sorted(mail, key=lambda v: v[0])
        self.pipe, self.last = cause.get("pipe", math.inf), {w: i for i, (_, w, _) in enumerate(self.inbox)}
        self.at, self.stop, self.kill, self.shut, self.lost, self.up, self.asleep, self.n = 0, math.inf, {}, set(), set(), set(), cause.get("asleep", (math.inf, 0.0)), Counter()

    def clock(self):
        self.now += 0.0000031 if self.begun else 0.0                   # 실행기가 처음 부른 것이 그 wave 의 시작이다
        self.begun = True
        return self.now

    # ---- multiprocessing 의 자리
    def Queue(self):
        self.now += self.cause.get("setup", 0.0038)                    # 감시를 준비한 시간
        return self

    def Event(self):
        return SimpleNamespace(set=self._told_to_stop, is_set=lambda: self.stop < math.inf)

    def Array(self, kind, n, lock=False):
        return [0] * n

    def Process(self, target=None, args=(), daemon=None):
        return _Worker(self, args[0])

    def _told_to_stop(self):
        self.stop = self.now + 0.00002
        self._cut(range(4))

    def _cut(self, workers):
        """큐의 관은 통지 `pipe` 개를 담는다. 넘친 것은 보낸 작업자 쪽에 남아, 그 작업자가 죽거나 끝내지면 사라진다."""
        if self.pipe < math.inf:
            self.lost.update(i for i in range(self.at + self.pipe, len(self.inbox)) if self.inbox[i][1] in workers)

    def get(self, timeout=None):
        """큐에서 하나. 멈추라는 말을 들은 작업자는 새 작업 대신 끝을 알리고, 끝내진 뒤의 것은 오지 않는다."""
        if timeout == 0.05 and "deaf" in self.cause:
            self.n["deaf"] += 1
            if self.n["deaf"] > self.cause["deaf"][0]:                  # 죽은 작업자를 보고 큐를 비우다가 메모리가 모자라다
                self.at += self.cause["deaf"][1]
                raise MemoryError()
        while self.at < len(self.inbox):
            when, w, (put, kind, key, payload) = self.inbox[self.at]
            if w not in self.up or put > self.kill.get(w, math.inf) or w in self.shut or self.at in self.lost:
                self.at += 1
                continue
            if when > self.now + timeout:
                break
            self.at += 1
            self.now = max(self.now, when) + 0.000004
            if kind in ("start", "worker_deadline") and payload["t"] > self.stop:
                self.shut.add(w)
                kind, key, payload = "worker_end", w, {"t": payload["t"]}
            self._doze(timeout)
            return kind, int(key) if kind.startswith("worker_") else key, payload
        self.now += timeout
        self._doze(timeout)
        raise queue.Empty

    def _doze(self, timeout):
        """기계가 통째로 멎었던 시간."""
        if timeout == 1.0 and self.now - self.t0 >= self.asleep[0]:
            self.now, self.asleep = self.now + self.asleep[1], (math.inf, 0.0)

    def sample(self, which):
        """표본 하나 — 정해 둔 일이 없으면 모형이 쓰는 여느 때의 값 (걸리는 시간까지 같아야 대본을 쓸 때 모형으로 미리 본 때와 어긋나지 않는다)."""
        k, self.n[which] = self.n[which], self.n[which] + 1
        special, loop = self.cause.get(which), self.J.LOOP
        usual = (880000000 + 4096 * (97 * k % 4001), 0.00021 + 0.00012 * loop.wobble(1, k, 4), None) if which == "rss" else (loop.AS_IT_IS, 0.0006 + 0.0003 * loop.wobble(1, k, 5), None)
        value, took, error = (special(k, self.now - self.t0) if special else None) or usual
        self.now += took
        if error is not None:
            name, _, said = error.partition(": ")
            raise {"PermissionError": PermissionError, "OSError": OSError}[name](said)
        if which == "rss" or value is None:
            return value
        new, free = value if isinstance(value, (list, tuple)) else (value, 24982720512 - 28672 * k)
        return 159392 if new == loop.AS_IT_IS else new, free


class _Worker:
    def __init__(self, world, w):
        self.world, self.w, self.pid = world, w, None

    def start(self):
        self.pid = 4_000_000 + self.w
        self.world.up.add(self.w)                                      # 띄우지 않은 작업자의 글은 오지 않는다

    @property
    def exitcode(self):
        s, w = self.world, self.w
        if self.pid is None or s.ends[w] > s.now or not (s.codes[w] or s.last.get(w, -1) < s.at + s.pipe):
            return None                                                # 제 발로 끝나는 작업자는 큐에 넣은 것을 다 보낸 뒤에 끝난다
        if s.codes[w]:
            s._cut([w])
        return s.codes[w]

    def is_alive(self):
        return self.pid is not None and self.exitcode is None

    def terminate(self):
        s, w = self.world, self.w
        s.kill[w] = s.stop - 0.00002 + s.cause.get("grace", 0.0002) + 0.00005 * w
        if w not in s.cause.get("lingers", ()):
            s.ends[w], s.codes[w], s.last[w] = s.kill[w] + 0.004, -15, -1

    def join(self, timeout=None):
        self.world.now = max(self.world.now, min(self.world.ends[self.w], self.world.now + timeout))

    def kill(self):
        pass                                                           # 끝내지 못한 작업자 (`lingers`) 는 이것도 듣지 않는다


def _ran(J, tmp, happens, *, units=("J_V|A0|0", "J_V|A1|0"), done=None, left=25800.0, wall=None, partials=None, tweak=None, patch=None, remeasured=(159392, 24982720512)) -> dict:
    """wave 하나를 진짜 `RunnerA` · `mon.supervise` · `StopRule_A` 로 돌린다 → 판정기의 확인이 읽을 기록.
    happens(장면) = 그 wave 에서 일어난 일 · done = 작업자마다 끝낸 작업의 수 (그다음 작업은 끝나지 않는다) · partials = {작업: 평가 수} (구조 오류로 끝난다) · tweak(행) = 돌려준 행을 고침 ·
    patch(mp, 장면) = 실행기의 함수를 바꿔 끼움 · remeasured = 감시가 돌아온 뒤에 다시 잰 용량 (예외면 그것을 낸다)."""
    t0, tasks = 1000.0, J.plan(units, {}, J.MAT["npy"])[0]

    def row_of(x, t_start, t_end):
        row = dict(J.done(x, {}), t_start=t_start, t_end=t_end, wall=t_end - t_start, cpu=0.98 * (t_end - t_start))
        if tweak:
            tweak(row)
        return row
    busy = {w: [x["task_id"] for x in tasks if x["worker"] == w][n] for w, n in enumerate(done or ())}
    scene = J.Scene(0, tasks, t0, left, row_of, wall or J.pace, busy)
    cause = {**scene.base, **happens(scene)}
    if partials:
        by = {x["task_id"]: x for x in tasks}
        cause["until"] = {**cause.get("until", {}), **{tid: scene.at + 0.00002 * i for i, tid in enumerate(partials)}}
        cause["fails"] = {tid: functools.partial(J.failing, by[tid], {}, n, J.STOP_ERROR) for tid, n in partials.items()}
    world = _World(J, t0, J.LOOP.crew(tasks, t0, t0 + left, 1, row_of, cause), cause)

    def measured(roots, free_path):
        if isinstance(remeasured, Exception):
            raise remeasured
        return remeasured
    tmp.mkdir()
    with pytest.MonkeyPatch.context() as mp:
        import multiprocessing
        mp.setattr(multiprocessing, "get_context", lambda method=None: world)
        mp.setattr(mon, "rss_bytes", lambda pids: world.sample("rss"))
        mp.setattr(mon, "disk_sample", lambda roots, free_path: world.sample("disk"))
        if patch:
            patch(mp, scene)
        runner = c4a.RunnerA(d_meas=t0 + left, supervisor_path=tmp / "SUPERVISOR_A.jsonl", out_roots=(tmp,), free_path=tmp, maxfev=2000, clock=world.clock, disk_sample=measured)
        back = runner([dict(x) for x in tasks], {}, None)
        told = runner.record()
    (line,) = base._lines(tmp / "SUPERVISOR_A.jsonl")
    pa = {u: [r for r, x in zip(back["states"], tasks) if x["unit"] == u] for u in units}
    return json.loads(json.dumps(c4a._plain({
        "HEADER": {"limits_a": c4a.LIMITS_A, "times_s": c4a.TIMES_S, "n_workers": c4a.N_WORKERS}, "SUPERVISOR_A": [line], "STORE_A": {"phase_a": pa},
        "RULE_A": {"rules": told["rules"], "post_checks": told["post_checks"], "units": told["units"], "waves": told["wave_rules"]}, "OPERATION": {"waves": told["waves"]},
        "RESOURCES": {"limits_a": c4a.LIMITS_A, "waves": [{"wave": w["wave"], "resources": w.get("resources")} for w in told["waves"]]},
        "END_RECORD": {"handoff": {"units": []}, "deadlines": {"D_meas": t0 + left}}})))


def _looked(V, made, handed) -> tuple:
    """그 줄을 판정기의 확인 (9 의 모두 · 13 의 `loop_relation` 모두) 에 넣는다 → (답, 걸린 것)."""
    (ln,), pa, need = made["SUPERVISOR_A"], made["STORE_A"]["phase_a"], V.Need()
    rec = dict(made, END_RECORD=dict(made["END_RECORD"], handoff={"units": list(handed)}))
    try:
        V.line_copies(rec, need.at(9), [list(pa)])
        if ln["supervise_called"]:
            view = V.View(ln, made["RULE_A"]["waves"][0]["stop_rule"], [r for rs in pa.values() for r in rs])
            for name, _, _, holds in V.RELATIONS:
                need.at(13)("loop_relation", name, holds(view))
    except V.Bad as e:
        return "거부", (need.n, *e.args)
    return ("보류", tuple(dict.fromkeys(need.held))) if need.held else ("받음", ())


LOST_NOTICE = ((13, "loop_relation", "빠진 통지"),)
FULL_STOP = 4 * 2 ** 30 + 4096                                         # 메모리의 한도를 조금 넘은 것


def _late(value):
    """앞의 다섯 작업이 끝난 뒤부터 표본이 이 값이다."""
    return lambda key: lambda s: {key: lambda k, now: value if now >= s.at - s.t0 else None}


def _pile(stop_at=math.inf):
    """작업이 통지를 읽는 것보다 빨리 끝난다 — 한 바퀴에 0.03 s 가 들고, 관에 들지 못한 통지는 보낸 쪽에 남는다."""
    return lambda s: {"rss": lambda k, now: (880000000 if now < stop_at else FULL_STOP, 0.03, None), "pipe": 24}


def _inside_the_rule(error, again=False):
    """규칙이 unit 을 보는 자리에서 난 예외 — again = 그 까닭을 적다가 메모리가 한 번 더 모자란다."""
    def patch(mp, scene):
        real = c4a.StopRule_A._unit_tick

        def unit_tick(self, now, started, done):
            if now >= scene.at - scene.t0:
                if again:
                    self._errors = _Forgetful()
                raise error
            return real(self, now, started, done)
        mp.setattr(c4a.StopRule_A, "_unit_tick", unit_tick)
    return patch


def _judging_fails(mp, scene):
    """다섯째 완료의 비용 표본을 판정하다가 메모리가 모자라다."""
    real, seen = h.cost_sample_judgment, []

    def judged(row):
        seen.append(row)
        if len(seen) == 5:
            raise MemoryError()
        return real(row)
    mp.setattr(h, "cost_sample_judgment", judged)


def _typing_fails(mp, scene):
    """까닭에 넣을 첫 수를 글로 바꾸다가 메모리가 모자라다."""
    real, seen = c4a._n3, []

    def text(v):
        seen.append(v)
        return f"<{type(v).__name__}>" if len(seen) == 1 else real(v)
    mp.setattr(c4a, "_n3", text)


def _last_word_unread(s):
    """맨 먼저 일을 마친 작업자가 끝을 알리고 나가는 사이에 감시가 메모리 표본 하나에 0.53 s 를 썼다. 그 작업자가 끝난 것을 보고 큐를 비우는데 메모리가 모자라 한 글도 읽지 못했다
    (모형의 같은 이름의 장면을 이 wave 의 때에 맞춘 것)."""
    at = min(x["t"] for x in s.run({})[0]["worker_end"].values()) - s.t0
    return {"rss": lambda k, now: (880000000, 0.53, None) if at - 0.5 <= now <= at - 0.25 else None, "deaf": (0, 0)}


FIVE = (2, 1, 1, 1)                                                    # 다섯 작업을 끝내고 네 작업자가 다음 작업을 하던 때


def _stop_texts(J) -> dict:
    """쓴 쪽 → {이름: (받음이 아닌 것의 답, `_ran` 의 인자)}."""
    plain, one = (lambda s: {}), {"units": ("J_V|A0|0",)}
    return {
        "monitor": {
            "memory_over_the_limit": (None, dict(happens=J.memory, done=FIVE)),
            "disk_over_the_limit": (None, dict(happens=J.disk, done=FIVE)),
            "first_sample_late": (None, dict(happens=lambda s: {"rss": lambda k, now: (880000000, 5.4, None) if k == 0 else None}, done=FIVE)),
            "no_sample": (("거부", (9, "stop_text")), dict(happens=_late((None, 0.31, None))("rss"), done=FIVE)),
            "late_sample": (None, dict(happens=J.late_sample, done=FIVE)),
            "failed_memory_sample": (None, dict(happens=J.failed_sample, done=FIVE)),
            "failed_disk_sample": (None, dict(happens=J.failed_disk_sample, done=FIVE)),
            "memory_gap": (None, dict(happens=J.slow_disk, done=FIVE)),
            "deadline_at_the_top": (None, dict(happens=plain, done=FIVE, left=75.0)),
            "deadline_after_a_memory_sample": (None, dict(happens=J.deadline_during("rss", 0.8), done=FIVE, left=75.0)),
            "deadline_after_a_disk_sample": (None, dict(happens=J.deadline_during("disk", 5.0), done=FIVE, left=75.0)),
            "workers_saw_the_deadline": (None, dict(happens=J.all_see_the_deadline, done=FIVE, left=75.0)),
            "never_started": (None, dict(happens=J.never_ready, left=61.0082)),
            "died_by_a_signal": (None, dict(happens=lambda s: {"died": {1: (s.at, -11)}}, done=FIVE)),
            "ended_without_a_word": (("보류", LOST_NOTICE), dict(happens=J.lost(("worker_end", "2")))),
            "structural_error": (None, dict(happens=plain, done=FIVE, partials={5: 3})),
            "ended_without_a_stop": (None, dict(happens=plain)),
            "finished_during_the_stop": (None, dict(happens=J.one_finishes_after(J.memory), done=FIVE)),
            "start_notice_after_the_stop": (None, dict(happens=J.first_notice_late, done=(0, 1, 1, 1), **one)),
            "error_read_behind_piled_notices": (None, dict(happens=_pile(), done=(20, 20, 20, 20), partials={80: 3}, wall=J.hasty)),
            "notices_lost_at_the_stop": (None, dict(happens=_pile(2.5), wall=J.hasty)),
            "last_word_left_unread": (("보류", ((9, "stop_text", "다 읽지 못한 큐"),)), dict(happens=_last_word_unread, **one)),
        },
        "rule": {
            "cost": (None, dict(happens=J.slow_evaluations)),
            "sample_format": (None, dict(happens=plain, tweak=lambda r: r.update(wall=None) if r["run_id"] == 9 else None, **one)),
            "unit_in_progress": (None, dict(happens=plain, done=FIVE)),
            "unit_over_by_its_end": (None, dict(happens=J.just_over, **one)),
            "unit_seen_too_late": (None, dict(happens=J.whole_too_late, **one)),
            "error_inside": (None, dict(happens=plain, done=FIVE, patch=_inside_the_rule(ValueError("합성")))),
            "error_while_telling_the_error": (("보류", ((9, "rule_record", "tick 이 없는 부름"),)), dict(happens=plain, done=FIVE, patch=_inside_the_rule(MemoryError(), again=True))),
            "error_while_judging": (("보류", ((9, "rule_record", "판정 함수의 메모리 오류"),)), dict(happens=plain, patch=_judging_fails)),
            "error_while_typing_a_number": (("보류", ((9, "stop_text", "수 대신 적힌 이름"),)), dict(happens=plain, done=FIVE, patch=_typing_fails)),
        },
        "runner": {
            "left_a_process_behind": (None, dict(happens=J.leftover_process)),
            "could_not_measure_again": (None, dict(happens=plain, remeasured=OSError("합성"))),
            "too_large_when_measured_again": (None, dict(happens=plain, remeasured=(2 ** 30 + 1, 24982720512))),
            "wave_not_started": (None, dict(happens=plain, left=59.9371)),
        },
    }


@pytest.mark.parametrize("who", ["monitor", "rule", "runner"])
def test_t05_judge_reads_the_real_stop_texts(tmp_path, fixed, who):
    """지금 코드가 내는 감시 줄과 중지의 글을 판정기의 확인에 넣는다. 인계한 unit 이 없으면 적어 둔 여섯을 빼고 모두 받음이고, 그 줄의 첫 unit 이 인계되었으면 중지가 적힌 줄은 까닭이 무엇이든 보류다."""
    V = fixed(_judge_v4())
    J, wrong, reasons = _model(), [], []
    _set(V, J, J.PIN_SMALL)
    runs = _stop_texts(J)[who]
    for i, (name, (want, how)) in enumerate(runs.items()):
        made = _ran(J, tmp_path / str(i), **how)
        (ln,), first = made["SUPERVISOR_A"], next(iter(made["STORE_A"]["phase_a"]))
        stop = ln.get("global_stop")
        reasons.append((name, stop or ln["global_stop_returned"]))
        got, handed = _looked(V, made, []), _looked(V, made, [first])
        if want is None and got != ("받음", ()) or want is not None and (got[0], got[1][:len(want[1])] if want[0] == "거부" else got[1]) != want:
            wrong.append((name, want, got, stop))
        if got[0] != "거부" and ((9, "rule_record", "멈춘 wave 의 unit") in handed[1]) is not (stop is not None):
            wrong.append((name, "첫 unit 을 넘김", handed, stop))
    assert wrong == []
    assert [name for name, why in reasons if why is None] == (["ended_without_a_stop"] if who == "monitor" else [])
    assert len({re.sub("[0-9.]+", "0", why) for _, why in reasons if why}) >= {"monitor": 15, "rule": 7, "runner": 4}[who]      # 저마다 다른 까닭이다


def test_t05_judge_center_row_needs_the_options_item(fixed):
    """정확히 상자의 중앙에서 시작한 행 — 어느 반경에서도 옮겨지지 않으므로 시작점 확인은 옛 옵션을 알아채지 못한다. 옵션 확인이 거부한다."""
    V = fixed(_judge_v4())
    J = _model()
    _set(V, J, J.PIN_SMALL)
    task = dict(V.make_plan(V.UNITS_A, {}, J.MAT["npy"])[0][0], x0=list(CENTRE))
    boxes = V.region_boxes(_json(OLD_SEAL / "SOBOL_PHASE_A.json"))
    for radius, refused in (("0.1", None), ("1.0", (6, "row_options"))):
        want = base._start(CENTRE, *_box("A0"), float(radius))[0]
        row = {"state": "COMPLETED", "x0": list(CENTRE), "n_eval": 40, "termination": "converged", "warnings": [], "x_first": list(want["x_base"]), "x_first_note": None, **want,
               "options_received": dict(RECEIVED, initial_tr_radius=radius)}
        assert want["x_base"] == CENTRE and want["start_moved_any"] is False
        need = V.Need().at(6)
        assert V.start_fields(need, row, task, boxes, "", False) is True and need.held == []
        got = None
        try:
            V.row_options(need, row)
        except V.Bad as e:
            got = (need.n, e.args[0])
        assert got == refused and need.held == []


# ======================================================================== T6 — 옵션의 세대
def _seal_with(tmp, source, change=None) -> tuple:
    """봉인 폴더의 사본 → (폴더, MANIFEST 의 sha256). change(표) 로 옵션 표를 고치면 MANIFEST 도 다시 맞춘다."""
    dest = tmp / "seal"
    if source == V2:
        _new_seal(dest)
    else:
        shutil.copytree(OLD_SEAL, dest)
    if change is not None:
        table, man = _json(dest / "COBYQA_OPTIONS.json"), _json(dest / "MANIFEST.json")
        change(table)
        data = json.dumps(table, ensure_ascii=False).encode("utf-8")
        (dest / "COBYQA_OPTIONS.json").write_bytes(data)
        (dest / "MANIFEST.json").write_text(json.dumps(dict(man, **{"COBYQA_OPTIONS.json": _sha(data)})), encoding="utf-8")
    return dest, _sha((dest / "MANIFEST.json").read_bytes())


def _without_models(table):
    del table["implementation_files_sha256"]["scipy/_lib/cobyqa/models.py"]


FRONT = {                                                              # 이름 → (봉인, 고침, 넘기는 세대, 문제 글에 있어야 하는 이름 — 없으면 받아들임)
    "new_options_new_seal": (V2, None, V2, None),
    "old_options_old_seal": (V1, None, V1, None),
    "new_options_old_seal": (V1, None, V2, "initial_tr_radius"),
    "old_options_new_seal": (V2, None, V1, "initial_tr_radius"),
    "models_file_changed": (V2, None, V2, "models.py"),
    "impl_name_missing": (V2, _without_models, V2, "models.py"),
    "gen_omitted": (V2, None, None, "initial_tr_radius"),
    "unknown_gen": (V2, None, "cobyqa-opts-v9", "cobyqa-opts-v9"),
    "accepted_false": (V2, lambda t: t.update(accepted=False), V2, "accepted"),
}


@pytest.mark.parametrize("case", list(FRONT))
def test_t06_front_identity(tmp_path, monkeypatch, case):
    """앞단 식별 (`e3a.identity` → `c5.env_identity`) 이 옵션의 세대와 봉인을 맞춘다. 환경의 두 표 (lock · profile) 는 게이트가 보므로 봉인의 것을 그대로 준다."""
    assert (prof.OPTS_V1, prof.OPTS_V2) == (V1, V2)
    source, change, gen, named = FRONT[case]
    seal, sha = _seal_with(tmp_path, source, change)
    monkeypatch.setattr(prof, "lock_text", lambda: (seal / "REIL_C6.lock.txt").read_text(encoding="utf-8"))
    monkeypatch.setattr(prof, "profile", lambda: _json(seal / "PROFILE.json"))
    if case == "models_file_changed":                                  # 설치본의 다섯 파일 가운데 models.py 만 한 바이트 다르다
        real, site = Path(scipy.__file__).resolve().parent / "_lib" / "cobyqa", tmp_path / "site" / "scipy"
        shutil.copytree(real, site / "_lib" / "cobyqa", ignore=shutil.ignore_patterns("__pycache__"))
        with open(site / "_lib" / "cobyqa" / "models.py", "ab") as f:
            f.write(b"\n")
        monkeypatch.setattr(scipy, "__file__", str(site / "__init__.py"))
    asked, real_identity = [], c5.env_identity

    def spy(**kw):
        asked.append(kw)
        return real_identity(**kw)
    monkeypatch.setattr(c5, "env_identity", spy)
    got = e3a.identity(venv=sys.prefix, seal=seal, manifest_sha256=sha, **({} if gen is None else {"gen": gen}))
    if named is None:
        assert (got["ok"], got["problems"], got["options_generation"], got["full_c6_check"]) == (True, [], gen, "NOT_RUN")
        assert asked[0]["options"] == (NEW_OPTIONS if gen == V2 else OLD_OPTIONS) and sorted(asked[0]["impl"]) == (IMPL_V2 if gen == V2 else IMPL_V1)
    else:
        assert got["ok"] is False and got["problems"] and any(named in p for p in got["problems"]), got["problems"]
        assert len(asked) == (0 if case == "unknown_gen" else 1)        # 모르는 세대는 식별을 부르기 전에 거부한다


def test_t06_c5_identity_needs_explicit_options(tmp_path, monkeypatch):
    """옵션을 빠뜨리고 식별을 부를 수 없다 — 기본값이 옛 세대로 돌아가지 않게. C5 의 식별 명령은 제 옵션 (옛 세대) 을 적어 넘긴다."""
    assert inspect.signature(c5.env_identity).parameters["options"].default is inspect.Parameter.empty
    with pytest.raises(TypeError, match="options"):
        c5.env_identity(venv=sys.prefix, sealed=OLD_SEAL)
    asked = []

    def env_identity(**kw):
        asked.append(kw)
        return {"ok": True, "problems": [], "record": {}, "full_c6_check": "NOT_RUN"}
    monkeypatch.setattr(c5, "env_identity", env_identity)
    assert c5.cmd_identity(sys.prefix, tmp_path / "identity.json") == 0
    assert [kw.get("options") for kw in asked] == [OLD_OPTIONS]


BACK = {                                                               # 이름 → (봉인, 고침, 넘기는 옵션, 세대, 예외의 글에 있어야 하는 이름 — 없으면 받아들임)
    "match": (V2, None, NEW_OPTIONS, V2, None),
    "old_seal": (V1, None, NEW_OPTIONS, V2, "initial_tr_radius"),
    "impl_name_missing": (V2, _without_models, NEW_OPTIONS, V2, "models.py"),
    "unknown_gen": (V2, None, NEW_OPTIONS, "cobyqa-opts-v9", "cobyqa-opts-v9"),
    "accepted_false": (V2, lambda t: t.update(accepted=False), NEW_OPTIONS, V2, "accepted"),
    "all_documented_false": (V2, lambda t: t.update(all_documented=False), NEW_OPTIONS, V2, "all_documented"),
    "non_radius_option_differs": (V2, lambda t: t["options"]["maxfev"].update(planned="1999"), dict(NEW_OPTIONS, maxfev=1999), V2, "maxfev"),      # 봉인과는 같고 세대의 표와만 다르다
    "manifest_entry_differs": (V2, None, NEW_OPTIONS, V2, "MANIFEST"),
}


@pytest.mark.parametrize("case", list(BACK))
def test_t06_back_check(tmp_path, case):
    """실행기가 봉인 · 실제로 넘길 옵션 · 세대의 표를 견준다 (`options_meta_a`)."""
    check = c4a.options_meta_a
    source, change, options, gen, named = BACK[case]
    seal, sha = _seal_with(tmp_path, source, change)
    if case == "manifest_entry_differs":                               # 표의 바이트만 다르다 (읽은 내용은 같다)
        with open(seal / "COBYQA_OPTIONS.json", "ab") as f:
            f.write(b"\n")
    if named is None:
        assert check(seal, options, gen) == {"generation": V2, "sealed_sha256": NEW_OPTIONS_SHA, "seal_manifest_sha256": NEW_SEAL_MANIFEST, "passed": RECEIVED}
        assert sha == NEW_SEAL_MANIFEST
        return
    with pytest.raises(c4a.C4AStop) as why:
        check(seal, options, gen)
    assert named in str(why.value)


def test_t06_prepare_a_passes_the_generation(tmp_path, monkeypatch):
    """`prepare_a` 가 앞단 식별에 새 세대를 넘긴다 — 빠뜨리면 새 봉인이 거부된다. 앞 단계는 가짜이고 식별에서 멈춘다."""
    asked, request = [], tmp_path / "request.md"
    request.write_text("# 합성\n", encoding="utf-8")
    monkeypatch.setattr(c4a, "_input_files", lambda **kw: {})
    monkeypatch.setattr(c4a, "_binding_table", lambda files, expected: ({}, []))
    monkeypatch.setattr(c4a, "check_approval_a", lambda **kw: {})
    monkeypatch.setattr(c4a, "load_sources_a", lambda *a, **kw: {})

    def identity(**kw):
        asked.append(kw)
        return {"ok": False, "problems": ["여기서 그친다"]}
    monkeypatch.setattr(e3a, "identity", identity)
    with pytest.raises(c4a.C4AStop, match="여기서 그친다"):
        c4a.prepare_a(venv="/v", seal=tmp_path / "seal", seal_manifest_sha256=c4a.SEAL_MANIFEST_SHA256, arrays=ARRAYS, xlsx=tmp_path / "LFP_Data.xlsx", util_path=tmp_path / "util_LFP.py",
                      sources=tmp_path / "SOURCES_A.json", sources_sha256="0" * 64, execution_request=request, execution_request_sha256=_sha(request.read_bytes()), approval_section="§0",
                      work=tmp_path / "work", evidence=tmp_path / "ev", out=tmp_path / "ev" / "run", t_a0=0.0, clock=lambda: 0.0)
    assert [kw.get("gen") for kw in asked] == [V2]
    assert asked[0]["venv"] == "/v" and asked[0]["seal"] == tmp_path / "seal" and asked[0]["manifest_sha256"] == c4a.SEAL_MANIFEST_SHA256


def test_t06_prepare_a_writes_what_the_judge_expects(shelf_root, fixed):
    """진짜 `prepare_a` 가 꾸린 HEADER · IDENTITY 를 판정기가 받는다 — 옵션을 읽고 HEADER 를 꾸리는 줄은 진짜로 돌고, 앞 단계는 바탕 폴더에 적힌 값을 돌려주는 가짜다."""
    V = fixed(_judge_v4())
    shelf = _shelf(shelf_root, V, "complete")
    docs, J = shelf.read(), shelf.J
    head, start = docs["HEADER"], docs["IDENTITY"]["start"]
    binding, seen, shown = head["approval"]["binding"], head["consumed"], {}

    def table(files, expected):
        return {n: copy.deepcopy(start[n]) for n in files}, []

    def loaded(util, xlsx):
        shown["models"], shown["halfcell"] = {int(r): {"row": r, "dVdQ_exp_interp": np.full(8, 0.2)} for r in seen["models"]}, ["halfcell"]
        return {**shown, **{k: head["p0_binding"][k] for k in ("rows", "references", "PE", "NE")}}
    argv = head["argv"]
    arg = dict(zip(argv[2::2], argv[3::2]))
    t_a0, ready = head["deadlines"]["t_a0"], head["prepare_elapsed_s"]
    names = [n for n in start if not n.startswith("scripts/")]
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(c4a, "LEDGER", V.LEDGER)
        mp.setattr(c4a, "_input_files", lambda **kw: {n: Path(start[n]["path"]) for n in names})
        mp.setattr(c4a, "_binding_table", table)
        mp.setattr(c4a, "check_approval_a", lambda **kw: copy.deepcopy(head["approval"]))
        mp.setattr(c4a, "load_sources_a", lambda *a, **kw: copy.deepcopy(head["sources"]["files"]))
        mp.setattr(c4a, "input_binding_a", lambda files, expected: table(files, expected)[0])
        mp.setattr(c4a, "check_arrays_a", lambda *a, **kw: copy.deepcopy(head["arrays"]))
        mp.setattr(e3a, "identity", lambda **kw: copy.deepcopy(head["identity"]))
        mp.setattr(c5, "load_util", lambda *a: (object(), head["util_file"]))
        mp.setattr(c4a, "_load_inputs_a", loaded)
        mp.setattr(c4a, "_binding_problems_a", lambda *a: [])
        mp.setattr(c5, "model_digest", lambda m: seen["halfcell"] if m is shown["halfcell"] else seen["models"][m["row"]])
        mp.setattr(c4a, "_utc", lambda: head["start_utc"])
        mp.setattr(sys, "argv", list(argv))
        mp.chdir(shelf.bms)
        for k, v in head["blas_env"].items():
            mp.setenv(k, v)
        shutil.rmtree(shelf.ev / "run")
        prep = c4a.prepare_a(venv=arg["--venv"], seal=arg["--seal"], seal_manifest_sha256=arg["--seal-manifest-sha256"], arrays=arg["--arrays"], xlsx=arg["--xlsx"], util_path=arg["--util"],
                             sources=arg["--sources"], sources_sha256=arg["--sources-sha256"], execution_request=arg["--execution-request"],
                             execution_request_sha256=arg["--execution-request-sha256"], approval_section=arg["--approval-section"], work=arg["--work"], evidence=arg["--evidence"], out=arg["--out"],
                             t_a0=t_a0, clock=lambda: t_a0 + ready)
    assert binding["paths"]["evidence"] == str(shelf.ev) and prep["header"]["options"]["generation"] == V2
    again, sealed, options = prep["options_now"], shelf.bms / "reil_c6_opts2_20261223" / "COBYQA_OPTIONS.json", prep["ctx"]["options"]
    kept = sealed.read_bytes()
    assert again() == prep["options_meta"] == {"generation": V2, "sealed_sha256": NEW_OPTIONS_SHA, "seal_manifest_sha256": NEW_SEAL_MANIFEST, "passed": RECEIVED}
    sealed.write_bytes(kept + b" ")                                    # 끝의 확인은 봉인 파일과 실제로 넘긴 옵션을 정말로 다시 읽는다 — 시작 값을 그대로 돌려주지 않는다
    with pytest.raises(c4a.C4AStop, match="MANIFEST"):
        again()
    sealed.write_bytes(kept)
    options["maxfev"] = 1999
    with pytest.raises(c4a.C4AStop, match="maxfev"):
        again()
    options["maxfev"] = 2000
    assert again() == prep["options_meta"]
    rec, heard = _normal(J, "complete")
    rec = {k: shelf._moved(v) for k, v in rec.items() if k != "mat"}
    units = list(V.UNITS_A)

    def change(mp, given):                                             # 준비는 진짜 것으로, 감시와 시계는 바탕의 것으로 — unit 표만 줄인 표다
        given.update({k: prep[k] for k in ("header", "pre", "id_start", "options_meta", "options_now")}, units=units)
        given["ctx"]["options"] = prep["ctx"]["options"]
        mp.setattr(c4a, "_binding_table", table)
        given["rehash"] = prep["rehash"]
    res = _replay(J, rec, heard, shelf.ev / "run", live=True, change=change)
    meta = docs["META"]
    shelf._told(_summary(res), meta)
    got = shelf.judged()
    assert got["answers"] == dict.fromkeys(NEW_ITEMS, "받음"), {i: got["seen"][i] for i in NEW_ITEMS}
    assert [i for i, ok in got["ok"].items() if not ok] == [] and got["handoff"] == sorted(FOLDERS["complete"][1])
    made = _json(shelf.ev / "run" / "HEADER.json")
    assert made["implementation_basis"]["opts_path"] == REQUEST_V6 and made["options"] == {"generation": V2, "sealed_sha256": NEW_OPTIONS_SHA, "seal_manifest_sha256": NEW_SEAL_MANIFEST,
                                                                                         "passed": RECEIVED, "maxfev": 2000}


@pytest.mark.parametrize("entry", ["phase_a", "phase_b"])
def test_t06_dry_entries_pass_the_generation(tmp_path, monkeypatch, entry):
    """두 건조 진입점이 식별에 새 옵션 여덟과 구현 파일 이름 다섯을 넘기고, 옛 봉인의 `check` 인정을 옮기지 않는다. 식별에서 멈추므로 그 뒤 (util 사본 읽기) 로는 가지 않는다."""
    seal, sha = _seal_with(tmp_path, V2)
    asked, answers, real = [], [], e3a.identity

    def env_identity(**kw):
        asked.append(kw)
        return {"ok": False, "problems": ["여기서 그친다"], "record": {}, "full_c6_check": "NOT_RUN"}

    def identity(**kw):
        answers.append(real(**kw))
        return answers[-1]
    monkeypatch.setattr(e3a, "identity", identity)
    run = {"phase_a": h.dryrun, "phase_b": hb.dryrun_b}[entry]
    with pytest.raises(h.HStop, match="여기서 그친다"):
        run(tmp_path / "out", venv="/v", seal=seal, manifest_sha256=sha, arrays_dir=ARRAYS, h_arrays_dir=tmp_path / "h", h_manifest_sha256="0" * 64, util_copy=tmp_path / "util.txt",
            p0_result=tmp_path / "P0.json", env_identity=env_identity)
    assert [kw.get("options") for kw in asked] == [NEW_OPTIONS] and sorted(asked[0]["impl"]) == IMPL_V2
    assert [a["full_c6_check"] for a in answers] == ["NOT_RUN"] and not (tmp_path / "out").exists()


@pytest.mark.parametrize("gen, options, names", [(V1, OLD_OPTIONS, IMPL_V1), (V2, NEW_OPTIONS, IMPL_V2)], ids=["v1", "v2"])
def test_t06_the_synthetic_call_uses_the_generation(tmp_path, monkeypatch, gen, options, names):
    """봉인을 만들 때의 합성 호출에도 그 세대의 옵션을 넘긴다 — 봉인 파일에는 적히지 않아 바이트로는 드러나지 않는다. 모르는 세대는 셋 모두 거부한다."""
    got = []

    def fake(fun, x0, **kw):
        got.append(kw)
        return _returned([0.3] * 4)
    _minimize(monkeypatch, fake)
    made = prof.cobyqa_options(gen)
    assert [(kw["options"], kw["method"]) for kw in got] == [(options, "COBYQA")] and {k: type(v) for k, v in got[0]["options"].items()} == {k: type(v) for k, v in options.items()}
    assert {k: v["planned"] for k, v in made["options"].items()} == {k: repr(v) for k, v in options.items()} and made["accepted"] is True
    assert sorted(Path(k).name for k in made["implementation_files_sha256"]) == names
    for name, cheap in (("lock_text", lambda: "lock\n"), ("profile", lambda: {}), ("sobol", lambda out: {})):
        monkeypatch.setattr(prof, name, cheap)
    for call in (prof.cobyqa_options, functools.partial(prof.emit, tmp_path / "seal"), functools.partial(prof.check, OLD_SEAL)):
        with pytest.raises(ValueError, match="cobyqa-opts-v9"):
            call("cobyqa-opts-v9")
    assert len(got) == 1 and not (tmp_path / "seal" / "MANIFEST.json").exists()


def test_t06_dry_options_are_fixed():
    """건조 전용 옵션 여덟 — 새 반경이고 두 상한만 작다."""
    assert h.DRY_OPTIONS == dict(NEW_OPTIONS, maxfev=50, maxiter=100)
    assert h.OPTIONS == NEW_OPTIONS and h.OPTIONS_GEN == V2


def test_t06_minimize_receives_the_recorded_options(monkeypatch, lab):
    """최적화기가 정말로 받은 옵션 = 새 세대 = 행에 적힌 것."""
    got = []

    def fake(fun, x0, **kw):
        got.append(kw["options"])
        fun(np.asarray(x0, dtype=float))
        return _returned(x0)
    _minimize(monkeypatch, fake)
    row = h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx)
    assert got == [NEW_OPTIONS] and row["options_received"] == RECEIVED
    assert {k: type(v) for k, v in got[0].items()} == {k: type(v) for k, v in NEW_OPTIONS.items()}


def _table(fn):
    """봉인의 옵션 표에서 칸 하나를 고치고, 두 sha256 을 기록에 적힌 자리와 판정기의 고정값까지 모두 맞춘다 — 바이트가 아니라 칸의 확인이 걸리게."""
    def change(shelf):
        seal, V = shelf.bms / "reil_c6_opts2_20261223", shelf.V
        table, man = _json(seal / "COBYQA_OPTIONS.json"), _json(seal / "MANIFEST.json")
        fn(table)
        data = json.dumps(table, ensure_ascii=False).encode("utf-8")
        (seal / "COBYQA_OPTIONS.json").write_bytes(data)
        listed = json.dumps(dict(man, **{"COBYQA_OPTIONS.json": _sha(data)})).encode("utf-8")
        (seal / "MANIFEST.json").write_bytes(listed)
        docs = {n: json.loads(json.dumps(d, ensure_ascii=False).replace(NEW_OPTIONS_SHA, _sha(data)).replace(NEW_SEAL_MANIFEST, _sha(listed))) for n, d in shelf.read().items()}
        shelf.write(docs)
        V.SEAL_MANIFEST_SHA256, V.SEAL_OPTIONS_SHA256 = _sha(listed), _sha(data)
    return change


def _passed(name, **new):
    return lambda docs: docs[name]["options"]["passed"].update(new)


def _one_value_everywhere(docs):
    for name in ("HEADER", "STORE_A", "END_RECORD"):
        _passed(name, final_tr_radius="1e-05")(docs)
    for r in [r for rs in docs["STORE_A"]["phase_a"].values() for r in rs] + docs["ROWS_A"]["rows"]:
        r["options_received"]["final_tr_radius"] = "1e-05"


OLD_RADIUS = {"initial_tr_radius": "1.0"}
OPTION_CASES = {                                                       # 이름 → (바탕, 걸리는 번호와 확인, 바꾸는 법)
    "seal_manifest": ("complete", (1, "seal_manifest"), ("재료", _another_byte("reil_c6_opts2_20261223", "MANIFEST.json"))),
    "options_file": ("complete", (1, "options_file"), ("재료", _another_byte("reil_c6_opts2_20261223", "COBYQA_OPTIONS.json"))),
    "planned_value": ("complete", (2, "planned"), ("재료", _table(lambda t: t["options"]["final_tr_radius"].update(planned="1e-05")))),
    "documented_false": ("complete", (2, "documented"), ("재료", _table(lambda t: t["options"]["scale"].update(documented=False)))),
    "accepted_false": ("complete", (2, "accepted"), ("재료", _table(lambda t: t.update(accepted=False)))),
    "implementation_names": ("complete", (2, "implementation"), ("재료", _table(_without_models))),
    "header_options": ("complete", (3, "meta"), ("기록", _passed("HEADER", **OLD_RADIUS))),
    "store_options": ("complete", (3, "meta"), ("기록", _passed("STORE_A", **OLD_RADIUS))),
    "end_options": ("complete", (3, "meta"), ("기록", _passed("END_RECORD", **OLD_RADIUS))),
    "one_value_everywhere": ("complete", (3, "meta"), ("기록", _one_value_everywhere)),
    "header_generation": ("complete", (4, "identity"), ("기록", lambda docs: docs["HEADER"]["identity"].update(options_generation=V1))),
    "store_schema_v1": ("complete", (5, "schema"), ("기록", lambda docs: docs["STORE_A"].update(schema="reil-c4a-store-a-v1"))),
    "end_schema_v1": ("complete", (5, "schema"), ("기록", lambda docs: docs["END_RECORD"].update(schema="reil-c4a-end-record-v1"))),
    "one_row": ("complete", (6, "row_options"), ("기록", _rows(lambda r: {"options_received": dict(r["options_received"], **OLD_RADIUS)}))),
    "one_partial": ("stopped", (6, "partial_options"), ("기록", _partials(lambda q: {"options_received": dict(q["options_received"], **OLD_RADIUS)}))),
}


@pytest.mark.parametrize("name", list(OPTION_CASES))
def test_t06_judge_options_binding_refuses(shelf_root, fixed, name):
    """옵션 쪽을 바꾼 폴더 15 — `options_binding` 만 거부다 (봉인의 MANIFEST 가 다르면 두 항목 모두)."""
    V = fixed(_judge_v4())
    base_name, want, how = OPTION_CASES[name]
    got = _changed(shelf_root, V, name, base_name, how).judged()
    if name != "seal_manifest":
        _only(got, "phase_a.options_binding", want)
        return
    assert [i for i, ok in got["ok"].items() if not ok] == list(NEW_ITEMS)
    assert [[got["seen"][i][k] for k in ("answer", "failed_rule", "failed_check")] for i in NEW_ITEMS] == [["거부", *want]] * 2
    assert got["execution_validity"] is False and got["handoff"] == []


# ======================================================================== T7 – T8 — 첫 호출의 오류 · 다루지 않는 입력 · 경계
def test_t07_first_call_error_keeps_x_first(monkeypatch, lab):
    """첫 평가에서 util 이 오류를 낸 행 (평가 수 1) 에도 첫 인자가 남는다 (실제 COBYQA 1)."""
    lab.mod.MODE["kind"], seen, x0 = "fail", _heard(monkeypatch), [0.62, 0.8, 0.3, 0.1]
    row = h.run_phase_a(_task(x0), lab.ctx)
    first = row["x_first"]
    assert len(seen) == 1 and _same(first, seen[0]) and _same(row["x_base"], seen[0]) and row["x_first_note"] is None
    assert (row["n_eval"], row["termination"], row["state"], row["error"]["origin"], row["start_moved"]) == (1, "solver_error", "COMPLETED", "util", [True, False, False, False])


def test_t07_no_call_is_recorded_as_unobserved(monkeypatch, lab):
    """`fun` 을 한 번도 부르지 않고 최적화기 쪽 오류로 끝난 행 — 첫 인자는 null 이고 까닭이 적힌다."""
    _minimize(monkeypatch, _scipy_fault())
    row = h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx)
    first, note = row["x_first"], row["x_first_note"]
    assert (first, note, row["n_eval"], row["termination"], row["error"]["origin"]) == (None, NOT_CALLED, 0, "solver_error", "optimizer")
    assert {k: row[k] for k in SEVEN[2:]} == base._start([0.9, 0.8, 0.3, 0.1], *_box("A0"), 0.1)[0]


def test_t07_a_structural_error_before_any_call(monkeypatch, lab):
    """`fun` 앞에서 우리 쪽 오류로 전체를 멈춘 부분 기록 — 예측 다섯 칸이 있고 첫 인자는 null 과 까닭이다."""
    def ours(fun, x0, **kw):
        raise RuntimeError("합성 — 우리 코드")
    _minimize(monkeypatch, ours)
    part = _stopped(lambda: h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx)).partial
    first = part["x_first"]
    assert (first, part["x_first_note"], part["n_eval"], part["stop_error"]["origin"]) == (None, NOT_CALLED, 0, "ours")
    assert {k: part[k] for k in SEVEN[2:]} == base._start([0.9, 0.8, 0.3, 0.1], *_box("A0"), 0.1)[0] and part["options_received"] == RECEIVED


def test_t07_structural_partial_keeps_x_first(monkeypatch, lab):
    """첫 평가에서 우리 코드의 오류로 멈춘 부분 기록 (실제 COBYQA 1) — util 이 아무것도 돌려주지 않아 우리 쪽의 읽는 줄이 떨어진다."""
    lab.mod.MODE["kind"], seen = "none", _heard(monkeypatch)
    part = _stopped(lambda: h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx)).partial
    first = part["x_first"]
    assert len(seen) == 1 and _same(first, seen[0]) and _same(part["x_base"], seen[0]) and part["x_first_note"] is None
    assert (part["n_eval"], part["stop_error"]["type"], part["stop_error"]["origin"]) == (1, "TypeError", "ours")


def test_t07_a_partly_fixed_box(monkeypatch, lab):
    """한 좌표의 폭이 0 인 상자 (실제 COBYQA 1) — 최적화기가 그 좌표를 빼고 풀어도 첫 인자가 예측과 같다."""
    lo, hi = (list(v) for v in _box("A2"))
    lo[2] = hi[2] = 0.3
    x0 = [0.62, 0.8, 0.31, 1.49]
    lab.mod.MODE["kind"], seen = "fail", _heard(monkeypatch)
    row = h.run_local(_task(x0, "A2"), lab.ctx, lambda task, ctx: dict(h.phase_a_problem(task, ctx), lo=lo, hi=hi))
    first = row["x_first"]
    want = base._start(x0, lo, hi, 0.1)[0]
    assert len(seen) == 1 and _same(first, seen[0]) and _same(row["x_base"], seen[0]) and first[2] == 0.3
    assert row["start_fixed"] == [2] and {k: row[k] for k in want} == want and row["start_projected"] == [2] and row["start_moved"] == [False, False, False, True]


@pytest.mark.parametrize("over", [
    {"lo": [0.5, 0.5], "hi": [0.5, 0.5]}, {"scale": False}, {"radius": 0.0}, {"x0": [0.5, math.nan]}, {"x0": [0.5]}, {"lo": [0.0, 1.0], "hi": [1.0, 0.0]}],
    ids=["all_fixed", "scale_false", "radius_zero", "nonfinite", "dimension", "reversed_bounds"])
def test_t07_unsupported_inputs_are_refused(over):
    """다루지 않는 입력은 값을 바꿔 계속하지 않고 거부한다."""
    predict = h.predict_start
    given = {"x0": [0.5, 0.5], "lo": [0.0, 0.0], "hi": [1.0, 1.0], "radius": 0.1, "scale": True, **over}
    with pytest.raises(ValueError):
        predict(given["x0"], given["lo"], given["hi"], radius=given["radius"], scale=given["scale"])


def test_t07_an_unsupported_input_stops_with_a_partial(monkeypatch, lab):
    """그런 입력을 받은 지역 실행은 최적화기를 부르지 않고 전체를 멈춘다. 준 시작점과 받은 옵션은 부분 기록에 남는다."""
    called = []

    def fake(fun, x0, **kw):
        called.append(kw)
        return _returned(x0)
    _minimize(monkeypatch, fake)
    lab.ctx["options"]["scale"] = False
    stop = _stopped(lambda: h.run_phase_a(_task([0.9, 0.8, 0.3, 0.1]), lab.ctx))
    assert called == []
    assert stop.info["type"] == "ValueError" and stop.info["origin"] == "ours" and stop.info["kind"] == "structural"
    assert stop.partial["x0"] == [0.9, 0.8, 0.3, 0.1] and stop.partial["options_received"] == dict(RECEIVED, scale="False") and "x_base" not in stop.partial


def test_t08_exact_bounds_and_round_trips_are_not_moves():
    """정확한 경계점 16 은 모두 옮김이 아니다 (AD3). 정규화 값이 바뀌는 넷과 되돌린 값이 달라지는 넷은 서로 다른 집합이고, 간격 제약을 어긴 시작점을 고치지 않는다."""
    predict, normalised, returned = h.predict_start, set(), set()
    for box, (region, *_) in BOXES.items():
        lo, hi = _box(region)
        for j in range(4):
            for side, v in (("lo", lo[j]), ("hi", hi[j])):
                x0 = [0.5 * (a + b) for a, b in zip(lo, hi)]
                x0[j] = v
                got, (want, (z0, z, _)) = predict(x0, lo, hi, radius=0.1, scale=True), base._start(x0, lo, hi, 0.1)
                assert got == want and got["start_moved"] == [False] * 4 and got["start_moved_any"] is False and got["start_projected"] == []
                normalised |= {(box, j, side)} if z0[j] != z[j] else set()
                returned |= {(box, j, side)} if got["x_base"][j] != v else set()
    assert normalised == {("A0_their_box", 0, "lo"), ("A0_their_box", 0, "hi"), ("A1_A2_wide_box", 0, "lo"), ("A1_A2_wide_box", 1, "lo")}
    assert returned == {("A0_their_box", 0, "lo"), ("A0_their_box", 2, "lo"), ("A1_A2_wide_box", 0, "lo"), ("A1_A2_wide_box", 1, "lo")}
    broken = [0.9, 0.8, 0.2, 0.6]                                      # d_P 가 d_N 보다 작다 — 최적화기는 선형 제약을 시작점에서 맞추지 않는다
    assert predict(broken, *_box("A0"), radius=0.1, scale=True)["x_base"] == base._start(broken, *_box("A0"), 0.1)[0]["x_base"]
    assert predict(broken, *_box("A0"), radius=0.1, scale=True)["x_base"][2] < 0.3
    near = predict([0.6000000000000001, 0.8, 0.3, 5e-324], *_box("A0"), radius=0.1, scale=True)      # 경계 바로 옆의 값에는 AD3 을 쓰지 않는다
    assert near["start_moved"] == [True, False, False, False] and near["x_base"][0] == 0.6000000000000001 and near["x_base"][3] == 0.0


# ======================================================================== F1 – F8 — 고정한 바이트 · 이름 목록 · 옛것 보존 · 전체 크기
def test_f1_the_candidate_seal_is_the_registered_one():
    """저장소의 후보 봉인 폴더 — 파일 열하나, 등록한 바이트 둘, 나머지 아홉은 옛 봉인과 같다. 이 폴더에 기대는 시험은 이것 하나다."""
    names, old = sorted(os.listdir(NEW_SEAL)), _json(OLD_SEAL / "MANIFEST.json")
    got = {n: (NEW_SEAL / n).read_bytes() for n in names}
    assert names == sorted([*old, "MANIFEST.json"]) and len(names) == 11
    assert (_sha(got["COBYQA_OPTIONS.json"]), len(got["COBYQA_OPTIONS.json"])) == (NEW_OPTIONS_SHA, 2924)
    assert (_sha(got["MANIFEST.json"]), len(got["MANIFEST.json"])) == (NEW_SEAL_MANIFEST, 954)
    assert all(got[n] == (OLD_SEAL / n).read_bytes() for n in names if n not in ("COBYQA_OPTIONS.json", "MANIFEST.json"))
    assert json.loads(got["MANIFEST.json"]) == {n: _sha(got[n]) for n in names if n != "MANIFEST.json"}


def test_f2_pinned_constants_match_the_committed_files():
    """실행기 · launcher · 판정기에 적힌 봉인과, 소스 목록 밖에서 실행되는 두 파일의 크기와 sha256 — 서로 같고 지금의 파일과도 같다."""
    assert (c4a.SEAL, c4a.SEAL_MANIFEST_SHA256) == (NEW_SEAL, NEW_SEAL_MANIFEST)
    V = _judge_v4()
    assert (L.SEAL, L.SEAL_MANIFEST_SHA256) == (NEW_SEAL, NEW_SEAL_MANIFEST)
    assert (V.SEAL, V.SEAL_MANIFEST_SHA256, V.SEAL_OPTIONS_SHA256, V.ARRAYS, V.ARRAYS_MANIFEST_SHA256) == (NEW_SEAL, NEW_SEAL_MANIFEST, NEW_OPTIONS_SHA, ARRAYS, ARRAYS_MANIFEST)
    now = {rel: (BMS.parent / rel).read_bytes() for rel in ("bms-balancing/scripts/reil_c6_profile.py", "degradation-degeneracy/tools/env_profile.py")}
    assert L.EXTRA_EXECUTED == V.EXTRA == {rel: {"bytes": len(b), "sha256": _sha(b)} for rel, b in now.items()}


def test_f2_frame_lists_agree():
    """launcher · 외곽 v4 · 판정기 v4 의 파일 이름 목록과, 증거 폴더에 두는 사본의 목록이 서로 같다. v3 는 끝 기록기 하나뿐이다."""
    V = _judge_v4()
    outer = _draft(OUTER_V4, "opts2_outer_v4")
    names = ("scripts/reil_c4a_launch.py", "docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt", "docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt",
             "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt")
    assert tuple(L.FRAME_RELPATHS) == tuple(outer.FRAME_RELPATHS) == tuple(V.FRAME_RELPATHS) == names
    assert outer.FRAME_COPIES == V.FRAME_COPIES == dict(zip(("00_outer.py", "00_judge.py", "00_end_writer.py"), names[1:]))
    assert all((BMS / n).is_file() for n in names) and [n for n in names if "_v3_" in n] == [names[3]]


def test_f3_outer_v4_is_outer_v3_except_for_names():
    """외곽 v4 는 머리 글과 이름 상수 둘을 빼면 v3 와 같은 코드다."""
    def rest(path):
        with open(path, "rb") as f:
            tree = ast.parse(f.read())
        assert ast.get_docstring(tree) is not None
        body = [n for n in tree.body[1:] if not (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in ("FRAME_RELPATHS", "FRAME_COPIES"))]
        assert len(body) == len(tree.body) - 3
        return ast.dump(ast.Module(body, []))
    assert rest(OUTER_V4) == rest(BMS / "docs" / "REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt")


def test_f4_judge_v4_keeps_the_old_items(tmp_path):
    """E 단계의 판정이 v3 와 같고, phase_a 의 옛 항목이 그대로 있으며, 근거 파일이 없으면 새 둘도 거짓이다."""
    V, V3 = _judge_v4(), base._draft("judge_v3")
    ev, empty = tmp_path / "reil_c4e1_20990101", tmp_path / "reil_c4a_20990101"
    base._e_fixture(ev)
    for step in base.E_STEPS:
        assert V.judge(ev, step, "§99") == V3.judge(ev, step, "§99")
    assert tuple(V.PHASE_A_ITEMS) == (*V3.PHASE_A_ITEMS, *NEW_ITEMS) and set(OLD_ITEMS) == {"phase_a.frame", *V3.PHASE_A_ITEMS} and len(V.PHASE_A_ITEMS) == 16
    empty.mkdir()
    old, new = V3.judge(empty, "phase_a", "§99"), V.judge(empty, "phase_a", "§99")
    assert [i for i in new["items"] if i["id"] not in NEW_ITEMS] == old["items"]
    assert new["answers"] == dict.fromkeys(NEW_ITEMS, "거부") and new["held"] == [] and new["execution_validity"] is False and new["handoff"] == []
    tree = ast.walk(ast.parse(JUDGE_V4.read_text(encoding="utf-8")))    # 증거 폴더에서 홀로 도는 파일이다 — 표준 라이브러리만 쓰고 실행기의 함수를 가져다 쓰지 않는다
    used = {name.partition(".")[0] for n in tree if isinstance(n, (ast.Import, ast.ImportFrom)) for name in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or "."])}
    assert used and used <= sys.stdlib_module_names, sorted(used - sys.stdlib_module_names)


def test_f5_the_old_generation_is_kept():
    """옛 세대의 옵션 · 봉인을 만드는 기본 길 · C4-E 가 쓰는 식별은 그대로다."""
    old = prof.OPTS_V1
    assert old == V1 and prof.GENERATIONS[old]["options"] == prof.COBYQA_OPTIONS == c5.OPTIONS == OLD_OPTIONS and sorted(prof.GENERATIONS[old]["impl"]) == IMPL_V1
    assert {k: type(v) for k, v in prof.COBYQA_OPTIONS.items()} == {k: type(v) for k, v in OLD_OPTIONS.items()} and sorted(prof.GENERATIONS) == [V1, V2]
    assert [inspect.signature(f).parameters["gen"].default for f in (prof.cobyqa_options, prof.emit, prof.check)] == [V1] * 3
    asked = []

    def env_identity(**kw):
        asked.append(kw)
        return {"ok": True, "problems": [], "record": {}, "full_c6_check": "NOT_RUN"}
    got = e3a.identity(venv="/v", seal=OLD_SEAL, manifest_sha256=OLD_SEAL_MANIFEST, env_identity=env_identity)
    assert [kw["options"] for kw in asked] == [OLD_OPTIONS] and asked[0].get("impl") is None
    assert got["ok"] is True and got["full_c6_check"].startswith("CREDITED") and "options_generation" not in got


def test_f6_implementation_requests_are_not_execution_requests(tmp_path, monkeypatch):
    """launcher 의 사전 점검 — 두 구현 요청서를 실행 요청서 자리에 주면 저마다 그 경로의 문제 하나만 남는다. 승인의 대조는 문제 없음으로, 환경 탐침은 가짜로 바꿔 두었다 (자식 실행 0)."""
    known = {L.IMPL_REQUEST_OPTS: REQUEST_V6, L.IMPL_REQUEST: "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"}
    assert all(a == b for a, b in known.items()) and len(known) == 2
    t = base._tree_a(tmp_path)
    monkeypatch.setattr(L, "approval_problems", lambda **kw: ({}, []))
    env, _ = L._child_env(dict(os.environ), t.work)
    prefix = t.work / "pycache" / L.STEP_NAME

    def problems(request):
        sha = _sha(request.read_bytes())
        argv = L.build_argv(t.ev, base.APPROVAL_SECTION, prefix, sources=t.sources, sources_sha256=t.s_sha, execution_request=request, execution_request_sha256=sha, py=base.PY, bms=t.bms,
                            venv=t.tmp / "venv", seal=t.seal, seal_manifest_sha256=t.man_sha, data=t.data, arrays=t.arrays, work=t.work)
        return L.precheck(t.ev, argv, prefix, env=env, execution_request=request, execution_request_sha256=sha, section=base.APPROVAL_SECTION, sources=t.sources, sources_sha256=t.s_sha,
                          frame_sources=t.frame, frame_sources_sha256=t.f_sha, repo=t.repo, py=base.PY, seal=t.seal, seal_manifest_sha256=t.man_sha, lock_sha256=t.lock_sha, work=t.work,
                          data=t.data, data_files=t.data_files, p0_result=t.p0, arrays=t.arrays, e3a_run=t.e3a_run, ledger=t.ledger, extra=t.extra, limits=t.limits,
                          child_wait_s=L.CHILD_WAIT_S, run=base._fake_run(t))["problems"]
    assert problems(t.request) == []
    for rel in known:
        (t.bms / rel).write_bytes(t.request.read_bytes())
        found = problems(t.bms / rel)
        assert len(found) == 1 and rel in found[0], found


META = {"generation": V2, "sealed_sha256": NEW_OPTIONS_SHA, "seal_manifest_sha256": NEW_SEAL_MANIFEST, "passed": RECEIVED}


def _short_run(tmp, now=None, **over) -> tuple:
    """unit 하나를 가짜 감시로 끝까지 돌린 실행 → (STORE_A, END_RECORD, HEADER, 반환). now(감시를 돌린 뒤인가) = 옵션을 다시 읽는 함수."""
    fake = base.FakeSupervise(base._complete_plan)
    if now is not None:
        over["options_now"] = lambda: now(bool(fake.calls))
    prep = base._prep(tmp, [U0], _arrays(), **over)
    res = c4a.execute_a(prep, t_a0=0.0, clock=base._Clock(1.0), supervise=fake, disk_sample=base._disk_ok)
    run = prep["out"]
    return _json(run / "STORE_A.json"), _json(run / "END_RECORD.json"), _json(run / "HEADER.json"), res


def test_f7_store_and_end_record_carry_the_options(tmp_path):
    """옵션의 확인을 세 곳에 적는다 — `STORE_A` · `END_RECORD` · `HEADER` (+ maxfev). 옵션이 적히지 않은 옛 `STORE_A` 는 sha256 이 맞아도 읽지 않는다. 게시할 때 옵션을 빠뜨릴 수 없고, 시작 값이 없는
    실행은 무효다."""
    store, end, header, res = _short_run(tmp_path, options_meta=copy.deepcopy(META), options_now=lambda: copy.deepcopy(META), header={"options": dict(META, maxfev=2000)})
    options = store["options"]
    assert options == end["options"] == {k: v for k, v in header["options"].items() if k != "maxfev"} == META and end["options_error"] is None
    assert (store["schema"], end["schema"]) == ("reil-c4a-store-a-v2", "reil-c4a-end-record-v2")
    assert res["validity"]["valid"] is True and res["handoff"]["units"] == [U0]
    pub = res["store_publish"]
    assert c4a.load_store_a(pub["path"], pub["sha256"])["options"] == META
    old = tmp_path / "STORE_A_v1.json"
    old.write_text(json.dumps(dict(store, schema="reil-c4a-store-a-v1")), encoding="utf-8")
    with pytest.raises(c4a.C4AStop, match="스키마"):
        c4a.load_store_a(old, _sha(old.read_bytes()))
    assert inspect.signature(c4a.publish_store_a).parameters["options"].default is inspect.Parameter.empty
    _, end, _, res = _short_run(tmp_path / "without", options_meta=None, options_now=lambda: None)
    assert end["pre"]["problems"] == ["끝의 옵션 — 시작 값이 없다"] and res["validity"]["valid"] is False and res["handoff"]["units"] == []


@pytest.mark.parametrize("case", ["changed", "unreadable"])
def test_f7_options_read_again_at_the_end(tmp_path, case):
    """끝에서 옵션이 달라졌거나 봉인을 읽지 못했다 — 예외 없이 끝 기록까지 쓰고, 까닭을 적고, 무효로 하고, 아무것도 넘기지 않는다. 감시를 돌리기 앞에는 시작 값 그대로였다 — 미리 읽어 둔 값을 끝에 적는
    실행기는 여기서 떨어진다. 읽지 못한 때의 예외는 진짜 확인 함수가 내는 것 (`C4AStop`) 이다."""
    other = dict(META, seal_manifest_sha256="0" * 64)

    def now(ran):
        if not ran:
            return copy.deepcopy(META)
        if case == "unreadable":
            raise c4a.C4AStop("합성")
        return copy.deepcopy(other)
    store, end, _, res = _short_run(tmp_path, now, options_meta=copy.deepcopy(META))
    error = end["options_error"]
    assert (error, end["options"]) == ((None, other) if case == "changed" else ("C4AStop: 합성", None)) and store["options"] == META
    assert end["pre"]["ok"] is False and end["pre"]["problems"] == ["끝의 옵션 — " + ("시작 값과 다르다" if case == "changed" else "C4AStop: 합성")]
    for v in (end["validity"], res["validity"]):
        assert v["valid"] is False and [r for r in v["reasons"] if r.startswith("사전 대조 — ") and "끝의 옵션" in r] == v["reasons"]
    assert res["handoff"]["units"] == end["handoff"]["units"] == [] and res["record"]["state"] == "COMPLETE"


GATED = [f"J_Vs|{r}|{row}" for row in range(11) for r in ("A0", "A1")]
RUN_UNITS = [f"{o}|{r}|{row}" for row in range(11) for o, r in (("J_V", "A0"), ("J_V", "A1"), ("J_V", "A2"), ("J_D", "A0"), ("rho", "A0"))]


def _sealed_points(V) -> dict:
    return {n: V.npy((ARRAYS / n).read_bytes()) for n in ("sobol_A0_their_box_seed0.npy", "sobol_A0_their_box_seed1.npy", "sobol_A1_A2_wide_box_seed0.npy", "sobol_A1_A2_wide_box_seed1.npy")}


def test_f8_the_judge_unit_table_matches_the_plan():
    """판정기에 적힌 unit 77 과 그 차례, 그리고 판정기의 계획 함수가 내는 줄이지 않은 계획 (wave 12 · 작업 7,040) — 시험이 따로 만든 것과 작업마다 같다."""
    V = _judge_v4()
    assert list(V.UNITS_A) == [u["unit"] for u in h.units()] and len(V.UNITS_A) == 77 and set(V.UNITS_A) == {*GATED, *RUN_UNITS}
    got = V.make_plan(list(V.UNITS_A), dict.fromkeys(GATED, "합성"), _sealed_points(V))
    first = [u for u in RUN_UNITS if not u.startswith("rho|")]
    want, tid = [], 0
    for units in [first] + [[u] for u in RUN_UNITS if u.startswith("rho|")]:
        tasks = []
        for unit in units:
            objective, region, row = unit.split("|")
            points = np.concatenate([_arrays()[region, 0], _arrays()[region, 1]])
            for run in range(128):
                tasks.append({"task_id": tid, "run_id": run, "unit": unit, "objective": objective, "region": region, "row": int(row), "seed": run // 64,
                              "x0": [float(v) for v in points[run]], "worker": tid % 4})
                tid += 1
        want.append(tasks)
    assert (len(got), sum(map(len, got))) == (12, 7040)
    assert [_canon(w) for w in got] == [_canon(w) for w in want]


FULL_SIZE = {                                                          # 이름 → (견준 시작점의 수, 부분 기록의 수, 넘기지 않는 unit)
    "full_complete": (7040, 0, ()),
    "full_stopped_at_row_9": (6790, 1, ("rho|A0|9", "rho|A0|10")),
    "full_without_the_rho_of_row_10": (6912, 0, ("rho|A0|10",)),
    "full_with_a_long_first_wave": (7040, 0, ()),
    "full_20261208": (7040, 0, ()),
}


@pytest.mark.parametrize("name", list(FULL_SIZE))
def test_f8_the_judge_accepts_full_size_records(monkeypatch, fixed, name):
    """unit 77 의 표를 그대로 둔 판정기에 넣는 전체 크기의 기록 — 다섯째는 2026-12-08 의 실제 행과 감시 줄이다."""
    V = fixed(_judge_v4())
    J, table = _model(), tuple(V.UNITS_A)
    judge = _answers(V, J, monkeypatch)
    assert set(J.FULL) == set(FULL_SIZE) and tuple(J.PIN["units"]) == table
    checked, partials, kept = FULL_SIZE[name]
    rec = J.FULL[name]()
    got = judge(rec, J.PIN)
    assert [got[i][5] for i in ITEMS] == ["받음", "받음"], _said(got)
    counts = got["start_match"][4]
    assert (counts["checked"], counts["partials"], counts["unobserved"]) == (checked, partials, counts["checked"] - counts["partials"] - counts["observed"])
    assert rec["END_RECORD"]["handoff"]["units"] == rec["RUN_A"]["handoff"]["units"] == sorted(u for u in RUN_UNITS if u not in kept)
    J.CALM.clear()


@pytest.mark.parametrize("part, n, held", [("a2", 50, 6), ("later", 50, 7), ("a1", 5, 0)], ids=["a2", "later", "a1"])
def test_f8_the_judge_refuses_full_size_records(monkeypatch, fixed, part, n, held):
    """줄인 표에 없는 unit 의 완료 행 하나를 고친 전체 크기의 기록 — 답 · 번호 · 이름 · 자리가 등록한 것과 같다."""
    V = fixed(_judge_v4())
    J, wrong, answers = _model(), [], Counter()
    judge = _answers(V, J, monkeypatch)
    cases = [c for c in J.WIDE_REFUSE if c[0].startswith(part + "_")]
    assert (len(cases), len(J.WIDE_REFUSE)) == (n, 105) and _registered([c[:2] for c in cases], _by_name(NEW_CASES)) == []
    for case in cases:
        rec, pin = J.build(case)
        got = judge(rec, pin)
        answers[got["start_match"][5] if got["start_match"][5] != "받음" else got["options_binding"][5]] += 1
        wrong += [] if _meets(case[1], got) else [(case[0], _said(got))]
    assert (answers["보류"], answers["거부"], wrong) == (held, n - held, [])
    J.BASE.clear()


def test_f8_the_judge_uses_each_regions_own_box():
    """A2 와 A0 의 행을 저마다의 상자로 계산하는가 — 시작점을 글자로 적은 값과 견준다."""
    V = _judge_v4()
    plan = V.make_plan(list(V.UNITS_A), dict.fromkeys(GATED, "합성"), _sealed_points(V))
    tasks, boxes = {x["task_id"]: x for wave in plan for x in wave}, V.region_boxes(_json(OLD_SEAL / "SOBOL_PHASE_A.json"))

    def said(tid, region, x_base, projected):
        want = base._start(tasks[tid]["x0"], *_box(region), 0.1)[0]
        assert (want["x_base"], want["start_projected"]) == (x_base, projected)
        need = V.Need().at(6)
        try:
            V.start_fields(need, {**want, "x_first": list(x_base), "x_first_note": None, "n_eval": 40, "termination": "converged"}, tasks[tid], boxes, "", False)
        except V.Bad as e:
            return need.n, e.args[0]
        return None
    assert (tasks[256]["unit"], tasks[256]["run_id"], tasks[5632]["unit"], tasks[5632]["run_id"]) == ("J_V|A2|0", 0, "rho|A0|0", 0)
    assert said(256, "A2", [0.7919395063072443, 1.44, 1.215309750288725, 0.8275258932262659], []) is None
    assert said(256, "A0", [0.7919395063072443, 1.1, 0.5, 0.8275258932262659], [1, 2]) == (6, "start_value")
    assert said(5632, "A0", [0.8049747942946852, 1.07, 0.4295391631964594, 0.663762946613133], []) is None
