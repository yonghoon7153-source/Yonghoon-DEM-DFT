"""REIL C4-A 대상 시험 원문 — C4A-T01–T15 · T17 · T18 (구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` §6-1 · §7 b0 ①).

전부 가짜다 — 가짜 util · 가짜 minimize · 가짜 시계 · 가짜 supervise · 가짜 popen / run / killpg · 합성 입력 · 봉인 Phase A 배열 (읽기만) · 실제 P0 기록
(읽기만). 허용표 (§6-2) 의 이 파일 행 = 모든 nodeid · 모든 단계에서 K1–K7 0: optimizer · 하위 프로세스 · 신호 · fork 작업자 · xlsx 해석을 부르지 않는다
(감시는 가짜라 task_fn 을 부르지 않고, launcher_a 의 자식 · 탐침 · Git 은 주입한 가짜다). 자료 (`LFP_Data.xlsx`) · 보존 util 사본 · 노트북은 열지 않는다.
계수기 자체 검증 T16a–j 는 이 파일이 아니다 (`tests/test_c4a_callcount.py`).

RED (b2) 의 기대 (§6-1 머리 · v3 정정 N1 bootstrap): nodeid 마다 기대표 `EXPECT_A.json` 이 정한 골격 함수의 `NotImplementedError` **하나**로 실패한다
(다른 예외 · 예상 밖 통과 = 멈춤 — fixture 가 진실을 가린다). 그래서 시험마다 새 API 의 첫 호출이 그 골격 함수이고, 그 앞에는 기존 모듈 (h · hb · mon)
과 시험 자신의 준비만 둔다. 시험 docstring 첫 줄의 `[RED 골격 실패 — <함수>]` 가 그 함수다. 골격의 `NotImplementedError` 문구 = `<파일>:<qualname>`.
`pytest.raises` 는 골격이 올릴 수 없는 형 (`c4a.C4AStop` · `h.HStop` · `mon.Structural` · `SystemExit`) 만 쓴다 — `Exception` 처럼 넓은 형으로
골격의 실패를 삼키지 않는다. GREEN (c) 은 이 원문 그대로 전부 통과해야 한다 (원문을 고치지 않는다).

nodeid 는 b1 에서 고정된다 — 매개변수 id 는 c 에서 바뀔 수 있는 상수 (목록 경로 · 입력 이름) 에 기대지 않는 고정 문자열이다.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.machinery
import importlib.util
import json
import math
import os
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import reil_c4_h as h
from scripts import reil_c4_hb as hb
from scripts import reil_c4_monitor as mon
from scripts import reil_c4a_launch as L
from scripts import reil_c4a_run as c4a
from scripts import reil_c5_pilot as c5

BMS = Path(__file__).resolve().parents[1]
P0_RESULT = BMS / "evidence" / "reil_p0_20261006" / "P0_RESULT.json"
PHASE_A_ARRAYS = BMS / "reil_c4_arrays_20261013"
ARRAYS_MANIFEST_SHA256 = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"   # 요청서 v4 §4-3 의 Phase A 배열 MANIFEST
IMPL_REQUEST = "REIL_C4A_IMPL_REQUEST_v4_20261124.md"                                          # 구현 요청서 — 실행 승인으로 쓰지 않는다
DRAFTS = {"outer_v2": "REIL_C4E1_E113_OUTER_DRAFT_v2_20261104.py.txt", "judge_v2": "REIL_C4E1_E113_JUDGE_DRAFT_v2_20261104.py.txt",
          "end_writer_v2": "REIL_C4E1_E113_END_WRITER_DRAFT_v2_20261104.py.txt", "outer_v3": "REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt",
          "judge_v3": "REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "end_writer_v3": "REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt"}
E_STEPS = ("identity", "fetch", "run")
STOP = "가짜 감시 중지 (시험)"
DEADLINE_STOP = "단계 경계 — 측정 마감 9900.0 s · 신규 시작 중지 · 진행 중 작업 중단"
UNKNOWN = "Unknown solver options: not_a_cobyqa_option"
SIX = ("warnings", "warnings_n_total", "warnings_n_distinct", "warnings_distinct_exact", "warnings_n_overflow", "warnings_n_truncated")
NOWARN = {"warnings": [], "warnings_n_total": 0, "warnings_n_distinct": 0, "warnings_distinct_exact": True, "warnings_n_overflow": 0,
          "warnings_n_truncated": 0}
APPROVAL_SECTION = "§151"
REQUEST_REL = "docs/REIL_C4A_EXEC_REQUEST_FIXTURE.md"
GIT_HEAD = "a" * 40
PY = Path(sys.executable)
NO_CALL = "fun 이 한 번도 불리지 않았다"                                                       # 옵션 v2 (구현 요청서 v6 §4-4) — 첫 인자를 보지 못한 까닭
RECEIVED = {"disp": "False", "f_target": "-inf", "feasibility_tol": "1e-12", "final_tr_radius": "1e-06", "initial_tr_radius": "0.1", "maxfev": "2000",
            "maxiter": "4000", "scale": "True"}                                                # 새 세대의 옵션을 행에 적는 꼴
OPTIONS_META = {"generation": "cobyqa-opts-v2", "sealed_sha256": "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff",
                "seal_manifest_sha256": "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473", "passed": RECEIVED}
REGION_BOX = {"A0": ([0.6, 0.5, 0.005, 0.0], [1.1, 1.1, 0.5, 1.0]), "A1": ([0.3, 0.3, -0.5, -0.5], [1.5, 1.5, 1.5, 1.5]),
              "A2": ([0.3, 0.3, -0.5, -0.5], [1.5, 1.5, 1.5, 1.5])}                             # 봉인 SOBOL_PHASE_A.json 의 상자


# ======================================================================== 공통 준비 (기존 모듈 · 합성 값만 — 새 API 를 부르지 않는다)
def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _unit(name):
    return next(u for u in h.units() if u["unit"] == name)


def _tasks(names, arrays, start_id=0):
    """계획 task (기존 `h.phase_a_tasks` — 작업자 4 · task_id 는 start_id 부터)."""
    return h.phase_a_tasks([_unit(n) for n in names], arrays, 4, start_id=start_id)


def _start(x0, lo, hi, radius):
    """COBYQA 가 처음 평가하는 점의 참조 계산 — SciPy 1.17.1 의 넘파이 줄을 옮겨 적었다 (`scipy/_lib/cobyqa/` 의 problem.py 689–701 · 703–710 · 728–760 · 1144–1148,
    models.py 33–67 · 192, utils/math.py 28–33). 구현의 `h.predict_start` 를 부르지 않는다. → (행의 예측 다섯 칸, (정규화한 시작점, 옮긴 뒤, 고정 좌표) — 자유 좌표만)."""
    x0, xl, xu = (np.array(v, dtype=float) for v in (x0, lo, hi))
    tol = 10.0 * np.finfo(float).eps * max(xl.size, 1.0) * max(np.max(np.abs(a), initial=1.0) for a in (xl, xu))
    fixed_idx = (xl <= xu) & (np.abs(xl - xu) < tol)
    fixed_val = np.clip(0.5 * (xl[fixed_idx] + xu[fixed_idx]), xl[fixed_idx], xu[fixed_idx])
    free_lo, free_hi = xl[~fixed_idx], xu[~fixed_idx]
    given = np.clip(x0[~fixed_idx], free_lo, free_hi)
    factor, shift = 0.5 * (free_hi - free_lo), 0.5 * (free_hi + free_lo)
    low, high = -np.ones(given.size), np.ones(given.size)
    z0 = (given - shift) / factor
    rhobeg = min(radius, 0.5 * np.min(high - low))
    z = np.copy(z0)
    very_close_xl = z <= low + 0.5 * rhobeg
    z[very_close_xl] = low[very_close_xl]
    close_xl = (low + 0.5 * rhobeg < z) & (z <= low + rhobeg)
    z[close_xl] = np.minimum(low[close_xl] + rhobeg, high[close_xl])
    very_close_xu = z >= high - 0.5 * rhobeg
    z[very_close_xu] = high[very_close_xu]
    close_xu = (z < high - 0.5 * rhobeg) & (high - rhobeg <= z)
    z[close_xu] = np.maximum(high[close_xu] - rhobeg, low[close_xu])
    full = np.empty(x0.size)
    full[fixed_idx] = fixed_val
    full[~fixed_idx] = (z + np.zeros(z.size)) * factor + shift          # 첫 평가 = 중심 + 0 번째 보간점 (0)
    full = np.clip(full, xl, xu)
    moved = np.zeros(x0.size, dtype=bool)
    at_bound = ((given == free_lo) & (z == -1.0)) | ((given == free_hi) & (z == 1.0))          # 원 단위로 정확히 경계인 시작점은 옮김이 아니다 (AD3)
    moved[~fixed_idx] = (z != z0) & ~at_bound
    fixed = [int(j) for j in np.flatnonzero(fixed_idx)]
    cells = {"x_base": [float(v) for v in full], "start_moved": [bool(v) for v in moved], "start_moved_any": bool(moved.any()), "start_fixed": fixed,
             "start_projected": [int(j) for j in np.flatnonzero((x0 < xl) | (x0 > xu))]}
    return cells, ([float(v) for v in z0], [float(v) for v in z], fixed)


def _done(task, t0, *, rel_start=1.0, wall=2.0, n_eval=10, **over):
    """완료 행 (H 행의 필수 필드 · 경고 여섯 · 감시의 t_start_rel · 시작점 일곱 칸과 받은 옵션) — t_start = t0 + rel_start + 0.5 (start 사건이 H 의 t0 보다
    먼저) · wall = t_end − t_start (같은 두 값을 뺀다 — h.py 877)."""
    t_start = t0 + rel_start + 0.5
    t_end = t_start + wall
    v = 0.1 + 0.001 * task["run_id"]
    row = {k: task[k] for k in ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "worker")}
    row.update(x0=[float(x) for x in task["x0"]], x=[float(x) for x in task["x0"]], value=v, witness="valid", termination="converged",
               n_eval=n_eval, t_start=t_start, t_end=t_end, wall=t_end - t_start, state="COMPLETED", t_start_rel=rel_start,
               **dict(NOWARN, warnings=[]))
    row.update(_start(task["x0"], *REGION_BOX[task["region"]], 0.1)[0], x_first_note=None, options_received=dict(RECEIVED))
    row["x_first"] = list(row["x_base"])
    if task["objective"] == "rho":
        row["components"] = {"J_V": v, "J_D": v}
    row.update(over)
    return row


def _ns(task, reason):
    return {"task_id": task["task_id"], "worker": task["worker"], "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": reason}


def _si(task, reason):
    return {"task_id": task["task_id"], "worker": task["worker"], "state": "STARTED_INTERRUPTED", "t_start_rel": 1.0,
            "n_eval_observed": "≥ 3 · 미확인", "elapsed_s": 2.0, "interrupt_reason": reason}


def _sup(states, *, global_stop=None, alive=0, drain_ok=True, measure=0.0, drop=()):
    """`mon.supervise` 의 반환 꼴 (states + 열한 키) — drop 의 키는 뺀다 (원근거 누락)."""
    out = {"states": states, "global_stop": global_stop, "samples": {"rss": [], "disk": []}, "workers": {}, "worker_end": {},
           "worker_deadline": {}, "structural": [], "owned_alive_after": alive, "drain_ok": drain_ok, "t_stop": 1.0, "deadline_rel": measure,
           "exitcodes": {}}
    for k in drop:
        del out[k]
    return out


class FakeSupervise:
    """가짜 감시 — task_fn 을 부르지 않는다 (fork · optimizer 0). 호출마다 tasks 의 task_id · 받은 키워드를 적고 plan(k, tasks, kw) 를 돌려준다."""

    def __init__(self, plan):
        self.plan, self.calls = plan, []

    def __call__(self, tasks, ctx, task_fn, **kw):
        self.calls.append({"task_ids": [t["task_id"] for t in tasks], "task_fn": task_fn, **kw})
        return self.plan(len(self.calls), tasks, kw)


def _complete_plan(k, tasks, kw):
    return _sup([_done(t, kw["t0"]) for t in tasks], measure=kw["limits"]["measure"])


class _Clock:
    """가짜 시계 (monotonic 대신) — 값은 시험이 정한다."""

    def __init__(self, now):
        self.now = float(now)

    def __call__(self):
        return self.now


class _Spy:
    def __init__(self, fn):
        self.fn, self.n = fn, 0

    def __call__(self, *a, **kw):
        self.n += 1
        return self.fn(*a, **kw)


def _disk_ok(roots, free_path):
    return 0, 10 ** 15


def _runner(tmp, fake, clk, *, d_meas=10_000.0, disk=_disk_ok):
    return c4a.RunnerA(d_meas=d_meas, supervisor_path=tmp / "SUPERVISOR_A.jsonl", out_roots=(tmp,), free_path=tmp, maxfev=1024, clock=clk,
                       supervise=fake, disk_sample=disk)


def _lines(p: Path) -> list:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _ctx(**over):
    """stage_a 의 ctx (가짜 감시라 task_fn 을 부르지 않는다 — 게이트 (int 키) · J_D 마스크 · 분모 · 옵션만 쓰인다)."""
    ctx = {"gates": {r: {"accepted": False} for r in range(11)}, "models": {r: {"dVdQ_exp_interp": np.full(8, 0.2)} for r in range(11)},
           "denominators": {}, "options": dict(h.OPTIONS)}
    ctx.update(over)
    return ctx


def _store(phase_a, not_run=None):
    store = hb.new_store()
    store["planned_units"] = list(phase_a) + list(not_run or {})
    store["phase_a"].update(phase_a)
    store["not_run"].update(not_run or {})
    return store


def _parts(**over):
    """`validity_a` 의 입력 — 모두 바른 값 (양성 대조의 기준) · 시험이 하나씩 바꾼다."""
    base = {"pre": {"ok": True, "problems": []}, "integrity": {"ok": True, "units": {}},
            "counts": {"unaccounted_units": [], "unaccounted_runs": 0, "row_count_mismatch": 0},
            "store_publish": {"ok": True, "path": "STORE_A.json", "sha256": "0" * 64, "bytes": 2, "error": None},
            "records": {"file_set_ok": True, "record_state": "COMPLETE"}, "runner": {"ok": True, "problems": []},
            "timing": {"t_rec0": 1.0, "D_clean": 2.0}}
    base.update(over)
    return base


def _prep(tmp, units, arrays, **over):
    """execute_a 의 prep (준비가 끝난 상태 — 자료 · util 없이 합성)."""
    ev = tmp / "ev"
    out = ev / "run"
    out.mkdir(parents=True)
    prep = {"out": out, "evidence": ev, "ctx": _ctx(), "arrays": arrays, "units": list(units), "maxfev": 1024,
            "header": {"fixture": "합성 — 가짜 감시 · 실자료 0"}, "pre": {"ok": True, "problems": []}, "id_start": {}, "rehash": lambda: {},
            "options_meta": copy.deepcopy(OPTIONS_META), "options_now": lambda: copy.deepcopy(OPTIONS_META)}
    prep.update(over)
    return prep


@pytest.fixture(scope="module")
def arrays():
    """봉인 Phase A 배열 (읽기만 — 기존 `h.load_phase_a_arrays` 의 MANIFEST 대조)."""
    return h.load_phase_a_arrays(PHASE_A_ARRAYS)


# ======================================================================== T01 · T02 — plan-a · 게이트 키
def test_t01_plan_a_counts_registered_gated_and_planned_runs_from_the_real_p0_and_sealed_arrays(tmp_path, monkeypatch):
    """[RED 골격 실패 — plan_a] `plan-a` — 등록 9,856 · 끝점 게이트 22 unit · 계획 7,040 (실제 P0 · 봉인 배열 · util import 없음)."""
    def forbid(*a, **kw):
        raise AssertionError("plan-a 는 util 을 적재하지 않는다")
    monkeypatch.setattr(c5, "load_util", forbid)
    out = tmp_path / "plan"
    rec = c4a.plan_a(out, p0_result=P0_RESULT, arrays_dir=PHASE_A_ARRAYS, arrays_manifest_sha256=ARRAYS_MANIFEST_SHA256)
    b = (out / "PLAN_A.json").read_bytes()
    doc = json.loads(b)
    assert rec["ok"] is True and rec["plan_a_sha256"] == _sha(b)
    for d in (rec, doc):
        assert d["registered_runs"] == 9856 and d["planned_runs"] == 7040 and d["util_imported"] is False
        assert len(d["endpoint_gated_units"]) == 22
    assert doc["endpoint_gated_units"] == rec["endpoint_gated_units"]
    res = json.loads(P0_RESULT.read_text(encoding="utf-8"))
    ext = {e["row"]: e for e in res["extraction"] if e.get("kind") == "analysis"}
    want = sorted(u["unit"] for u in h.units() if u["objective"] == "J_Vs"
                  and not h.endpoint_gate(ext[u["row"]]["V_first"], ext[u["row"]]["V_last"])["accepted"])
    assert sorted(doc["endpoint_gated_units"]) == want and len(want) == 22
    assert doc["arrays_manifest_sha256"] == ARRAYS_MANIFEST_SHA256 and doc["p0_result_sha256"] == _sha(P0_RESULT.read_bytes())
    with pytest.raises(c4a.C4AStop):                                  # 덮어쓰지 않는다
        c4a.plan_a(out, p0_result=P0_RESULT, arrays_dir=PHASE_A_ARRAYS, arrays_manifest_sha256=ARRAYS_MANIFEST_SHA256)
    with pytest.raises(c4a.C4AStop):                                  # 배열 MANIFEST 의 명시 sha 가 다르면 쓰지 않는다
        c4a.plan_a(tmp_path / "plan2", p0_result=P0_RESULT, arrays_dir=PHASE_A_ARRAYS, arrays_manifest_sha256="0" * 64)
    assert not (tmp_path / "plan2").exists()


def test_t02_gate_keys_are_int_and_agree_with_stage_a_and_str_keys_are_refused():
    """[RED 골격 실패 — gates_a] 게이트 키 int · `stage_a` 와 맞음 (str 키 거부)."""
    res = json.loads(P0_RESULT.read_text(encoding="utf-8"))
    gates = c4a.gates_a(res)
    assert sorted(gates) == list(range(11)) and all(type(k) is int for k in gates)
    ext = {e["row"]: e for e in res["extraction"] if e.get("kind") == "analysis"}
    assert gates == {r: h.endpoint_gate(ext[r]["V_first"], ext[r]["V_last"]) for r in range(11)}
    for u in h.units():
        if u["objective"] == "J_Vs":
            nr = hb._not_run_a(u, {"gates": gates})
            assert (nr is not None and nr[0] == "NOT_RUN:ENDPOINT_GATE") == (not gates[u["row"]]["accepted"])
    assert c4a.check_gates_a(gates) is None
    with pytest.raises(c4a.C4AStop):
        c4a.check_gates_a({str(k): v for k, v in gates.items()})
    with pytest.raises(c4a.C4AStop):
        c4a.check_gates_a({k: v for k, v in gates.items() if k != 3})
    # 거부하는 이유 (기존 동작) — str 키를 stage_a 에 그대로 주면 수용된 셀도 조용히 끝점 미실행이 된다
    strkeys = {str(r): {"accepted": True} for r in range(11)}
    assert hb._not_run_a(_unit("J_Vs|A0|0"), {"gates": strkeys})[0] == "NOT_RUN:ENDPOINT_GATE"


# ======================================================================== T03 · T04 · T05 — 입력 · 배열 · 소스 목록
INPUT_KINDS = {"xlsx": "LFP_Data.xlsx", "util": "util_LFP.py", "p0": "P0_RESULT.json", "c6": "C6_MANIFEST.json",
               "arrays_manifest": "ARRAYS_MANIFEST.json", "e3a": "E3A_END_RECORD.json"}


def _inputs(tmp):
    """§4-3 의 여섯 입력 종류를 나타내는 합성 파일 · 기대값."""
    d = tmp / "inputs"
    d.mkdir()
    files, expected = {}, {}
    for kind, name in INPUT_KINDS.items():
        b = f"{kind} — 합성 입력 바이트\n".encode()
        (d / name).write_bytes(b)
        files[name] = d / name
        expected[name] = {"sha256": _sha(b), "bytes": len(b)}
    return files, expected


@pytest.mark.parametrize("kind", ["xlsx", "util", "p0", "c6", "arrays_manifest", "e3a"])
def test_t03_an_input_sha_mismatch_is_refused_before_start(tmp_path, kind):
    """[RED 골격 실패 — input_binding_a] 입력 sha 불일치 (xlsx · util · P0 · C6 · 배열 MANIFEST · E3a 근거) → 시작 전 거부."""
    files, expected = _inputs(tmp_path)
    table = c4a.input_binding_a(files, expected)
    assert set(table) == set(files)
    assert all(r["ok"] is True and r["sha256"] == expected[n]["sha256"] and r["bytes"] == expected[n]["bytes"] for n, r in table.items())
    name = INPUT_KINDS[kind]
    files[name].write_bytes(files[name].read_bytes() + b"!")
    with pytest.raises(c4a.C4AStop):
        c4a.input_binding_a(files, expected)


def test_t03_a_missing_input_or_a_missing_expected_value_is_refused_before_start(tmp_path):
    """[RED 골격 실패 — input_binding_a] 기대값 없는 입력 (신뢰 기대값 없이 통과시키지 않는다) · 없는 파일 · 크기만 다름 → 시작 전 거부."""
    files, expected = _inputs(tmp_path)
    assert all(r["ok"] for r in c4a.input_binding_a(files, expected).values())
    with pytest.raises(c4a.C4AStop):
        c4a.input_binding_a(files, {k: v for k, v in expected.items() if k != "P0_RESULT.json"})
    with pytest.raises(c4a.C4AStop):
        c4a.input_binding_a(dict(files, **{"util_LFP.py": tmp_path / "inputs" / "없는_파일.py"}), expected)
    with pytest.raises(c4a.C4AStop):
        c4a.input_binding_a(files, dict(expected, **{"LFP_Data.xlsx": dict(expected["LFP_Data.xlsx"], bytes=1)}))


def _arrays_fixture(tmp):
    """가짜 C6 봉인 MANIFEST (npy 넷의 sha · lock 항목) + 배열 폴더 (봉인 npy 바이트의 사본 · ARRAYS.json · 로컬 MANIFEST) — 서로 일치."""
    seal, arr = tmp / "seal", tmp / "arrays"
    seal.mkdir()
    arr.mkdir()
    names = sorted({f"sobol_{h.REGION_ARRAY[r]}_seed{s}.npy" for r in h.REGIONS for s in h.PHASE_A_SEEDS})
    npy = {n: (PHASE_A_ARRAYS / n).read_bytes() for n in names}
    for n, b in npy.items():
        (arr / n).write_bytes(b)
    c6 = json.dumps({**{n: _sha(b) for n, b in npy.items()}, "REIL_C6.lock.txt": _sha(b"lock (fixture)")}, sort_keys=True, indent=1).encode()
    (seal / "MANIFEST.json").write_bytes(c6)
    meta = json.dumps({"c6_manifest_sha256": _sha(c6), "arrays": {n: {"npy_sha256": _sha(b)} for n, b in npy.items()}}, sort_keys=True).encode()
    (arr / "ARRAYS.json").write_bytes(meta)
    man = json.dumps({**{n: _sha(b) for n, b in npy.items()}, "ARRAYS.json": _sha(meta)}, sort_keys=True, indent=1).encode()
    (arr / "MANIFEST.json").write_bytes(man)
    return SimpleNamespace(seal=seal, arrays=arr, names=names, c6_sha=_sha(c6), man_sha=_sha(man))


def test_t04_changing_an_npy_and_its_local_manifest_together_is_still_caught(tmp_path):
    """[RED 골격 실패 — check_arrays_a] 배열 npy 와 로컬 MANIFEST 를 함께 바꿔도 잡힌다 (C6 MANIFEST 항목에 직접 대조 · 로컬 MANIFEST sha = 명시값)."""
    fx = _arrays_fixture(tmp_path)
    rec = c4a.check_arrays_a(fx.arrays, arrays_manifest_sha256=fx.man_sha, seal=fx.seal, seal_manifest_sha256=fx.c6_sha)
    assert rec["manifest_sha256"] == fx.man_sha and rec["c6_manifest_sha256"] == fx.c6_sha
    n = fx.names[0]
    a = np.load(fx.arrays / n, allow_pickle=False).copy()
    a[0, 0] = a[0, 0] + 0.125
    np.save(fx.arrays / n, a)                                        # npy 를 바꾸고
    nb = (fx.arrays / n).read_bytes()
    meta = json.loads((fx.arrays / "ARRAYS.json").read_bytes())
    meta["arrays"][n]["npy_sha256"] = _sha(nb)
    mb = json.dumps(meta, sort_keys=True).encode()
    (fx.arrays / "ARRAYS.json").write_bytes(mb)
    man = json.loads((fx.arrays / "MANIFEST.json").read_bytes())
    man.update({n: _sha(nb), "ARRAYS.json": _sha(mb)})              # 로컬 기록 둘도 함께 바꾼다
    new = json.dumps(man, sort_keys=True, indent=1).encode()
    (fx.arrays / "MANIFEST.json").write_bytes(new)
    assert h.load_phase_a_arrays(fx.arrays)[("A0", 0)][0, 0] == a[0, 0]     # 로컬 자기 일치 (기존 적재 · MANIFEST 대조) 는 통과한다
    for man_arg in (fx.man_sha, _sha(new)):                          # 명시 sha 를 그대로 둬도 · 새 sha 로 바꿔도
        with pytest.raises(c4a.C4AStop):
            c4a.check_arrays_a(fx.arrays, arrays_manifest_sha256=man_arg, seal=fx.seal, seal_manifest_sha256=fx.c6_sha)
    with pytest.raises(c4a.C4AStop):                                 # C6 MANIFEST 의 명시 sha 가 다르면
        c4a.check_arrays_a(fx.arrays, arrays_manifest_sha256=_sha(new), seal=fx.seal, seal_manifest_sha256="0" * 64)


SRC_RELS = ("scripts/a_one.py", "scripts/a_two.py", "docs/a_three.py.txt")


def _write_list(path, schema, entries) -> str:
    b = json.dumps({"schema": schema, "base": "bms-balancing/", "files": entries}, sort_keys=True, indent=1).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b)
    return _sha(b)


def _list_problems(which, lst, sha, base):
    """which = sources_a → run-a 의 `load_sources_a` (거부 = C4AStop · 통과 = 목록 항목) · frame → launcher_a 의 `frame_problems` (문제 목록)."""
    if which == "sources_a":
        try:
            got = c4a.load_sources_a(lst, sha, relpaths=SRC_RELS, base=base)
        except c4a.C4AStop as e:
            return [str(e)]
        assert got == json.loads(lst.read_bytes())["files"]
        return []
    rows, probs = L.frame_problems(lst, sha, relpaths=SRC_RELS, bms=base)
    if not probs:
        assert sorted(rows) == sorted(SRC_RELS) and all(r["ok"] is True for r in rows.values())
    return probs


T05_CASES = [(w, c) for w in ("sources_a", "frame") for c in ("added", "missing", "changed", "source_and_list")]


@pytest.mark.parametrize("which,change", T05_CASES, ids=[f"{w}-{c}" for w, c in T05_CASES])
def test_t05_a_source_list_refuses_added_missing_or_changed_entries_and_a_list_rewritten_with_its_sources(tmp_path, which, change):
    """[RED 골격 실패 — load_sources_a (sources_a-*) · frame_problems (frame-*)] SOURCES_A · FRAME — 항목 추가 · 누락 · 변경 → 거부 · 소스와 목록을
    함께 바꾸면 목록 sha 인자로 거부 (N6)."""
    schema = c4a.SOURCES_A_SCHEMA if which == "sources_a" else L.FRAME_SCHEMA
    base = tmp_path / "bms"
    content = {r: f"# {r} (합성 소스)\n".encode() for r in SRC_RELS}
    for r, b in content.items():
        (base / r).parent.mkdir(parents=True, exist_ok=True)
        (base / r).write_bytes(b)
    entries = {r: {"sha256": _sha(b), "bytes": len(b)} for r, b in content.items()}
    lst = tmp_path / "list" / "LIST.json"
    sha = _write_list(lst, schema, entries)
    assert _list_problems(which, lst, sha, base) == []               # 양성 대조 — 바른 목록 · 바른 바이트
    if change == "added":
        xb = "# 목록 밖 소스\n".encode()
        (base / "scripts" / "a_extra.py").write_bytes(xb)
        sha = _write_list(lst, schema, {**entries, "scripts/a_extra.py": {"sha256": _sha(xb), "bytes": len(xb)}})
    elif change == "missing":
        sha = _write_list(lst, schema, {r: e for r, e in entries.items() if r != SRC_RELS[1]})
    elif change == "changed":
        (base / SRC_RELS[0]).write_bytes(content[SRC_RELS[0]] + "# 바뀜\n".encode())
    else:                                                            # 소스와 목록을 함께 — 목록 안의 대조는 통과 · 인자 sha (고정값) 만 다르다
        nb = content[SRC_RELS[0]] + "# 바뀜\n".encode()
        (base / SRC_RELS[0]).write_bytes(nb)
        new_sha = _write_list(lst, schema, {**entries, SRC_RELS[0]: {"sha256": _sha(nb), "bytes": len(nb)}})
        assert _list_problems(which, lst, new_sha, base) == []       # 새 sha 를 인자로 주면 통과한다 — 남은 방어는 인자 sha 뿐
    assert _list_problems(which, lst, sha, base) != []


# ======================================================================== T06 · T07 · T08 — 행 무결성 · 정당한 미실행
def test_t06_a_duplicate_in_place_of_a_run_hides_from_plan_counts_but_not_from_row_integrity(arrays):
    """[RED 골격 실패 — row_integrity_a] 128 행 중 하나를 다른 run_id 의 중복으로 대체: plan_counts 세 수는 0 / 빈 목록인데 ROW_INTEGRITY_A 는
    구조 오류 · 유효성 false (N7)."""
    U = "J_V|A0|4"
    tasks = _tasks([U], arrays)
    store = _store({U: [_done(t, 100.0) for t in tasks]})
    clean = c4a.row_integrity_a(store, tasks)
    assert clean["ok"] is True and clean["units"][U]["integrity_ok"] is True and clean["units"][U]["structural"] == []
    assert clean["units"][U]["n_rows"] == clean["units"][U]["n_planned"] == 128
    assert c4a.validity_a(**_parts(integrity=clean, counts=hb.plan_counts(store)["phase_a"]))["valid"] is True     # 양성 대조
    rows = store["phase_a"][U]
    i5 = next(i for i, r in enumerate(rows) if r["run_id"] == 5)
    i6 = next(i for i, r in enumerate(rows) if r["run_id"] == 6)
    rows[i5] = copy.deepcopy(rows[i6])
    pa = hb.plan_counts(store)["phase_a"]
    assert (pa["unaccounted_units"], pa["unaccounted_runs"], pa["row_count_mismatch"]) == ([], 0, 0)
    integ = c4a.row_integrity_a(store, tasks)
    u = integ["units"][U]
    kinds = {(e["kind"], e["task_id"]) for e in u["structural"]}
    assert integ["ok"] is False and u["integrity_ok"] is False
    assert ("duplicate", tasks[6]["task_id"]) in kinds and ("missing", tasks[5]["task_id"]) in kinds
    v = c4a.validity_a(**_parts(integrity=integ, counts=pa))
    assert v["valid"] is False and any(r.startswith("ROW_INTEGRITY_A") for r in v["reasons"])


def test_t07_127_and_129_rows_cancel_in_the_total_but_both_units_are_integrity_errors(arrays):
    """[RED 골격 실패 — row_integrity_a] 한 unit 127 행 · 다른 unit 129 행 (합계 상쇄) → 두 unit 모두 무결성 오류 (N7)."""
    A, B = "J_V|A0|5", "J_V|A1|5"
    ta, tb = _tasks([A], arrays), _tasks([B], arrays, start_id=128)
    ra, rb = [_done(t, 0.0) for t in ta], [_done(t, 0.0) for t in tb]
    rb.append(ra.pop(7))
    store = _store({A: ra, B: rb})
    integ = c4a.row_integrity_a(store, ta + tb)
    pa = hb.plan_counts(store)["phase_a"]
    assert pa["row_count_mismatch"] == 0 and pa["unaccounted_runs"] == 0 and pa["unaccounted_units"] == []
    ua, ub = integ["units"][A], integ["units"][B]
    assert (ua["n_rows"], ub["n_rows"]) == (127, 129) and integ["ok"] is False
    assert ua["integrity_ok"] is False and ("missing", ta[7]["task_id"]) in {(e["kind"], e["task_id"]) for e in ua["structural"]}
    assert ub["integrity_ok"] is False and ("unplanned", ta[7]["task_id"]) in {(e["kind"], e["task_id"]) for e in ub["structural"]}


def test_t07_x0_or_run_id_different_from_the_plan_is_a_row_error(arrays):
    """[RED 골격 실패 — row_integrity_a] x0 / run_id 불일치 → 오류 (계획 task · 봉인 배열의 값과 비교)."""
    U = "J_D|A0|6"
    t = _tasks([U], arrays)
    rows = [_done(x, 0.0) for x in t]
    rows[3]["x0"] = [v + 0.5 for v in rows[3]["x0"]]
    rows[9]["run_id"] = 99
    integ = c4a.row_integrity_a(_store({U: rows}), t)
    kinds = {(e["kind"], e["task_id"]) for e in integ["units"][U]["structural"]}
    assert ("x0_mismatch", t[3]["task_id"]) in kinds and ("run_id_mismatch", t[9]["task_id"]) in kinds
    assert integ["units"][U]["integrity_ok"] is False and integ["ok"] is False


def test_t07_legitimate_not_started_and_started_interrupted_rows_are_not_errors(arrays):
    """[RED 골격 실패 — row_integrity_a] 정당한 NOT_STARTED / STARTED_INTERRUPTED (필드가 바름 · unit 없음) 는 오류 아님 — 계획 unit 으로 분류."""
    U = "J_V|A2|7"
    t = _tasks([U], arrays)
    rows = [_done(x, 0.0) for x in t[:100]] + [_si(x, STOP) for x in t[100:110]] + [_ns(x, STOP) for x in t[110:]]
    integ = c4a.row_integrity_a(_store({U: rows}), t)
    u = integ["units"][U]
    assert integ["ok"] is True and u["integrity_ok"] is True and u["structural"] == []
    assert sorted(u["legit_incomplete"]) == sorted(x["task_id"] for x in t[100:])


def test_t07_c2_a_row_whose_unit_differs_from_the_plan_is_a_row_error_and_the_original_row_is_kept(arrays):
    """[RED 골격 실패 — row_integrity_a] (v3 — C2) 미완 행에 계획과 다른 `unit` 이 있으면 구조적 행 오류 · 원행은 그대로 · `unit` 이 없는 미완 행은 계획
    unit 으로 분류 (완료 행의 다른 unit 도 먼저 비교해 오류)."""
    U = "J_V|A0|8"
    t = _tasks([U], arrays)
    rows = [_done(x, 0.0) for x in t[:120]] + [_ns(x, STOP) for x in t[120:]]
    rows[121]["unit"] = "J_V|A1|8"
    rows[5]["unit"] = "J_V|A2|8"
    before = copy.deepcopy(rows)
    store = _store({U: rows})
    integ = c4a.row_integrity_a(store, t)
    u = integ["units"][U]
    kinds = {(e["kind"], e["task_id"]) for e in u["structural"]}
    assert ("unit_mismatch", t[121]["task_id"]) in kinds and ("unit_mismatch", t[5]["task_id"]) in kinds
    assert u["integrity_ok"] is False
    assert store["phase_a"][U] == before                             # 원행 그대로 — 계획값으로 덮어쓰지 않는다 (STORE_A 는 원문)
    assert all("unit" not in r for r in store["phase_a"][U][122:])
    assert t[122]["task_id"] in u["legit_incomplete"]


def _fab_runner(seen, invalid_units=()):
    """Phase A 작업을 돌리지 않고 필드가 갖춰진 완료 행을 만드는 실행기 (최적화 · fork 0) — 받은 계획 task 를 seen 에 모은다."""
    def runner(tasks, ctx, task_fn):
        assert task_fn is h.run_phase_a
        seen.extend(tasks)
        bad = {"witness": "invalid:NONFINITE", "value": float("nan")}
        return {"states": [_done(t, 0.0, **(bad if t["unit"] in invalid_units else {})) for t in tasks], "global_stop": None}
    return runner


def test_t08_legitimate_not_runs_are_counted_with_reasons_and_are_not_errors(arrays):
    """[RED 골격 실패 — counts_a] 정당한 미실행 (ENDPOINT_GATE · JD_EMPTY_MASK · RHO_PRECONDITION) 은 이유와 함께 세고 오류가 아니다."""
    empty = c4a.counts_a(hb.new_store())
    assert empty["identities"] == {"units": True, "runs": True} and empty["not_run"] == {}
    seen = []
    models = {r: {"dVdQ_exp_interp": np.full(8, 0.2)} for r in range(11)}
    models[1] = {"dVdQ_exp_interp": np.full(8, 0.9)}                # 빈 마스크 → 그 셀의 J_D · ρ 미실행
    names = ["J_Vs|A0|0", "J_D|A0|1", "rho|A0|1", "J_V|A0|2", "J_D|A0|2", "rho|A0|2"]
    store = hb.new_store()
    hb.stage_a(names, _ctx(models=models), _fab_runner(seen, invalid_units=("J_D|A0|2",)), store, arrays, n_workers=4)
    cnt = c4a.counts_a(store)
    assert {u: v["category"] for u, v in cnt["not_run"].items()} == {
        "J_Vs|A0|0": "NOT_RUN:ENDPOINT_GATE", "J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": "NOT_RUN:JD_EMPTY_MASK",
        "rho|A0|2": "NOT_RUN:RHO_PRECONDITION"}
    assert all(isinstance(v["reason"], str) and v["reason"] for v in cnt["not_run"].values())
    assert cnt["identities"] == {"units": True, "runs": True}
    pa = cnt["plan_counts"]["phase_a"]
    assert pa["not_run"] == {"NOT_RUN:ENDPOINT_GATE": 1, "NOT_RUN:JD_EMPTY_MASK": 2, "NOT_RUN:RHO_PRECONDITION": 1}
    assert (pa["unaccounted_units"], pa["unaccounted_runs"], pa["row_count_mismatch"]) == ([], 0, 0)
    integ = c4a.row_integrity_a(store, seen)
    assert integ["ok"] is True and set(integ["units"]) == {"J_V|A0|2", "J_D|A0|2"}
    assert c4a.validity_a(**_parts(integrity=integ, counts=pa))["valid"] is True


# ======================================================================== T09 · T10 — wave · 지속 전역 중지 · 공통 절대 마감
def test_t09_a_wave_1_global_stop_publishes_store_a_once_with_no_rho_entry_and_one_supervisor_line(tmp_path, arrays, monkeypatch):
    """[RED 골격 실패 — execute_a] wave 1 전역 중지 → STORE_A 가 finally 에서 한 번 게시 · ρ 진입 없음 · SUPERVISOR_A 1 줄 (runner_a 호출 1) · 수 정합
    (C1 · N4)."""
    spy = _Spy(c4a.publish_store_a)
    monkeypatch.setattr(c4a, "publish_store_a", spy)
    prep = _prep(tmp_path, ["J_V|A0|0", "J_D|A0|0", "rho|A0|0"], arrays)
    fake = FakeSupervise(lambda k, tasks, kw: _sup([_ns(t, STOP) for t in tasks], global_stop=STOP, measure=kw["limits"]["measure"]))
    c4a.execute_a(prep, t_a0=0.0, clock=_Clock(10.0), supervise=fake, disk_sample=_disk_ok)
    out = prep["out"]
    assert len(fake.calls) == 1 and spy.n == 1
    assert len(_lines(out / "SUPERVISOR_A.jsonl")) == 1
    sb = (out / "STORE_A.json").read_bytes()
    doc = c4a.load_store_a(out / "STORE_A.json", _sha(sb))
    assert doc["not_run"]["rho|A0|0"]["category"] == "NOT_RUN:RHO_PRECONDITION" and "rho|A0|0" not in doc["phase_a"]
    assert STOP in doc["not_run"]["rho|A0|0"]["reason"]
    assert [e["reason"] for e in doc["events"] if e["kind"] == "global_stop"] == [STOP]
    end = json.loads((out / "END_RECORD.json").read_text(encoding="utf-8"))
    assert end["store_publish"]["ok"] is True and end["store_publish"]["sha256"] == _sha(sb)
    counts = json.loads((out / "COUNTS.json").read_text(encoding="utf-8"))
    assert counts["identities"] == {"units": True, "runs": True}
    pa = counts["plan_counts"]["phase_a"]
    assert (pa["planned_units"], pa["run_units"], pa["not_run"]) == (3, 2, {"NOT_RUN:RHO_PRECONDITION": 1})
    assert pa["run_states"] == {"NOT_STARTED": 256} and pa["global_stops"] == [STOP]


def test_t10_a_stop_inside_a_rho_wave_leaves_the_later_rho_unrun_and_every_wave_measures_to_the_same_deadline(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] ρ wave 안 중지 → 뒤 ρ 는 NOT_RUN:RHO_PRECONDITION · 둘째 wave 의 measure = 같은 절대 마감까지의 잔여
    (새 예산 아님) (N4)."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        clk.now += 50.0
        if k == 1:
            return _complete_plan(k, tasks, kw)
        return _sup([_ns(t, STOP) for t in tasks], global_stop=STOP, measure=kw["limits"]["measure"])
    fake = FakeSupervise(plan)
    runner = _runner(tmp_path, fake, clk, d_meas=10_000.0)
    store = hb.new_store()
    with pytest.raises(h.HStop):
        hb.stage_a(["J_V|A0|0", "J_D|A0|0", "rho|A0|0", "J_V|A0|1", "J_D|A0|1", "rho|A0|1"], _ctx(), runner, store, arrays, n_workers=4)
    assert len(fake.calls) == 2
    assert store["not_run"]["rho|A0|1"]["category"] == "NOT_RUN:RHO_PRECONDITION" and "rho|A0|1" not in store["phase_a"]
    assert [c["t0"] for c in fake.calls] == [100.0, 150.0]
    assert [c["limits"]["measure"] for c in fake.calls] == [9900.0, 9850.0]
    for c in fake.calls:
        assert c["t0"] + c["limits"]["measure"] == pytest.approx(10_000.0, abs=1e-9)
        assert {k: v for k, v in c["limits"].items() if k != "measure"} == c4a.LIMITS_A
        assert isinstance(c["stop_rule"], c4a.StopRule_A) and c["stop_rule"].deadline_rel == c["limits"]["measure"]
        assert c["n_workers"] == 4 and [str(x) for x in c["out_roots"]] == [str(tmp_path)] and str(c["free_path"]) == str(tmp_path)
    rec = runner.record()
    assert rec["calls"] == rec["supervisor_lines"] == len(_lines(tmp_path / "SUPERVISOR_A.jsonl")) == 2


def test_t10_a_wave_with_at_most_60_s_left_is_not_started(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] 잔여 ≤ 60 s 면 시작 안 함 (N4) — supervise 를 부르지 않고 모든 task NOT_STARTED · 사유 '단계 경계 — 남은
    측정 시간' · 그 호출도 SUPERVISOR_A 한 줄 (supervise_called false)."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        clk.now = 940.0                                              # 다음 호출의 잔여 = 1000 − 940 = 60 s
        return _complete_plan(k, tasks, kw)
    fake = FakeSupervise(plan)
    runner = _runner(tmp_path, fake, clk, d_meas=1000.0)
    runner(_tasks(["J_V|A0|0"], arrays), _ctx(), h.run_phase_a)
    out = runner(_tasks(["J_D|A0|0"], arrays, start_id=128), _ctx(), h.run_phase_a)
    assert len(fake.calls) == 1
    assert all(s["state"] == "NOT_STARTED" and s["interrupt_reason"].startswith("단계 경계 — 남은 측정 시간") for s in out["states"])
    assert isinstance(out["global_stop"], str) and out["global_stop"].startswith("단계 경계 — 남은 측정 시간")
    lines = _lines(tmp_path / "SUPERVISOR_A.jsonl")
    assert len(lines) == 2 and [x["supervise_called"] for x in lines] == [True, False]
    clk2 = _Clock(939.5)                                              # 대조 — 잔여 60.5 s 면 시작한다
    (tmp_path / "b").mkdir()
    fake2 = FakeSupervise(_complete_plan)
    _runner(tmp_path / "b", fake2, clk2, d_meas=1000.0)(_tasks(["J_V|A0|0"], arrays), _ctx(), h.run_phase_a)
    assert len(fake2.calls) == 1 and fake2.calls[0]["limits"]["measure"] == 60.5


@pytest.mark.parametrize("case", ["owned_alive_after_1", "drain_ok_false"])
def test_t10_live_workers_or_a_failed_drain_with_no_global_stop_become_a_persistent_string_stop(tmp_path, arrays, case):
    """[RED 골격 실패 — RunnerA.__init__] (v3 — N4 cleanup_gate) 가짜 supervise 가 global_stop None + owned_alive_after 1 (또는 drain_ok false) →
    runner_a 가 문자열 중지를 돌려준다 · 뒤 ρ 는 실행 없이 분류 · supervise 호출 수 1 · 걸린 runner_a 를 직접 다시 불러도 supervise 0 · 모두
    NOT_STARTED · 유효성 false."""
    clk = _Clock(100.0)
    bad = {"alive": 1} if case == "owned_alive_after_1" else {"drain_ok": False}
    fake = FakeSupervise(lambda k, tasks, kw: _sup([_done(t, kw["t0"]) for t in tasks], measure=kw["limits"]["measure"], **bad))
    runner = _runner(tmp_path, fake, clk)
    store = hb.new_store()
    with pytest.raises(h.HStop):
        hb.stage_a(["J_V|A0|0", "J_D|A0|0", "rho|A0|0"], _ctx(), runner, store, arrays, n_workers=4)
    assert len(fake.calls) == 1
    assert store["not_run"]["rho|A0|0"]["category"] == "NOT_RUN:RHO_PRECONDITION" and "rho|A0|0" not in store["phase_a"]
    stops = [e["reason"] for e in store["events"] if e["kind"] == "global_stop"]
    assert len(stops) == 1 and stops[0].startswith("runner_a 사후 검사 — P1")
    again = runner(_tasks(["J_V|A1|0"], arrays, start_id=10_000), _ctx(), h.run_phase_a)
    assert len(fake.calls) == 1 and again["global_stop"] == stops[0]
    assert all(s["state"] == "NOT_STARTED" and s["interrupt_reason"].startswith("지속 전역 중지 — ") for s in again["states"])
    rec = runner.record()
    assert rec["ok"] is False and rec["persistent_stop"] == stops[0] and rec["calls"] == rec["supervisor_lines"] == 2
    assert rec["supervise_calls"] == 1 and any(p["check"] == "P1" for p in rec["post_checks"])
    v = c4a.validity_a(**_parts(runner=rec))
    assert v["valid"] is False and any(r.startswith("runner_a") for r in v["reasons"])


# ======================================================================== T11 — 상한 있는 경고 기록기 · 집계
FAKE_UTIL = '''
import numpy as np


def dVdQ_hc(V_PE_hc, q_PE_hc, V_NE_hc, q_NE_hc, m_P, m_N, d_P, d_N, interp_len=300):
    q = np.linspace(-0.5, 5.0, 50)
    return q, q, q, q, q, q, q, q


def objective_fun(x, Model, halfcell):
    d = np.asarray(x, dtype=float) - np.array([0.9, 0.8, 0.3, 0.1])
    return np.array([0.0, float(d @ d) + 1e-6, 0.0, float(np.abs(d).sum()) + 1e-6])
'''


@pytest.fixture
def fake_util(tmp_path):
    """가짜 util 을 파일로 써서 경로로 적재 (보존 util 사본 · 자료 0) · Phase A ctx."""
    p = tmp_path / "fake_util_LFP_c4a.py"
    p.write_text(FAKE_UTIL, encoding="utf-8")
    loader = importlib.machinery.SourceFileLoader(f"fake_util_c4a_{tmp_path.name}", str(p))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    model = lambda: {"Q_exp_interp": np.linspace(0.0, 3.0, 100), "V_exp_interp": np.linspace(2.0, 3.6, 100),   # noqa: E731
                     "dVdQ_exp_interp": np.full(100, 0.2)}
    ctx = {"util": mod, "util_file": str(p.resolve()), "models": {r: model() for r in range(11)}, "halfcell": [None] * 4,
           "options": dict(h.DRY_OPTIONS), "gates": {r: {"accepted": False} for r in range(11)}, "denominators": {}}
    return SimpleNamespace(mod=mod, ctx=ctx)


def _a_task():
    return {"task_id": 0, "run_id": 0, "unit": "J_V|A0|3", "objective": "J_V", "region": "A0", "row": 3, "seed": 0, "start_index": 0,
            "x0": [0.9, 0.8, 0.3, 0.1], "worker": 0}


def _warning_minimize(monkeypatch, texts, *, raise_after=None):
    """경고를 차례로 내고 (목적 호출 0) x0 를 돌려주거나 raise_after 를 올리는 가짜 minimize (실제 COBYQA 0)."""
    import scipy.optimize as so

    def fake_min(fun, x0, **kw):
        for cat, text in texts:
            warnings.warn(text, cat)
        if raise_after is not None:
            raise raise_after
        return SimpleNamespace(x=np.asarray(x0, dtype=float), fun=0.5, status=0, success=True, message="fake status", nfev=0, nit=1)
    monkeypatch.setattr(so, "minimize", fake_min)


def _show(box, text, cat=UserWarning):
    box.show(cat(text), cat, __file__, 1)


def test_t11_the_recorder_keeps_20_keys_counts_overflow_and_reports_a_lower_bound(tmp_path):
    """[RED 골격 실패 — _WarnBox.__init__] 키 20 상한 · overflow 수 · `distinct_exact` false 와 하한 (N3) — 잘림 없는 키 20 + 새 키 하나 더 →
    overflow 1 · distinct 21 (하한) · exact false."""
    box = h._WarnBox()
    for i in range(20):
        _show(box, f"w{i:02d}")
    assert box.fields() == {"warnings": sorted(f"UserWarning: w{i:02d}" for i in range(20)), "warnings_n_total": 20,
                            "warnings_n_distinct": 20, "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0}
    _show(box, "w20")
    _show(box, "w00")
    f = box.fields()
    assert (f["warnings_n_total"], f["warnings_n_distinct"], f["warnings_n_overflow"], f["warnings_n_truncated"]) == (22, 21, 1, 0)
    assert f["warnings_distinct_exact"] is False and len(f["warnings"]) == 20 and "UserWarning: w20" not in f["warnings"]
    assert box.counts["UserWarning: w00"] == 2 and box.unknown_option is False


def test_t11_truncation_at_240_bytes_and_a_prefix_collision_make_the_distinct_count_inexact():
    """[RED 골격 실패 — _WarnBox.__init__] 240 B 잘림 수 · (v3 — N3 distinct) 접두사 충돌 (앞 240 B 같고 뒤만 다른 둘) → 키 1 · 잘림 2 ·
    overflow 0 · distinct 1 · exact false · 다중 바이트 문자는 끊지 않는다."""
    box = h._WarnBox()
    base = "x" * 300
    _show(box, base + "A")
    _show(box, base + "B")
    key = ("UserWarning: " + base)[:240]
    assert list(box.counts) == [key] and box.counts[key] == 2
    f = box.fields()
    assert (f["warnings_n_total"], f["warnings_n_distinct"], f["warnings_n_overflow"], f["warnings_n_truncated"]) == (2, 1, 0, 2)
    assert f["warnings_distinct_exact"] is False and f["warnings"] == [key]
    kb = h._WarnBox()
    text = "가" * 200
    _show(kb, text)
    (k,) = list(kb.counts)
    assert ("UserWarning: " + text).startswith(k) and 240 - 3 < len(k.encode("utf-8")) <= 240 and kb.n_truncated == 1


def test_t11_the_recorder_retains_only_its_five_slots_with_at_most_20_keys_of_240_bytes():
    """[RED 골격 실패 — _WarnBox.__init__] (v3 — N3 retained_bytes) 보관 객체 개수 (키 ≤ 20 · 각 키 ≤ 240 B · 키별 계수 ≤ 20 · 스칼라 셋 · 표지
    하나) — 바이트 총량은 단언하지 않는다."""
    box = h._WarnBox()
    for i in range(100):
        _show(box, f"{i:03d}" + "y" * 400)
    assert type(box).__slots__ == ("counts", "n_total", "n_overflow", "n_truncated", "unknown_option") and not hasattr(box, "__dict__")
    assert len(box.counts) == 20 and all(len(k.encode("utf-8")) <= 240 for k in box.counts)
    assert sum(len(k.encode("utf-8")) for k in box.counts) <= 20 * 240
    assert all(type(v) is int for v in box.counts.values())
    assert [type(box.n_total), type(box.n_overflow), type(box.n_truncated), type(box.unknown_option)] == [int, int, int, bool]
    assert (box.n_total, box.n_overflow, box.n_truncated) == (100, 80, 100)


def test_t11_a_late_unknown_option_after_the_key_cap_is_still_a_structural_stop(fake_util, monkeypatch):
    """[RED 골격 실패 — _WarnBox.__init__] 키 상한 뒤의 늦은 Unknown solver options → 구조 중지 (판정은 기록기의 표지 — 저장 키가 아니다) · partial
    에 그 시점의 여섯 필드."""
    import scipy.optimize as so
    box = h._WarnBox()
    for i in range(20):
        _show(box, f"w{i:02d}")
    _show(box, UNKNOWN, so.OptimizeWarning)
    assert box.unknown_option is True and box.n_overflow == 1 and not any("Unknown solver options" in k for k in box.counts)
    _warning_minimize(monkeypatch, [(UserWarning, f"w{i:02d}") for i in range(20)] + [(so.OptimizeWarning, UNKNOWN)])
    with pytest.raises(mon.Structural) as ei:
        h.run_phase_a(_a_task(), fake_util.ctx)
    assert ei.value.info["type"] == "OptimizeWarning"
    part = ei.value.partial
    assert {k: part[k] for k in SIX} == {"warnings": sorted(f"UserWarning: w{i:02d}" for i in range(20)), "warnings_n_total": 21,
                                         "warnings_n_distinct": 21, "warnings_distinct_exact": False, "warnings_n_overflow": 1,
                                         "warnings_n_truncated": 0}
    assert part["n_eval"] == 0


def test_t11_an_early_structural_error_partial_keeps_the_warning_counts_at_that_point(fake_util, monkeypatch):
    """[RED 골격 실패 — _WarnBox.__init__] 조기 구조 오류 (최적화 중 우리 코드의 예외) partial 에 그 시점 계수 (0 으로 채우지 않음)."""
    box = h._WarnBox()
    for t in ("a", "b", "a"):
        _show(box, t)
    want = box.fields()
    assert want == {"warnings": ["UserWarning: a", "UserWarning: b"], "warnings_n_total": 3, "warnings_n_distinct": 2,
                    "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0}
    _warning_minimize(monkeypatch, [(UserWarning, "a"), (UserWarning, "b"), (UserWarning, "a")],
                      raise_after=RuntimeError("가짜 구조 오류 (우리 코드 — 시험)"))
    with pytest.raises(mon.Structural) as ei:
        h.run_phase_a(_a_task(), fake_util.ctx)
    assert ei.value.info["kind"] == "structural" and ei.value.info["type"] == "RuntimeError"
    assert {k: ei.value.partial[k] for k in SIX} == want


def _wrow(keys, *, n_total, exact, truncated):
    return {"state": "COMPLETED", "warnings": sorted(keys), "warnings_n_total": n_total, "warnings_n_distinct": len(keys) + int(not exact),
            "warnings_distinct_exact": exact, "warnings_n_overflow": int(not exact), "warnings_n_truncated": truncated}


def test_t11_the_run_aggregate_caps_truncated_keys_at_50_and_says_reevaluation_warnings_are_not_counted():
    """[RED 골격 실패 — warnings_summary_a] 집계 50 상한 · "재평가 경고 미집계" (N3) · (v3) 집계의 '잘린 키 기준' 표지."""
    rows = []
    for r in range(6):
        keys = [f"r{r}_k{i}" for i in range(10)] + (["A_common"] if r < 3 else [])
        rows.append(_wrow(keys, n_total=len(keys) + r, exact=(r % 2 == 0), truncated=r))
    agg = c4a.warnings_summary_a(rows)
    assert len(agg["keys"]) == 50 and agg["keys_overflow"] == 11 and agg["keys"]["A_common"] == 3
    assert agg["distinct_truncated_keys"] == {"label": "잘린 키 (≤ 240 B) 기준 고유 수", "value": 61}
    assert agg["rows_inexact"] == 3 and agg["n_truncated_sum"] == 15 and agg["n_total_sum"] == sum(r["warnings_n_total"] for r in rows)
    assert agg["reeval_warnings"] == "미집계 (stderr)" and "행마다 저장된 키" in agg["scope"]


# ======================================================================== T12 — StopRule_A · N5 판정 함수
def _snap(now, started, done, planned):
    return {"now_rel": now, "started": dict(started), "done": {k: dict(v) for k, v in done.items()}, "progress": {t: 0 for t in planned},
            "planned": list(planned)}


def _d(wall, n_eval=1024, termination="converged"):
    return {"wall": wall, "n_eval": n_eval, "termination": termination}


def _rule(task_unit, deadline=1000.0):
    return c4a.StopRule_A(1, task_unit, 1024, n_workers=4, unit_limit_s=900, deadline_rel=deadline)


def test_t12_the_single_n5_judgment_classifies_samples_solver_error_exclusions_and_format_errors():
    """[RED 골격 실패 — cost_sample_judgment] 0 평가 solver_error 는 표본 제외 · 비유한 / 음수 wall · bool n_eval → 형식 오류 (N5 · 판정 함수 하나)."""
    J = h.cost_sample_judgment
    ok = J({"termination": "converged", "wall": 2.0, "n_eval": 8})
    assert ok["class"] == "eligible" and ok["c"] == 0.25 and ok["format_ok"] is True
    assert J({"termination": "budget", "wall": 0.0, "n_eval": 3})["class"] == "eligible"
    se = J({"termination": "solver_error", "wall": 0.01, "n_eval": 0})
    assert se["class"] == "excluded_solver_error" and se["c"] is None and se["format_ok"] is True
    bad_se = J({"termination": "solver_error", "wall": 0.01, "n_eval": True})
    assert bad_se["class"] == "excluded_solver_error" and bad_se["format_ok"] is False
    for bad in ({"wall": float("nan"), "n_eval": 5}, {"wall": float("inf"), "n_eval": 5}, {"wall": -0.5, "n_eval": 5}, {"wall": None, "n_eval": 5},
                {"wall": True, "n_eval": 5}, {"wall": 1.0, "n_eval": 0}, {"wall": 1.0, "n_eval": -2}, {"wall": 1.0, "n_eval": True},
                {"wall": 1.0, "n_eval": 2.0}):
        for term in ("converged", "budget"):
            j = J({"termination": term, **bad})
            assert j["class"] == "format_error" and j["format_ok"] is False and j["c"] is None and isinstance(j["reason"], str)


@pytest.mark.parametrize("bad", ["nan_wall", "negative_wall", "bool_n_eval", "zero_n_eval"])
def test_t12_a_malformed_normal_return_row_is_a_string_reason_not_a_structural_error(bad):
    """[RED 골격 실패 — StopRule_A.__init__] 비유한 / 음수 wall · bool n_eval · 0 평가 정상 행 → 문자열 사유 (구조 오류 아님 — apply_rule 의 예외
    분류와 섞이지 않는다)."""
    rule = _rule({0: "J_V|A0|9", 1: "J_V|A0|10"})
    rows = {"nan_wall": _d(float("nan")), "negative_wall": _d(-1.0), "bool_n_eval": _d(1.0, n_eval=True), "zero_n_eval": _d(1.0, n_eval=0)}
    ev = {"structural": []}
    r = mon.apply_rule(rule, _snap(10.0, {0: 1.0, 1: 2.0}, {0: rows[bad]}, [0, 1]), ev)
    assert ev["structural"] == [] and isinstance(r, str) and r.startswith("비용 표본 형식 오류 — task 0")


def test_t12_eligible_7_does_not_judge_and_8_does():
    """[RED 골격 실패 — StopRule_A.__init__] 적격 7 / 8 경계 (wave 안 누적 · tick 마다 다시)."""
    planned = list(range(16))
    tu = {t: f"u{t}" for t in planned}
    r7 = _rule(tu)(_snap(100.0, {t: 90.0 for t in range(7)}, {t: _d(1.0, n_eval=1) for t in range(7)}, planned))
    assert r7 is None
    r8 = _rule(tu)(_snap(100.0, {t: 90.0 for t in range(8)}, {t: _d(1.0, n_eval=1) for t in range(8)}, planned))
    assert isinstance(r8, str) and r8.startswith("비용 중단 — ")


def test_t12_the_upper_median_and_the_strict_comparison_decide_the_cost_stop():
    """[RED 골격 실패 — StopRule_A.__init__] 위쪽 중앙 (0-기반 ⌊n/2⌋) · 엄격한 > — c = k/1024 (k = 1…8) · 남은 8 · maxfev 1024 · 작업자 4 → 위쪽 중앙
    5/1024 이면 now + 10 · 990 → 1000 (같음 — 멈추지 않음) · 991 → 1001 > 1000 (아래 중앙 4/1024 · 평균 4.5/1024 면 991 에서도 ≤ 1000)."""
    planned = list(range(16))
    tu = {t: f"u{t}" for t in planned}
    started = {t: 960.0 for t in range(8)}
    done = {t: _d(float(t + 1)) for t in range(8)}
    rule = _rule(tu)
    assert rule(_snap(990.0, started, done, planned)) is None
    r = rule(_snap(991.0, started, done, planned))
    assert isinstance(r, str) and r.startswith("비용 중단 — ")


def test_t12_zero_evaluation_solver_error_rows_are_not_cost_samples():
    """[RED 골격 실패 — StopRule_A.__init__] 0 평가 solver_error 는 표본 제외 (0 으로 나누지 않음 · 완료로 센다) · 평가가 있는 solver_error 도 표본이
    아니다 (적격 7 + solver_error 1 → 판정 없음)."""
    planned = list(range(20))
    tu = {t: f"u{t}" for t in planned}
    done = {t: _d(float(t + 1)) for t in range(8)}
    done.update({t: _d(0.5, n_eval=0, termination="solver_error") for t in range(8, 12)})
    started = {t: 960.0 for t in range(12)}
    rule = _rule(tu)
    assert rule(_snap(990.0, started, done, planned)) is None        # 남은 20 − 12 = 8 → 같은 투영 1000.0
    r = rule(_snap(991.0, started, done, planned))
    assert isinstance(r, str) and r.startswith("비용 중단 — ")
    done7 = {t: _d(1.0, n_eval=1) for t in range(7)}
    done7[7] = _d(1.0, n_eval=5, termination="solver_error")
    assert _rule(tu)(_snap(100.0, {t: 90.0 for t in range(8)}, done7, planned)) is None


def test_t12_a_unit_past_900_s_in_progress_is_a_reason_and_its_origin_is_the_snapshot_start():
    """[RED 골격 실패 — StopRule_A.__init__] unit 900 s 초과 → 사유 · (v3 — d) 첫 시작은 snapshot `started` (원점 0 이 아니다)."""
    U = "J_V|A0|9"
    rule = _rule({0: U, 1: U, 2: "J_V|A1|9"})
    snap = lambda now: _snap(now, {0: 100.0}, {}, [0, 1, 2])         # noqa: E731
    assert rule(snap(999.5)) is None                                 # 899.5 ≤ 900
    r = rule(snap(1000.5))
    assert isinstance(r, str) and f"unit {U} 900 s 초과 (진행 중)" in r


def test_t12_late_completion_is_judged_by_the_tick_that_first_observes_it():
    """[RED 골격 실패 — StopRule_A.__init__] (v3 — N4 late_completion) 가짜 시계 snapshot: (a) 899.8 진행 중 → 사유 없음 · 다음 tick 900.8 에 마지막 완료
    (started + wall = 900.5) → '900 s 초과 (완료 하한)' (b) started + wall = 899.9 인데 처음 관측이 900.3 → '900 s 미확인'."""
    U = "J_V|A0|9"
    st = {0: 0.0, 1: 1.0}
    rule = _rule({0: U, 1: U})
    assert rule(_snap(899.8, st, {0: _d(10.0)}, [0, 1])) is None
    r = rule(_snap(900.8, st, {0: _d(10.0), 1: _d(899.5)}, [0, 1]))
    assert isinstance(r, str) and f"unit {U} 900 s 초과 (완료 하한)" in r
    r = _rule({0: U, 1: U})(_snap(900.3, st, {0: _d(10.0), 1: _d(898.9)}, [0, 1]))
    assert isinstance(r, str) and f"unit {U} 900 s 미확인 (완료 관측 지연)" in r


def test_t12_a_unit_closed_when_its_last_completion_is_seen_by_900_s_is_not_examined_again():
    """[RED 골격 실패 — StopRule_A.__init__] (v3 — c) 899.95 에 마지막 완료 관측 → 닫힘 · 뒤 tick 에서 다시 보지 않음 (닫힌 unit 은 다시 보지 않는다)."""
    U = "J_V|A0|9"
    st = {0: 0.0, 1: 1.0}
    done = {0: _d(10.0), 1: _d(800.0)}
    rule = _rule({0: U, 1: U})
    assert rule(_snap(899.95, st, done, [0, 1])) is None
    assert rule(_snap(5000.0, st, done, [0, 1])) is None             # 다시 보면 '미확인' 이 될 snapshot
    assert U in rule.record()["closed_units"]
    r = _rule({0: U, 1: U})(_snap(5000.0, st, done, [0, 1]))         # 대조 — 처음 관측이 5000 이면 미확인
    assert isinstance(r, str) and f"unit {U} 900 s 미확인" in r


# ======================================================================== T13 — STORE_A 한 번 게시
def _small_store():
    store = hb.new_store()
    store["planned_units"] = ["J_V|A0|0", "rho|A0|0"]
    store["phase_a"]["J_V|A0|0"] = [{"task_id": 0, "state": "NOT_STARTED", "worker": 0, "t_start_rel": None, "interrupt_reason": STOP}]
    store["not_run"]["rho|A0|0"] = {"category": "NOT_RUN:RHO_PRECONDITION", "reason": f"선행 미완 — {STOP}"}
    store["events"].append({"seq": 1, "kind": "global_stop", "key": "phase_a wave 1", "reason": STOP})
    store.update(seq=1, next_task_id=128)
    return store


def test_t13_store_a_round_trips_and_is_published_exclusively(tmp_path):
    """[RED 골격 실패 — publish_store_a] 왕복 일치 · 배타 게시 (대상이 있으면 실패 · 덮어쓰지 않음) · 반환 sha = 게시한 바이트 (C1)."""
    store, integ = _small_store(), {"ok": True, "units": {}}
    pub = c4a.publish_store_a(tmp_path, store, integrity=integ, options=OPTIONS_META)
    p = tmp_path / "STORE_A.json"
    b = p.read_bytes()
    assert pub["ok"] is True and pub["error"] is None and pub["sha256"] == _sha(b) and pub["bytes"] == len(b)
    doc = c4a.load_store_a(p, pub["sha256"])
    assert {k: doc[k] for k in c4a.STORE_A_KEYS} == json.loads(json.dumps({k: store[k] for k in c4a.STORE_A_KEYS}))
    assert doc["row_integrity"] == integ
    with pytest.raises(c4a.C4AStop):
        c4a.load_store_a(p, "0" * 64)
    pub2 = c4a.publish_store_a(tmp_path, dict(store, seq=999), integrity=integ, options=OPTIONS_META)
    assert pub2["ok"] is False and isinstance(pub2["error"], str) and p.read_bytes() == b


def test_t13_a_write_failure_is_not_retried_and_makes_the_run_invalid(tmp_path):
    """[RED 골격 실패 — publish_store_a] 쓰기 실패 → 예외 없이 실패 반환 (재시도 · 덮어쓰기 없음) · 유효성 false."""
    target = tmp_path / "not_a_folder"
    target.write_bytes(b"a file where the output folder should be")
    pub = c4a.publish_store_a(target, _small_store(), integrity={"ok": True, "units": {}}, options=OPTIONS_META)
    assert pub["ok"] is False and isinstance(pub["error"], str) and pub["sha256"] is None
    assert target.read_bytes() == b"a file where the output folder should be"
    v = c4a.validity_a(**_parts(store_publish=pub))
    assert v["valid"] is False and any(r.startswith("STORE_A") for r in v["reasons"])


def test_t13_end_record_carries_the_published_sha_and_a_failed_publish_is_attempted_once(tmp_path, arrays, monkeypatch):
    """[RED 골격 실패 — execute_a] END_RECORD 의 sha (C1) · 게시는 finally 에서 한 번 — 실패해도 다시 하지 않는다 · 유효성 false."""
    spy = _Spy(c4a.publish_store_a)
    monkeypatch.setattr(c4a, "publish_store_a", spy)
    ok = _prep(tmp_path / "ok", ["J_V|A0|0"], arrays)
    c4a.execute_a(ok, t_a0=0.0, clock=_Clock(10.0), supervise=FakeSupervise(_complete_plan), disk_sample=_disk_ok)
    end = json.loads((ok["out"] / "END_RECORD.json").read_text(encoding="utf-8"))
    assert spy.n == 1 and end["store_publish"]["ok"] is True
    assert end["store_publish"]["sha256"] == _sha((ok["out"] / "STORE_A.json").read_bytes())
    bad = _prep(tmp_path / "bad", ["J_V|A0|0"], arrays)
    (bad["out"] / "STORE_A.json").write_bytes(b"already here")
    res = c4a.execute_a(bad, t_a0=0.0, clock=_Clock(10.0), supervise=FakeSupervise(_complete_plan), disk_sample=_disk_ok)
    assert spy.n == 2 and (bad["out"] / "STORE_A.json").read_bytes() == b"already here"
    end2 = json.loads((bad["out"] / "END_RECORD.json").read_text(encoding="utf-8"))
    assert end2["store_publish"]["ok"] is False and end2["store_publish"]["error"]
    assert res["validity"]["valid"] is False and any(r.startswith("STORE_A") for r in res["validity"]["reasons"])


# ======================================================================== T14 — launcher_a · 실행 승인 결속 · 정리 · 원근거
def _pairs(argv):
    return {a: argv[i + 1] for i, a in enumerate(argv[:-1]) if a.startswith("--")}


def test_t14_the_child_argv_is_fixed_and_carries_the_execution_request_not_the_implementation_request(tmp_path):
    """[RED 골격 실패 — build_argv] argv 고정 · 승인 인자는 실행 요청서 (§4-2) — 이 구현 요청서가 아니다."""
    ev, prefix = tmp_path / "ev", tmp_path / "work" / "pycache" / "x"
    kw = dict(py=Path("/py-fixture"), bms=tmp_path / "bms", venv=tmp_path / "venv", seal=tmp_path / "seal", data=tmp_path / "data",
              arrays=tmp_path / "arrays", sources=tmp_path / "S.json", sources_sha256="1" * 64,
              execution_request=tmp_path / "bms" / "docs" / "REQ.md", execution_request_sha256="2" * 64, seal_manifest_sha256="3" * 64,
              work=tmp_path / "work")
    a1 = L.build_argv(ev, "§151", prefix, **kw)
    assert a1 == L.build_argv(ev, "§151", prefix, **kw)
    assert a1[:5] == ["/py-fixture", "-I", "-B", "-X", f"pycache_prefix={prefix}"]
    assert a1[5] == str(tmp_path / "bms" / L.RUN_SCRIPT) and a1[6] == "run-a"
    p = _pairs(a1)
    assert p["--execution-request"] == str(kw["execution_request"]) and p["--execution-request-sha256"] == "2" * 64
    assert p["--approval-section"] == "§151" and p["--sources"] == str(kw["sources"]) and p["--sources-sha256"] == "1" * 64
    assert p["--out"] == str(ev / "run") and p["--evidence"] == str(ev)
    assert not any(IMPL_REQUEST in a for a in a1)
    a2 = L.build_argv(tmp_path / "ev2", "§152", prefix, **kw)
    diff = [i for i, (x, y) in enumerate(zip(a1, a2)) if x != y]
    assert len(a1) == len(a2) and diff and all(a1[i] == "§151" or a1[i].startswith(str(ev)) for i in diff)


def _request_text(binding) -> str:
    return ("# C4-A 실행 요청서 (fixture · 합성)\n\n결속 블록:\n\n```c4a-binding\n" + json.dumps(binding, ensure_ascii=False, sort_keys=True)
            + "\n```\n")


def _ledger_parts(blocks, *, extra=""):
    """원장 (fixture) 의 세 조각 — §150 (무관) · §151 (c4a-approval 블록들) · §152. §151 원문 = 둘째 조각의 바이트 그대로."""
    head = "# 원장 (fixture)\n\n## §150 무관한 절 (fixture)\n\n- 본문만 있다.\n\n"
    s151 = ("## §151 C4-A 실행 승인 (fixture)\n\n- 사용자 원문 \"실행 승인\" (fixture).\n\n"
            + "".join(f"```c4a-approval\n{json.dumps(b, ensure_ascii=False, sort_keys=True)}\n```\n\n" for b in blocks) + extra)
    tail = "## §152 다음 절 (fixture)\n\n- 끝.\n"
    return head, s151, tail


def _write_ledger(t, blocks):
    head, s151, tail = _ledger_parts(blocks)
    t.ledger.write_text(head + s151 + tail, encoding="utf-8")


def _tree_a(tmp, *, limits=None):
    """launcher_a 의 사전 대조가 통과하는 tmp 의 바른 기록 — 가짜 저장소 (목록 둘의 파일 · 목록 밖 실행 파일 둘) · 목록 둘 · 봉인 (lock 머리줄의
    env_profile sha) · 자료 · 입력 (P0 · 배열 MANIFEST · E3a 기록) · 실행 요청서 (c4a-binding = 소비값) · 원장 (§151 의 c4a-approval) · 증거 · 작업 ·
    빈 /proc. 입력의 시작 바이트는 launcher_a 의 `measure_inputs` 로 잰다 (이름 규칙은 c 에서 — 여기서는 여섯 종류의 sha 가 다 있는지만 본다)."""
    tmp.mkdir(parents=True, exist_ok=True)
    tmp = tmp.resolve()
    repo = tmp / "repo"
    bms = repo / "bms-balancing"
    (bms / "docs").mkdir(parents=True)
    content = {r: f"# {r} (대조용 가짜 · 실행하지 않음)\n".encode() for r in L.SOURCES_A_RELPATHS}
    content.update({r: f"# {r} (FRAME 가짜 · 실행하지 않음)\n".encode() for r in L.FRAME_RELPATHS})
    for r, b in content.items():
        (bms / r).parent.mkdir(parents=True, exist_ok=True)
        (bms / r).write_bytes(b)
    sources, frame = tmp / "lists" / "SOURCES_A.json", tmp / "lists" / "SOURCES_A_FRAME.json"
    s_sha = _write_list(sources, L.SOURCES_A_SCHEMA, {r: {"sha256": _sha(content[r]), "bytes": len(content[r])} for r in L.SOURCES_A_RELPATHS})
    f_sha = _write_list(frame, L.FRAME_SCHEMA, {r: {"sha256": _sha(content[r]), "bytes": len(content[r])} for r in L.FRAME_RELPATHS})
    extra_content = {k: f"# {k} (목록 밖 실행 파일 가짜)\n".encode() for k in L.EXTRA_EXECUTED}
    for k, b in extra_content.items():
        (repo / k).parent.mkdir(parents=True, exist_ok=True)
        (repo / k).write_bytes(b)
    extra = {k: {"sha256": _sha(b), "bytes": len(b)} for k, b in extra_content.items()}
    seal = tmp / "seal"
    seal.mkdir()
    lock = f"# REIL C6 lock — 대조용 가짜 (env_profile.py · 그 파일 sha256 {extra[L.ENV_PROFILE]['sha256']})\n# 둘째 줄\n".encode()
    (seal / L.C6_LOCK).write_bytes(lock)
    man = json.dumps({L.C6_LOCK: _sha(lock)}, sort_keys=True).encode()
    (seal / "MANIFEST.json").write_bytes(man)
    data = tmp / "data"
    data.mkdir()
    (data / "LFP_Data.xlsx").write_bytes(b"xlsx-bytes")
    (data / "util_LFP.py").write_bytes(b"util-bytes")
    data_files = {"LFP_Data.xlsx": {"sha256": _sha(b"xlsx-bytes"), "bytes": 10}, "util_LFP.py": {"sha256": _sha(b"util-bytes"), "bytes": 10}}
    p0 = tmp / "p0" / "P0_RESULT.json"
    p0.parent.mkdir()
    p0.write_bytes(b'{"p0": "fixture"}\n')
    arrays = tmp / "arrays"
    arrays.mkdir()
    (arrays / "MANIFEST.json").write_bytes(b'{"arrays": "fixture"}\n')
    e3a_run = tmp / "e3a_run"
    e3a_run.mkdir()
    for n in ("END_RECORD.json", "ROWS.json"):
        (e3a_run / n).write_bytes(f'{{"{n}": "fixture"}}\n'.encode())
    ev, work, proc = tmp / "ev", tmp / "work", tmp / "proc"
    ev.mkdir()
    proc.mkdir()
    inputs = L.measure_inputs(data=data, p0_result=p0, seal=seal, arrays=arrays, e3a_run=e3a_run)
    want = {_sha(b"xlsx-bytes"), _sha(b"util-bytes"), _sha(p0.read_bytes()), _sha(man), _sha((arrays / "MANIFEST.json").read_bytes())}
    want |= {_sha(x.read_bytes()) for x in e3a_run.iterdir()}
    assert want <= {e["sha256"] for e in inputs.values()} and all(set(e) >= {"sha256", "bytes"} for e in inputs.values())
    lim = dict(L.LIMITS_A if limits is None else limits)
    binding = {"approval_scope": L.APPROVAL_SCOPE, "sources_a": {"path": str(sources), "sha256": s_sha},
               "sources_a_frame": {"path": str(frame), "sha256": f_sha}, "inputs": inputs, "limits_a": lim, "times_s": dict(L.TIMES_S),
               "n_workers": L.N_WORKERS, "tick_s": L.TICK_S, "disk_every_s": L.DISK_EVERY_S,
               "paths": {"work": str(work), "data": str(data), "evidence": str(ev)}}
    request = bms / REQUEST_REL
    request.write_text(_request_text(binding), encoding="utf-8")
    rsha = _sha(request.read_bytes())
    approval = {"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": L.APPROVAL_SCOPE,
                "execution_request": {"path": REQUEST_REL, "sha256": rsha}, "user_text": "실행 승인 (fixture 원문)"}
    t = SimpleNamespace(tmp=tmp, repo=repo, bms=bms, sources=sources, s_sha=s_sha, frame=frame, f_sha=f_sha, extra=extra, seal=seal,
                        man_sha=_sha(man), lock_sha=_sha(lock), data=data, data_files=data_files, p0=p0, arrays=arrays, e3a_run=e3a_run,
                        ev=ev, work=work, proc=proc, limits=lim, binding=binding, request=request, request_sha=rsha, approval=approval,
                        ledger=bms / "docs" / "LEDGER_FIXTURE.md")
    _write_ledger(t, [approval])
    return t


class _FakeProc:
    pid = 4_194_000                                                   # 가짜 /proc 에 없는 번호 — 그룹은 비어 있다
    returncode = 0

    def wait(self, timeout=None):
        return 0

    def poll(self):
        return 0


class FakePopen:
    """가짜 자식 (실제 Popen 0) — 받은 argv · start_new_session 을 적고 child(argv, kw) 로 stdout / stderr 파일에 쓴 뒤 끝난 프로세스를 돌려준다."""

    def __init__(self, child):
        self.child, self.calls = child, []

    def __call__(self, argv, **kw):
        self.calls.append({"argv": [str(a) for a in argv], "start_new_session": kw.get("start_new_session")})
        self.child(argv, kw)
        return _FakeProc()


def _child_ok(argv, kw, err=b""):
    kw["stdout"].write(json.dumps({"ok": True, "fixture": "가짜 run-a"}).encode() + b"\n")
    if err:
        kw["stderr"].write(err)


def _probe_doc(t, exe, prefix):
    """v6 탐침과 같은 꼴의 문서 — 플래그 · 빈 sys.path · `scripts` 네임스페이스 · LEAVES 의 적재 선택 = tmp 의 승인 소스."""
    scripts = str(t.bms / "scripts")
    specs = {"scripts": {"finder": L.PATHFINDER, "found": True, "origin": None, "loader": None, "locations": [scripts]}}
    for leaf in L.LEAVES:
        specs[f"scripts.{leaf}"] = {"finder": L.PATHFINDER, "found": True, "origin": str(t.bms / "scripts" / f"{leaf}.py"),
                                    "loader": L.SOURCE_LOADER, "locations": None}
    return {"path": [], "executable": exe, "prefix": "", "version": "fixture", "isolated": 1, "ignore_environment": 1, "no_user_site": 1,
            "safe_path": True, "dont_write_bytecode": 1, "pycache_prefix": prefix, "sitecustomize": None, "meta_path": [L.PATHFINDER],
            "specs": specs}


def _fake_run(t):
    """가짜 `subprocess.run` (실제 하위 프로세스 0) — git 은 고정 HEAD · 빈 porcelain · 탐침 (`-c`) 은 `_probe_doc`."""
    calls = []

    def run(argv, **kw):
        argv = [str(a) for a in argv]
        calls.append(argv)
        if Path(argv[0]).name == "git":
            return SimpleNamespace(returncode=0, stdout=(GIT_HEAD + "\n") if "rev-parse" in argv else "", stderr="")
        prefix = next(a.split("=", 1)[1] for a in argv if a.startswith("pycache_prefix="))
        return SimpleNamespace(returncode=0, stdout=json.dumps(_probe_doc(t, argv[0], prefix)).encode(), stderr=b"")
    run.calls = calls
    return run


def _launch_a(t, *, section=APPROVAL_SECTION, request=None, request_sha=None, popen=None, run=None, killpg=None):
    def no_killpg(pgid, sig):
        raise AssertionError("가짜 그룹은 비어 있다 — killpg 를 부르지 않는다")
    return L.launch_a(t.ev, section, execution_request=request or t.request, execution_request_sha256=request_sha or t.request_sha,
                      sources=t.sources, sources_sha256=t.s_sha, frame_sources=t.frame, frame_sources_sha256=t.f_sha, repo=t.repo, py=PY,
                      venv=t.tmp / "venv", seal=t.seal, seal_manifest_sha256=t.man_sha, lock_sha256=t.lock_sha, work=t.work, data=t.data,
                      data_files=t.data_files, p0_result=t.p0, arrays=t.arrays, e3a_run=t.e3a_run, ledger=t.ledger, extra=t.extra,
                      limits=t.limits, env_base=dict(os.environ), popen=popen or FakePopen(_child_ok), run=run or _fake_run(t),
                      killpg=killpg or no_killpg, proc=t.proc)


def _meta_a(t):
    return json.loads((t.ev / f"{L.STEP_NAME}.meta.json").read_text(encoding="utf-8"))


T14_REFUSALS = ["no_section", "unrelated_section", "rejected", "implementation_only", "two_blocks", "scope_differs", "request_and_sha_swapped",
                "request_sha_arg", "request_body_changed", "binding_limits", "binding_sources_sha", "binding_inputs_sha", "binding_times"]


def _variant(t, case):
    """원장 · 요청서 · 인자를 case 대로 바꾼다 → (section, request, request_sha)."""
    section, request, rsha = APPROVAL_SECTION, t.request, t.request_sha
    if case == "no_section":                                          # 실행 승인 없음 (그 § 가 원장에 없다)
        section = "§199"
    elif case == "unrelated_section":                                 # § 는 있지만 승인 블록이 없다
        section = "§150"
    elif case in ("rejected", "implementation_only", "two_blocks", "scope_differs"):
        blk = dict(t.approval, **{"rejected": {"decision": "REJECTED"}, "implementation_only": {"kind": "C4A_IMPLEMENTATION"},
                                  "scope_differs": {"scope": "C4-A 다른 범위"}, "two_blocks": {}}[case])
        _write_ledger(t, [t.approval, t.approval] if case == "two_blocks" else [blk])
    elif case == "request_and_sha_swapped":                           # 다른 요청서와 그 sha 를 함께 — 승인 블록은 원래 요청서를 가리킨다
        other = t.bms / "docs" / "REIL_C4A_EXEC_REQUEST_OTHER.md"
        other.write_bytes(t.request.read_bytes() + "\n다른 요청서 (같은 결속 블록)\n".encode())
        request, rsha = other, _sha(other.read_bytes())
    elif case == "request_sha_arg":                                   # 요청서 sha 인자 불일치
        rsha = "0" * 64
    elif case == "request_body_changed":                              # 본문 sha 불일치 — 승인 뒤 요청서 바이트가 바뀜 (인자 · 블록은 원래 sha)
        t.request.write_bytes(t.request.read_bytes() + "\n승인 뒤 덧붙인 줄\n".encode())
    else:                                                             # 결속 블록 값 하나가 소비값과 다름 — 승인 · 인자는 그 요청서에 맞춘다
        b = copy.deepcopy(t.binding)
        if case == "binding_limits":
            b["limits_a"]["disk_new"] = b["limits_a"]["disk_new"] + 1
        elif case == "binding_sources_sha":
            b["sources_a"]["sha256"] = "0" * 64
        elif case == "binding_inputs_sha":
            b["inputs"][sorted(b["inputs"])[0]]["sha256"] = "0" * 64
        else:
            b["times_s"]["measure"] = b["times_s"]["measure"] + 1.0
        t.request.write_text(_request_text(b), encoding="utf-8")
        rsha = _sha(t.request.read_bytes())
        _write_ledger(t, [dict(t.approval, execution_request={"path": REQUEST_REL, "sha256": rsha})])
    return section, request, rsha


@pytest.mark.parametrize("case", T14_REFUSALS)
def test_t14_without_the_matching_execution_approval_no_child_is_launched(tmp_path, case):
    """[RED 골격 실패 — measure_inputs] 실행 승인 없음 · 요청서 sha 불일치 · 본문 sha 불일치 → 자식 안 띄움 · (v3 — N6) 원장 fixture: 무관한 § · 거절 ·
    구현 전용 · 블록 둘 · 범위 다름 · 요청서와 sha 인자 동시 교체 · 결속 블록 값 (LIMITS_A · 목록 sha · 입력 sha · 시간 몫) 하나가 소비값과 다름 →
    모두 자식 안 띄움 (주입한 가짜 popen 호출 0)."""
    t = _tree_a(tmp_path)
    section, request, rsha = _variant(t, case)
    popen = FakePopen(_child_ok)
    rc = _launch_a(t, section=section, request=request, request_sha=rsha, popen=popen)
    meta = _meta_a(t)
    assert rc != 0 and popen.calls == [] and meta["launched"] is False and meta["precheck_ok"] is False and meta["precheck_problems"]


def test_t14_the_matching_execution_approval_launches_exactly_one_child(tmp_path):
    """[RED 골격 실패 — measure_inputs] 양성 대조 (바른 기록) → 가짜 popen 1 · 새 세션 · 고정 argv · meta 의 request = 실행 요청서."""
    t = _tree_a(tmp_path)
    popen, run, kills = FakePopen(_child_ok), _fake_run(t), []
    _launch_a(t, popen=popen, run=run, killpg=lambda pgid, sig: kills.append((pgid, sig)))
    meta = _meta_a(t)
    assert len(popen.calls) == 1 and meta["launched"] is True and meta["precheck_ok"] is True, meta.get("precheck_problems")
    assert kills == []                                                # 자식이 끝났고 그룹이 비었다 — 정리 신호 0
    assert popen.calls[0]["argv"] == meta["argv"] and popen.calls[0]["start_new_session"] is True
    assert meta["request"] == str(t.request) and not any(IMPL_REQUEST in a for a in meta["argv"])
    p = _pairs(meta["argv"])
    assert (p["--execution-request"], p["--execution-request-sha256"], p["--approval-section"]) == (str(t.request), t.request_sha,
                                                                                                     APPROVAL_SECTION)
    assert all(Path(c[0]).name == "git" or "-c" in c for c in run.calls)       # 하위 프로세스는 주입한 run 으로만 (git · 탐침)


@pytest.mark.parametrize("case", ["data_sha", "frame", "pycache"])
def test_t14_a_data_sha_or_frame_mismatch_or_an_existing_pycache_folder_launches_no_child(tmp_path, case):
    """[RED 골격 실패 — measure_inputs] 자료 sha 사전 검사 · FRAME 대조 · 새 pycache (이미 있으면 어떤 파일도 만들기 전 SystemExit) → 자식 안 띄움."""
    t = _tree_a(tmp_path)
    popen = FakePopen(_child_ok)
    if case == "pycache":
        (t.work / "pycache" / L.STEP_NAME).mkdir(parents=True)
        with pytest.raises(SystemExit):
            _launch_a(t, popen=popen)
        assert popen.calls == [] and not (t.ev / f"{L.STEP_NAME}.meta.json").exists() and not (t.ev / f"{L.STEP_NAME}.precheck.json").exists()
        return
    if case == "data_sha":
        (t.data / "LFP_Data.xlsx").write_bytes(b"other-byte")         # 같은 크기 · 다른 바이트
        word = "LFP_Data.xlsx"
    else:
        word = L.FRAME_RELPATHS[0]
        (t.bms / word).write_bytes((t.bms / word).read_bytes() + "# 바뀜\n".encode())
    rc = _launch_a(t, popen=popen)
    meta = _meta_a(t)
    assert rc != 0 and popen.calls == [] and meta["launched"] is False and meta["precheck_ok"] is False
    assert word in " ".join(meta["precheck_problems"])


def test_t14_check_4_after_the_child_exits_measures_the_stderr_file_and_refuses_handoff_over_the_limit(tmp_path):
    """[RED 골격 실패 — measure_inputs] (v3 — N3 stderr) 가짜 자식이 끝난 뒤 stderr 파일이 상한을 넘김 → 확인 ④ → 단계 판정 false · 인계 거부."""
    lim = dict(L.LIMITS_A, disk_new=4 * 2 ** 20)
    small = _tree_a(tmp_path / "small", limits=lim)
    _launch_a(small, popen=FakePopen(_child_ok))
    m1 = _meta_a(small)
    assert m1["launched"] is True and m1["check4"]["ok"] is True and m1["check4"]["limit"] == 4 * 2 ** 20
    big = _tree_a(tmp_path / "big", limits=lim)
    _launch_a(big, popen=FakePopen(lambda argv, kw: _child_ok(argv, kw, err=b"e" * (5 * 2 ** 20))))
    m2 = _meta_a(big)
    assert m2["launched"] is True and m2["check4"]["ok"] is False and m2["check4"]["bytes"] > 4 * 2 ** 20
    assert m2["stage"]["complete"] is False and m2["handoff_allowed"] is False


def test_t14_run_a_refuses_an_unbound_execution_approval_before_start_with_the_same_record(tmp_path):
    """[RED 골격 실패 — check_approval_a] run-a 쪽의 같은 대조 (§4-2) — 바른 기록 통과 · §N 원문 sha · 구현 전용 · 무관한 § · 결속 값 하나 다름 →
    시작 전 거부 · launcher_a 와 run-a 의 결속 상수가 같다."""
    bms = tmp_path / "bms"
    (bms / "docs").mkdir(parents=True)
    consumed = {"approval_scope": c4a.APPROVAL_SCOPE, "sources_a": {"path": str(tmp_path / "S.json"), "sha256": "1" * 64},
                "sources_a_frame": {"path": str(tmp_path / "F.json"), "sha256": "2" * 64},
                "inputs": {"LFP_Data.xlsx": {"sha256": "3" * 64, "bytes": 10}}, "limits_a": dict(c4a.LIMITS_A), "times_s": dict(c4a.TIMES_S),
                "n_workers": c4a.N_WORKERS, "tick_s": c4a.TICK_S, "disk_every_s": c4a.DISK_EVERY_S,
                "paths": {"work": str(tmp_path / "work"), "data": str(tmp_path / "data"), "evidence": str(tmp_path / "ev")}}
    req = bms / "docs" / "REQ.md"
    req.write_text(_request_text(consumed), encoding="utf-8")
    rsha = _sha(req.read_bytes())
    blk = {"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": c4a.APPROVAL_SCOPE, "execution_request": {"path": "docs/REQ.md", "sha256": rsha},
           "user_text": "실행 승인 (fixture 원문)"}
    led = bms / "docs" / "LEDGER.md"
    head, s151, tail = _ledger_parts([blk])
    led.write_text(head + s151 + tail, encoding="utf-8")
    kw = dict(ledger=led, request=req, request_sha256=rsha, bms=bms)
    rec = c4a.check_approval_a(section="§151", consumed=consumed, **kw)
    assert rec["section_sha256"] == _sha(s151.encode()) and rec["ledger_sha256"] == _sha(led.read_bytes()) and rec["request_sha256"] == rsha
    for bad in (dict(consumed, n_workers=c4a.N_WORKERS + 1), dict(consumed, limits_a=dict(c4a.LIMITS_A, disk_new=1)),
                dict(consumed, inputs={"LFP_Data.xlsx": {"sha256": "4" * 64, "bytes": 10}}), dict(consumed, times_s=dict(c4a.TIMES_S, measure=1.0))):
        with pytest.raises(c4a.C4AStop):
            c4a.check_approval_a(section="§151", consumed=bad, **kw)
    with pytest.raises(c4a.C4AStop):
        c4a.check_approval_a(section="§150", consumed=consumed, **kw)
    led.write_text(head + _ledger_parts([dict(blk, kind="C4A_IMPLEMENTATION")])[1] + tail, encoding="utf-8")
    with pytest.raises(c4a.C4AStop):
        c4a.check_approval_a(section="§151", consumed=consumed, **kw)
    assert (L.LIMITS_A, L.TIMES_S, L.N_WORKERS, L.TICK_S, L.DISK_EVERY_S, L.APPROVAL_SCOPE, L.BINDING_KEYS, L.APPROVAL_KEYS) == (
        c4a.LIMITS_A, c4a.TIMES_S, c4a.N_WORKERS, c4a.TICK_S, c4a.DISK_EVERY_S, c4a.APPROVAL_SCOPE, c4a.BINDING_KEYS, c4a.APPROVAL_KEYS)
    assert (L.SOURCES_A_RELPATHS, L.SOURCES_A_SCHEMA) == (c4a.SOURCES_A_RELPATHS, c4a.SOURCES_A_SCHEMA)


@pytest.mark.parametrize("case", ["final_wave_alive", "missing_exitcodes", "missing_samples"])
def test_t14_cleanup_left_over_or_missing_supervisor_evidence_makes_the_run_invalid(tmp_path, arrays, case):
    """[RED 골격 실패 — RunnerA.__init__] 정리 미완 (owned_alive_after > 0) · supervisor 원근거 누락 → 유효성 false (N4 — run-a 의 실행 유효성)."""
    clk = _Clock(100.0)
    kw2 = {"alive": 1} if case == "final_wave_alive" else {"drop": ("exitcodes",) if case == "missing_exitcodes" else ("samples",)}
    fake = FakeSupervise(lambda k, tasks, kw: _sup([_done(t, kw["t0"]) for t in tasks], measure=kw["limits"]["measure"], **kw2))
    runner = _runner(tmp_path, fake, clk)
    out = runner(_tasks(["J_V|A0|3"], arrays), _ctx(), h.run_phase_a)
    want = "P1" if case == "final_wave_alive" else "P2"
    assert isinstance(out["global_stop"], str) and out["global_stop"].startswith(f"runner_a 사후 검사 — {want}")
    rec = runner.record()
    assert rec["ok"] is False and any(p["check"] == want for p in rec["post_checks"])
    assert len(_lines(tmp_path / "SUPERVISOR_A.jsonl")) == 1
    v = c4a.validity_a(**_parts(runner=rec))
    assert v["valid"] is False and any(r.startswith("runner_a") for r in v["reasons"])


# ======================================================================== T15 — 외곽 / 판정기 / 끝 기록 작성기 v3
def _draft(key):
    """docs 의 초안 (`.py.txt`) 을 경로로 적재 (sys.modules 에 넣지 않는다)."""
    p = BMS / "docs" / DRAFTS[key]
    loader = importlib.machinery.SourceFileLoader(f"c4a_draft_{key}", str(p))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def _e_fixture(ev):
    """E 단계 판정기 · 끝 기록 작성기의 대조 fixture (일부 기록만 — 두 판이 같은 입력을 읽는다)."""
    ev.mkdir(parents=True)
    (ev / "00_overall.json").write_text(json.dumps({"kind": "REIL_E113_OVERALL", "section": "§99", "T_a": 1_000_000_000,
                                                    "T_end": 1_000_021_600, "R": 1800}), encoding="utf-8")
    for name in ("03_identity", "04_fetch", "05_run"):
        (ev / f"{name}.launch_epoch.txt").write_bytes(b"1000000100\n")
        (ev / f"{name}.outer_rc.txt").write_bytes(b"0\n")
        (ev / f"{name}.outer_stderr.txt").write_bytes(b"")
        (ev / f"{name}.meta.json").write_text(json.dumps({"step": name, "launched": True, "child": {"rc": 0, "group": {"status": "empty"}}}),
                                              encoding="utf-8")
        (ev / f"{name}.watch_1.begin.json").write_text(json.dumps({"kind": "REIL_E113_WATCH_BEGIN", "k": 1}), encoding="utf-8")
    (ev / "05_run.stdout.log").write_text('a line\n{"ok": true, "final": {"complete": true, "E3a": "COMPLETE"}}\n', encoding="utf-8")
    (ev / "run").mkdir()
    (ev / "run" / "ROWS.json").write_text("[]", encoding="utf-8")


def test_t15_outer_v3_watches_phase_a_with_the_28800_s_allowance_and_slices_that_cover_it():
    """[RED 골격 실패 — watch_plan] §8 의 감시 여유 (단계 외곽 감시 기한 28,800 s) · 조각 × 판정기의 호출 수가 감시 여유 + 시작 창을 덮는다."""
    O3, J3, W3 = _draft("outer_v3"), _draft("judge_v3"), _draft("end_writer_v3")
    p = O3.watch_plan("phase_a")
    assert set(p) == {"allow_s", "slice_s", "start_wait_s"} and p["allow_s"] == 28_800.0 and p["slice_s"] > 0
    n = J3.MAX_CALLS["phase_a"]
    assert isinstance(n, int) and n >= 1 and p["slice_s"] * n >= p["allow_s"] + p["start_wait_s"]
    assert O3.STEPS["phase_a"] == J3.STEPS["phase_a"] == W3.STEPS["phase_a"] and J3.ALLOW_S["phase_a"] == p["allow_s"]


def test_t15_outer_v3_keeps_the_e_steps_of_v2(tmp_path):
    """[RED 골격 실패 — watch_plan] E 단계 동작 불변 — 감시 여유 · 조각 · 시작 창 · 기록 이름 · 판정기의 호출 수 = v2."""
    O2, O3, J2, J3 = _draft("outer_v2"), _draft("outer_v3"), _draft("judge_v2"), _draft("judge_v3")
    for step in E_STEPS:
        assert O3.watch_plan(step) == {"allow_s": O2.ALLOW_S[step], "slice_s": O2.WAIT_SLICE_S, "start_wait_s": O2.START_WAIT_S}
        assert O3.names(tmp_path, step) == O2.names(tmp_path, step)
        assert J3.MAX_CALLS[step] == J2.MAX_CALLS[step] and J3.ALLOW_S[step] == J2.ALLOW_S[step]
    assert {k: O3.STEPS[k] for k in E_STEPS} == O2.STEPS


def test_t15_judge_v3_keeps_the_e_steps_of_v2_on_the_same_fixture(tmp_path):
    """[RED 골격 실패 — judge] E 단계 동작 불변 — 같은 fixture 에서 v3 의 판정 dict = v2."""
    J2, J3 = _draft("judge_v2"), _draft("judge_v3")
    ev = tmp_path / "reil_c4e1_20990101"
    _e_fixture(ev)
    for step in E_STEPS:
        assert J3.judge(ev, step, "§99") == J2.judge(ev, step, "§99")


def test_t15_judge_v3_lists_the_phase_a_items_and_unverified_items_are_false_on_an_empty_fixture(tmp_path):
    """[RED 골격 실패 — judge] phase_a 항목 (fixture) — §5-2 의 항목이 모두 판정에 있고, 근거 파일이 없으면 거짓 (미확인) · 유효성 false → 인계 목록 0."""
    J3 = _draft("judge_v3")
    ev = tmp_path / "reil_c4a_20990101"
    ev.mkdir()
    res = J3.judge(ev, "phase_a", "§99")
    ok = {i["id"]: i["ok"] for i in res["items"]}
    assert set(J3.PHASE_A_ITEMS) <= set(ok)
    for k in ("phase_a.run_files", "phase_a.counts", "phase_a.row_integrity", "phase_a.store_a", "phase_a.supervisor_lines",
              "phase_a.post_checks", "phase_a.check4", "phase_a.section_unchanged"):
        assert ok[k] is False, k
    assert res["execution_validity"] is False and res["handoff"] == []


def test_t15_judge_v3_handoff_list_is_empty_unless_execution_validity_is_true():
    """[RED 골격 실패 — handoff_list] 판정기: 유효성 false → 인계 목록 0 · true 면 무결성 · 완료 · P4 · WITHIN_900 인 unit 만."""
    J3 = _draft("judge_v3")
    good = {"integrity_ok": True, "phase_a_complete": True, "p4_ok": True, "p5": "WITHIN_900"}
    units = {"J_V|A0|0": good, "J_D|A0|0": dict(good, p5="EXCEEDED_900"), "J_V|A1|0": dict(good, p4_ok=False),
             "J_V|A2|0": dict(good, integrity_ok=False), "rho|A0|0": dict(good, phase_a_complete=False), "J_Vs|A0|0": dict(good, p5="INCOMPLETE"),
             "J_Vs|A1|0": dict(good, p5="UNDETERMINED")}
    assert J3.handoff_list(False, units) == []
    assert J3.handoff_list(True, units) == ["J_V|A0|0"]


def test_t15_judge_v3_a_final_measurement_over_the_limit_after_the_launcher_returns_is_false(tmp_path):
    """[RED 골격 실패 — final_measure] 판정기: launcher 반환 뒤 최종 측정 (⑤) 초과 → false (겹친 루트는 한 번)."""
    J3 = _draft("judge_v3")
    root = tmp_path / "ev"
    (root / "run").mkdir(parents=True)
    (root / "run" / "big.bin").write_bytes(b"x" * 3000)
    (root / "meta.json").write_bytes(b"{}")
    over = J3.final_measure([root], 2000)
    assert over["ok"] is False and over["bytes"] == 3002 and over["limit"] == 2000
    assert J3.final_measure([root, root / "run"], 4000) == {"ok": True, "bytes": 3002, "limit": 4000}


def test_t15_judge_v3_a_changed_approval_section_text_is_false(tmp_path):
    """[RED 골격 실패 — section_unchanged] 판정기: 승인 §N 원문이 바뀜 → false (뒤에 덧붙인 새 § 는 §N 을 바꾸지 않는다)."""
    J3 = _draft("judge_v3")
    blk = {"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": "C4-A phase_a 실자료 실행 1 회",
           "execution_request": {"path": "docs/REQ.md", "sha256": "5" * 64}, "user_text": "실행 승인 (fixture 원문)"}
    head, s151, tail = _ledger_parts([blk])
    led = tmp_path / "LEDGER.md"
    led.write_text(head + s151 + tail, encoding="utf-8")
    sha = _sha(s151.encode())
    assert J3.section_unchanged(led, "§151", sha)["ok"] is True
    led.write_text(head + s151 + tail + "\n## §153 덧붙인 절 (fixture)\n\n- 뒤에 붙인 것.\n", encoding="utf-8")
    assert J3.section_unchanged(led, "§151", sha)["ok"] is True
    led.write_text(head + s151.replace("실행 승인", "실행 승인 (고침)") + tail, encoding="utf-8")
    assert J3.section_unchanged(led, "§151", sha)["ok"] is False
    assert J3.section_unchanged(led, "§199", sha)["ok"] is False


def test_t15_end_writer_v3_collects_phase_a_and_keeps_the_e_step_rows_of_v2(tmp_path):
    """[RED 골격 실패 — step_row] 끝 기록 작성기 v3 — E 단계의 행 = v2 · 단계 phase_a 를 더한다."""
    W2, W3 = _draft("end_writer_v2"), _draft("end_writer_v3")
    ev = tmp_path / "reil_c4e1_20990101"
    _e_fixture(ev)
    for step in E_STEPS:
        assert W3.step_row(ev, W2.STEPS[step]) == W2.step_row(ev, W2.STEPS[step])
    assert {k: W3.STEPS[k] for k in E_STEPS} == W2.STEPS and "phase_a" in W3.STEPS
    name = W3.STEPS["phase_a"]
    (ev / f"{name}.meta.json").write_text(json.dumps({"step": "phase_a", "launched": True}), encoding="utf-8")
    row = W3.step_row(ev, name)
    assert set(W2.step_row(ev, W2.STEPS["run"])) <= set(row) and row["meta"]["sha256"] == _sha((ev / f"{name}.meta.json").read_bytes())


# ======================================================================== T17 — runner_a 사후 검사 (최종 drain 행 · t_end · 용량 · 순서)
def _unit_tasks(arrays, name="J_V|A0|0"):
    return _tasks([name], arrays)


def test_t17_bad_rows_from_the_final_drain_keep_the_first_reason_and_each_error_is_kept(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] 가짜 supervise 가 기한 중지 + 마지막 drain 의 행 (converged 인데 n_eval 0 / wall NaN / t_end 없음 / wall ≠
    t_end − t_start) → 최초 사유 (기한) 유지 · 각 오류가 post_checks 에 · 지속 중지 · 그 unit 인계 제외 · 유효성 false."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        rows = [_done(t, kw["t0"]) for t in tasks]
        rows[1]["n_eval"] = 0
        rows[2]["wall"] = float("nan")
        del rows[3]["t_end"]
        rows[4]["wall"] = rows[4]["wall"] + 0.25
        return _sup(rows, global_stop=DEADLINE_STOP, measure=kw["limits"]["measure"])
    fake = FakeSupervise(plan)
    runner = _runner(tmp_path, fake, clk)
    U = "J_V|A0|0"
    tasks = _unit_tasks(arrays)
    out = runner(tasks, _ctx(), h.run_phase_a)
    assert out["global_stop"] == DEADLINE_STOP
    st = out["states"]                                               # 행은 고치지 않는다 (원 상태 그대로)
    assert st[1]["n_eval"] == 0 and math.isnan(st[2]["wall"]) and "t_end" not in st[3] and len(st) == 128
    rec = runner.record()
    p4 = {(p["check"], p["task_id"]) for p in rec["post_checks"]}
    assert {("P4", tasks[i]["task_id"]) for i in (1, 2, 3, 4)} <= p4
    line = _lines(tmp_path / "SUPERVISOR_A.jsonl")[-1]
    assert {("P4", tasks[i]["task_id"]) for i in (1, 2, 3, 4)} <= {(p["check"], p.get("task_id")) for p in line["post_checks"]}
    assert rec["persistent_stop"] == DEADLINE_STOP and rec["ok"] is False and rec["units"][U]["p4_ok"] is False
    again = runner(_unit_tasks(arrays, "J_D|A0|0"), _ctx(), h.run_phase_a)
    assert len(fake.calls) == 1 and all(s["state"] == "NOT_STARTED" for s in again["states"])
    store = _store({U: st})
    ho = c4a.handoff_a(valid=True, integrity=c4a.row_integrity_a(store, tasks), store=store, arrays=arrays, runner=rec)
    assert U not in ho["units"] and ho["excluded"][U]
    assert c4a.validity_a(**_parts(runner=rec))["valid"] is False


def test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] solver_error 의 n_eval 0 은 오류 아님 — 중지 없음 · 유효성 · 인계 그대로."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        rows = [_done(t, kw["t0"]) for t in tasks]
        rows[5].update(termination="solver_error", n_eval=0, witness="invalid:SOLVER_ERROR", value=None, x=None, x_first=None, x_first_note=NO_CALL)
        return _sup(rows, measure=kw["limits"]["measure"])
    runner = _runner(tmp_path, FakeSupervise(plan), clk)
    U = "J_V|A0|0"
    tasks = _unit_tasks(arrays)
    out = runner(tasks, _ctx(), h.run_phase_a)
    rec = runner.record()
    assert out["global_stop"] is None and rec["ok"] is True and rec["post_checks"] == [] and rec["persistent_stop"] is None
    assert rec["units"][U] == {"p4_ok": True, "p5": "WITHIN_900"}
    store = _store({U: out["states"]})
    integ = c4a.row_integrity_a(store, tasks)
    assert integ["ok"] is True
    assert c4a.handoff_a(valid=True, integrity=integ, store=store, arrays=arrays, runner=rec)["units"] == [U]


def test_t17_a_last_completion_at_900_5_s_by_t_end_is_exceeded_and_stops_without_touching_validity(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] t_end 로 unit 900 판정 — 마지막 완료 900.5 → EXCEEDED_900 · 지속 중지 · 유효성 그대로 · 인계 제외."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        rows = [_done(t, kw["t0"], rel_start=0.0) for t in tasks]
        rows[-1] = _done(tasks[-1], kw["t0"], rel_start=0.0, wall=900.0)   # t_end − t0 = 0.5 + 900.0 = 900.5 · 첫 시작 0.0
        return _sup(rows, measure=kw["limits"]["measure"])
    fake = FakeSupervise(plan)
    runner = _runner(tmp_path, fake, clk)
    U = "J_V|A0|0"
    tasks = _unit_tasks(arrays)
    out = runner(tasks, _ctx(), h.run_phase_a)
    rec = runner.record()
    assert rec["units"][U] == {"p4_ok": True, "p5": "EXCEEDED_900"}
    assert isinstance(out["global_stop"], str) and out["global_stop"].startswith("runner_a 사후 검사 — P5")
    assert rec["persistent_stop"] == out["global_stop"] and rec["ok"] is True
    runner(_unit_tasks(arrays, "J_D|A0|0"), _ctx(), h.run_phase_a)
    assert len(fake.calls) == 1
    store = _store({U: out["states"]})
    integ = c4a.row_integrity_a(store, tasks)
    ho = c4a.handoff_a(valid=True, integrity=integ, store=store, arrays=arrays, runner=rec)
    assert U not in ho["units"] and any("EXCEEDED_900" in r for r in ho["excluded"][U])
    assert c4a.validity_a(**_parts(integrity=integ, runner=rec))["valid"] is True


def test_t17_a_completed_row_without_t_end_is_undetermined_and_makes_the_run_invalid(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] t_end 없음 → UNDETERMINED · 유효성 false."""
    clk = _Clock(100.0)

    def plan(k, tasks, kw):
        rows = [_done(t, kw["t0"]) for t in tasks]
        del rows[0]["t_end"]
        return _sup(rows, measure=kw["limits"]["measure"])
    runner = _runner(tmp_path, FakeSupervise(plan), clk)
    runner(_unit_tasks(arrays), _ctx(), h.run_phase_a)
    rec = runner.record()
    assert rec["units"]["J_V|A0|0"]["p5"] == "UNDETERMINED" and rec["ok"] is False
    v = c4a.validity_a(**_parts(runner=rec))
    assert v["valid"] is False and any(r.startswith("runner_a") for r in v["reasons"])


