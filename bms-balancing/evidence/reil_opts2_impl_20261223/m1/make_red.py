"""RED 기대 목록 — 구현 전 코드에서 여섯 파일의 이름 466 이 저마다 어떻게 끝나야 하는가 (요청서 v6 §7-1 의 M1 ②). 시험을 부르지 않는다.
종류는 요청서 §6-1 · §6-2 의 '구현 전' 칸을 옮겨 적었고, 난 자리는 그 줄의 글로 찾아 줄 번호를 얻는다 (글이 그 함수에 꼭 하나여야 한다).
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/m1/make_red.py [--check] [--against <CALLS_RED_A.json> <pytest 의 출력>]
  --against : 개발 실행에서 계수기가 적은 결과와 견준다 (`tools/check_records.py` 의 `red_problems` 그대로)."""
import ast
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[2]
NEW, OLD_A, OLD_B = "tests/test_reil_c4a_opts2.py", "tests/test_reil_c4a.py", "tests/test_reil_c4_0b2.py"
RED_FILES = ("tests/test_c4a_callcount.py", OLD_B, OLD_A, NEW, "tests/test_reil_c5_pilot.py", "tests/test_reil_c6_profile.py")

NO_JUDGE = ("FileNotFoundError", "_draft", 'with open(path, "rb") as f:', None)
KEY = lambda text, at=None, key="x_first": ("KeyError", at, text, f"'{key}'")
# 시험 함수 → (예외형, 난 자리의 함수 (None = 그 시험 자신), 그 줄의 글, KeyError 의 칸)
FALLS = {
    NEW: {
        "test_t01_sealed_starts_have_the_registered_counts": ("AttributeError", None, "predict = h.predict_start", None),
        "test_t02_the_first_fun_argument_equals_the_prediction": KEY('first = row["x_first"]', "_points"),
        "test_t02_branch_values_and_their_neighbours": KEY('first = row["x_first"]', "_points"),
        "test_t02_a_reused_buffer_and_later_calls_keep_the_first_point": KEY('assert _same(row["x_first"], A)'),
        "test_t02_a_failed_first_progress_notice_keeps_x_first": KEY('assert _same(part["x_first"], A)'),
        "test_t03_one_dimension_keeps_more_than_three_images": ("AttributeError", None, "move, grid = h.shift_one", None),
        "test_t03_thresholds_and_their_neighbours": ("AttributeError", None, "move, predict = h.shift_one, h.predict_start", None),
        "test_t03_fixed_width_is_strict": ("AttributeError", None, "predict = h.predict_start", None),
        "test_t04_three_and_four_dimensions": ("AttributeError", None, "predict, starts = h.predict_start", None),
        "test_t04_clip_replacement_projection_and_fixed_stay_apart": ("AttributeError", None, "predict = h.predict_start", None),
        "test_t05_row_integrity": None,                                  # 경우마다 다르다 — 아래
        "test_t05_structural_partials_are_mapped": None,
        "test_t06_front_identity": ("AttributeError", None, "assert (prof.OPTS_V1, prof.OPTS_V2) == (V1, V2)", None),
        "test_t06_c5_identity_needs_explicit_options": ("AssertionError", None, "assert inspect.signature(c5.env_identity)", None),
        "test_t06_back_check": ("AttributeError", None, "check = c4a.options_meta_a", None),
        "test_t06_prepare_a_passes_the_generation": ("AssertionError", None, 'assert [kw.get("gen") for kw in asked] == [V2]', None),
        "test_t06_dry_entries_pass_the_generation": ("AssertionError", None, 'assert [kw.get("options") for kw in asked] == [NEW_OPTIONS]', None),
        "test_t06_the_synthetic_call_uses_the_generation": ("TypeError", None, "made = prof.cobyqa_options(gen)", None),
        "test_t06_dry_options_are_fixed": ("AssertionError", None, "assert h.DRY_OPTIONS == dict(NEW_OPTIONS", None),
        "test_t06_minimize_receives_the_recorded_options": ("AssertionError", None, "assert got == [NEW_OPTIONS]", None),
        "test_t07_first_call_error_keeps_x_first": KEY('first = row["x_first"]'),
        "test_t07_no_call_is_recorded_as_unobserved": KEY('first, note = row["x_first"], row["x_first_note"]'),
        "test_t07_a_structural_error_before_any_call": KEY('first = part["x_first"]'),
        "test_t07_structural_partial_keeps_x_first": KEY('first = part["x_first"]'),
        "test_t07_a_partly_fixed_box": KEY('first = row["x_first"]'),
        "test_t07_unsupported_inputs_are_refused": ("AttributeError", None, "predict = h.predict_start", None),
        "test_t07_an_unsupported_input_stops_with_a_partial": ("AssertionError", None, "assert called == []", None),
        "test_t08_exact_bounds_and_round_trips_are_not_moves": ("AttributeError", None, "predict, normalised, returned = h.predict_start", None),
        "test_f1_the_candidate_seal_is_the_registered_one": ("FileNotFoundError", None, "names, old = sorted(os.listdir(NEW_SEAL))", None),
        "test_f2_pinned_constants_match_the_committed_files": ("AssertionError", None, "assert (c4a.SEAL, c4a.SEAL_MANIFEST_SHA256)", None),
        "test_f3_outer_v4_is_outer_v3_except_for_names": ("FileNotFoundError", "rest", 'with open(path, "rb") as f:', None),
        "test_f5_the_old_generation_is_kept": ("AttributeError", None, "old = prof.OPTS_V1", None),
        "test_f6_implementation_requests_are_not_execution_requests": ("AttributeError", None, "known = {L.IMPL_REQUEST_OPTS", None),
        "test_f7_store_and_end_record_carry_the_options": KEY('options = store["options"]', key="options"),
        "test_f7_options_read_again_at_the_end": KEY('error = end["options_error"]', key="options_error"),
    },
    OLD_A: {"test_t13_store_a_round_trips_and_is_published_exclusively": ("TypeError", None, "pub = c4a.publish_store_a(tmp_path, store, integrity=integ, options=OPTIONS_META)", None),
            "test_t13_a_write_failure_is_not_retried_and_makes_the_run_invalid": ("TypeError", None, "pub = c4a.publish_store_a(target, _small_store()", None)},
    OLD_B: {"test_b0_1_phase_a_rows_are_unchanged_by_the_generalization": ("AssertionError", None, "assert {k: v for k, v in row.items() if k not in TIMES} == want", None)},
}
JUDGED = ("test_t05_synthetic_records_match_the_runner", "test_t05_judge_", "test_t06_prepare_a_writes_what_the_judge_expects", "test_t06_judge_options_binding_refuses", "test_f2_frame_lists_agree",
          "test_f4_judge_v4_keeps_the_old_items", "test_f8_")           # 판정기 v4 파일을 가장 먼저 불러온다
