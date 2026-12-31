"""새 시험의 본문을 옛 코드와 대역으로 끝까지 돌려 본다 (`standin.py` 의 머리 글). 개발 실행에서만 부른다."""
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import standin as S  # noqa: E402

T, J, V = S.T, S.J, S.V
fixed, shelf_root = T.fixed, T.shelf_root


@pytest.fixture(autouse=True)
def stand_in(monkeypatch):
    S.install(monkeypatch)


def _shuffled(seq, seed=20261231):
    seq = list(seq)
    random.Random(seed).shuffle(seq)
    return seq


# ---------------------------------------------------------------- 가 — 실행기로 다시 돌리기 · 지금 코드의 감시 줄
@pytest.mark.parametrize("kind", ["valid", "invalid"])
def test_a_replay(tmp_path, monkeypatch, kind):
    real = T._comparable
    monkeypatch.setattr(T, "_comparable", lambda name, doc: S.without_the_new_cells(name, real(name, doc)))
    T.test_t05_synthetic_records_match_the_runner(tmp_path, kind)


@pytest.mark.parametrize("who", ["monitor", "rule", "runner"])
def test_a_stop_texts(tmp_path, fixed, who):
    T.test_t05_judge_reads_the_real_stop_texts(tmp_path, fixed, who)


# ---------------------------------------------------------------- 나 — 온전한 폴더
@pytest.mark.parametrize("name", list(T.FOLDERS))
def test_b_normal(shelf_root, fixed, name):
    T.test_t05_judge_accepts_normal_folders(shelf_root, fixed, name)


@pytest.mark.parametrize("name", list(T.START_CASES))
def test_b_start(shelf_root, fixed, name):
    T.test_t05_judge_start_match_refuses(shelf_root, fixed, name)


def test_b_no_waves(shelf_root, fixed):
    T.test_t05_judge_reads_a_run_without_waves(shelf_root, fixed)


@pytest.mark.parametrize("name", list(T.MEASURED))
def test_b_measured(shelf_root, fixed, name):
    T.test_t05_judge_measures_the_files_itself(shelf_root, fixed, name)


@pytest.mark.parametrize("name", list(T.OPTION_CASES))
def test_b_options(shelf_root, fixed, name):
    T.test_t06_judge_options_binding_refuses(shelf_root, fixed, name)


# ---------------------------------------------------------------- 다 — 바로 부르기 (앞부분만)
def test_c_accepts(monkeypatch, fixed):
    kept = dict(J.NORMAL)
    J.NORMAL.clear()
    J.NORMAL.update((k, kept[k]) for k in _shuffled(kept))
    try:
        S.probe(60, T.test_t05_judge_direct_cases, monkeypatch, fixed, "accepts")
        S.probe(30, T.test_t05_judge_on_a_longer_table, monkeypatch, fixed, "accepts")
    finally:
        J.NORMAL.clear()
        J.NORMAL.update(kept)


def test_c_refuses(monkeypatch, fixed):
    kept = list(J.EVERY)
    J.EVERY[:] = _shuffled(kept)
    try:
        S.probe(240, T.test_t05_judge_direct_cases, monkeypatch, fixed, "refuses")
        S.probe(120, T.test_t05_judge_on_a_longer_table, monkeypatch, fixed, "refuses")
    finally:
        J.EVERY[:] = kept


def test_c_unreadable(monkeypatch, fixed):
    T.test_t05_judge_direct_cases(monkeypatch, fixed, "unreadable")


def test_c_longer_fields(monkeypatch, fixed):
    S.probe(120, T.test_t05_judge_on_a_longer_table, monkeypatch, fixed, "fields")


@pytest.mark.parametrize("name", list(T.RECORDS))
def test_c_fields(monkeypatch, fixed, name):
    by, _ = T._cells()
    if name in by:
        by[name][:] = _shuffled(by[name])
    S.probe(70, T.test_t05_judge_one_field_changes, monkeypatch, fixed, name)


@pytest.mark.parametrize("part", ["diverging", "pinned"])
def test_c_facts(monkeypatch, fixed, part):
    F = T._tool("facts_v6")
    real = F.facts_of
    monkeypatch.setattr(F, "facts_of", lambda kind: _shuffled(real(kind)))
    S.probe(300, T.test_t05_judge_partial_changes, monkeypatch, fixed, part)


def test_c_copies(monkeypatch, fixed):
    S.probe(300, T.test_t05_judge_copied_values, monkeypatch, fixed)


# ---------------------------------------------------------------- 라 — 전체 크기 · 식 · 가운데
@pytest.mark.parametrize("name", list(T.FULL_SIZE))
def test_d_full(monkeypatch, fixed, name):
    T.test_f8_the_judge_accepts_full_size_records(monkeypatch, fixed, name)