def test_t17_capacity_over_the_limit_when_remeasured_after_return_stops_and_invalidates(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] 반환 뒤 용량 재측정 초과 (가짜 disk_sample) → 중지 · 유효성 false (확인 ②)."""
    clk = _Clock(100.0)
    seen = []

    def disk(roots, free_path):
        seen.append(([str(r) for r in roots], str(free_path)))
        return c4a.LIMITS_A["disk_new"] + 1, 10 ** 15
    fake = FakeSupervise(_complete_plan)
    runner = _runner(tmp_path, fake, clk, disk=disk)
    out = runner(_unit_tasks(arrays), _ctx(), h.run_phase_a)
    assert seen and seen[-1] == ([str(tmp_path)], str(tmp_path))
    assert isinstance(out["global_stop"], str) and out["global_stop"].startswith("runner_a 사후 검사 — P6")
    rec = runner.record()
    assert rec["ok"] is False and rec["persistent_stop"] == out["global_stop"] and any(p["check"] == "P6" for p in rec["post_checks"])
    runner(_unit_tasks(arrays, "J_D|A0|0"), _ctx(), h.run_phase_a)
    assert len(fake.calls) == 1
    assert c4a.validity_a(**_parts(runner=rec))["valid"] is False


def test_t17_with_no_global_stop_the_first_failure_in_p1_to_p6_order_is_the_reason_and_later_checks_still_run(tmp_path, arrays):
    """[RED 골격 실패 — RunnerA.__init__] global_stop None 일 때 첫 실패 (P1–P6 순서) 가 사유 · 앞이 실패해도 뒤 검사를 건너뛰지 않는다."""
    clk = _Clock(100.0)
    fake = FakeSupervise(lambda k, tasks, kw: _sup([_done(t, kw["t0"]) for t in tasks], alive=1, measure=kw["limits"]["measure"]))
    runner = _runner(tmp_path, fake, clk, disk=lambda roots, free_path: (c4a.LIMITS_A["disk_new"] + 1, 10 ** 15))
    out = runner(_unit_tasks(arrays), _ctx(), h.run_phase_a)
    assert out["global_stop"].startswith("runner_a 사후 검사 — P1") and len(out["global_stop"]) <= 400
    checks = [p["check"] for p in runner.record()["post_checks"]]
    assert "P1" in checks and "P6" in checks and checks.index("P1") < checks.index("P6")


# ======================================================================== T18 — 가짜 시계: 준비 · 정리 · 기록 창
def test_t18_the_absolute_deadlines_are_made_once_from_their_origins():
    """[RED 골격 실패 — deadlines_a] D_prep = t_a0 + 900 · D_meas = t_run0 + 25,800 · D_clean = D_meas + 600 · D_rec = D_clean + 900 (§8)."""
    assert c4a.deadlines_a(t_a0=1000.0, t_run0=1500.0) == {"D_prep": 1900.0, "D_meas": 27_300.0, "D_clean": 27_900.0, "D_rec": 28_800.0}


def test_t18_preparation_past_d_prep_starts_no_wave_and_only_records(tmp_path, arrays):
    """[RED 골격 실패 — execute_a] 준비가 D_prep 를 넘으면 wave 0 · 기록만."""
    fake = FakeSupervise(_complete_plan)
    prep = _prep(tmp_path, ["J_V|A0|0"], arrays)
    c4a.execute_a(prep, t_a0=0.0, clock=_Clock(900.5), supervise=fake, disk_sample=_disk_ok)
    out = prep["out"]
    assert fake.calls == []
    end = json.loads((out / "END_RECORD.json").read_text(encoding="utf-8"))
    assert end["prep_exceeded"] is True and end["waves"] == 0
    assert end["deadlines"]["t_run0"] == 900.5 and end["deadlines"]["D_prep"] == 900.0
    assert not (out / "SUPERVISOR_A.jsonl").exists() or _lines(out / "SUPERVISOR_A.jsonl") == []


def test_t18_the_last_wave_returning_after_d_clean_makes_the_run_invalid(tmp_path, arrays):
    """[RED 골격 실패 — execute_a] 마지막 wave 의 반환이 D_clean 뒤 → 유효성 false."""
    clk = _Clock(10.0)
    d_clean = 10.0 + c4a.MEASURE_A + c4a.CLEAN_S

    def plan(k, tasks, kw):
        clk.now = d_clean + 5.0
        return _complete_plan(k, tasks, kw)
    prep = _prep(tmp_path, ["J_V|A0|0"], arrays)
    res = c4a.execute_a(prep, t_a0=0.0, clock=clk, supervise=FakeSupervise(plan), disk_sample=_disk_ok)
    assert res["validity"]["valid"] is False and any(r.startswith("D_clean") for r in res["validity"]["reasons"])
    end = json.loads((prep["out"] / "END_RECORD.json").read_text(encoding="utf-8"))
    assert end["deadlines"]["t_rec0"] == d_clean + 5.0 > end["deadlines"]["D_clean"] == d_clean


def _written(out):
    return sorted(p.name for p in out.iterdir() if p.name != "SUPERVISOR_A.jsonl" and not p.name.endswith(".tmp"))


def test_t18_the_record_window_runs_from_t_rec0_to_d_rec_not_t_rec0_plus_900_s(tmp_path, arrays):
    """[RED 골격 실패 — execute_a] 기록 창 = t_rec0 → D_rec (정리를 포함하지 않음 · t_rec0 < D_clean 이면 900 s 보다 길다) — 첫 기록 뒤의 시계가
    t_rec0 + 1,000 s (> t_rec0 + 900 · < D_rec) 여도 기록은 끝까지 쓴다."""
    prep = _prep(tmp_path, ["J_V|A0|0"], arrays)
    out = prep["out"]
    res = c4a.execute_a(prep, t_a0=100.0, clock=lambda: 1110.0 if _written(out) else 110.0, supervise=FakeSupervise(_complete_plan),
                        disk_sample=_disk_ok)
    assert res["record"]["state"] == "COMPLETE" and res["validity"]["valid"] is True, res["validity"]["reasons"]
    dl = json.loads((out / "END_RECORD.json").read_text(encoding="utf-8"))["deadlines"]
    assert dl["t_rec0"] == 110.0 and dl["D_rec"] == 110.0 + c4a.MEASURE_A + c4a.CLEAN_S + c4a.RECORD_S and dl["D_rec"] - dl["t_rec0"] > 900.0


def test_t18_a_write_that_would_start_after_d_rec_is_not_started_and_files_already_written_keep_their_sha(tmp_path, arrays):
    """[RED 골격 실패 — execute_a] 쓰기 전 D_rec 확인 → 넘으면 이후 파일 0 · RECORD_INCOMPLETE · 이미 쓴 파일 · sha 보존."""
    prep = _prep(tmp_path, ["J_V|A0|0"], arrays)
    out = prep["out"]
    d_rec = 110.0 + c4a.MEASURE_A + c4a.CLEAN_S + c4a.RECORD_S
    res = c4a.execute_a(prep, t_a0=100.0, clock=lambda: d_rec + 1.0 if len(_written(out)) >= 2 else 110.0,
                        supervise=FakeSupervise(_complete_plan), disk_sample=_disk_ok)
    names = _written(out)
    assert len(names) == 2 and "END_RECORD.json" not in names
    assert res["record"]["state"] == "RECORD_INCOMPLETE" and res["record"]["files"] and set(res["record"]["files"]) <= set(names)
    for n, s in res["record"]["files"].items():
        assert _sha((out / n).read_bytes()) == s
    assert res["validity"]["valid"] is False