ACCEPTS = {"test_t05_row_integrity": ("normal", "first_call_error", "no_call", "partial_normal", "partial_no_call", "interrupted_not_returned", "not_started"),
           "test_t05_structural_partials_are_mapped": ("normal", "event_without_a_number", "worker_event_without_a_number", "first_notice_failed", "partial_with_nan")}
BY_CASE = {"test_t05_row_integrity": (KEY('assert one["start"] == dict(zip(COUNTED, want))', key="start"), ("AssertionError", None, 'assert ({e["kind"] for e in one["structural"]}', None)),
           "test_t05_structural_partials_are_mapped": (None, ("AssertionError", None, "assert [sorted(set(items)) for items, _ in got]", None))}


class Lines:
    def __init__(self, rel):
        self.rel, text = rel, (BMS / rel).read_text(encoding="utf-8")
        self.lines, self.spans = text.split("\n"), {}
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, ast.FunctionDef):
                self.spans.setdefault(n.name, []).append((n.lineno, n.end_lineno))

    def at(self, fn, text):
        ((a, b),) = self.spans[fn]
        found = [i for i in range(a, b + 1) if self.lines[i - 1].strip().startswith(text)]
        assert len(found) == 1, (self.rel, fn, text, found)
        return f"{self.rel}:{found[0]}:{fn}"


def expected():
    ids = [n for n in (HERE / "EXPECTED_NODEIDS.txt").read_text(encoding="utf-8").splitlines() if n.partition("::")[0] in RED_FILES]
    order = {f: i for i, f in enumerate(RED_FILES)}
    ids.sort(key=lambda n: order[n.partition("::")[0]])                # 안정 정렬 — 파일 안의 차례는 그대로
    text, used, out = {rel: Lines(rel) for rel in FALLS}, set(), []
    for n in ids:
        rel, _, rest = n.partition("::")
        fn, _, case = rest.partition("[")
        table, falls = FALLS.get(rel, {}), None
        if fn in BY_CASE:
            falls = BY_CASE[fn][0 if case.rstrip("]") in ACCEPTS[fn] else 1]
        elif fn in table:
            falls = table[fn]
        elif rel == NEW:
            assert fn.startswith(JUDGED), fn
            falls = NO_JUDGE
        used.add((rel, fn))
        out.append({"id": n, "phase": None, "exc_type": None, "where": None, "key": None} if falls is None else
                   {"id": n, "phase": "call", "exc_type": falls[0], "where": text[rel].at(falls[1] or fn, falls[2]), "key": falls[3]})
    assert {(r, f) for r, t in FALLS.items() for f in t} <= used and len(out) == 466
    return out


def main(argv):
    rows, p = expected(), HERE / "RED_EXPECT.json"
    data = (json.dumps(rows, ensure_ascii=False, indent=0) + "\n").encode("utf-8")
    kinds = {}
    for r in rows:
        kinds[r["exc_type"] or "통과"] = kinds.get(r["exc_type"] or "통과", 0) + 1
    print(len(rows), kinds)
    if argv[:1] == ["--against"]:
        sys.path.insert(0, str(HERE.parent / "tools"))
        spec = importlib.util.spec_from_file_location("check_records", HERE.parent / "tools" / "check_records.py")
        C = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(C)
        wrong = C.red_problems(json.loads(Path(argv[1]).read_text(encoding="utf-8")), rows, Path(argv[2]).read_text(encoding="utf-8"), str(BMS))
        print("어긋난 것", len(wrong), *wrong[:20], sep="\n")
        return 1 if wrong else 0
    if argv == ["--check"]:
        same = p.is_file() and p.read_bytes() == data
        print("같다" if same else "다르다")
        return 0 if same else 1
    p.write_bytes(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