@pytest.mark.parametrize("part, n, held", [("a2", 50, 5), ("later", 50, 8), ("a1", 5, 0)])
def test_d_full_refused(monkeypatch, fixed, part, n, held):
    S.probe(12, T.test_f8_the_judge_refuses_full_size_records, monkeypatch, fixed, part, n, held)


def test_d_plan_and_boxes():
    T.test_f8_the_judge_unit_table_matches_the_plan()
    T.test_f8_the_judge_uses_each_regions_own_box()


def test_d_center(fixed):
    T.test_t05_judge_center_row_needs_the_options_item(fixed)


@pytest.mark.parametrize("box", list(T.BOXES))
def test_d_sealed_starts(box):
    T.test_t01_sealed_starts_have_the_registered_counts(box)


def test_d_formula(tmp_path):
    T.test_t03_one_dimension_keeps_more_than_three_images()
    for values in ([(-0.9500000000000001, -1.0), (-0.95, -1.0), (-0.9499999999999998, -0.9)], [(-0.9000000000000001, -0.9), (-0.9, -0.9), (-0.8999999999999999, -0.8999999999999999)],
                   [(0.8999999999999999, 0.8999999999999999), (0.9, 0.9), (0.9000000000000001, 0.9)], [(0.9499999999999998, 0.9), (0.95, 1.0), (0.9500000000000001, 1.0)]):
        T.test_t03_thresholds_and_their_neighbours(values)
    for width, fixed_at in ((4.440892098500625e-15, [1]), (4.440892098500626e-15, []), (4.440892098500627e-15, [])):
        T.test_t03_fixed_width_is_strict(width, fixed_at)
    T.test_t04_clip_replacement_projection_and_fixed_stay_apart(tmp_path)
    T.test_t08_exact_bounds_and_round_trips_are_not_moves()
    for over in ({"lo": [0.5, 0.5], "hi": [0.5, 0.5]}, {"scale": False}, {"radius": 0.0}, {"x0": [0.5, float("nan")]}, {"x0": [0.5]}, {"lo": [0.0, 1.0], "hi": [1.0, 0.0]}):
        T.test_t07_unsupported_inputs_are_refused(over)


def test_d_registered_answers():
    """시험에 글자로 적은 답 135 가 근거 폴더의 것과 같은가 (답을 보는 시험이 가장 먼저 하는 확인)."""
    assert T._registered([(n, J.wanted_of(n)) for n in J.NORMAL], T._by_name(T.NEW_NORMALS)) == []
    assert T._registered([c[:2] for c in J.EVERY], T._by_name(T.NEW_CASES)) == []


def test_d_seal_folders(tmp_path, monkeypatch):
    """봉인 폴더의 사본과 옛 식별 — 옛 봉인은 받고, 새 봉인은 옛 코드가 반경의 이름으로 거부한다."""
    for source, ok in ((T.V1, True), (T.V2, False)):
        (tmp_path / source).mkdir()
        seal, sha = T._seal_with(tmp_path / source, source)
        monkeypatch.setattr(T.prof, "lock_text", lambda: (seal / "REIL_C6.lock.txt").read_text(encoding="utf-8"))
        monkeypatch.setattr(T.prof, "profile", lambda: T._json(seal / "PROFILE.json"))
        got = T.e3a.identity(venv=sys.prefix, seal=seal, manifest_sha256=sha)
        assert got["ok"] is ok and (ok or any("initial_tr_radius" in p for p in got["problems"])), got["problems"]


def test_d_launcher_precheck(tmp_path, monkeypatch):
    """두 구현 요청서의 시험 — 옛 launcher 는 C4-A 의 것만 거부하므로 새 것에서 떨어져야 한다."""
    monkeypatch.setattr(T.L, "IMPL_REQUEST_OPTS", T.REQUEST_V6, raising=False)
    with pytest.raises(AssertionError) as why:
        T.test_f6_implementation_requests_are_not_execution_requests(tmp_path, monkeypatch)
    here = [f.frame.f_locals for f in why.traceback if f.frame.code.raw is T.test_f6_implementation_requests_are_not_execution_requests.__code__]
    assert here and here[0]["rel"] == T.REQUEST_V6 and here[0]["found"] == []


# ---------------------------------------------------------------- 마 — 시작점 칸을 바깥에서 더한 옛 지역 실행기 (실제 COBYQA 가 처음 평가하는 점까지)
lab = T.lab


@pytest.fixture
def with_cells(monkeypatch):
    S.install_cells(monkeypatch)


class _Node:
    def __init__(self, name):
        self.name, self.nodeid = name, f"tryout::{name}"


def _request(name):
    return type("R", (), {"node": _Node(name)})()


@pytest.mark.parametrize("seed", [0, 1])
@pytest.mark.parametrize("box", list(T.BOXES))
def test_e_first_points(monkeypatch, with_cells, lab, box, seed):
    T.test_t02_the_first_fun_argument_equals_the_prediction(_request(f"first_{box}_{seed}"), monkeypatch, lab, box, seed)


@pytest.mark.parametrize("box", list(T.BOXES))
def test_e_branches(monkeypatch, with_cells, lab, box):
    T.test_t02_branch_values_and_their_neighbours(_request(f"branch_{box}"), monkeypatch, lab, box)


@pytest.mark.parametrize("n", [3, 4])
def test_e_dimensions(monkeypatch, with_cells, lab, n):
    T.test_t04_three_and_four_dimensions(monkeypatch, lab, n)


@pytest.mark.parametrize("fn", ["test_t02_a_reused_buffer_and_later_calls_keep_the_first_point", "test_t02_a_failed_first_progress_notice_keeps_x_first", "test_t07_first_call_error_keeps_x_first",
                                "test_t07_no_call_is_recorded_as_unobserved", "test_t07_a_structural_error_before_any_call", "test_t07_structural_partial_keeps_x_first", "test_t07_a_partly_fixed_box",
                                "test_t07_an_unsupported_input_stops_with_a_partial", "test_t06_minimize_receives_the_recorded_options"])
def test_e_one_run(monkeypatch, with_cells, lab, fn):
    getattr(T, fn)(monkeypatch, lab)


@pytest.mark.parametrize("name", list(T.RECORDS))
def test_f_broken(shelf_root, fixed, name):
    T.test_t05_judge_reads_broken_files(shelf_root, fixed, name)


# ---------------------------------------------------------------- 바 — 어긋난 정상 기록 하나를 따로 (실행기가 그때 무엇을 쓰는가)
def test_g_the_record_that_differs(tmp_path):
    """끝 통지를 큐가 잃은 채 중지 없이 끝난 실행 — 실행기가 쓴 기록을 이 개발 실행의 폴더에 남기고, 모형의 기록과 다른 자리를 모두 찍는다."""
    import json
    import os
    name = "finished_notice_lost_in_the_queue"
    rec, heard = T._normal(J, name)
    out = tmp_path / "run"
    out.mkdir()
    res = T._replay(J, rec, heard, out)
    made, kept = {**{n: T._record(out, n) for n in T.WRITTEN}, "RUN_A": T._summary(res)}, Path(os.environ["REIL_OPTS2_EVIDENCE"])
    changed = {}
    for n in (*T.WRITTEN, "RUN_A"):
        a, b = (S.without_the_new_cells(n, T._comparable(n, d[n])) for d in (rec, made))
        while True:                                                     # 다른 자리를 하나씩 맞추어 가며 모두 찾는다
            d = T._differs(a, b)
            if d is None:
                break
            changed.setdefault(n, []).append(d)
            keys = [k for k in a if T._canon(a.get(k)) != T._canon(b.get(k))] if isinstance(a, dict) else []
            if not keys:
                break
            a[keys[0]] = b.get(keys[0])
    (kept / "differs.json").write_text(json.dumps(changed, ensure_ascii=False, indent=1), encoding="utf-8")
    for n in ("ROW_INTEGRITY_A", "END_RECORD", "RUN_A", "COUNTS"):
        (kept / f"runner_{n}.json").write_text(json.dumps(made[n], ensure_ascii=False, indent=1), encoding="utf-8")
    assert sorted(changed) == ["END_RECORD", "ROW_INTEGRITY_A", "RUN_A", "STORE_A"], sorted(changed)


def _replayed(tmp_path, names) -> list:
    """그 이름들을 옛 실행기로 다시 돌려 어긋난 것을 모두 모은다 (`test_t05_synthetic_records_match_the_runner` 의 고리 그대로)."""
    wrong = []
    for i, name in enumerate(names):
        rec, heard = T._normal(J, name)
        out = tmp_path / str(i)
        out.mkdir()
        res = T._replay(J, rec, heard, out)
        made = {**{n: T._record(out, n) for n in T.WRITTEN}, "RUN_A": T._summary(res)}
        for n in (*T.WRITTEN, "RUN_A"):
            d = T._differs(*(S.without_the_new_cells(n, T._comparable(n, doc[n])) for doc in (rec, made)))
            wrong += [(name, n, d)] if d else []
    return wrong


@pytest.mark.parametrize("part", range(4))
def test_h_later_names(tmp_path, part):
    """앞의 실행 (개발 02) 에서 어긋난 다섯 가운데 이름을 모르는 하나 — 그 기록 뒤의 이름만 넷으로 나누어."""
    names = [n for n in J.NORMAL if not (n == "waves_zero" or n.startswith("invalid_"))]
    names = names[names.index("finished_notice_lost_in_the_queue") + 1:]
    wrong = _replayed(tmp_path, names[part::4])
    print("이름", len(names[part::4]), wrong)
    assert wrong == [], "\n".join(map(str, wrong))
