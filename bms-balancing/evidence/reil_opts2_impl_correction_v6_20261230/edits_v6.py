"""2b 구현 요청서 v6 의 정정 — 요청서 v6 의 근거 도구에서 이 폴더의 도구로 가는 바꾸기 모두. 구현이 아니다.

옛 폴더 (`reil_opts2_impl_request_v6_20261228/`) 의 바이트는 그대로 두고, 거기서 읽은 글에 아래의 (지금 글, 바꾼 글) 을 차례로 넣으면 이 폴더의 같은 이름 파일이 된다. 지금 글은 그때의 글에 꼭 한 번 나와야 한다. 판정 모형 (`judge_model_v6.py`)
의 것은 단계로 나뉘어 있다 (`STEPS`) — `ways` · `made` · `cases` · `sweep_cases` · `fail_cases` · `partial_cases` 까지는 새 기록과 기대 답과 그것을 짓는 함수뿐이고 규칙은 그대로다. 그 뒤가 규칙이고 (`image` = R1 · `closer` 와 `late` = R2 · `wide` = R3 · `uncounted` = R4 ·
`lost_row` = R5 · `road` = R6 · `root` = R7 · `gap` = R8 · `failed` = R9 · `told` = R10 · `entry` = R11), `words` 는 머리글이다. 단계마다 등록한 기록을 모두 다시 판정한 것은 `red_green_v6.py` 다.

usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/edits_v6.py   (이 폴더의 파일이 정말 그렇게 만들어지는지 본다)"""
import hashlib
from pathlib import Path

# ================================================================ 1. 훑기에서 나온 것 — R6 – R8 과 그 기록
# ---------------------------------------------------------------- 등록할 것 (규칙은 그대로)
SWEEP_CASES = [
    # 값이 없던 행을 짓는 함수 — 절반에서는 값이 있었다. 한 번도 없던 행은 따로 짓는다
    ('''def no_value(q, lost="J_D"):
    """모든 평가가 비유한이던 행 — 돌려받은 값도 다시 계산한 값도 NaN 이라 평가 수를 다 쓰고 끝난다 (값이 유한하지 않으면 '수렴' 이 아니다 — cobyqa/main.py:1447). 돌려받는 점은 `lost_at` 이다. lost = 유한하지 않은 성분."""
''', '''def no_value(q, lost="J_D", n=MAXFEV // 2):
    """처음 아홉 점이 모두 NaN 이었고 돌려받은 값도 NaN 인 행 — 평가 수를 다 쓰고 끝난다 (값이 유한하지 않으면 '수렴' 이 아니다 — cobyqa/main.py:1447). 돌려받는 점은 `lost_at` 이다. lost = 유한하지 않은 성분 · n = 유한하지 않던 평가의 수:
    나머지에서는 값이 있었지만 그 점들이 모두 돌려받은 점보다 덜 어기지 않아 목록에 들지 못했다 (problem.py:819–873). 한 번도 없었으면 그 행은 보류다 (`never_a_value`)."""
'''),
    ('''    q.update(fun=float("nan"), value=float("nan"), n_nonfinite=q["n_eval"], witness="invalid:NONFINITE")
''', '''    q.update(fun=float("nan"), value=float("nan"), n_nonfinite=n, witness="invalid:NONFINITE")
'''),
    ('''    """평가가 모두 NaN 이었으면 돌려받는 점 — 처음 아홉 가운데 간격 제약을 지킨 첫째 점 그대로다 (시작점이 지켰으면 시작점).''', '''    """처음 아홉이 모두 NaN 이었고 값이 있는 점이 목록에 들지 못했으면 돌려받는 점 — 아홉 가운데 간격 제약을 지킨 첫째 점 그대로다 (시작점이 지켰으면 시작점).'''),
    ('''else {"fun": float("nan"), "n_nonfinite": r["n_eval"]})
''', '''else {"fun": float("nan"), "n_nonfinite": MAXFEV // 2})
'''),
    ('''def point_of(r, at):
''', '''def never(lost="J_D", **change):
    """유한한 값을 하나도 얻지 못한 채 평가 수를 다 쓴 행 — change = 더 고칠 칸."""
    return lambda r: (no_value(r, lost, MAXFEV), r.update(change))


def far_too_large(r):
    """다른 행이 가지 않은 점에서, 어느 배정도 실수의 제곱근보다도 큰 값을 돌려받았다."""
    at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])
    r.update(value=1e200, fun=1e200)


def never_seen_in(unit, beside, run):
    """전체 크기의 기록을 처음부터 다시 짓는다 — 이 run 에서 unit 의 행은 유한한 값을 하나도 얻지 못했고, 같은 아홉을 평가한 beside 의 행은 그 아홉에서만 얻지 못했다. 평가 수가 바뀌므로 비용 규칙의 셈까지 그 행들에서 나오게 한다."""
    change = {unit: never(), beside: no_value}
    return lambda rec: rec.update(folder(units=UNITS, tweak=lambda r: change[r["unit"]](r) and None if r["run_id"] == run and r["unit"] in change else None))


def never_before_the_stop(r):
    """멈춘 wave 에서 먼저 끝난 ρ 의 한 행이 유한한 값을 하나도 얻지 못했다 — 같은 시작점의 J_D 도 처음 아홉 점에서는 얻지 못했다."""
    change = {AT("J_D|A0|1"): no_value, AT("rho|A0|1"): never()}.get(r["unit"])
    if change and r["run_id"] == 4:
        change(r)


def never_saw_a_value(r):
    """run 4 의 시작점에서 자료 행 0 의 J_V 와 ρ, 자료 행 1 의 J_D 와 ρ 가 유한한 값을 하나도 얻지 못했다 — 넷은 같은 길을 걸어 같은 점에서 같은 수로 끝났다. 그런 길은 보간 식이 거의 풀리지 않는다는 표시가 이어질 때만 이만큼 길어지고, 아니면 이 행은 분류하지
    못한 끝으로 끝나 실행 전체가 멈춘다."""
    for d, row in (("J_V", 0), ("J_D", 1)):
        if r["run_id"] == 4 and r["objective"] in (d, "rho") and beside(r, f"{d}|A0|{row}"):
            never(d)(r)


def a_hair_over_the_tolerance(r):
    """돌려준 점이 간격 제약을 1e-12 보다 1.0e-16 만큼 더 어긴 행 — 최적화기가 축척한 좌표에서 잰 것은 1e-12 를 넘지 않아 '수렴' 으로 끝났다 (`HAIR`)."""
    if (r["unit"], r["run_id"]) == ("J_V|A1|0", 1):
        at_point(r, [*r["x"][:2], 1.4999987717290424, 1.4998987717300425])
        r["witness"] = witness_of(r)


def point_of(r, at):
'''),
    # 같은 아홉 값을 보면 열째 점도 같다 — 둘째 점의 ρ 가 J_V 의 값과 다른 수가 되게 J_D 의 비를 크게 한다
    ('''    """평가 수를 다 쓰고 이 점 (`point_of`) 과 이 값으로 돌아온 행 — 유한하지 않은 평가는 lost 번. ρ 면 value 가 J_V 의 성분이고, 작은 J_D 의 비를 누르므로 ρ 의 값이기도 하다."""
''', '''    """평가 수를 다 쓰고 이 점 (`point_of`) 과 이 값으로 돌아온 행 — 유한하지 않은 평가는 lost 번. ρ 면 value 가 J_V 의 성분이고, 값은 두 성분의 비 가운데 큰 것이다 (분모는 1.0 · 2.0)."""
'''),
    ('''        r.update(fun=value, value=value, n_nonfinite=lost)
        if r["objective"] == "rho":
''', '''        got = max(value, J_D / 2.0) if r["objective"] == "rho" and num(value) else value
        r.update(fun=got, value=got, n_nonfinite=lost)
        if r["objective"] == "rho":
'''),
    ('''    ("A0", 2, {"J_V": (1, 3.25, MAXFEV - 1), "rho": (1, 3.25, 8)}),            # J_V 는 둘째 점에서만 유한했다 (첫 점은 무한대). ρ 는 뒤에서 덜 어긴 성한 점을 하나 지난 다음, 그 둘째 점을 다시 평가했다
''', '''    ("A0", 2, {"J_V": (1, 3.25, MAXFEV - 1), "rho": (1, 3.25, 8, 7.5)}),       # J_V 는 둘째 점에서만 유한했다 (첫 점은 무한대). ρ 는 뒤에서 덜 어긴 성한 점을 하나 지난 다음, 그 둘째 점을 다시 평가했다 — 거기서 J_D 의 비가 더 커서 두 행이 본 값은 다르다
'''),
    # 오류 앞에서 값이 하나도 없던 두 행은 함께 끝난다
    ('''run 8 은 아홉 점에서 모두 J_V 가
    유한하지 않았다 — J_V 의 행은 아홉째를 마친 바로 뒤 최적화기 자신의 오류로, ρ 의 행은 열째 평가에서 끝났고, J_D 의 행은 돌아왔다."""
''', '''run 8 과 9 는 아홉 점에서 모두 J_V 가
    유한하지 않았다 — 값이 없던 J_V 와 ρ 의 행은 같은 길을 걸으므로 함께 끝난다: run 8 에서는 아홉째를 마친 바로 뒤 최적화기 자신의 오류로, run 9 에서는 열째 평가 안에서. J_D 의 행은 돌아왔다."""
'''),
    ('''    if beside(r, "J_V|A0|1") and r["run_id"] == 8 and r["objective"] != "J_D":
        solver_error(r, POINTS + (r["objective"] == "rho"))
        r.update(n_nonfinite=POINTS)
        if r["objective"] == "J_V":
            while_iterating(r)
''', '''    if beside(r, "J_V|A0|1") and r["run_id"] in (8, 9) and r["objective"] != "J_D":
        solver_error(r, r["run_id"] + 1)
        r.update(n_nonfinite=POINTS)
        if r["run_id"] == 8:
            while_iterating(r)
'''),
    # 0 에 가까운 가장 작은 값 — 배정도 실수의 제곱근인 수로
    ('''def nearly_zero(r):
    """J_V 의 (자료 행 1 에서는 J_D 의) 가장 작은 값이 1e-160 이라,''', '''TINY = math.sqrt(1e-320)                                               # 1e-160 쯤 — 배정도 실수의 제곱근인 수 (1e-160 자신은 어느 실수의 제곱근도 아니다)


def nearly_zero(r, least=TINY):
    """J_V 의 (자료 행 1 에서는 J_D 의) 가장 작은 값이 1e-160 쯤이라,'''),
    ('''            r.update(value=1e-160, fun=1e-160)
''', '''            r.update(value=least, fun=least)
'''),
    ('''{r["unit"] for r in v.rows if r["value"] == 1e-160} == {"J_V|A0|0", "J_V|A1|0", "J_D|A0|1"}''', '''{r["unit"] for r in v.rows if r["value"] == TINY} == {"J_V|A0|0", "J_V|A1|0", "J_D|A0|1"}'''),
    # 정상 기록 셋과 그 기대 · 바뀐 기대 하나
    ('''    "disk_sample_over_the_limit_left_uncounted": lambda: changed_after(NORMAL["late_first_disk_sample_after_a_whole_wave"](), sample_left_uncounted),
}
''', '''    "disk_sample_over_the_limit_left_uncounted": lambda: changed_after(NORMAL["late_first_disk_sample_after_a_whole_wave"](), sample_left_uncounted),
    "rows_that_never_saw_a_value": lambda: read_back(folder(tweak=never_saw_a_value)),
    "converged_a_hair_over_the_tolerance": lambda: folder(tweak=a_hair_over_the_tolerance),
    "stopped_a_hair_inside_the_tolerance": lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED), lambda rec: on_part(rec, PT, lambda q: q.update(x=[*q["x"][:2], 0.2501464974025106, 0.2500464974035106]))),
}
'''),
    ('''    "disk_sample_over_the_limit_left_uncounted": W("세지 않은 용량 표본", IN_A_STOP),
''', '''    "disk_sample_over_the_limit_left_uncounted": W("세지 않은 용량 표본", IN_A_STOP),
    "values_lost_before_the_failures": W("값이 없던 행"),
    "rows_that_never_saw_a_value": W("값이 없던 행"),
'''),
    ('''[("J_D", 7, 4, 1), ("J_V", 7, 4, 1), ("J_V", 8, 9, 9), ("rho", 7, 4, 2), ("rho", 8, 10, 9)],
''', '''[("J_D", 7, 4, 1), ("J_V", 7, 4, 1), ("J_V", 8, 9, 9), ("J_V", 9, 10, 9), ("rho", 7, 4, 2), ("rho", 8, 9, 9), ("rho", 9, 10, 9)],
'''),
    ('''    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole and''', '''    "rows_that_never_saw_a_value": lambda v: not v.text and sorted((r["objective"], r["run_id"]) for r in v.rows if r["n_nonfinite"] == r["n_eval"] > 0) == [("J_D", 4), ("J_V", 4), ("rho", 4), ("rho", 4)]
        and len({(r["status"], r["nfev"], r["nit"], *r["x"]) for r in v.rows if r["n_nonfinite"] == r["n_eval"] > 0}) == 1,
    "converged_a_hair_over_the_tolerance": lambda v: v.quiet and [KEPT < over_by(r) <= KEPT + Fraction(1, 10 ** 16) and r["termination"] == "converged" for r in v.rows if (r["unit"], r["run_id"]) == ("J_V|A1|0", 1)] == [True],
    "stopped_a_hair_inside_the_tolerance": lambda v: [(q["termination"], num(q["fun"]), KEPT - Fraction(1, 10 ** 16) <= over_by(q) <= KEPT) for q in (r["structural_partial"] for r in v.rows if "structural_partial" in r)] == [("unclassified", True, True)],
    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole and'''),
    ('''Counter((r["witness"], r["n_nonfinite"] % r["n_eval"], began_inside(r), never_inside(r)) for r in v.rows if r["witness"] != "valid")
        == {("invalid:NONFINITE", 0, False, True): 1,''', '''Counter((r["witness"], r["n_nonfinite"], began_inside(r), never_inside(r)) for r in v.rows if r["witness"] != "valid")
        == {("invalid:NONFINITE", MAXFEV // 2, False, True): 1,'''),
    ('''and [r["n_nonfinite"] for r in v.rows if 0 < r["n_nonfinite"] < r["n_eval"]] == [POINTS],''', '''and sorted(r["n_nonfinite"] for r in v.rows if r["n_nonfinite"]) == [POINTS, *[MAXFEV // 2] * 3],'''),
    # 거부 · 보류 경우
    ('''    ("disk_stop_without_its_check", S(9, "post_items", ""), "invalid_disk_stop", unwritten_check),
]
''', '''    ("disk_stop_without_its_check", S(9, "post_items", ""), "invalid_disk_stop", unwritten_check),
    # 값이 하나도 없던 행은 목적함수와 상관없이 길이 하나다 — 그 길에서 벗어난 기록 (v6 은 모두 받았다)
    ("ratio_found_where_a_part_never_had_a_value", H("값이 없던 행"), None, told_of(5, J_D=never(), rho=not_finite(POINTS))),
    ("two_ends_of_one_road", H("값이 없던 행"), None, told_of(4, J_V=never("J_V"), rho=never("J_V", nit=LONG + 1))),
    ("two_ends_of_one_road_in_two_data_rows", H("값이 없던 행"), None, lambda: folder(tweak=lambda r: never("J_V", nit=LONG + r["row"])(r) and None if r["region"] == "A0" and r["run_id"] == 4 and r["objective"] in ("J_V", "rho") else None)),
    ("two_points_at_the_end_of_one_road", H("값이 없던 행"), None, told_of(5, J_V=never("J_V"), rho=lambda r: (never("J_V")(r), at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])))),
    ("ratio_that_went_on_where_a_part_failed", H("값이 없던 행"), None, told_of(5, J_D=lambda r: (solver_error(r, 12), r.update(n_nonfinite=11)), rho=not_finite(11))),
    ("ratio_that_went_on_after_the_ninth", H("값이 없던 행"), None, told_of(8, J_V=lambda r: (solver_error(r, POINTS), r.update(n_nonfinite=POINTS), while_iterating(r)), rho=lambda r: (solver_error(r, POINTS + 1), r.update(n_nonfinite=POINTS)))),
    # 어느 배정도 실수의 제곱근도 아닌 값
    ("value_too_small_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=lambda r: nearly_zero(r, 1e-200))),
    ("value_too_large_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=one_row(far_too_large))),
    ("part_too_small_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=one_row(lambda r: r["components"].update(J_D=1e-200), "rho|A0|0"))),
    ("value_between_two_roots", H("제곱근의 크기"), None, lambda: folder(tweak=lambda r: nearly_zero(r, 1e-160))),
    # 간격 제약을 1e-12 보다 분명히 더, 또는 덜 어겼는데 끝난 까닭이 반대다
    ("converged_beyond_the_tolerance", S(6, "row_result", "끝난 까닭"), None, told_of(2, J_V=lambda r: (at_point(r, point_of(r, 1.5e-12)), r.update(witness=witness_of(r))))),
    ("gap_broken_a_little_from_a_start_that_kept_it", FROM_THE_NINE, None, told_of(4, J_V=came_back(1.5e-12, 1.003, 0))),
    ("unclassified_end_inside_the_tolerance", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", lambda rec: on_part(rec, PT, ended_at(7e-13, 3.5, 0))),
    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
    ("value_never_seen_before_a_stop", H("값이 없던 행"), None, lambda: halt(partials={PT: 3}, tweak=never_before_the_stop)),
    ("part_too_small_for_a_root_before_a_stop", H("제곱근의 크기"), None, lambda: halt(partials={PT: 3}, tweak=one_row(lambda r: r["components"].update(J_D=1e-200), "rho|A0|1", 4))),
]
'''),
    # 줄인 표에 없는 unit 의 완료 행 넷 — A2 와 행 3 – 10
    ('''                  ("a2_infinite_beside_finite_evaluations", ''', '''                  ("a2_value_never_seen", {"start_match": W("값이 없던 행")}, "full_complete", never_seen_in("J_V|A2|5", "J_V|A1|5", 5)),
                  ("later_value_never_seen", {"start_match": W("값이 없던 행")}, "full_complete", never_seen_in("rho|A0|9", "J_D|A0|9", 70)),
                  ("a2_value_too_large_for_a_root", {"start_match": W("제곱근의 크기")}, "full_complete", functools.partial(in_the_row, "J_V|A2|6", far_too_large)),
                  ("later_part_too_small_for_a_root", {"start_match": W("제곱근의 크기")}, "full_complete", functools.partial(in_the_row, "rho|A0|7", lambda r: r["components"].update(J_D=1e-200))),
                  ("a2_infinite_beside_finite_evaluations", '''),
    # 보류의 까닭 둘
    ('''    ("row_type", "프로세서 시간"): ''', '''    ("row_result", "값이 없던 행"): "최적화기는 유한하지 않은 값을 모두 같은 수로 받는다 (cobyqa/problem.py:901–905) — 값을 하나도 얻지 못한 행의 길은 목적함수와 상관없이 하나다. 첫 점이 간격 제약을 지켰으면 (제약이 없는 A2 도) 그 길에서는 반경이 줄기만 해서, 평가 2,000 번에 닿기 훨씬 앞에서 분류하지 못한 끝으로 끝나고 실행 전체가 멈춘다. 다만 보간 식이 거의 풀리지 않는다는 표시 (models.py:568–571) 가 이어지지 않는다는 것, 첫 점이 어긴 행도 그렇게 끝난다는 것, 같은 수를 넣은 선형 계산이 작업자가 달라도 비트까지 같다는 것을 소스의 줄로는 말할 수 없다",
    ("row_type", "제곱근의 크기"): "J_V 와 J_D 는 제곱근이다 (reil_c4_h.py:468–471) — 배정도 실수의 제곱근은 2.2e-162 와 1.4e154 사이에 있고 (0 은 따로), 1.5e-154 아래에서는 띄엄띄엄 있다. 그런데 배정도로 바꾸는 것은 제곱근을 구한 뒤라, util 이 더 넓은 형의 수를 돌려주면 그 밖의 값도 나온다",
    ("row_type", "프로세서 시간"): '''),
]

# ---------------------------------------------------------------- R6 — 값을 하나도 얻지 못한 행은 보류
ROAD = [('''def called_by(e):
    """그 오류가 나려면''', '''def never_a_value(r):
    """처음 아홉 점을 마치고도 유한한 값을 하나도 얻지 못한 행인가 — 돌려받은 행이면 평가 모두가, 오류로 끝난 행이면 그 앞에서 마친 평가 모두가 (`finished` 와 같은 셈)."""
    done = r["nfev"] if r["error"] is None else r["n_eval"] - called_by(r["error"])
    return r["n_nonfinite"] >= done >= POINTS


def called_by(e):
    """그 오류가 나려면'''),
        ('''    need("row_type", "오류의 이름", (r["error"] is None or''', '''    need("row_result", "값이 없던 행", not never_a_value(r))
    need("row_type", "오류의 이름", (r["error"] is None or''')]

# ---------------------------------------------------------------- R7 — J_V 와 J_D 의 값은 배정도 실수의 제곱근이다 (보류)
ROOT = [('''def ended_ok(r):
''', '''def rooted(v):
    """어느 배정도 실수의 제곱근인가 (유한하지 않은 수는 보지 않는다). 제곱이 넘치지도 모자라지도 않으면 그 제곱근은 늘 그 수 자신이고, 모자라거나 넘치는 쪽에서는 제곱의 바로 옆 수까지 본다."""
    return not num(v) or v == 0 or any(num(y) and math.sqrt(y) == v for y in (v * v, math.nextafter(v * v, 0.0), math.nextafter(v * v, math.inf)))


def ended_ok(r):
'''),
        ('''    # 계산은 한 가닥으로 하므로 (reil_c4a_launch.py:377–378''', '''    need("row_type", "제곱근의 크기", e or all(map(rooted, (r["components"] or {}).values() if x["objective"] == "rho" else (r["fun"], r["fun"] if lost else r["value"]))))
    # 계산은 한 가닥으로 하므로 (reil_c4a_launch.py:377–378''')]

# ---------------------------------------------------------------- R8 — 간격 제약을 지켰다고 보는 폭은 1e-12, 봐주는 것은 실수의 끝자리뿐 (거부)
GAP = [('''and num(r["fun"]) and over_by(r) <= 2 * KEPT)''', '''and num(r["fun"]) and over_by(r) <= KEPT + HAIR)'''),
       ('''    out, here, ways = far > 2 * KEPT, ''', '''    out, here, ways = far > KEPT + HAIR, '''),
       ('''어긴 만큼은 최적화기가 축척한 좌표에서 재므로 위아래로 절반과 두 배까지 봐준다."""''', '''어긴 만큼은 최적화기가 축척한 좌표에서 재므로 실수의 끝자리만큼은 (`HAIR`) 봐준다."""'''),
       ('''(not num(q["fun"]) or over_by(q) >= KEPT / 2)''', '''(not num(q["fun"]) or over_by(q) >= KEPT - HAIR)''')]

# ================================================================ 2. 따로 읽는 검토에서 나온 것 — R9 와 그 기록
# ---------------------------------------------------------------- 등록할 것 (규칙은 그대로)
FAIL_CASES = [
    # 정상 기록 `rows_that_came_back_in_rare_ways` 의 두 줄 — 최적화기의 셈 그대로 재면 나올 수 없었다 (`possible_v6.py`)
    ('''    ("A0", 5, {"J_V": (1, 3.5, 0), "rho": (0, 3.0, 0)}),                       # 똑같이''', '''    ("A0", 7, {"J_V": (1, 3.5, 0), "rho": (0, 3.0, 0)}),                       # 똑같이'''),
    ('''    ("A1", 2, {"J_V": (3, math.nan, 2)}),                                      # 아홉째 점은 넷째와 실수의 끝자리만큼만 다르다 — 덜 어기지 않았으면 NaN 은 넷째 것이 남고
    ("A1", 8, {"J_V": (8, math.nan, 3)}),                                      # 덜 어겼으면 아홉째 것이 남는다
''', '''    ("A1", 2, {"J_V": (3, math.nan, 2)}),                                      # 아홉째 점은 넷째와 실수의 끝자리만큼만 다르다 — 덜 어기지 않았으므로 NaN 은 넷째 것이 남는다
'''),
    ('''자료 행 0 의 아홉 run 이 `RARE_RETURNS`''', '''자료 행 0 의 여덟 시작점이 `RARE_RETURNS`'''),
    # 오류가 난 점과 그 곁을 짓는 함수
    ('''def told_of(run, region="A0", **change):
''', '''def nine_of(run, region="A0"):
    """그 run 의 처음 아홉 점과, 끝에 (번호 9) 옮기기 앞의 시작점 — 시작점이 다른 행이 그 점을 돌려받게 할 때 쓴다."""
    x0, box = MAT["npy"][npy_name(region, run // 64)][run % 64], box_of(region)
    return [*(p for p, *_ in first_nine(x0, *box)), unmoved(x0, *box)]


def failed_and_found(*stories):
    """한 시작점의 행들이 오류로 끝났고, 시작점이 다른 행 하나가 그 점이나 그 곁을 값과 함께 돌려받았다. 하나 = (영역, run, 그 시작점의 완료 행을 고치는 함수 — 부분 기록이 만난 오류거나 앞에서 이미 적었으면 None, 돌려받은 행의 (unit, run), 점, 값) — ρ 면 값은 J_V 의 성분이고, 그 비가 ρ 의 값이다
    (분모는 1.0 · 2.0)."""
    def f(r):
        for region, run, failed, (unit, other), x, v in stories:
            if failed and r["run_id"] == run and in_row_0(r, region):
                failed(r)
            if r["run_id"] == other and r["unit"] == (unit if region == "A1" else AT(unit)):
                at_the_same_point(r, x)
                r.update(value=v, fun=v)
                if r["objective"] == "rho":
                    r["components"] = {"J_V": v, "J_D": 2.0}
    return f


def in_util(n):
    """n 째 평가 안에서 util 의 오류로 끝난 행."""
    return lambda r: solver_error(r, n)


def lost_where_it_failed(r):
    """run 9 의 행들이 넷째 평가에서 util 의 오류로 끝났는데, run 5 의 J_V 행은 바로 그 점을 NaN 과 함께 돌려받았다 (같은 아홉을 평가한 ρ 의 행에서도 그 아홉은 NaN 이었다)."""
    if r["run_id"] == 9 and in_row_0(r, "A0"):
        solver_error(r, 4)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 5):
        no_value(r)
        at_the_same_point(r, nine_of(9)[3])
    if (r["unit"], r["run_id"]) == (AT("rho|A0|0"), 5):
        r["n_nonfinite"] = POINTS


def failed_at_the_same_point(r):
    """run 12 의 행들이 여섯째 평가에서 util 의 오류로 끝났고, run 9 의 J_V 행이 바로 그 점을 돌려받아 재평가도 같은 오류로 끝났다. 그 점의 첫 좌표는 끝자리가 갈리는 자리라 (`on_the_edge`), 최적화기가 값을 얻은 것은 끝자리가 다른 이웃한 점이다."""
    if r["run_id"] == 12 and in_row_0(r, "A0"):
        solver_error(r, 6)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 9):
        at_point(r, nine_of(12)[5])
        not_reevaluated(r)


# 오류가 난 점의 곁 — 하나하나 나올 수 있다. 하나 = `failed_and_found` 의 것
BESIDE_THE_FAILURES = (
    ("A0", 4, in_util(1), ("J_V|A0|1", 9), nine_of(4)[0], 3.5),                # 자료 행이 다르면 util 은 같은 점에서 값을 낼 수도 있다
    ("A0", 11, in_util(5), ("J_V|A0|0", 9), [math.nextafter(nine_of(11)[4][0], 2.0), *nine_of(11)[4][1:]], 3.5),      # 첫 좌표가 끝자리 하나만큼 다른 점
    ("A0", 14, lambda r: r["objective"] == "J_V" and in_linear_algebra(r, POINTS, while_iterating), ("J_D|A0|0", 9), nine_of(14)[8], 3.5),      # 아홉째를 마친 뒤 최적화기 자신이 오류를 냈다 — 아홉째 점에는 값이 있었다
    ("A0", 21, lambda r: (solver_error(r, 4), its_own_error(r)), ("J_V|A0|0", 12), nine_of(21)[3], 3.5),      # 넷째를 마친 뒤 최적화기 자신이 오류를 냈다
    ("A0", 23, in_util(2), ("rho|A0|0", 12), nine_of(23)[0], 3.5),             # 둘째 점에서 오류가 났다 — 첫 점에는 값이 있었다
    ("A0", 18, lambda r: in_linear_algebra(r, 2), ("J_V|A0|0", 16), nine_of(18)[1], 3.5),      # 첫 점과 옮기기 앞의 시작점에서 선형 계산 오류가 났다 — 둘째 점은 평가하지 않았다
    ("A0", 11, None, ("J_V|A0|0", 17), nine_of(11)[2], 3.5),                   # run 11 은 다섯째에서 오류가 났다 — 셋째 점은 마쳤고
    ("A0", 11, None, ("J_V|A0|0", 19), nine_of(11)[6], 3.5),                   # 일곱째 점은 평가하지 않았다
    ("A0", 37, lambda r: r["objective"] == "J_V" and solver_error(r, 12), ("J_V|A0|0", 22), nine_of(37)[8], 3.5),      # 열두째 평가에서 오류가 났다 — 아홉째 점에는 값이 있었다
)


def told_of(run, region="A0", **change):
'''),
    # 정상 기록 하나와 그 자체 점검
    ('''    "rows_that_never_saw_a_value": lambda: read_back(folder(tweak=never_saw_a_value)),
''', '''    "rows_that_never_saw_a_value": lambda: read_back(folder(tweak=never_saw_a_value)),
    "values_beside_the_points_that_failed": lambda: folder(tweak=failed_and_found(*BESIDE_THE_FAILURES)),
    "reevaluation_failed_at_a_point_that_had_failed": lambda: folder(tweak=failed_at_the_same_point),
    "value_at_a_second_point_that_was_never_evaluated": lambda: folder(tweak=failed_and_found(("A0", 18, in_util(2), ("J_V|A0|0", 16), nine_of(18)[1], 3.5))),
'''),
    ('''    "converged_a_hair_over_the_tolerance": lambda v: v.quiet and''', '''    "values_beside_the_points_that_failed": lambda v: v.quiet and [(r["unit"], r["run_id"]) for r in v.rows for *_, who, x, _ in BESIDE_THE_FAILURES if r["x"] == x] == [(AT(unit), run) for unit, run in (
        ("J_D|A0|0", 9), ("J_V|A0|0", 9), ("J_V|A0|0", 12), ("J_V|A0|0", 16), ("J_V|A0|0", 17), ("J_V|A0|0", 19), ("J_V|A0|0", 22), ("J_V|A0|1", 9), ("rho|A0|0", 12))]
        and Counter((r["run_id"], r["n_eval"], r["error"]["origin"]) for r in v.rows if r["error"]) == {(4, 1, "util"): 3, (11, 5, "util"): 3, (14, 9, "optimizer"): 1, (18, 2, "util"): 3, (21, 4, "optimizer"): 3, (23, 2, "util"): 3, (37, 12, "util"): 1},
    "converged_a_hair_over_the_tolerance": lambda v: v.quiet and'''),
    # 첫 점에서 선형 계산 오류가 나고 옮기기 앞의 시작점에서 다른 오류가 났다 — 행에는 둘째 평가의 다른 오류만 남아, 평가하지 않은 둘째 점에서 난 것과 가릴 수 없다. 유효한 실행도 이럴 수 있으므로 보류다
    ('''    "rows_that_never_saw_a_value": W("값이 없던 행"),
''', '''    "rows_that_never_saw_a_value": W("값이 없던 행"),
    "reevaluation_failed_at_a_point_that_had_failed": W("끝자리 좌표의 재평가 오류"),
    "value_at_a_second_point_that_was_never_evaluated": W("둘째 평가의 오류가 난 점의 값"),
'''),
    ('''    "values_beside_the_points_that_failed": lambda v: v.quiet and''', '''    "value_at_a_second_point_that_was_never_evaluated": lambda v: not v.text and [(r["objective"], r["n_eval"], r["error"]["type"] != "LinAlgError", r["start_moved_any"]) for r in v.rows if r["error"]] == [(d, 2, True, True) for d in ("J_D", "J_V", "rho")]
        and [(r["unit"], r["run_id"]) for r in v.rows if r["x"] == nine_of(18)[1]] == [(AT("J_V|A0|0"), 16)] and nine_of(18)[0] != nine_of(18)[POINTS],
    "reevaluation_failed_at_a_point_that_had_failed": lambda v: not v.text and [(r["objective"], r["n_eval"]) for r in v.rows if r["error"]] == [("J_D", 6), ("J_V", 6), ("rho", 6)]
        and [(r["unit"], r["run_id"], r["reeval_error"]["type"]) for r in v.rows if r["x"] == nine_of(12)[5]] == [(AT("J_V|A0|0"), 9, SHAPE["error"]["error"]["type"])] and on_the_edge(nine_of(12)[5], box_of("A0")),
    "values_beside_the_points_that_failed": lambda v: v.quiet and'''),
    # 거부 · 보류 경우
    ('''    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
''', '''    # 간격의 폭을 쓰는 나머지 두 자리 — 같은 시작점의 행들을 함께 볼 때 · '수렴' 한 뒤 라벨을 세다 멈춘 부분 기록
    ("gap_broken_a_little_beside_a_ratio_that_kept_it", TOGETHER, None, told_of(24, J_V=came_back(1.5e-12, 3.0, 2))),
    ("partial_converged_beyond_the_tolerance", S(7, "partial_type", "돌려받은 칸"), None,
     lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=dict(STOP_ERROR, stage="label")), lambda rec: on_part(rec, PT, lambda q: q.update(x=point_of(q, 1.5e-12))))),
    # util 이 오류를 낸 점의 값을 같은 자료 행의 다른 행이 적었다 — 처음 아홉 평가가 겹치지 않는 시작점이라 v6 은 받았고, 그 값이 분모가 되기도 한다. 이웃한 받음은 `values_beside_the_points_that_failed` 다
    # 첫 점이 적힌 시작점과도 옮기기 앞의 시작점과도 다른 run 이고, 그 뒤에 실패한 다른 시작점의 점에는 값이 없다
    ("value_at_a_start_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 18, in_util(1), ("J_V|A0|0", 9), nine_of(18)[0], 0.5), ("A0", 21, in_util(4), ("J_V|A0|0", 12), nine_of(21)[6], 3.5)))),
    # 앞에 실패한 다른 시작점의 점에는 값이 없다 · 오류의 이름이 다르다
    ("value_of_the_second_objective_at_a_fifth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(
        ("A0", 4, in_util(1), ("J_V|A0|0", 12), nine_of(4)[6], 3.5), ("A0", 11, lambda r: (solver_error(r, 5), r["error"].update(type="KeyError")), ("J_D|A0|0", 9), nine_of(11)[4], 1.0)))),
    ("ratio_at_a_ninth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 4, in_util(POINTS), ("rho|A0|0", 9), nine_of(4)[8], 3.5)))),
    ("value_at_a_third_point_that_failed_in_the_other_region", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A1", 1, in_util(3), ("J_D|A0|0", 9), nine_of(1, "A1")[2], 1.5)))),
    ("value_at_a_point_where_a_partial_failed_in_linear_algebra", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 5}, done_first=11, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[4], 3.5))), functools.partial(failed_in_linear_algebra, tid=11, fun=1.005, n_nonfinite=0))),
    ("value_at_a_point_where_a_partial_had_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 4}, done_first=11, error=dict(STOP_ERROR, stage="ours"), tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[3], 3.5))), lambda rec: on_part(rec, 11, ended_by_its_error))),
    # NaN 도 값이다 — 그 점의 평가가 오류로 끝나지 않았다고 말한다. run 5 의 아홉은 모두 간격 제약을 어겼고 NaN 이었으며, 뒤에 평가한 지킨 점이 run 9 의 넷째 점이다
    ("value_lost_at_a_fourth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=lost_where_it_failed)),
    # 둘째 평가의 오류는 난 점이 둘 가운데 하나다 — 첫 평가가 선형 계산 오류로 실패했으면 첫 점과 옮기기 앞의 시작점이고, 아니면 둘째 점이다
    ("value_at_a_second_point_that_failed", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 4, in_util(2), ("J_V|A0|0", 9), nine_of(4)[1], 0.5)))),
    ("value_at_a_start_that_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 18, lambda r: in_linear_algebra(r, 2), ("J_V|A0|0", 9), nine_of(18)[0], 0.5)))),
    ("value_at_an_unmoved_start_that_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A1", 33, lambda r: in_linear_algebra(r, 2), ("J_V|A1|0", 9), nine_of(33, "A1")[POINTS], 0.5)))),      # 적힌 시작점과 끝자리가 다르다
    ("value_at_a_start_where_a_partial_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={18: 2}, done_first=18, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 18, None, ("J_V|A0|0", 9), nine_of(18)[0], 3.5))), functools.partial(failed_in_the_first_evaluation, tid=18))),
    ("value_at_a_second_point_where_a_partial_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 2}, done_first=11, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[1], 3.5))), functools.partial(failed_in_linear_algebra, n=2, tid=11, fun=1.005, n_nonfinite=0))),      # 첫 점이 옮기기 앞의 시작점과 같다
    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
'''),
    # 줄인 표에 없는 unit 의 완료 행 — A1 과 A2 는 처음 아홉 점을 함께 평가한다
    ('''                  ("a2_value_too_large_for_a_root", ''', '''                  ("a2_value_at_a_point_that_failed", {"start_match": (7, "twin_rows", "오류가 난 점의 값")}, "full_complete", failed_and_found_in("A2", 5, 4, in_util(4), "J_V", 9, 3)),
                  ("later_value_at_a_point_that_failed", {"start_match": (7, "twin_rows", "오류가 난 점의 값")}, "full_complete", failed_and_found_in("A0", 9, 71, in_util(1), "rho", 70, 0)),
                  ("later_value_at_a_second_point_that_failed", {"start_match": W("둘째 평가의 오류가 난 점의 값")}, "full_complete", failed_and_found_in("A0", 6, 71, in_util(2), "J_D", 70, 1)),
                  ("a2_value_too_large_for_a_root", '''),
    ('''def at_a_number_that_nothing_gives(r):
''', '''def failed_and_found_in(region, row, run, failed, objective, other, k):
    """전체 크기의 기록을 처음부터 다시 짓는다 — 이 자료 행에서 그 시작점과 상자가 같은 행이 모두 함께 오류로 끝났고 (A2 면 A1 의 것도), 다른 시작점의 행 하나가 그 시작점의 k 째 점을 값과 함께 돌려받았다."""
    def tweak(r):
        if r["row"] == row and BOX_OF[r["region"]] == BOX_OF[region] and r["run_id"] == run and r["objective"] != "J_Vs":
            failed(r)
        elif (r["unit"], r["run_id"]) == (f"{objective}|{region}|{row}", other):
            at_the_same_point(r, nine_of(run, region)[k])
    return lambda rec: rec.update(folder(units=UNITS, tweak=tweak))


def at_a_number_that_nothing_gives(r):
'''),
    # 요청서 v6 부터 있던 줄 번호 셋
    ('''돌려준 값은 평가한 값 가운데 하나라 음수가 없고 유한하지 않으면 그런 평가가 있었다 (reil_c4_h.py:829 · :853)''', '''돌려준 값은 평가한 값 가운데 하나라 음수가 없고 유한하지 않으면 그런 평가가 있었다 (reil_c4_h.py:829 · :854)'''),
    ('''실행기는 '수가 아니다' 로 읽는다 (reil_c4a_run.py:172–181)''', '''실행기는 '수가 아니다' 로 읽는다 (reil_c4a_run.py:172–179)'''),
    (''''수가 아니다' 로 읽혀 요약에서만 빠진다 (reil_c4a_run.py:172–181 · :942–951)''', ''''수가 아니다' 로 읽혀 요약에서만 빠진다 (reil_c4a_run.py:172–179 · :942–951)'''),
    # 보류의 까닭 하나
    ('''    ("twin_rows", "다른 시작점의 같은 점"): "다른 시작점이''', '''    ("twin_rows", "둘째 평가의 오류가 난 점의 값"): "둘째 평가에서 난 오류는 난 점이 둘 가운데 하나다 — 첫 평가가 선형 계산 오류로 실패하면 최적화기가 그것을 받고 옮기기 앞의 시작점을 새로 평가하므로 (cobyqa/main.py:565–576 · problem.py:1213–1215), 거기서 또 난 것도 둘째 평가의 것이다. 어느 쪽인지는 오류의 이름으로만 가른다",
    ("twin_rows", "다른 시작점의 같은 점"): "다른 시작점이'''),
]

# ---------------------------------------------------------------- R9 — util 이 오류를 낸 점에는 값이 있을 수 없다 (거부 — 둘째 평가의 것은 보류)
FAILED = [('''def called_by(e):
    """그 오류가 나려면''', '''def failed_at(n, e, x, x0, box):
    """n 째 평가 (처음 아홉 안) 에서 util 이 오류를 냈으면, 그 오류가 난 점들의 바이트. 처음 아홉 점은 차례가 정해져 있으므로 (`first_nine`) 그 n 째 점이다. 둘째만은 두 길이 있다 — 첫 평가가 선형 계산 오류로 실패하면 최적화기가 그것을 받고, 마친 점이
    없으므로 옮기기 앞의 시작점을 새로 평가한다 (cobyqa/main.py:565–576 · problem.py:1213–1215). 행에 남은 오류가 그 이름이면 그 길로 보아 두 점이고, 돌아온 부분 기록 (e 가 없다) 이면 돌려받은 점 x 가 길을 말한다: 첫 점이면 둘째 점에서, 아니면 첫 점에서 났다."""
    nine = [key for _, key, *_ in first_nine(x0, *box)]
    if n != 2:
        return {nine[n - 1]}
    if e:
        return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}
    return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}


def called_by(e):
    """그 오류가 나려면'''),
          ('''    다시 계산한 값과 라벨도 같다."""
    fell, passed, silent, called, told, ends, same_end, back = {}, {}, {}, set(), {}, {}, Counter(), []
''', '''    다시 계산한 값과 라벨도 같고, 그 점의 평가에서 util 이 오류를 냈으면 (`failed_at`) 같은 자료 행의 어느 행도 그 점의 값을 얻지 못한다."""
    fell, passed, silent, called, told, ends, same_end, back = {}, {}, {}, set(), {}, {}, Counter(), []
    broke, valued = {False: set(), True: set()}, set()                 # 오류가 난 (자료 행, 점) — 둘째 평가의 것은 따로 · 다시 계산해 값을 얻은 (자료 행, 점)
'''),
          ('''else [n + (not called_by(e)) / 2, e])      # 평가 안에서 난 것은 n, 평가를 n 번 마친 뒤 (다음 것을 시작하기 전) 에 난 것은 n + 1/2
''', '''else [n + (not called_by(e)) / 2, e])      # 평가 안에서 난 것은 n, 평가를 n 번 마친 뒤 (다음 것을 시작하기 전) 에 난 것은 n + 1/2
                    if early or called_by(e):
                        k = told_by["nfev"] + 1 if early else n
                        broke[k == 2].update((row, p) for p in failed_at(k, e, told_by.get("x"), task[r["task_id"]]["x0"], boxes[region]))
'''),
          ('''            if whole and returned:
                if not cornered(r):
''', '''            if whole and returned:
                if kind != "J_Vs" and not r["reeval_error"]:
                    valued.add((row, marshal.dumps(r["x"], 2)))
                if not cornered(r):
'''),
          ('''    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:]))
''', '''    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:]))
    need("twin_rows", "오류가 난 점의 값", not broke[False] & valued)
    need("twin_rows", "둘째 평가의 오류가 난 점의 값", not broke[True] & valued)
''')]

# ================================================================ 3. 초안을 따로 읽은 검토에서 나온 것 — R10 · R11 과 그 기록
# ---------------------------------------------------------------- 등록할 것 (규칙은 그대로)
PARTIAL_CASES = [
    ('''def lost_where_it_failed(r):
''', '''def it_returned(x, ratio, lost=0, again=()):
    """멈춘 작업이 이 점과 이 값을 돌려받은 부분 기록. again = 거기서 다시 계산한 값과, ρ 면 두 성분 — 재평가와 라벨의 칸까지 적은 뒤에 멈췄을 때만 있다."""
    def f(q):
        q.update(x=list(x), fun=ratio, n_nonfinite=lost)
        if again:
            at_the_same_point(q, x)
            q.update(value=again[0], components=dict(zip(("J_V", "J_D"), again[1:])) or None, reeval_error=None)
            q.update(witness=witness_of(q))
    return f


IN_THE_LABELS = dict(SHORT_OF_MEMORY, stage="label")                   # 돌려받아 여덟 칸을 적은 뒤, 라벨을 세다 메모리가 모자라 멈췄다 — 그 점에서 다른 행이 라벨을 세었어도 어긋나지 않는다
AFTER_THE_LABELS = dict(SHORT_OF_MEMORY, stage="ours", traceback=["reil_c4_h.py:888:run_local", "reil_c4_h.py:877:_run_local"])      # 재평가와 라벨의 칸까지 적은 뒤, 시계를 읽다 메모리가 모자라 멈췄다 — 완료 행에서 칸 넷만 빠졌다 (reil_c4_h.py:875–877)


def stopped_ratio(at, ratio, tweak=None, tid=PT, error=IN_THE_LABELS, lost=0, again=()):
    """둘째 ρ wave 의 작업 하나가 돌려받은 뒤에 멈췄다 — 그 부분 기록은 이 점과 이 비를 적었다 (again 을 주면 다시 계산한 값과 두 성분도). at = 점, 또는 (그 점을 돌려받은 완료 행의 unit, run)."""
    rec = halt(partials={tid: SHAPE["rho"]["n_eval"]}, done_first=5 if tid == PT else 9, error=AFTER_THE_LABELS if again else error, tweak=tweak)
    x = at if type(at) is list else next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(at[0])] if r["run_id"] == at[1])
    on_part(rec, tid, it_returned(x, ratio, lost, again))
    return rec


def failed_after_nine_without_a_value(r):
    """아홉 점에서 모두 유한하지 않은 값을 얻고, 열째 평가에서 util 의 오류로 끝난 행."""
    solver_error(r, POINTS + 1)
    r.update(n_nonfinite=POINTS)


def beside_the_stopped_wave(run, change, *kinds):
    """멈춘 wave 와 자료 행이 같은 (A0) 이 run 의 완료 행 — kinds 를 주면 그 목적함수의 것만."""
    return lambda r: change(r) and None if beside(r, "J_V|A0|1") and r["run_id"] == run and (not kinds or r["objective"] in kinds) else None


def with_the_points_of_the_partials(r):
    """돌려받은 뒤에 멈춘 작업 넷이 앞으로 돌려받을 점의 행들 — ρ 의 run 2 는 J_D 의 몫이 더 큰 점을, J_V 의 run 6 은 끝자리가 갈리는 좌표에 놓인 점을 돌려받았고, 다른 자료 행의 run 4 는 첫 평가에서 util 의 오류로 끝났다."""
    if (r["unit"], r["run_id"]) == (AT("rho|A0|1"), 2):
        r.update(components={"J_V": 1.02, "J_D": 2.5}, value=1.25, fun=1.25)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|1"), 6):
        at_the_same_point(r, [0.6000000000000001, *r["x"][1:]])
    if r["run_id"] == 4 and in_row_0(r, "A0"):
        solver_error(r, 1)


def came_back_to_other_rows():
    """둘째 ρ wave 의 네 작업이 돌려받은 뒤에 멈췄고, 저마다 다른 행이 말하는 점을 돌려받았다 — 두 성분을 아는 점의 큰 쪽 (J_D 의 몫) · J_D 의 몫보다 큰 비 (거기서 J_V 의 몫이 더 컸다) · 끝자리가 갈리는 좌표에 놓여 최적화기가 평가한 것은 이웃한 점이라
    J_V 의 몫보다 끝자리 하나만큼 작은 비 · 다른 자료 행에서만 오류가 난 점."""
    rec = halt(partials=dict.fromkeys(range(PT, PT + 4), SHAPE["rho"]["n_eval"]), error=IN_THE_LABELS, tweak=with_the_points_of_the_partials)
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    for k, (x, ratio) in enumerate(((was("rho|A0|1", 2), 1.25), (was("J_D|A0|1", 3), 1.05), (was("J_V|A0|1", 6), math.nextafter(1.006, 0.0)), (nine_of(4)[0], 1.05))):
        on_part(rec, PT + k, it_returned(x, ratio))
    return rec


def stopped_where_others_had_a_value():
    """둘째 ρ wave 의 run 9 는 첫 평가의 util 안에서 메모리가 모자라 멈췄는데, J_V 의 run 9 는 바로 그 시작점을 값과 함께 돌려받았다 — 멈춘 까닭은 그 점의 것이 아니다. run 10 은 J_D 의 값이 있는 점에서 NaN 을 돌려받고 멈췄다 — 거기서 J_V 는 아무도 모른다.
    run 11 은 돌려받은 뒤 라벨을 세다 멈췄는데, 두 성분을 아는 점에서 큰 쪽 (J_V 의 몫) 을 적었다."""
    n = SHAPE["rho"]["n_eval"]
    lost, own = beside_the_stopped_wave(10, not_finite(POINTS), "J_V"), beside_the_stopped_wave(9, own_start, "J_V")
    rec = halt(partials={PT + 4: 1, PT + 5: n, PT + 6: n}, done_first=9, error=UNCLASSIFIED, errors={PT + 4: IN_UTIL, PT + 6: IN_THE_LABELS}, tweak=lambda r: lost(r) or own(r))
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    on_part(rec, PT + 5, it_returned(was("J_D|A0|1", 0), math.nan, n))
    on_part(rec, PT + 6, it_returned(was("rho|A0|1", 6), 1.06))
    return rec


def stopped_after_the_recalculation():
    """둘째 ρ wave 의 세 작업이 재평가와 라벨의 칸까지 적은 뒤에 멈췄다. 다시 계산한 값과 두 성분은 같은 점을 돌려받은 다른 행과 맞다 — 그런데 둘째 것은 끝자리가 갈리는 좌표에 놓여, 최적화기가 적은 비는 이웃한 점의 것이라 다시 계산한 값과 끝자리 하나가 다르다.
    셋째 것도 그런 좌표에 놓였는데, 다시 계산하다 util 이 오류를 냈다 — 바로 그 점의 값은 아무도 얻지 못했다."""
    rec = halt(partials=dict.fromkeys(range(PT, PT + 3), SHAPE["rho"]["n_eval"]), error=AFTER_THE_LABELS, tweak=with_the_points_of_the_partials)
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    on_part(rec, PT, it_returned(was("rho|A0|1", 2), 1.25, again=(1.25, 1.02, 2.5)))
    on_part(rec, PT, lambda q: q.update({k: SHAPE["rho"][k] for k in ("n_out_PE", "n_out_NE")}))      # 라벨은 점과 자료 행에서 나온다 — 그 점을 돌려받은 완료 행이 ρ 의 것이다
    on_part(rec, PT + 1, it_returned(was("J_V|A0|1", 6), math.nextafter(1.006, 0.0), again=(1.006, 1.006, 2.0)))
    on_part(rec, PT + 2, failed_when_recalculated([was("J_V|A0|1", 6)[0], was("rho|A0|1", 2)[1], *was("J_V|A0|1", 6)[2:]], 1.007))
    return rec


def ratio_that_multiplies_back_to_less():
    """둘째 ρ wave 의 run 9 가 넷째 점의 비 1.2 / 0.57 을 돌려받은 뒤 라벨을 세다 멈췄다. 0.57 은 그 자료 행의 가장 작은 J_V 이고, 넷째 점의 J_V 는 1.2 였다 — 그 비에 0.57 을 다시 곱하면 1.2 보다 끝자리 하나가 작다.
    J_V 의 run 9 는 값이 똑같이 1.2 인 둘째 점을 돌려받았다 (값이 같으면 먼저 평가한 점이 남는다)."""
    def f(r):
        if (r["objective"], r["run_id"], r["row"]) == ("J_V", 0, int(AT("J_V|A0|1").split("|")[2])):      # 영역이 달라도 같은 점의 같은 값이다
            r.update(value=0.57, fun=0.57)
        if (r["unit"], r["run_id"]) == (AT("J_V|A0|1"), 9):
            at_point(r, nine_of(9)[1])
            r.update(value=1.2, fun=1.2)
    return stopped_ratio(nine_of(9)[3], 1.2 / 0.57, f, tid=PT + 4)


def failed_when_recalculated(x, value):
    """멈춘 작업이 이 점과 이 값을 돌려받았는데, 그 점을 다시 계산하다 util 이 오류를 낸 부분 기록."""
    return lambda q: (it_returned(x, value, again=(value,))(q), not_reevaluated(q))


def failed_beside_the_other_objective(r):
    """끝자리가 갈리는 한 좌표의 같은 점 — run 3 의 J_V 는 다시 계산하다 오류를 만났는데, run 9 의 J_D 는 거기서 값을 얻었다."""
    if (r["unit"], r["run_id"]) in ((AT("J_V|A0|1"), 3), (AT("J_D|A0|1"), 9)):
        at_the_same_point(r, [0.6000000000000001, *SHAPE["one"]["x"][1:]])
        if r["objective"] == "J_V":
            not_reevaluated(r)


def others_tell(run, *others):
    """others = (먼저 끝난 run, 몇째 점, 값) — 시작점이 다른 J_V 의 그 행들이 이 run 의 바로 그 점을 돌려받아 거기서의 값을 말한다."""
    def f(r):
        for other, k, value in others:
            if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), other):
                if over(nine_of(run)[k - 1]):                         # 간격을 어긴 점은 예산을 다 쓴 행만 돌려받는다
                    out_of_budget(r)
                at_the_same_point(r, nine_of(run)[k - 1])
                r.update(value=value, fun=value, witness=witness_of(r))
    return f


def returned_early(run, n, back, fun, *others):
    """J_V 의 이 run 은 n 째 평가 (처음 아홉 안) 에서 util 이 선형 계산 오류를 내, 마친 점 가운데 back 째를 fun 과 함께 돌려받았다. n 이 열이면 아홉을 다 마치고 첫 모형을 짓다가 난 오류다 — 열째는 시작하지 않았다."""
    def back_with(q):
        q.update(x=list(nine_of(run)[back - 1]))
        if n > POINTS:
            q.update(heard(POINTS), n_eval=POINTS)
    return lambda: changed_after(folder(ALL_RHO, 0, partials={run: min(n, POINTS)}, done_first=run, error=UNCLASSIFIED, tweak=others_tell(run, *others)),
                                 lambda rec: (failed_in_linear_algebra(rec, n=n, tid=run, fun=fun, n_nonfinite=0), on_part(rec, run, back_with)))


def cut_before_the_turns(run, n, back, fun, *others):
    """J_V 의 이 run 이 back 째 점을 fun 과 함께 돌려받고 그 여덟 칸을 적던 중, 평가 수까지만 적고 메모리가 모자라 멈췄다 — 반복 수부터는 없다. n 이 아홉보다 적으면 n 째 평가에서 난 선형 계산 오류로 돌아온 것이고, 아니면 예산을 다 쓴 것이다."""
    def cut(q):
        it_returned(nine_of(run)[back - 1], fun)(q)
        q.update(zip(("status", "message"), NO_SOLUTION if n < POINTS else (5, ENDED[5][1])), nfev=n - (n < POINTS))
        if n < POINTS:
            q.update(heard(n), warnings_n_total=heard(n - 1)["warnings_n_total"] + 5)
        for k in ("nit", "termination", "error"):
            del q[k]
    return lambda: changed_after(folder(ALL_RHO, 0, partials={run: n}, done_first=run, error=dict(SHORT_OF_MEMORY, stage="ours", traceback=["reil_c4_h.py:888:run_local", "reil_c4_h.py:854:_run_local"]), tweak=others_tell(run, *others)), lambda rec: on_part(rec, run, cut))


def failed_at_a_point_it_had_passed(r):
    """J_V 의 run 12 가 끝자리가 갈리는 좌표에 놓인 제 여섯째 점을 돌려받았는데, 그 점을 다시 계산하다 util 이 오류를 냈다 — 여섯째 평가에서는 나지 않았다."""
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 12):
        at_the_same_point(r, nine_of(12)[5])
        not_reevaluated(r)


def three_others_tell(region, run, at, value, n=MAXFEV):
    """이 시작점은 평가 n 번 만에, at 째 점과 간격 제약을 똑같이 어긴 점의 3.5 를 돌려받았다 — 유한하지 않은 평가는 일곱이다. 시작점이 다른 세 행은 그 첫째 · 넷째 · 아홉째 점을 돌려받아 거기서의 값을 말한다 (NaN · NaN · value). A0 의 run 83 에서는 아홉째가 앞의 점 모두보다
    분명히 덜 어겨 목록에 먼저 든다. A1 의 run 59 에서는 아홉째가 넷째와 실수의 끝자리에서만 갈린다 — 목록에 들었으면 넷째보다, 따라서 넷째만큼 어긴 돌려받은 점보다도 덜 어긴 것이고, 들지 못했으면 아홉을 마친 목록이 NaN 뿐이라 열째인 이 점도 들지 못한다."""
    nine = nine_of(run, region)

    def f(r):
        if r["unit"] == f"rho|{region}|0" and r["run_id"] in (run, 41, 95):      # 같은 아홉 점에서 J_V 가 유한하지 않으면 비도 그렇다
            r["n_nonfinite"] = POINTS
        if r["unit"] != f"J_V|{region}|0":
            return
        if r["run_id"] == run:
            beside_the_ninth(value=3.5, lost=7, k=at - 1)(r)
            if n < MAXFEV:
                r.update(heard(n), status=6, message=ENDED[6][1], n_eval=n, nfev=n, nit=MAXITER)
        for other, k in ((41, 0), (95, 3)):
            if r["run_id"] == other:
                no_value(r)
                at_point(r, nine[k])
        if r["run_id"] == 126:
            out_of_budget(r)
            at_point(r, nine[8])
            r.update(fun=value, value=value, witness=witness_of(r))
    return lambda: folder(tweak=f)


def lost_where_it_failed(r):
'''),
    # 이웃한 정상 기록 — 위의 거부들 곁에서, 정말 나올 수 있는 것
    ('''    "stopped_a_hair_inside_the_tolerance": lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED), lambda rec: on_part(rec, PT, lambda q: q.update(x=[*q["x"][:2], 0.2501464974025106, 0.2500464974035106]))),
''', '''    "stopped_a_hair_inside_the_tolerance": lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED), lambda rec: on_part(rec, PT, lambda q: q.update(x=[*q["x"][:2], 0.2501464974025106, 0.2500464974035106]))),
    "partials_that_came_back_to_the_points_of_other_rows": came_back_to_other_rows,
    "stopped_where_other_rows_had_a_value": stopped_where_others_had_a_value,
    "linear_algebra_failed_in_the_second_evaluation": lambda: changed_after(folder(ALL_RHO, 0, partials={7: 2}, done_first=7, error=UNCLASSIFIED), functools.partial(failed_in_linear_algebra, n=2, tid=7)),
    "better_value_than_the_ninth_that_was_closer": three_others_tell("A0", 83, 1, 5.0),
    "stopped_after_the_value_was_recalculated": stopped_after_the_recalculation,
    "linear_algebra_failed_before_the_better_value": returned_early(11, 5, 1, 1.011, (9, 3, 3.5), (10, 7, 0.5)),
    "linear_algebra_failed_where_a_closer_point_was_worse": returned_early(16, 6, 5, 1.5, (15, 1, 3.5)),
    "ratio_of_a_partial_that_multiplies_back_to_less_than_its_part": ratio_that_multiplies_back_to_less,
'''),
    ('''    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole
'''.rstrip("\n"), '''    "partials_that_came_back_to_the_points_of_other_rows": lambda v: v.told == [(PT + k, "label", NO_MEMORY, SHAPE["rho"]["n_eval"]) for k in range(4)] and [[(r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and q["x"] == r["x"] and beside(r, "J_V|A0|1")] for q in v.parts] == [
        [("rho", 2)], [("J_D", 3)], [("J_V", 6)], []] and [on_the_edge(q["x"], box_of("A0")) for q in v.parts] == [False, False, True, False] and v.parts[3]["x"] == nine_of(4)[0] and {(r["objective"], r["n_eval"]) for r in v.rows if r["state"] == "COMPLETED" and r["error"] and r["run_id"] == 4} == {("J_V", 1), ("J_D", 1), ("rho", 1)},
    "stopped_where_other_rows_had_a_value": lambda v: v.told == [(PT + 4, "optimize", NO_MEMORY, 1), (PT + 5, "optimize", "UnclassifiedTermination", SHAPE["rho"]["n_eval"]), (PT + 6, "label", NO_MEMORY, SHAPE["rho"]["n_eval"])] and v.parts[1]["fun"] != v.parts[1]["fun"]
        and sorted((r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and beside(r, "J_V|A0|1") and r["x"] in (nine_of(9)[0], v.parts[1]["x"], v.parts[2]["x"])) == [("J_D", 0), ("J_V", 9), ("rho", 6)],
    "linear_algebra_failed_in_the_second_evaluation": lambda v: "status -2" in v.text and [[q[k] for k in ("n_eval", "nfev", "nit", "n_nonfinite")] + [q["x"] == first_nine(q["x0"], *box_of(q["region"]))[0][0] == unmoved(q["x0"], *box_of(q["region"])) == q["x0"], q["fun"] == q["fun"]] for q in v.parts] == [[2, 1, 0, 0, True, True]],
    "better_value_than_the_ninth_that_was_closer": lambda v: v.whole and [(r["value"], r["nfev"], r["n_nonfinite"], r["x"][2:] == nine_of(83)[0][2:]) for r in v.rows if (r["unit"], r["run_id"]) == ("J_V|A0|0", 83)] == [(3.5, MAXFEV, 7, True)]
        and [(k, repr(r["value"])) for k in (0, 3, 8) for r in v.rows if r["unit"] == "J_V|A0|0" and r["x"] == nine_of(83)[k]] == [(0, "nan"), (3, "nan"), (8, "5.0")],
    "stopped_after_the_value_was_recalculated": lambda v: v.told == [(PT + k, "ours", NO_MEMORY, SHAPE["rho"]["n_eval"]) for k in range(3)]
        and [(q["fun"] == q["value"], on_the_edge(q["x"], box_of("A0")), q["witness"]) for q in v.parts] == [(True, False, "valid"), (False, True, "valid"), (False, True, "invalid:REEVAL_ERROR")]
        and [[(r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and q["x"] == r["x"] and beside(r, "J_V|A0|1") and (r["components"] or {"J_V": r["value"]})["J_V"] == q["components"]["J_V"]] for q in v.parts] == [[("rho", 2)], [("J_V", 6)], []],
    "linear_algebra_failed_before_the_better_value": lambda v: "status -2" in v.text and [[q["x"] == nine_of(11)[0]] + [q[k] for k in ("n_eval", "nfev", "n_nonfinite", "fun")] for q in v.parts] == [[True, 5, 4, 0, 1.011]]
        and [(k, r["run_id"], r["value"]) for k in range(9) for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|0") and r["x"] == nine_of(11)[k]] == [(2, 9, 3.5), (6, 10, 0.5)],
    "linear_algebra_failed_where_a_closer_point_was_worse": lambda v: "status -2" in v.text and [[q["x"] == nine_of(16)[4], over(nine_of(16)[4]) > over(nine_of(16)[0]) > 0] + [q[k] for k in ("nfev", "nit", "fun")] for q in v.parts] == [[True, True, 5, 0, 1.5]]
        and [(k, r["run_id"], r["value"]) for k in range(9) for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|0") and r["x"] == nine_of(16)[k]] == [(0, 15, 3.5)],
    "ratio_of_a_partial_that_multiplies_back_to_less_than_its_part": lambda v: v.told == [(PT + 4, "label", NO_MEMORY, SHAPE["rho"]["n_eval"])] and [(q["x"] == nine_of(9)[3], q["fun"] == 1.2 / 0.57 and q["fun"] * 0.57 < 1.2) for q in v.parts] == [(True, True)]
        and [r["value"] for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|1") and r["x"] == nine_of(9)[1]] == [1.2] and min(r["value"] for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|1")) == 0.57,
    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole
'''.rstrip("\n")),
    ('''    v.told = [(e["task_id"], e.get("stage"), e.get("type"), (e.get("partial") or {}).get("n_eval")) for ln in lines for e in ln.get("structural") or []]
''', '''    v.told = [(e["task_id"], e.get("stage"), e.get("type"), (e.get("partial") or {}).get("n_eval")) for ln in lines for e in ln.get("structural") or []]
    v.parts = [r["structural_partial"] for r in v.rows if "structural_partial" in r]
'''),
    # 거부 · 보류 경우
    ('''    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
''', '''    # 멈춘 작업의 부분 기록이 돌려받은 점과 값 — 앞의 wave 가 넘기는 J_V · J_D 의 행과 같은 점이면 그 행들과도 맞아야 한다. 이웃한 받음은 `partials_that_came_back_to_the_points_of_other_rows` 다
    ("ratio_of_a_partial_at_a_fourth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: stopped_ratio(nine_of(4)[3], 1.05, beside_the_stopped_wave(4, in_util(4)))),
    ("ratio_of_a_partial_at_a_second_point_that_failed", H("둘째 평가의 오류가 난 점의 값"), None, lambda: stopped_ratio(nine_of(4)[1], 1.05, beside_the_stopped_wave(4, in_util(2)))),
    ("ratio_of_a_partial_below_its_first_part", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 0), 0.5)),
    ("ratio_of_a_partial_below_its_second_part", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.001)),
    ("ratio_of_a_partial_above_both_of_its_parts", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("rho|A0|1", 0), 1.2)),
    ("ratio_of_a_partial_lost_where_its_parts_were_not", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(
        ("rho|A0|1", 0), math.nan, beside_the_stopped_wave(5, not_finite(POINTS), "J_V"), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    ("value_of_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=IN_THE_LABELS), lambda rec: on_part(rec, 11, it_returned(rec["STORE_A"]["phase_a"][AT("J_V|A0|0")][9]["x"], 3.5)))),
    ("value_of_a_partial_unlike_the_second_part_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={2 * 128 + 11: SHAPE["one"]["n_eval"]}, done_first=2 * 128 + 11, error=IN_THE_LABELS), lambda rec: on_part(rec, 2 * 128 + 11, it_returned(rec["STORE_A"]["phase_a"][AT("J_D|A0|0")][9]["x"], 3.5)))),
    # 재평가의 칸까지 적고 멈췄으면 그 점에서 다시 계산한 값과 두 성분도 말한다 — 끝자리가 갈리는 좌표에서도 바로 그 점의 것이다. 이웃한 받음은 `stopped_after_the_value_was_recalculated` 다
    ("first_part_told_by_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 0), 1.5, again=(1.5, 1.5, 2.0))),
    ("second_part_told_by_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.2, again=(1.2, 1.2, 2.3))),
    ("part_told_by_a_partial_on_an_edge_unlike_the_value_there", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 6), 1.006, with_the_points_of_the_partials, again=(1.5, 1.5, 2.0))),
    ("ratio_of_a_partial_unlike_its_own_parts", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.2, again=(1.2, 1.0, 2.003))),
    ("value_of_a_partial_unlike_its_own_recalculation", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 11, lambda q: it_returned(q["x"], 1.011, again=(1.5,))(q)))),
    # 다시 계산하다 util 이 오류를 냈다고 적은 점 — 같은 점을 같은 코드로 계산하므로, 값을 얻은 행이 있을 수 없다. 이웃한 정상 기록은 위의 것과 `reevaluation_failed_on_an_edge` 다
    ("recalculation_of_a_partial_failed_where_it_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 11, lambda q: failed_when_recalculated(q["x"], 1.011)(q)))),
    ("recalculation_of_a_partial_failed_where_another_row_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        stopped_ratio(("J_V|A0|1", 6), 1.006, with_the_points_of_the_partials, again=(1.006, 1.006, 2.0)), lambda rec: on_part(rec, PT, not_reevaluated))),
    ("recalculation_failed_where_another_objective_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_beside_the_other_objective)),
    # 값을 적은 행이 없어도, 어느 행이 처음 아홉에서 오류 없이 지나온 점이면 그렇다 — 앞의 것에서는 시작점이 다른 두 행 (일곱째 평가에서 오류로 끝났다) 이 여섯째로, 뒤의 둘에서는 제 행만 지나왔다. 셋 다 끝자리가 갈리는 좌표에 놓인 점이다
    ("recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        stopped_ratio(nine_of(12)[5], 1.05, beside_the_stopped_wave(12, in_util(7)), again=(1.05, 1.0, 2.1)), lambda rec: on_part(rec, PT, not_reevaluated))),
    ("recalculation_of_a_partial_failed_at_a_point_it_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={12: SHAPE["one"]["n_eval"]}, done_first=12, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 12, failed_when_recalculated(nine_of(12)[5], 1.012)))),
    ("recalculation_failed_at_a_point_it_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_at_a_point_it_had_passed)),
    # 비가 무한대다 — 두 성분이 유한해야 하고 (하나라도 아니면 NaN 이다), 분모가 보통의 크기면 넘칠 수 없다
    ("infinite_ratio_of_a_partial_where_a_part_was_infinite", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(
        ("J_V|A0|1", 0), math.inf, lambda r: beside_the_stopped_wave(5, not_finite(POINTS), "J_V")(r) or beside_the_stopped_wave(0, came_back(None, math.inf, 1), "J_V")(r), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    ("infinite_ratio_of_a_partial_where_both_parts_were_finite", H("넘친 비"), None, lambda: stopped_ratio(
        nine_of(9)[0], math.inf, beside_the_stopped_wave(5, not_finite(POINTS), "J_V"), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    # 멈춘 작업이 돌려받은 점이 다른 행의 처음 아홉 가운데 하나다 — 그 비가 말하는 것보다 나쁜 값을 돌려받았거나, 거기서는 값을 얻지 못했다
    ("first_part_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(9)[0], 1.005, tid=PT + 4)),
    ("second_part_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(14)[0], 1.1, beside_the_stopped_wave(14, set_to(value=2.5, fun=2.5), "J_D"), tid=PT + 4)),      # 그 시작점의 ρ 는 아직 돌지 않았다
    ("ratio_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(4)[0], 1.02)),      # 두 성분은 그 비 아래고, ρ 의 1.04 만 위다
    ("ratio_of_a_partial_at_a_start_that_lost_its_value", TOGETHER, None, lambda: stopped_ratio(nine_of(3)[0], 1.05, beside_the_stopped_wave(3, failed_after_nine_without_a_value, "J_V", "rho"), error=UNCLASSIFIED)),
    # util 안에서 멈춘 평가는 마치지 못했다 — 그 값은 셀 수 없다. 이웃한 받음은 `stopped_just_after_a_value_was_lost` 다 (우리 코드에서 멈췄으면 센 뒤였을 수 있다)
    ("value_lost_in_the_evaluation_that_stopped_inside_util", TOGETHER, None, lambda: changed_after(halt(partials={PT: 1}, error=IN_UTIL), lambda rec: on_part(rec, PT, not_finite(1)))),
    # 아홉을 마치기 앞에 돌아온 작업도, 마친 점들 가운데 가장 나은 것을 돌려받았어야 한다. 이웃한 받음은 `linear_algebra_failed_before_the_better_value` 다
    ("value_returned_early_where_the_third_was_better", TOGETHER, None, returned_early(11, 5, 1, 1.011, (9, 3, 0.75), (10, 7, 0.5))),
    # 간격을 어긴 점끼리도 그렇다 — 그렇게 돌아올 때는 벌점이 0 이라, 더 어긴 점이라도 값이 작은 쪽을 돌려준다. 이웃한 받음은 `linear_algebra_failed_where_a_closer_point_was_worse` 다
    ("value_returned_early_where_a_point_further_out_was_better", TOGETHER, None, returned_early(16, 6, 1, 3.5, (15, 5, 1.5))),
    # 아홉을 다 마쳤어도 반복을 시작하기 앞이면 그렇다. 여덟 칸을 적다가 끊겨 반복 수가 없는 부분 기록이면, 평가가 아홉보다 적을 때 그렇다 — 셋째 것은 그보다 많아 벌점을 모르므로 끊긴 칸만 보류다
    ("value_returned_before_the_first_turn_where_a_point_further_out_was_better", TOGETHER, None, returned_early(16, POINTS + 1, 1, 3.5, (15, 5, 1.5))),
    ("value_returned_early_in_cells_cut_before_the_turns", TOGETHER, None, cut_before_the_turns(16, 6, 1, 3.5, (15, 5, 1.5))),
    ("value_returned_late_in_cells_cut_before_the_turns", H("메모리 오류로 끊긴 칸"), None, cut_before_the_turns(16, MAXFEV, 4, 3.5, (15, 1, 1.5))),
    # 처음 아홉 뒤에 평가한 점이 없으므로, 끝자리가 갈리는 좌표에서도 돌려받은 값은 바로 그 점의 것이다
    ("value_returned_early_on_an_edge_unlike_the_value_there", S(7, "twin_rows", "같은 점의 값"), None, returned_early(12, 8, 6, 1.5, (11, 6, 3.5))),
    # 뒤에 평가한 점의 무한대를 돌려받았는데 유한한 값이 하나 있었다 — 그 점은 넷째 점과 똑같이 어겼다. NaN 뿐이던 목록에 처음 드는 값은 넷째의 것이거나 넷째보다 덜 어긴 점의 것이라 (아홉째가 끝자리만큼 그럴 수 있다) 이 점보다 낫거나 이 점을 들지 못하게 한다. 첫 점부터 값이 있었으면 유한한 값은 어디서 나와도 무한대를 이긴다
    ("infinite_value_that_broke_the_gap_as_much_as_the_fourth", FROM_THE_NINE, None, told_of(59, "A1", J_V=beside_the_ninth(value=math.inf, lost=MAXFEV - 1, k=3))),
    ("infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth", FROM_THE_NINE, None, told_of(82, "A1", J_V=lambda r: (came_back(None, math.inf, MAXFEV - 1)(r), at_point(r, [*r["x"][:2], 1.0707635672932865, 1.4000100000000038]), r.update(witness=witness_of(r))))),
    # 유한한 값에서도 그렇다 — 평가가 꼭 열 번일 때다. 이웃한 받음은 `better_value_than_the_ninth_that_was_closer` 다 (거기서는 아홉째가 분명히 덜 어겨 먼저 들었고, 그 값이 돌려받은 것보다 나쁘다)
    ("value_that_the_ninth_beat_or_shut_out", TOGETHER, None, three_others_tell("A1", 59, 4, 3.0, POINTS + 1)),
    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
'''),
]

# ---------------------------------------------------------------- 규칙 R10 — 멈춘 작업의 부분 기록이 돌려받은 점과 값도, 같은 점을 말하는 다른 행과 맞아야 한다
TOLD = [
    ('''    다시 계산한 값과 라벨도 같고, 그 점의 평가에서 util 이 오류를 냈으면 (`failed_at`) 같은 자료 행의 어느 행도 그 점의 값을 얻지 못한다."""
''', '''    다시 계산한 값과 라벨도 같고, 그 점의 평가에서 util 이 오류를 냈으면 (`failed_at`) 같은 자료 행의 어느 행도 그 점의 값을 얻지 못한다. 돌려받은 뒤에 멈춘 작업의 부분 기록도 그 점의 값을 말한다 — 최적화기가 적은 값은, 끝자리가 갈리는
    좌표에 놓인 점이면 (`on_the_edge`) 바로 그 점의 것인지 모르므로 보지 않는다 (처음 아홉 뒤에 평가한 점이 없으면 안다 — 아홉은 평가한 비트 그대로 돌아온다). 재평가의 칸까지 적었으면 (reil_c4_h.py:875–877) 다시 계산한 값과 두 성분, 그리고 다시 계산하다 난 오류는
    늘 그 점의 것이다. 어느 행이 처음 아홉 가운데 마친 점에서도 util 은 오류를 내지 않았다."""
'''),
    ('''    broke, valued = {False: set(), True: set()}, set()                 # 오류가 난 (자료 행, 점) — 둘째 평가의 것은 따로 · 다시 계산해 값을 얻은 (자료 행, 점)
''', '''    broke, valued = {False: set(), True: set()}, set()                 # 오류가 난 (자료 행, 점) — 둘째 평가의 것은 따로 · util 이 오류 없이 계산한 (자료 행, 점)
'''),
    ('''            if whole and returned:
                if kind != "J_Vs" and not r["reeval_error"]:
                    valued.add((row, marshal.dumps(r["x"], 2)))
                if not cornered(r):
                    ends.setdefault((u, marshal.dumps(r["x"], 2)), []).append(tuple(r["x_base"]))
                seen = {} if r["reeval_error"] else {**(r["components"] if kind == "rho" else {kind: r["value"]}), "라벨": [r["n_out_PE"], r["n_out_NE"], r.get("label_error")]}
                for k, v in {**seen, f"{kind} 의 재평가": r["reeval_error"]}.items():
                    told.setdefault((row, marshal.dumps(r["x"], 2), k), []).append(v)
''', '''            if returned:
                key, seen = marshal.dumps(told_by["x"], 2), []
                if whole and not r["reeval_error"]:
                    seen = [*(r["components"].items() if kind == "rho" else [(kind, r["value"])]), ("라벨", [r["n_out_PE"], r["n_out_NE"], r.get("label_error")])]
                elif not whole:                                       # ρ 의 부분 기록은 그 비를 말하고, 재평가의 칸까지 적었으면 두 성분도 말한다
                    said = (kind, None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]), (kind, q.get("value")), *(q.get("components") or {}).items()
                    seen = [(k, v) for k, v in said if v is not None]
                if seen and kind != "J_Vs":
                    valued.add((row, key))
                if told_by.get("reeval_error") and kind != "J_Vs":    # 바로 그 점을 다시 계산하다 util 이 오류를 냈다 — 그 점의 값은 누구도 얻지 못한다
                    broke[False].add((row, key))
                if whole:
                    seen.append((f"{kind} 의 재평가", r["reeval_error"]))
                    if not cornered(r):
                        ends.setdefault((u, key), []).append(tuple(r["x_base"]))
                for k, v in seen:
                    told.setdefault((row, key, k), []).append(v)
'''),
    ('''            if kind != "J_Vs" and told_by.get("n_eval") and not early:      # 처음 아홉 가운데 마친 점들이 어땠는지를 말한다 — 끝까지 가지 못한 행도 거기까지의 비유한의 수는 말한다
''', '''            if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):      # 처음 아홉 가운데 마친 점들이 어땠는지를 말한다 — 끝까지 가지 못한 행도 거기까지의 비유한의 수는 말한다. 하나만 마치고 돌아온 것은 그 값 말고 더 말할 것이 없고, 첫 평가가 실패했으면 그 하나는 옮기기 앞의 시작점의 것이다
'''),
    ('''                back.append((u, run, told_by, *finished(told_by, first_nine(task[r["task_id"]]["x0"], *boxes[region]))))
''', '''                nine, more = finished(told_by, first_nine(task[r["task_id"]]["x0"], *boxes[region]))
                back.append((u, run, told_by, nine, more))
                if len(nine) > 1:                                     # 하나뿐이면 그것은 옮기기 앞의 시작점의 것일 수 있다 (`failed_at`)
                    valued.update((row, p) for _, p, *_ in nine)
'''),
    ('''    free, far, fun, c, after = r["region"] == "A2", over_by(r), r["fun"], branch(r["fun"]), r["nfev"] - size
''', '''    free, far, fun, c, after = r["region"] == "A2", over_by(r), r["fun"], branch(r["fun"]), r["nfev"] - size
    soon = r["nfev"] < POINTS or r.get("nit") == 0                     # 반복을 시작하기 앞에 돌아왔다 — 반복 수를 적기 앞에 끊긴 부분 기록이면 평가가 아홉보다 적을 때만 안다
'''),
    (''' (벌점이 얼마였는지는 기록에 없다) ''', ''' (벌점이 얼마였는지는 기록에 없다). 반복을 시작하기 앞에 돌아온 행만은 벌점이 0 이라 (cobyqa/main.py:525–576) 어긴 점끼리는 값이 작으면 이긴다 '''),
    ('''        return v is not None and (v < fun and near in (0, 1) or v == fun and near in ((0, 1) if k < at else (1,)))
''', '''        return v is not None and (v < fun and (soon or near in (0, 1)) or v == fun and near in ((0, 1) if k < at else (1,)))
'''),
    ('''    (reil_c4_h.py:823–831). 어디서 끊겼는지를 오류로 적지 못한 부분 기록은 마지막 하나를 마쳤는지 모르므로, 그 하나를 뒤의 수로 친다."""
''', '''    (reil_c4_h.py:823–831). 어디서 끊겼는지를 오류로 적지 못한 부분 기록은 마지막 하나를 마쳤는지 모르므로, 그 하나를 뒤의 수로 친다 — util 안에서 멈췄으면 그것은 마치지 못했다."""
'''),
    ('''    e = r.get("error")
    done = r["n_eval"] - (not e or called_by(e))
    return nine[:done], done + (not e) - len(nine[:done])
''', '''    e, stop = r.get("error"), r.get("stop_error") or {}
    done = r["n_eval"] - (not e or called_by(e))
    unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")
    return nine[:done], done + unsure - len(nine[:done])
'''),
    ('''    narrow = nine_agree(pa, back, told, False)                         # 좁게 놓아도 함께 나올 수 있으면 넓게 놓아도 그렇다 — 놓을 수 있는 갈래가 더 많을 뿐이다
    need("twin_rows", "처음 아홉 점", narrow or nine_agree(pa, back, told, True))
''', '''    dens = functools.lru_cache(maxsize=None)(lambda row: [best(pa[f"{d}|A0|{row}"]) for d in ("J_V", "J_D")])      # 그 자료 행의 ρ 를 나누는 두 수
    narrow = nine_agree(dens, back, told, False)                       # 좁게 놓아도 함께 나올 수 있으면 넓게 놓아도 그렇다 — 놓을 수 있는 갈래가 더 많을 뿐이다
    need("twin_rows", "처음 아홉 점", narrow or nine_agree(dens, back, told, True))
'''),
    ('''    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:]))
''', '''    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:])
         and all(rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")], v[0], dens(row)) for (row, key, k), v in told.items() if k == "rho"))
'''),
    ('''def nine_agree(pa, back, told, wide):
    """자료 행 · 상자 · run 이 같은 행은 처음 아홉 점이 같다 — 거기서 나온 J_V 와 J_D 의 값이 무엇이었든, 그 행들이 모두 함께 나올 수 있는가 (`asked` · `some_way`). 그 점의 값은 같은 자료 행의 다른 칸이 말하기도
    한다 (돌려준 점이 바로 그 점인 행). ''', '''def rated_ok(parts, ratio, dens):
    """멈춘 작업이 적은 ρ 의 값이, 다른 행이 바로 그 점에서 말한 두 성분 (모르면 None) 과 맞는가 — 두 성분이 모두 유한하면 두 비 가운데 큰 것이고, 하나라도 유한하지 않으면 NaN 이다 (reil_c4_h.py:474–480)."""
    have = [(v, d) for v, d in zip(parts, dens) if v is not None]
    if ratio != ratio:
        return len(have) < 2 or not all(num(v) for v, _ in have)
    return all(num(v) and v / d <= ratio for v, d in have) and (len(have) < 2 or ratio in [v / d for v, d in have])


def at_most(ratio, den):
    """den 으로 나눈 것이 이 비를 넘지 않는 수의 위쪽 끝 — 나눗셈과 곱셈의 반올림만큼 넉넉하다."""
    return math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)


def nine_agree(dens, back, told, wide):
    """자료 행 · 상자 · run 이 같은 행은 처음 아홉 점이 같다 — 거기서 나온 J_V 와 J_D 의 값이 무엇이었든, 그 행들이 모두 함께 나올 수 있는가 (`asked` · `some_way`). 그 점의 값은 같은 자료 행의 다른 칸이 말하기도
    한다 (돌려준 점이 바로 그 점인 행). 멈춘 작업이 그 비만 말한 점이면, 그 비가 유한할 때 두 성분도 유한하고 비가 허락하는 것 (`at_most`) 보다 크지 않다. '''),
    ('''    groups, dens = {}, {}
    for u, run, r, nine, more in back:
        kind, region, row = u.split("|")
        groups.setdefault((row, BOX_OF[region], run), []).append((("J_V", "J_D", "rho").index(kind), r, nine, more))
        if kind == "rho" and row not in dens:
            dens[row] = [best(pa[f"{d}|A0|{row}"]) for d in ("J_V", "J_D")]
''', '''    groups = {}
    for u, run, r, nine, more in back:
        kind, region, row = u.split("|")
        groups.setdefault((row, BOX_OF[region], run), []).append((("J_V", "J_D", "rho").index(kind), r, nine, more))
'''),
    ('''        rated, one = any(o == 2 for o, *_ in rows), all(o == 0 for o, *_ in rows)
        known, there = [], []
''', '''        rated, known, there = any(o == 2 for o, *_ in rows), [], []
'''),
    ('''            two = [told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]
            ratio = None if not rated or None in two else max(v / d for v, d in zip(two, dens[row])) if all(map(num, two)) else math.nan
            both = [ANY_VALUE if v is None else (branch(v),) for v in two]
            known.append((*two, ratio))
            there.append(tuple((a, b, c) for a in both[0] for b in ((0,) if one else both[1])
                               for c in (ONLY_NAN if a or b else (branch(ratio),) if ratio is not None else (0, 1) if rated and (wide or min(dens[row]) < 1e-154) else (0,))))
''', '''            *two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "rho"))      # said = 멈춘 작업이 이 점에서 적은 비
            den = dens(row) if rated or said is not None else ()
            ratio = said if said is not None else None if not rated or None in two else max(v / d for v, d in zip(two, den)) if all(map(num, two)) else math.nan
            both = [ANY_VALUE if v is None else (branch(v),) for v in two]
            known.append((*(two if said is None else [at_most(said, d) if v is None else v for v, d in zip(two, den)]), ratio))
            there.append(tuple((a, b, c) for a in both[0] for b in both[1]
                               for c in (ONLY_NAN if a or b else (branch(ratio),) if said is None and ratio is not None else (0, 1) if den and (wide or min(den) < 1e-154) else (0,)) if said is None or c == branch(said)))
'''),
]

# ---------------------------------------------------------------- 규칙 R11 — NaN 뿐이던 목록에 처음 값으로 든 점까지 본 정확한 식 (원장 §236 의 표 15 가 말한 몫을 닫는다)
ENTRY = [
    ('''    목록에는 NaN 인 점 하나가 있거나 값이 있는 점들이 있다. NaN 인 점이 있는 동안에는 그보다 덜 어긴 점만 들어와 그것을 밀어내고, 값이 있는 점이 한 번 들어온 뒤로는 NaN 이 들어오지 못한다. 그래서 점마다 셋을 말한다 —
      목록에 들지 못할 때 될 수 있는 갈래 (아직 NaN 뿐이고, 이 점이 그보다 덜 어기지 않았다) · 목록이 값을 받을 때 될 수 있는 갈래 (돌려받은 점을 이기는 것은 없다 — `beats`) · 앞의 점보다 모두 덜 어겨 NaN 뿐인 목록에 들 수 있는가.
''', '''    목록에는 NaN 인 점 하나가 있거나 값이 있는 점들이 있다. NaN 인 점이 있는 동안에는 그보다 덜 어긴 점만 들어와 그것을 밀어내고, 값이 있는 점이 한 번 들어온 뒤로는 NaN 이 들어오지 못한다. 그래서 점마다 세 자리에서 될 수 있는 갈래를 말한다 —
      목록이 NaN 뿐인 채로 남을 때 (이 점도 NaN 이거나, 앞의 점보다 덜 어기지 않았다) · NaN 뿐이던 목록에 처음 값으로 들 때 (`opens`) · 목록에 이미 값이 있을 때. 뒤의 둘에서는 돌려받은 점을 이기지 않아야 한다 (`beats`).
'''),
    ('''        return [(which, ((ANY_VALUE, (), False),) * size, ((n - more, n), None))]
''', '''        return [(which, ((ANY_VALUE, (), ()),) * size, ((n - more, n), None))]
'''),
    ('''    def beats(k, b, at):
''', '''    def to(k, at):
        """k 째 점이, at 째에 평가해 돌려받은 점보다 덜 어겼는가 (`nearer`)."""
        return 0 if at == size and no_less[k] else nearer((gaps[k], nine[k][0][2:]), (far, r["x"][2:] if at < size else None))

    def opens(k, b, at):
        """NaN 뿐이던 목록에 k 째 점이 갈래 b 로 처음 들 수 있는가 — 앞의 점 모두보다 덜 어겼어야 한다. 그 값이 돌려받은 값보다 나쁘지 않으면 돌려받은 점은 이 점보다도 덜 어겼어야 하므로 (`beats`), 앞의 점 가운데 돌려받은 점보다
        더 어기지 않은 것이 있을 수 없다."""
        v = math.inf if b else known[k] if known else None
        return first[k] is not False and not (v is not None and v <= fun and any(to(i, at) in (0, 1) for i in range(k)))

    def beats(k, b, at):
'''),
    ('''        near = 0 if at == size and no_less[k] else nearer((gaps[k], nine[k][0][2:]), (far, r["x"][2:] if at < size else None)) if out else 0
''', '''        near = to(k, at) if out else 0
'''),
    ('''            steps.append((() if k == at and c < 2 else may, tuple(b for b in may if not beats(k, b, at)), first[k]))      # 값이 있는 점을 거기서 돌려받았으면 거기서 목록에 들었다
''', '''            steps.append((() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True),      # 값이 있는 점을 거기서 돌려받았으면 거기서 목록에 들었다
                          tuple(b for b in may if b < 2 and opens(k, b, at) and not beats(k, b, at)), tuple(b for b in may if not beats(k, b, at))))
'''),
    ('''    blocked, taken, first = point
    n += c > 0
    if held:
        return ((n, True),) * (c in taken)
    return ((n, False),) * (c in blocked and (c == 2 or first is not True)) + ((n, True),) * (c < 2 and c in taken and first is not False)
''', '''    blocked, entry, taken = point
    n += c > 0
    if held:
        return ((n, True),) * (c in taken)
    return ((n, False),) * (c in blocked) + ((n, True),) * (c in entry)
'''),
]

# ================================================================ 4. 판정 모형 — 새 기록과 R1 – R5
# ---------------------------------------------------------------- 등록할 것 (규칙은 그대로) — 두 창의 반례 · 이웃한 대조 · 우리가 더 찾은 자리
CASES_STEP = [
    # 정상 기록 넷과 그 기대
    ('''    "stopped_after_a_failure_named_like_a_stop": lambda: changed_after(halt(partials={PT: 12}, error=dict(STOP_ERROR, stage="ours")), lambda r: on_part(r, PT, lambda q: (ended_by_its_error(q), q["error"].update(type="MemoryError")))),
}
''', '''    "stopped_after_a_failure_named_like_a_stop": lambda: changed_after(halt(partials={PT: 12}, error=dict(STOP_ERROR, stage="ours")), lambda r: on_part(r, PT, lambda q: (ended_by_its_error(q), q["error"].update(type="MemoryError")))),
    # 정정 기록에서 더한 것 — 거부하는 새 경우와 이웃한, 나올 수 있는 기록
    "returned_beside_a_number_that_nothing_gives": lambda: folder(tweak=one_row(moved_to(0.12500000000000006, 0.99), run=0)),
    "start_returned_by_two_objectives": told_of(3, J_V=came_back(0, 3.0, 0), rho=came_back(0, 3.0, 0)),
    "evaluated_again_a_little_closer": lambda: folder(tweak=closer_again),
    "stopped_in_the_last_evaluation": lambda: halt(partials={PT: MAXFEV}),
    "disk_sample_over_the_limit_left_uncounted": lambda: changed_after(NORMAL["late_first_disk_sample_after_a_whole_wave"](), sample_left_uncounted),
}
'''),
    ('''    "stopped_after_a_failure_named_like_a_stop": W("partial_type 오류의 이름"),
''', '''    "stopped_after_a_failure_named_like_a_stop": W("partial_type 오류의 이름"),
    "disk_sample_over_the_limit_left_uncounted": W("세지 않은 용량 표본", IN_A_STOP),
'''),
    ('''    "stopped_after_a_failure_named_like_a_stop": lambda v: v.told == [(PT, "ours", ONE_ERROR, 12)] and v.ln["structural"][0]["partial"]["error"]["type"] == NO_MEMORY,
''', '''    "stopped_after_a_failure_named_like_a_stop": lambda v: v.told == [(PT, "ours", ONE_ERROR, 12)] and v.ln["structural"][0]["partial"]["error"]["type"] == NO_MEMORY,
    "returned_beside_a_number_that_nothing_gives": lambda v: v.quiet and [(ways_to(r["x"][3], 0.0, 1.0) > 0, ways_to(math.nextafter(r["x"][3], 0.0), 0.0, 1.0)) for r in v.rows if r["task_id"] == 0] == [(True, 0)]
        and v.rec["STORE_A"]["rho_denominators"]["rho|A0|0"][0] == 0.99,
    "start_returned_by_two_objectives": lambda v: v.quiet and [(r["objective"], r["x"] == r["x_base"], never_inside(r)) for r in v.rows if r.get("status") == 5] == [(d, True, True) for d in ("J_V", "rho")],
    "evaluated_again_a_little_closer": lambda v: v.quiet and sorted((r["run_id"], r["objective"]) for r in v.rows if r.get("status") == 5 and never_inside(r)) == [(6, "J_V"), (13, "J_V"), (16, "J_V"), (17, "J_V"), (17, "rho")]
        and [-1e-12 < float(over_by(r) - nine[k][-1]) <= 0 and (r["x"][2:] == nine[k][0][2:]) for r in v.rows if (r["unit"], r["run_id"]) in {(AT("J_V|A0|0"), run) for run in (6, 13, 16, 17)}
             for k, nine in [(0 if r["run_id"] == 17 else POINTS - 1, first_nine(r["x0"], *box_of("A0")))]] == [False, True, True, True],
    "stopped_in_the_last_evaluation": lambda v: v.told == [(PT, "optimize", ONE_ERROR, MAXFEV)],
    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole and not v.why and v.text.startswith("디스크 첫 표본 지연 — ") and [x["value"][1] < LIMITS["disk_free"] for x in v.disk] == [True] and not v.post,
'''),
    # 그것을 짓는 함수
    ('''def own_start(r):
''', '''def moved_to(d_N, value):
    """돌려준 점의 d_N 과 값을 이것으로."""
    def f(r):
        at_point(r, [*r["x"][:3], d_N])
        r.update(fun=value, value=value)
    return f


def next_to(v, a, b, way):
    """v 에서 way 쪽으로 처음 만나는, 최적화기가 돌려줄 수 있는 수."""
    v = math.nextafter(v, way)
    while not ways_to(v, a, b):
        v = math.nextafter(v, way)
    return v


def beside_the_ninth(d_P=0, d_N=0, value=math.nan, lost=0, k=POINTS - 1):
    """아홉이 모두 간격 제약을 어긴 행이 뒤에 평가한 점과 이 값을 돌려받았다 (NaN 이면 모든 평가가 NaN 이었다 · 아니면 유한하지 않은 평가는 lost 번). 그 점은 가장 덜 어긴 아홉째 점에서 (k 를 주면 그 점에서) 첫 좌표를 1e-3, 두 어긋남을 이만큼 옮긴 것이다
    — 무한대면 돌려줄 수 있는 수로 한 칸."""
    def f(r):
        (no_value if math.isnan(value) else came_back(None, value, lost))(r)
        (x, y, *gap), (lo, hi) = first_nine(r["x0"], *box_of(r["region"]))[k][0], box_of(r["region"])
        at_point(r, [x + 1e-3, y, *(next_to(v, a, b, by) if math.isinf(by) else landed(v + by, a, b) for v, a, b, by in zip(gap, lo[2:], hi[2:], (d_P, d_N)))])
        r["witness"] = witness_of(r)
    return f


def lost_with_the_ratio(run, **moved):
    """그 run 의 J_V 가 `beside_the_ninth` 의 점에서 NaN 이었고, 같은 아홉을 평가한 ρ 도 거기서 모두 NaN 이었다."""
    return {(run, "J_V"): beside_the_ninth(**moved), (run, "rho"): lambda r: r.update(n_nonfinite=POINTS)}


CLOSER_AGAIN = {(17, "J_V"): came_back(1, 3.5, 0), (17, "rho"): came_back(0, 3.0, 0), **lost_with_the_ratio(13), **lost_with_the_ratio(16), **lost_with_the_ratio(6, d_P=2e-13, d_N=1e-13)}


def closer_again(r):
    """아홉이 모두 간격 제약을 어긴 시작점 넷 — 뒤에 평가한 점이 아홉의 어느 점보다 실수의 끝자리만큼만 덜 어겼다. run 17 의 J_V 는 값이 더 작은 첫 점 대신 두 어긋남이 같은 둘째 점을 돌려받았고, run 13 과 16 의 J_V 는 아홉이 모두 NaN 이던 뒤에
    아홉째와 두 어긋남이 같은 점의 NaN 을 돌려받았다 — 그 수가 조금 덜 어긴 축척한 좌표에서도 나온다 (run 17 과 13 은 d_N 이, run 16 은 d_P 가). run 6 의 것은 1e-13 만큼 덜 어겼다. 이웃한 거부: `ratio_at_the_start_that_broke_the_gap_as_much` ·
    `value_lost_where_the_ninth_broke_the_gap_as_much` · `value_lost_where_the_ninth_was_already_the_closest` · `value_lost_a_little_beyond_the_ninth`."""
    change = CLOSER_AGAIN.get((r["run_id"], r["objective"]))
    if change and in_row_0(r, "A0"):
        change(r)


def sample_left_uncounted(rec, by=1):
    """늦어서 멈춘 첫 디스크 표본의 빈 자리가 한도보다 by 바이트 작았는데, 사후 검사에는 적히지 않았다 — 그 표본이 수인지 보다가 메모리가 모자라 세지 못했다 (reil_c4a_run.py:172–179 · :954–970)."""
    ln = rec["SUPERVISOR_A"][-1]
    free = ln["limits"]["disk_free"] - by
    ln["samples"]["disk"][0]["value"][1] = free
    for name in ("OPERATION", "RESOURCES"):
        rec[name]["waves"][-1]["resources"].update(disk_free_min=free)


def own_start(r):
'''),
    # 거부 · 보류 경우
    ('''WIDE_REFUSE, PARTIAL_REFUSE = wide_cases(), partial_cases()
''', '''def beside_a_failure(change):
    """재평가만 실패한 행의 다른 칸을 함께 바꾼다."""
    def f(rec):
        for rs in rows_of(rec):
            change(next(r for r in rs if r.get("reeval_error")))
    return f


def unwritten_check(rec):
    """디스크 표본이 한도를 넘어 멈춘 실행의 사후 검사에서 그 항목을 지운다 — 그 중지의 글이 있으면 실행기는 표본을 세지 못해도 적는다 (reil_c4a_run.py:954–970 · :1244–1246)."""
    for f in (rec["SUPERVISOR_A"][-1], rec["RULE_A"]):
        f["post_checks"] = [x for x in f["post_checks"] if x["value"]["item"] != "check_1_in_wave_sample"]
    rec["OPERATION"]["waves"][-1]["n_post_checks"] = rec["END_RECORD"]["experiment"]["post_checks"] = len(rec["RULE_A"]["post_checks"])


BESIDE_A_FAILURE = (                                                   # 재평가만 실패한 행 (끝자리 좌표) 에서 함께 바꾼 칸 — 첫 줄은 회신의 보기 그대로다
    ("five_cells", "끝난 까닭", lambda r: r.update(x=[r["x"][0], 999.0, *r["x"][2:]], fun=-1.0, nfev=99999, status=999, n_out_PE=123)),
    ("point_outside", "수와 점", lambda r: r["x"].__setitem__(1, 999.0)),
    ("negative_value", "수와 점", set_to(fun=-1.0)),
    ("one_more_evaluation", "두 번 적힌 수", lambda r: r.update(nfev=r["nfev"] + 1)),
    ("unknown_status", "끝난 까닭", set_to(status=999)),
    ("one_label", "칸의 이름", set_to(n_out_PE=123)),
    ("other_label", "칸의 이름", set_to(n_out_NE=123)),
    ("no_label", "칸의 이름", lambda r: r.pop("n_out_NE")),
    ("label_error", "칸의 이름", lambda r: r.update(label_error=dict(r["reeval_error"], stage="label"))),
    ("class", "잔차 · 등급 · 활성 경계", set_to(feasibility_class="infeasible")),
    ("witness", "증인", set_to(witness="invalid:NONFINITE")),
)
IN_WHICH = {"끝난 까닭": "row_result", "두 번 적힌 수": "row_result", "칸의 이름": "row_result", "수와 점": "row_type", "잔차 · 등급 · 활성 경계": "row_witness", "증인": "row_witness"}
FIXED_REFUSE = [                                                       # 정정 기록에서 더한 것 — 두 창이 v6 에서 든 반례와 그 이웃 · 우리가 더 찾은 같은 까닭의 자리
    # 축척한 좌표 어느 것에서도 나오지 않는 수 — 0.125 의 바로 위 숫자 (A0 의 d_N). 그 위의 숫자는 나온다 (`returned_beside_a_number_that_nothing_gives`)
    ("smallest_value_at_a_number_that_nothing_gives", S(6, "row_type", "수와 점"), None, lambda: folder(tweak=one_row(moved_to(0.12500000000000003, 0.99), run=0))),
    ("returned_number_that_nothing_gives", S(6, "row_type", "수와 점"), None, lambda: folder(tweak=one_row(moved_to(0.12500000000000003, 1.0005), run=1))),
    ("returned_number_that_nothing_gives_in_a_partial", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", lambda rec: on_part(rec, PT, lambda q: q["x"].__setitem__(3, 0.12500000000000003))),
    # 뒤에 평가한 점이 아홉의 어느 점보다 덜 어기지 않았다 — 두 어긋남이 같고 그 수가 덜 어긴 축척한 좌표에서는 나오지 않거나 (run 3 과 68 은 좌표가 하나뿐 · run 6 은 여럿이지만 아홉째의 것이 가장 덜 어겼다), 두 수가 한 칸씩 더 어긴 쪽이거나, 1e-13 만큼 더 어겼다
    ("ratio_at_the_start_that_broke_the_gap_as_much", TOGETHER, None, told_of(3, J_V=came_back(1, 3.5, 0), rho=came_back(0, 3.0, 0))),
    ("value_lost_where_the_ninth_broke_the_gap_as_much", FROM_THE_NINE, None, told_of(68, J_V=beside_the_ninth(), rho=not_finite(POINTS))),
    ("value_lost_where_the_ninth_was_already_the_closest", FROM_THE_NINE, None, told_of(6, J_V=beside_the_ninth(), rho=not_finite(POINTS))),
    ("value_lost_one_step_beyond_the_ninth", FROM_THE_NINE, None, told_of(8, J_V=beside_the_ninth(-math.inf, math.inf), rho=not_finite(POINTS))),
    ("value_lost_a_little_beyond_the_ninth", FROM_THE_NINE, None, told_of(8, J_V=beside_the_ninth(-2e-13, -1e-13), rho=not_finite(POINTS))),
    ("value_beside_the_ninth_that_was_already_the_closest", TOGETHER, None, told_of(6, J_V=beside_the_ninth(value=3.5), rho=came_back(8, 3.0, 0))),
    ("value_a_little_beyond_the_ninth_that_was_smaller", TOGETHER, None, told_of(8, J_V=beside_the_ninth(-2e-13, -1e-13, 3.5), rho=came_back(8, 3.0, 0))),
    ("equal_value_at_the_eighth_point_that_broke_the_gap_more", TOGETHER, None, told_of(2, J_V=came_back(7, 3.5, 0), rho=came_back(8, 3.5, 0))),
    ("worse_value_a_hair_beyond_the_edge_of_the_gap", TOGETHER, None, told_of(4, J_V=came_back(3e-16, 1.7, 0), rho=came_back(0, 1.004, 0, 2.0055))),
    # 끝자리가 갈리는 좌표라 뒤에서 온 것일 수도 있지만, 다시 계산한 값이 아홉에서의 값을 말한다 — v6 에 있던 둘 (A1 의 run 3) 은 이제 앞의 확인이 먼저 거부해, 축척한 좌표가 여럿인 시작점에서 하나씩 더 본다
    ("infinite_value_on_another_edge_beside_finite_ones", TOGETHER, None, told_of(67, "A1", J_V=came_back(8, math.inf, 3))),
    ("infinite_value_on_another_edge_at_the_fourth_point", TOGETHER, None, told_of(67, "A1", J_V=came_back(3, math.inf, 3))),
    # 평가 수의 위쪽 끝 · 보류한 뒤의 거부
    ("partial_of_one_evaluation_too_many", S(7, "partial_eval_count"), "stopped_in_the_last_evaluation", lambda rec: on_part(rec, PT, set_to(n_eval=MAXFEV + 1))),
    ("processor_time_held_beside_a_wrong_edge", S(6, "row_witness", "잔차 · 등급 · 활성 경계"), None, at_task(1, lambda r: (r.update(cpu=r["wall"] + 1.5), r["active"].update(g=True)))),
    # 라벨 칸 하나가 아예 없는 행
    ("row_without_one_of_its_labels", S(6, "row_result", "칸의 이름"), None, at_task(1, lambda r: r.pop("n_out_PE"))),
    # 재평가만 실패한 행이라도 나머지 칸은 끝까지 본다
    *((f"{kind}_failed_again_beside_{name}", S(6, IN_WHICH[where], where), base, beside_a_failure(change)) for kind, base in (("row", "reevaluation_failed_on_an_edge"), ("ratio", "reevaluation_of_a_ratio_failed_on_an_edge"))
      for name, where, change in BESIDE_A_FAILURE),
    ("disk_stop_without_its_check", S(9, "post_items", ""), "invalid_disk_stop", unwritten_check),
]


WIDE_REFUSE, PARTIAL_REFUSE = wide_cases(), partial_cases()
'''),
    ('''("v6 에서 더한 것", V6_REFUSE),
''', '''("v6 에서 더한 것", V6_REFUSE), ("정정 기록에서 더한 것", FIXED_REFUSE),
'''),
    # 이은 표의 부분 기록 둘 · 전체 크기의 완료 행 셋
    ('''    (3, 0, "partial_unknown_option", "unknown_option", "부분 기록", warned_once_more),
)
''', '''    (3, 0, "partial_unknown_option", "unknown_option", "부분 기록", warned_once_more),
    (MAXFEV, 7, "partial_one_evaluation_too_many", "partial_eval_count", "", set_to(n_eval=MAXFEV + 1)),
)
'''),
    ('''                  ("a2_infinite_beside_finite_evaluations", ''', '''                  *((f"{tag}_number_that_nothing_gives", {"start_match": (6, "row_type", "수와 점")}, "full_complete", functools.partial(in_the_row, unit, at_a_number_that_nothing_gives)) for tag, unit in (("a2", "J_V|A2|7"), ("later", "rho|A0|6"))),
                  ("a1_worse_than_its_own_start_in_the_other_region", {"start_match": (7, "twin_rows", "처음 아홉 점")}, "full_complete", rebooked(lambda rec: (
                      in_the_row("J_V|A1|0", came_back(1, 3.5, 0), rec, 59), in_the_row("J_V|A2|0", at_its_start(0.5), rec, 59)) and None)),
                  ("a2_infinite_beside_finite_evaluations", '''),
    ('''def better_at_its_ninth_point(r):
''', '''def at_a_number_that_nothing_gives(r):
    """돌려준 d_N 을, 상자의 아래쪽 끝에 가까운 수 가운데 축척한 좌표 어느 것에서도 나오지 않는 것으로 — 거기서는 이웃한 숫자 몇마다 하나씩만 나온다."""
    a, b = (e[3] for e in box_of(r["region"]))
    v = a + 0.0625 * (b - a)
    while ways_to(v, a, b):
        v = math.nextafter(v, b)
    at_point(r, [*r["x"][:3], v])


def at_its_start(value):
    """제 시작점을 그대로, 이 값으로 돌려받았다."""
    def f(r):
        at_point(r, r["x_base"])
        r.update(value=value, fun=value)
    return f


def better_at_its_ninth_point(r):
'''),
    # 보류한 뒤에 거부한 기록 — 앞의 보류도 결과에 남는다
    ('''    print("  경계를 조금 옮긴 거짓 — 모두 맞춰 고쳐도 받지 않는다")
''', '''    got = judge(build(next(c for c in FIXED_REFUSE if c[0] == "processor_time_held_beside_a_wrong_edge"))[0])["start_match"]
    assert (got[5], got[1:4], got[6]) == ("거부", (6, "row_witness", "잔차 · 등급 · 활성 경계"), ((6, "row_type", "프로세서 시간"),)), got
    print(f"  앞에서 보류하고 뒤에서 거부한 기록 (processor_time_held_beside_a_wrong_edge) — 답은 거부 {why(got)} 이고, 앞의 보류 {' · '.join(f'{n} {name} ({where})' for n, name, where in got[6])} 도 결과에 남는다")
    print("  경계를 조금 옮긴 거짓 — 모두 맞춰 고쳐도 받지 않는다")
'''),
    # 이은 표의 요약 줄 — 답은 모두 같지만 걸린 확인의 목록은 하나에서 더 있다
    ('''답과 걸린 확인이 모두 줄인 표에서와 같다 ({answers(pooled(on_joined, again, 2))}). "
          f"확인 하나가 더 걸리는 것 {len(ON_JOINED)}: {' · '.join(ON_JOINED)}")''', '''답은 모두 줄인 표에서와 같고 ({answers(pooled(on_joined, again, 2))}), 걸린 확인도 {len(ON_JOINED)} 을 빼고 모두 같다. "
          f"확인 하나가 더 걸리는 것 {len(ON_JOINED)}: {' · '.join(ON_JOINED)}")'''),
    ('''stop_text=9, rule_record=9, resources_copy=9,''', '''stop_text=9, rule_record=9, resources_copy=9, post_items=9,'''),
]

# ---------------------------------------------------------------- 축척한 좌표에서 나올 수 있는 수 — 식 하나 (쓰는 곳은 아래의 단계들)
WAYS = [('''NINE = {}


def first_nine(x0, lo, hi):
''', '''ONE_BITS = struct.unpack("<q", struct.pack("<d", 1.0))[0]              # 1.0 의 비트를 정수로 읽은 것 — 0 이상인 실수는 이 정수의 차례가 수의 차례다


@functools.lru_cache(maxsize=None)
def ways_to(v, a, b):
    """돌려준 좌표 v 를 내는 축척한 좌표 z 가 [−1, 1] 에 몇이나 있는가. 최적화기는 z 를 그 안에 넣은 뒤 z × 반폭 + 중심을 상자에 넣어 돌려준다 (cobyqa/problem.py:735–737 · :1146–1148 · :1292–1296 · main.py:1446 · :1471) —
    그래서 0 에 가까운 수 가운데는 어느 z 에서도 나오지 않는 것이 있고, 하나에서만 나오는 것도 있다. z 가 커지면 결과가 작아지는 일은 없으므로, 실수의 차례대로 이진 탐색해 v 를 내는 처음과 끝을 찾는다."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)

    def z_of(n):                                                       # 0 에서 n 째 실수 (음수면 아래로)
        z = struct.unpack("<d", struct.pack("<q", abs(n)))[0]
        return z if n >= 0 else -z

    def first(past):
        low, top = -ONE_BITS, ONE_BITS + 1
        while low < top:
            m = (low + top) // 2
            low, top = (low, m) if past(min(max(z_of(m) * half + mid, a), b)) else (m + 1, top)
        return low
    return first(lambda y: y > v) - first(lambda y: y >= v)


NINE = {}


def first_nine(x0, lo, hi):
''')]

# ---------------------------------------------------------------- 우리가 지어낸 돌려준 좌표를, 최적화기가 돌려줄 수 있는 수로
MADE = [('''def over_the_gap(r):
''', '''def landed(v, a, b):
    """최적화기가 이 자리에서 돌려줄 수 있는 수 — v 가 그런 수면 그대로, 아니면 축척했다가 되돌린 것."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)
    return v if ways_to(v, a, b) else min(max(min(max((v - mid) / half, -1.0), 1.0) * half + mid, a), b)


def over_the_gap(r):
'''),
        ('''    low = box_of(r["region"])[0][2]
    at_point(r, [*r["x"][:2], low, low + 0.25])
''', '''    lo, hi = box_of(r["region"])
    at_point(r, [*r["x"][:2], landed(lo[2], lo[2], hi[2]), landed(lo[2] + 0.25, lo[3], hi[3])])
'''),
        ('''    return [*r["x"][:2], lo[2], hi[3]]
''', '''    return [*r["x"][:2], landed(lo[2], lo[2], hi[2]), hi[3]]
'''),
        ('''    return r["x"] if at is None else first_nine(r["x0"], *box_of(r["region"]))[at][0] if type(at) is int else [*r["x"][:2], 0.25, 0.25 - 1e-4 + at]
''', '''    lo, hi = box_of(r["region"])
    return r["x"] if at is None else first_nine(r["x0"], lo, hi)[at][0] if type(at) is int else [*r["x"][:2], landed(0.25, lo[2], hi[2]), landed(0.25 - 1e-4 + at, lo[3], hi[3])]
''')]

# ---------------------------------------------------------------- 3 — 돌려준 좌표마다 그것을 내는 축척한 좌표가 있다 (거부)
IMAGE = [('''(models.py:660–677 · main.py:650 · :683 · :840), 돌려준 값은''', '''(models.py:660–677 · main.py:650 · :683 · :840), 좌표마다 그것을 내는 축척한 좌표가 있고 (`ways_to`), 돌려준 값은'''),
         ('''all(a <= v <= b and (v != 0 or math.copysign(1.0, v) > 0) for v, a, b in zip(r["x"], *box))
            and type(r["nit"])''', '''all(a <= v <= b and (v != 0 or math.copysign(1.0, v) > 0) and ways_to(v, a, b) > 0 for v, a, b in zip(r["x"], *box))
            and type(r["nit"])''')]

# ---------------------------------------------------------------- 4 — 뒤에 평가한 점의 두 수가 처음 아홉의 어느 점과 같거나 더 나쁘면, 그 점보다 덜 어겼을 수 없다 (거부 둘)
CLOSER = [('''KEPT, GAP = Fraction(OPT["feasibility_tol"]), Fraction(1, 10 ** 4)     # 최적화기가 제약을 지켰다고 보는 폭 · 두 어긋남의 간격 (d_P − d_N 의 하한 — 영역 A0 · A1)
''', '''KEPT, GAP = Fraction(OPT["feasibility_tol"]), Fraction(1, 10 ** 4)     # 최적화기가 제약을 지켰다고 보는 폭 · 두 어긋남의 간격 (d_P − d_N 의 하한 — 영역 A0 · A1)
HAIR = Fraction(1, 2 ** 48)                                            # 두 점 가운데 어느 쪽이 덜 어겼는지 실수의 끝자리가 가르는 폭 — 최적화기는 축척한 좌표에서, 우리는 되돌린 좌표에서 잰다. 곱 · 더하기 · 되돌리기의 반올림을 모두 더하고, 축척한 좌표가 [−1, 1] 을 끝자리만큼 벗어난 것까지 봐도 두 점의 차이에서 2.0e-15 를 넘지 않는다
'''),
          ('''    return None if abs(g - h) <= 2 * KEPT else 1 if g < h else -1
''', '''    return None if abs(g - h) <= HAIR else 1 if g < h else -1
'''),
          ('''            NINE[key].append((p, marshal.dumps(p, 2), on_the_edge(p, (lo, hi)), False if near''', '''            NINE[key].append((p, marshal.dumps(p, 2), on_the_edge(p, (lo, hi)), closer(z, lo, hi), False if near'''),
          ('''끝자리가 갈리는 좌표에 놓였는가, 앞의 점보다 모두''', '''끝자리가 갈리는 좌표에 놓였는가, 그 두 어긋남이 덜 어긴 좌표에서도 나오는가 (`closer`), 앞의 점보다 모두'''),
          ('''def unmoved(x0, lo, hi):
''', '''def closer(z, lo, hi):
    """축척한 좌표 z 에서 평가한 점의 d_P 와 d_N 이, 그보다 덜 어긴 축척한 좌표에서도 나오는가 → (d_P 가, d_N 이). 최적화기는 간격 제약을 축척한 그 둘로만 재고 (cobyqa/problem.py:742–749 · :809 · :1150–1190) d_P 가 클수록, d_N 이 작을수록
    덜 어긴다. 되돌리는 셈은 수의 차례를 지키므로 바로 옆의 수만 되돌려 보면 된다. 끝에 놓인 좌표는 [−1, 1] 의 바로 바깥을 평가했을 수도 있다 — 돌려줄 때 그 안에 넣으므로 같은 수가 된다 (:1292–1296)."""
    def back(v, a, b):
        return min(max(min(max(v, -1.0), 1.0) * (0.5 * (b - a)) + 0.5 * (b + a), a), b)
    return tuple(back(math.nextafter(v, way), a, b) == back(v, a, b) for v, way, a, b in zip(z[2:], (math.inf, -math.inf), lo[2:], hi[2:]))


def unmoved(x0, lo, hi):
'''),
          ('''    out, here, ways = far > 2 * KEPT, next((k for k, (p, *_) in enumerate(nine) if p == r["x"]), size), []
''', '''    out, here, ways = far > 2 * KEPT, next((k for k, (p, *_) in enumerate(nine) if p == r["x"]), size), []
    x_P, x_N = r["x"][2:]
    no_less = [(x_P < p[2] or x_P == p[2] and not up) and (x_N > p[3] or x_N == p[3] and not down) for p, _, _, (up, down), *_ in nine]      # 뒤에 평가해 돌려받은 점이 그 점보다 덜 어겼을 수 없다
'''),
          ('''        near = nearer((gaps[k], nine[k][0][2:]), (far, r["x"][2:] if at < size else None)) if out else 0
''', '''        near = 0 if at == size and no_less[k] else nearer((gaps[k], nine[k][0][2:]), (far, r["x"][2:] if at < size else None)) if out else 0
'''),
          ('''    돌려받은 점이 아홉 가운데 하나면 거기서 들었거나 뒤에서 그 점을 다시 평가해 들었고, 아니면 뒤의 평가에서 들었다. 끝자리가''', '''    돌려받은 점이 아홉 가운데 하나면 거기서 들었거나 뒤에서 그 점을 다시 평가해 들었고, 아니면 뒤의 평가에서 들었다. 뒤에서 든 점의 d_P 가 아홉의 어느 점보다 크지 않고 d_N 이 작지 않으면 그 점보다 덜 어기지
    않았다 — 두 수가 같을 때는, 그 수가 덜 어긴 축척한 좌표에서도 나오면 모른다 (`closer`). 끝자리가''')]
LATE = [('''            bare = low > 0 and (far <= low + 2 * KEPT or c == 0 and after > 1)
''', '''            bare = low > 0 and (far <= low + HAIR and True not in no_less or c == 0 and after > 1)      # 아홉 가운데 어느 점보다 덜 어겼을 수 없으면 NaN 뿐인 목록에 들지 못한다
''')]

# ---------------------------------------------------------------- 6 — 두 성분이 유한한데 ρ 가 넘쳤다는 것은 거부가 아니라 보류
WIDE = [('''def nine_agree(pa, back, told):
''', '''def nine_agree(pa, back, told, wide):
'''),
        ('''두 성분이 유한한데 ρ 가 유한하지 않으려면 나눈 값이 넘쳐야 한다 — 성분은 제곱근이라 (:468–471)
    1.4e154 를 넘지 않으므로 분모가 1e-154 보다 작을 때뿐이다."""
''', '''두 성분이 유한한데 ρ 가 유한하지 않으려면 나눈 값이 넘쳐야 한다. wide 가 거짓이면 분모가 1e-154 보다
    작을 때만 넘칠 수 있다고 본다 — 배정도 실수의 제곱근은 1.4e154 를 넘지 않는다. 그런데 실행기는 제곱근을 구한 **뒤에** 배정도로 바꾸므로 (:468–471), util 이 더 넓은 형의 수를 돌려주면 성분이 그보다 클 수 있다. wide 가 참이면
    분모가 무엇이든 넘칠 수 있다고 본다."""
'''),
        ('''(0, 1) if rated and min(dens[row]) < 1e-154 else (0,)''', '''(0, 1) if rated and (wide or min(dens[row]) < 1e-154) else (0,)'''),
        ('''    need("twin_rows", "처음 아홉 점", nine_agree(pa, back, told))
''', '''    narrow = nine_agree(pa, back, told, False)                         # 좁게 놓아도 함께 나올 수 있으면 넓게 놓아도 그렇다 — 놓을 수 있는 갈래가 더 많을 뿐이다
    need("twin_rows", "처음 아홉 점", narrow or nine_agree(pa, back, told, True))
    need("twin_rows", "넘친 비", narrow)
''')]
WIDE_WHY = [('''    ("twin_rows", "다른 시작점의 같은 점"): ''', '''    ("twin_rows", "넘친 비"): "실행기는 제곱근을 구한 뒤에 배정도로 바꾼다 (reil_c4_h.py:468–471) — util 이 더 넓은 형의 수를 돌려주면 유한한 두 성분의 비도 넘칠 수 있고, util 을 열지 않고는 그 형을 말할 수 없다",
    ("twin_rows", "다른 시작점의 같은 점"): ''')]
WIDE_ANSWERS = [("one_ratio_not_finite_among_nine_evaluations", None), ("values_lost_in_a_partial_alone", None), ("values_lost_in_a_returned_partial", None), ("values_lost_in_a_partial_before_its_fourth_point", None),
                ("one_value_too_many_lost_in_a_partial", None), ("values_lost_in_an_early_partial_alone", None)]
WIDE_ANSWERS = [(f'''    ("{name}", S(7, "twin_rows", "처음 아홉 점"),''', f'''    ("{name}", H("넘친 비"),''') for name, _ in WIDE_ANSWERS]
WIDE_ANSWERS += [('''    ("ratio_after_the_nine_and_none_at_the_start", TOGETHER,''', '''    ("ratio_after_the_nine_and_none_at_the_start", H("넘친 비"),''')]

# ---------------------------------------------------------------- 8 — 용량 확인이 세지 못한 디스크 표본은 거부가 아니라 보류
UNCOUNTED_WHY = [('''    ("resources_copy", "표본의 요약"): ''', '''    ("post_items", "세지 않은 용량 표본"): "용량 확인도 표본이 수인지 같은 함수로 본다 (reil_c4a_run.py:954–970) — 거기서 메모리가 모자라면 한도를 넘은 표본을 세지 못하고, 멈춘 까닭이 다른 것이면 사후 검사에 적히지 않는다",
    ("resources_copy", "표본의 요약"): ''')]
UNCOUNTED = [('''        need("post_items", "", eq(fails, post_told(ln, p6, us, pa, p5)))
''', '''        told = post_told(ln, p6, us, pa, p5)
        # 멈춘 까닭이 디스크 표본이면 세지 못했어도 그 항목을 적는다 (reil_c4a_run.py:1244–1246)
        uncounted = not eq(fails, told) and not str(ln["global_stop"]).startswith("디스크 표본:") and eq(fails, [f for f in told if f["value"]["item"] != "check_1_in_wave_sample"])
        need("post_items", "", uncounted or eq(fails, told))
        need("post_items", "세지 않은 용량 표본", not uncounted)
''')]

# ---------------------------------------------------------------- 9 — 재평가만 실패한 행도 나머지 칸을 끝까지 본다
LOST_ROW = [('''거기서 재평가만 실패한 행은 보류하고 나머지 결과 칸은 보지 않는다
''', '''거기서 재평가만 실패한 행은 보류하되, 그 행에도 맞는 나머지 확인은 끝까지 본다
'''),
            ('''    if lost:
        return o
    need("row_result", "목적함수의 조각", e or (r["components"] is None) == (x["objective"] != "rho"))
''', '''    need("row_result", "목적함수의 조각", e or lost or (r["components"] is None) == (x["objective"] != "rho"))
'''),
            ('''    need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and r["n_out_PE"] == r["n_out_NE"] == "미확인"))
''', '''    unseen = r.get("n_out_PE") == r.get("n_out_NE") == "미확인"        # 라벨 오류가 있거나 재평가가 실패했으면 두 라벨을 세지 못했다. 재평가가 실패한 행에서는 라벨 함수를 부르지 않으므로 그 오류도 없다 (reil_c4_h.py:780–803)
    need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and not lost and unseen) and (not lost or unseen))
'''),
            ('''same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))''', '''same(r, "nfev", r["n_eval"]) and (lost or told_twice(r, boxes[x["region"]])))'''),
            ('''    need("row_result", "끝자리 좌표의 두 수", e or eq(r["fun"], r["value"]))
''', '''    need("row_result", "끝자리 좌표의 두 수", e or lost or eq(r["fun"], r["value"]))
'''),
            ('''    need("row_type", "수와 점", numbers_ok(r, e, boxes[x["region"]]))
''', '''    need("row_type", "수와 점", numbers_ok(dict(r, value=r["fun"]) if lost else r, e, boxes[x["region"]]))      # 다시 계산한 값이 없으면 최적화기가 적은 값으로 본다
'''),
            ('''r.get("witness") == ("invalid:SOLVER_ERROR" if e else witness_of(r)))
    return o
''', '''r.get("witness") == ("invalid:SOLVER_ERROR" if e else "invalid:REEVAL_ERROR" if lost else witness_of(r)))
    return o
''')]
EDGE_ANSWERS = [('''    ("infinite_value_on_an_edge_beside_finite_ones", TOGETHER,''', '''    ("infinite_value_on_an_edge_beside_finite_ones", FROM_THE_NINE,'''),
                ('''    ("infinite_value_on_an_edge_at_the_fourth_point", TOGETHER,''', '''    ("infinite_value_on_an_edge_at_the_fourth_point", FROM_THE_NINE,''')]

# ---------------------------------------------------------------- 머리글 (규칙은 그대로)
WORDS = [('''"""2b 구현 요청서 v6 의 계산 근거 2 — 판정기 규칙의 모형. 구현이 아니다 (판정기 v4 와 시험은 아직 없다).

요청서 v6 §4-7 의 두 항목 (`start_match` · `options_binding`) 을 글자대로 옮긴 작은 판정기로 다섯을 본다.
''', '''"""2b 구현 요청서 v6 과 그 정정 기록의 계산 근거 2 — 판정기 규칙의 모형. 구현이 아니다 (판정기 v4 와 시험은 아직 없다).

이 파일은 요청서 v6 이 고정한 모형 (옛 폴더의 같은 이름 · sha256 9fd5b319…) 에 정정 기록 (REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md) 의 규칙 열하나 (R1 – R11) 와 등록 기록을 넣은 것이다. 무엇을 바꿨는지는 그 정정 기록과 이 폴더의
diff 에 있고, 두 모형이 갈리는 기록은 against_v6.py 가 낸다.
요청서 v6 §4-7 과 정정 기록의 두 항목 (`start_match` · `options_binding`) 을 글자대로 옮긴 작은 판정기로 다섯을 본다.
'''),
         ('''두 창이 v2 – v5 에서 든 반례가 그렇게 되는가
''', '''두 창이 v2 – v6 에서 든 반례가 그렇게 되는가
''')]

STEPS = {"ways": WAYS, "made": MADE, "cases": CASES_STEP + WIDE_WHY + UNCOUNTED_WHY + WIDE_ANSWERS + EDGE_ANSWERS, "sweep_cases": SWEEP_CASES, "fail_cases": FAIL_CASES, "partial_cases": PARTIAL_CASES,      # 여기까지는 규칙이 그대로다
         "image": IMAGE, "closer": CLOSER, "late": LATE, "wide": WIDE, "uncounted": UNCOUNTED, "lost_row": LOST_ROW,
         "road": ROAD, "root": ROOT, "gap": GAP, "failed": FAILED, "told": TOLD, "entry": ENTRY, "words": WORDS}

# ================================================================ 5. 거름 계산
FILTER = [
    ('''    평가하고 ρ 의 값은 두 성분에서 나온다 (reil_c4_h.py:474–480). 아홉을 마치기 앞에 돌아온 행 (util 의 선형 계산 오류를 최적화기가 받은 것 — main.py:525–576) 과, 아홉 안이나 뒤에서 오류로 끊겨 돌려준 것이 없는 행
    (평가 안에서 · 평가를 마친 뒤 · 어디서인지 적지 못하고) 도 섞는다 — 그런 행은 마친 점까지의 비유한의 수만 말한다 (`finished`).
''', '''    평가하고 ρ 의 값은 두 성분에서 나온다 (reil_c4_h.py:474–480). 반복을 시작하기 앞에 돌아온 행 (아홉 안의 평가나 아홉 뒤의 모형 짓기에서 난 선형 계산 오류를 최적화기가 받은 것 — 벌점 0 으로 고른다 · main.py:525–576) 과, 아홉 안이나 뒤에서 오류로 끊겨 돌려준 것이 없는 행
    (평가 안에서 · 평가를 마친 뒤 · 어디서인지 적지 못하고 · 작업이 util 안에서 멈춰) 도 섞는다 — 그런 행은 마친 점까지의 비유한의 수만 말한다 (`finished`).
'''),
    ('''    견주는 것 (`beats`) 은 두 점만 놓고 본다 — 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가. 값이 알려진 어긴 점이 셋 이상이면 하나하나와만 견주고 함께는 보지 않는다 (요청서 §4-10 의 한계 3).
''', '''    견주는 것 (`beats`) 은 두 점만 놓고 본다 — 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가 (반복을 시작하기 앞에 돌아온 행이면 0 하나다). 값이 알려진 어긴 점이 셋 이상이면 하나하나와만 견주고 함께는 보지 않는다 (요청서 §4-10 의 한계 3).
'''),
    ('''        z = list(g.choice(nine))
''', '''        z = list(g.choice(nine))
        if g.random() < 0.5:                                              # 아홉의 한 점과 두 어긋남 (d_P · d_N) 만 같은 점
            z[:2] = [g.uniform(-1, 1) for _ in range(2)]
        if g.random() < 0.4:                                              # 그 두 좌표를 조금 옮긴다 — 끝자리 몇 칸이거나 1e-12 까지
            for j in (2, 3):
                if g.random() < 0.5:
                    z[j] += g.choice((-1, 1)) * 10 ** g.uniform(-16, -12)
                else:
                    for _ in range(g.randrange(4)):
                        z[j] = math.nextafter(z[j], g.choice((-2.0, 2.0)))
'''),
    ('''CUT = ("아홉 안에서", "아홉을 마친 뒤")                                   # 오류로 끊긴 행의 자리
''', '''def farthest(p, z, j, end):
    """j 째 축척한 좌표를 end (±1) 쪽으로 옮겨도 되돌린 수가 같은 가장 먼 것 — 반씩 좁혀 찾는다 (되돌리는 셈은 수의 차례를 지킨다)."""
    def back(v):
        return p.build([v if k == j else 0.0 for k in range(4)])[j]
    near, far = z[j], end
    if back(far) == back(near):
        return far
    while (mid := near + (far - near) / 2) not in (near, far):
        near, far = (mid, far) if back(mid) == back(z[j]) else (near, mid)
    return near


def easier(p, z):
    """축척한 좌표 z 의 d_P 와 d_N 이 그보다 덜 어긴 좌표에서도 나오는가 — 모형의 `closer` 는 바로 옆의 수만 되돌려 보고, 여기서는 같은 수가 나오는 끝까지 찾는다. 끝에 닿으면 그 바로 바깥을 평가했을 수도 있다."""
    return tuple(far == end or far != z[j] for j, end in ((2, 1.0), (3, -1.0)) for far in [farthest(p, z, j, end)])


CUT = ("아홉 안에서", "아홉을 마친 뒤", "작업이 util 안에서 멈춤")        # 오류로 끊긴 행의 자리 — 마지막 것은 부분 기록이고, 하던 평가를 마치지 못했다
'''),
    ('''    """자료 행 하나의 시작점 셋 — 목적함수와 영역 다섯의 행. → (판정기가 읽는 unit 표, 처음 아홉 점을 말하는 행, 점마다 아는 값, 돌려받은 행)"""
''', '''    """자료 행 하나의 시작점 셋 — 목적함수와 영역 다섯의 행. → (분모 둘, 처음 아홉 점을 말하는 행, 점마다 아는 값, 돌려받은 행)"""
'''),
    ('''    pa = {f"{o}|{r}|0": [{"witness": "valid", "value": den[o]}] if (o, r) in (("J_V", "A0"), ("J_D", "A0")) else [] for o, r in KINDS}      # 분모를 정하는 행
''', ''''''),
    ('''            total = g.randrange(J.POINTS) if g.random() < 0.08 else J.POINTS + g.choice((0, 0, 1, 2, 5, 20))      # 마친 평가의 수 — 아홉보다 적으면 그다음 평가에서 선형 계산 오류가 났다
''', '''            total = g.randrange(J.POINTS) if g.random() < 0.08 else J.POINTS + g.choice((0, 0, 1, 2, 5, 20))      # 마친 평가의 수 — 아홉보다 적으면 그다음 평가에서 선형 계산 오류가 났다
            soon = total < J.POINTS or total == J.POINTS and g.random() < 0.3      # 반복을 시작하기 앞에 돌아왔다 — 아홉을 다 마치고 모형을 짓다가도 그럴 수 있다 (cobyqa/main.py:525–576)
'''),
    ('''            r = {"region": region, "x0": x0, "n_eval": total + (total < J.POINTS), "nfev": total, "n_nonfinite": lost, "nit": max(0, total - J.POINTS),
                 **dict(zip(("status", "message"), J.NO_SOLUTION if total < J.POINTS else [0, J.ENDED[0][1]]))}
''', '''            r = {"region": region, "x0": x0, "n_eval": total + (total < J.POINTS), "nfev": total, "n_nonfinite": lost, "nit": 0 if soon else total - J.POINTS + 1,
                 **dict(zip(("status", "message"), J.NO_SOLUTION if soon else [0, J.ENDED[0][1]]))}
'''),
    ('''                how = g.choice(("평가 안에서", "평가를 마친 뒤", "적지 못함"))
                r.update(n_eval=total + (how == "평가 안에서" or how == "적지 못함" and g.random() < 0.5), nfev=None,
                         error=None if how == "적지 못함" else {"origin": "util" if how == "평가 안에서" else "optimizer", "stage": "optimize", "traceback": []})
''', '''                how = g.choice(("평가 안에서", "평가를 마친 뒤", "적지 못함", CUT[2]))
                r.update(n_eval=total + (how in ("평가 안에서", CUT[2]) or how == "적지 못함" and g.random() < 0.5), nfev=None, stop_error={"origin": "util" if how == CUT[2] else "ours", "stage": "optimize"},
                         error=None if how in ("적지 못함", CUT[2]) else {"origin": "util" if how == "평가 안에서" else "optimizer", "stage": "optimize", "traceback": []})
'''),
    ('''                    seen[CUT[total >= J.POINTS]] += 1
''', '''                    seen[CUT[2] if how == CUT[2] else CUT[total >= J.POINTS]] += 1
'''),
    ('''                k = chosen(kept, g.choice((0.0, 1e-3, 1.0, 1e3, 1e8)))
''', '''                k = chosen(kept, 0.0 if soon else g.choice((0.0, 1e-3, 1.0, 1e3, 1e8)))      # 반복을 시작하기 앞에 돌아올 때의 벌점은 0 이다
'''),
    ('''            began, far = region != "A2" and nine[0][-1] > 0, J.over_by(r) > 0
''', '''            began, far = region != "A2" and nine[0][-1] > 0, J.over_by(r) > 0
            late_out = region != "A2" and total > J.POINTS and J.over_by(r) > J.KEPT + J.HAIR
            beside = [ways for x, _, _, ways, *_ in nine if x[2:] == r["x"][2:]] if late_out else []
            next_to = late_out and any(x[2:] != r["x"][2:] and abs(J.over_by(r) - gap) <= 2 * J.KEPT for x, *_, gap in nine if gap)
'''),
    ('''                           ("값이 유한하지 않은 채 돌려받음", not math.isfinite(r["fun"])), ("아홉을 마치기 앞에 돌아옴", 0 < total < J.POINTS), ("첫 평가가 실패함", total == 0),
                           ("나눈 값이 넘침", o == "rho" and r["fun"] == INF), ("평가한 점과 돌려받은 점이 끝자리에서 다름", total > 0 and r["x"] in [x for x, _, edge, *_ in nine if edge]
''', '''                           ("값이 유한하지 않은 채 돌려받음", not math.isfinite(r["fun"])), ("아홉을 마치기 앞에 돌아와 다른 행과 함께 놓음", 1 < total < J.POINTS), ("하나만 마치고 돌아옴", total == 1), ("첫 평가가 실패함", total == 0), ("아홉을 다 마치고 반복 앞에 돌아옴", soon and total == J.POINTS),
                           ("나눈 값이 넘침", o == "rho" and r["fun"] == INF), ("뒤의 평가가 있고 어긴 채 아홉의 한 점과 두 어긋남이 같음", bool(beside)), ("그 가운데 그 수가 덜 어긴 좌표에서 나오지 않음", (False, False) in beside),
                           ("뒤의 평가가 있고 어긴 만큼이 아홉의 한 점과 2e-12 안에서 다름", next_to), ("평가한 점과 돌려받은 점이 끝자리에서 다름", total > 0 and r["x"] in [x for x, _, edge, *_ in nine if edge]
'''),
    ('''            for k, v in (dict(zip(("J_V", "J_D"), pieces(r["x"]))) if o == "rho" else {o: value(o, r["x"])}).items():
''', '''            says = dict(zip(("J_V", "J_D"), pieces(r["x"]))) if o == "rho" else {o: value(o, r["x"])}      # 완료 행은 그 점에서 다시 계산한 값을 말한다
            if g.random() < 0.2:                                          # 돌려받은 뒤에 작업이 멈췄다 — 부분 기록은 최적화기가 적은 값만 말한다 (ρ 면 그 비만 · 끝자리가 갈리는 좌표에 놓인 점이면, 아홉 뒤에 평가한 것이 있을 때는 아무것도)
                says = {} if r["nfev"] > J.POINTS and J.on_the_edge(r["x"], (p.lo, p.hi)) else {o: r["fun"]}
                seen["돌려받은 뒤에 멈춘 ρ 의 작업이 그 비만 말함"] += "rho" in says
                seen["그 점의 성분을 다른 행도 말함"] += "rho" in says and any(("0", marshal.dumps(r["x"], 2), d) in told for d in ("J_V", "J_D"))
                if g.random() < 0.3:                                      # 여덟 칸을 적다가 끊겨 반복 수부터는 없다 — 반복 앞에 돌아왔는지는 평가 수로만 안다. 그 칸들을 보는 확인은 끊긴 칸의 보류로 끝나므로 '처음 아홉 점' 에만 넣는다
                    r = {k: v for k, v in r.items() if k != "nit"}
                    seen["반복 수를 적기 앞에 끊김"] += 1
            for k, v in says.items():
'''),
    ('''            if total >= J.POINTS:
''', '''            if r["nfev"] > 1:                                             # 하나만 마치고 돌아온 것은 넣지 않는다 (`twin_rows`)
'''),
    ('''    return pa, back, told, returned
''', '''    return [den["J_V"], den["J_D"]], back, told, returned
'''),
    ('''    """(씨, 수) → 돌려받은 행 · 거기서 '돌려준 점' 에 걸린 것 · '처음 아홉 점' 에 걸린 묶음 · 본 꼴의 수."""
''', '''    """(씨, 수) → 돌려받은 행 · 거기서 '돌려준 점' 이나 '수와 점' 의 나올 수 있는 수에 걸린 것 · '처음 아홉 점' 과 '넘친 비' 에 걸린 묶음 (뒤의 것이 더 좁다) · '같은 점의 값' 의 비에 걸린 점 · 본 꼴의 수."""
'''),
    ('''    g, seen, got = random.Random(seed), Counter(), [0, 0, 0]
''', '''    g, seen, got = random.Random(seed), Counter(), [0, 0, 0, 0]
'''),
    ('''        pa, back, told, returned = rows(g, seen)
''', '''        dens, back, told, returned = rows(g, seen)
'''),
    ('''        got[1] += sum(not J.best_of_nine(r, box) for r, box in returned)
        got[2] += not J.nine_agree(pa, [(u, run, r, *J.finished(r, nine)) for u, run, r, nine in back], told)
''', '''        got[1] += sum(not (J.best_of_nine(r, box) and all(J.ways_to(v, a, b) for v, a, b in zip(r["x"], *box))) for r, box in returned)
        got[2] += not J.nine_agree(lambda row: dens, [(u, run, r, *J.finished(r, nine)) for u, run, r, nine in back], told, False)
        got[3] += sum(not J.rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")], v[0], dens) for (row, key, k), v in told.items() if k == "rho")
'''),
    ('''    """시작점의 꼴 — (제약이 있는가, 어긴 만큼이 차례로 몇째인가 (0 은 지킴), 끝자리가 갈리는 좌표에 놓인 점)."""
''', '''    """시작점의 꼴 — (제약이 있는가, 어긴 만큼이 차례로 몇째인가 (0 은 지킴), 끝자리가 갈리는 좌표에 놓인 점, 어긴 점마다 두 어긋남이 덜 어긴 좌표에서도 나오는가)."""
'''),
    ('''    return region != "A2", tuple(order.index(v) + 1 if v else 0 for v in gaps), tuple(k for k, (_, _, edge, *_) in enumerate(nine) if edge)
''', '''    return region != "A2", tuple(order.index(v) + 1 if v else 0 for v in gaps), tuple(k for k, (_, _, edge, *_) in enumerate(nine) if edge), tuple((k, ways) for k, (_, _, _, ways, *_) in enumerate(nine) if gaps[k])


def stepped(p, z, j, end):
    """j 째 좌표를 end (±1) 쪽으로, 되돌린 수가 처음 바뀌는 데까지 옮긴 것 — 이미 끝이면 그대로."""
    def moved(v):
        return [v if i == j else w for i, w in enumerate(z)]
    v = z[j] if p.build(moved(end))[j] != p.build(z)[j] else None
    while v is not None and p.build(moved(v))[j] == p.build(z)[j]:
        v = math.nextafter(v, end)
    return z if v is None else moved(v)


CLOSE = ("같은 어긋남", "한 칸 더", "한 칸 덜", "조금 더", "조금 덜")         # 아홉의 한 점의 곁 — 뒤의 넷은 뒤의 평가 한 번까지만 놓아 본다


def beside(p, k, z, less):
    """아홉의 k 째 점의 곁에서 뒤에 평가하는 점 {이름: (어긴 만큼, 되돌린 점)} — 어긴 만큼은 (k, 그 점보다 덜 어긴 만큼) 으로 적는다 (`broke`). 되돌린 점은 같은데 어긴 만큼이 끝자리에서 다를 수 있으면 이름을 하나 더 둔다.
    두 어긋남이 같은 점은 똑같이 어겼거나, 그 수가 덜 어긴 좌표에서도 나오면 (less = 좌표마다 그런가) 조금 덜 어겼다. 두 수가 한 칸씩 더 (덜) 어긴 쪽이면 끝자리만큼 더 (덜) 어겼거나, 반올림에 묻혀 똑같다. 둘을 같은 쪽으로 2e-13 과 1e-13 옮기면
    어긴 만큼은 1e-13 다르다 — 반올림이 가르지 못한다 (상자를 벗어나면 1e-13 과 2e-13 을 바꿔 반대쪽으로)."""
    z = [*GOOD[:2], *(min(max(v, -1.0), 1.0) for v in z[2:])]
    more, fewer = stepped(p, stepped(p, z, 2, -1.0), 3, 1.0), stepped(p, stepped(p, z, 2, 1.0), 3, -1.0)
    near = [next(at for a, b in ((2 * by, by), (-by, -2 * by)) for at in [[*z[:2], z[2] + a / p.factor[2], z[3] + b / p.factor[3]]] if max(map(abs, at)) <= 1) for by in (-1e-13, 1e-13)]
    x = {name: p.build(at) for name, at in zip(CLOSE, (z, more, fewer, *near))}
    cv = p.maxcv(z)
    assert p.maxcv(more) >= cv >= p.maxcv(fewer) and all(abs(abs(float(J.over(x[name]) - J.over(x["같은 어긋남"]))) - 1e-13) < 1e-15 for name in CLOSE[3:])
    out = {f"{name} {k}": ((k, by), x[name]) for name, by in zip(CLOSE, (0.0, 0.0, 0.0, -1e-13, 1e-13))}
    out["더", f"한 칸 더 {k}"], out["덜", f"한 칸 덜 {k}"] = ((k, -3 * HAIR), x["한 칸 더"]), ((k, 3 * HAIR), x["한 칸 덜"])
    for name in ("같은 어긋남", "한 칸 더"):                              # 한 칸 더 어긴 쪽으로 옮길 수 없던 좌표 (상자의 끝) 는 수가 같다 — 그 수가 덜 어긴 좌표에서도 나오면 그 점도 덜 어겼을 수 있다
        if any(slack and x[name][j] == x["같은 어긋남"][j] for slack, j in zip(less, (2, 3))):
            out["덜", f"{name} {k}"] = (k, 3 * HAIR), x[name]
    return out


def broke(cv, cvs):
    """뒤의 점의 어긴 만큼 — 아홉의 k 째 점의 곁이면 (k, 그 점보다 덜 어긴 만큼) 으로 적혀 있다."""
    return cvs[cv[0]] - cv[1] if type(cv) is tuple else cv
'''),
    ('''    그보다 조금 덜 어긴 것은 ("끝", 그 번호, "덜 어김"))."""
''', '''    그보다 조금 덜 어긴 것은 ("끝", 그 번호, "덜 어김")). 어긴 점마다 첫 두 좌표가 다르고 두 어긋남이 그 점의 곁인 점 다섯도 둔다 (`beside`)."""
'''),
    ('''    assert not p.gap or 0 < spots["경계의 점"][0] <= TOL and 0 < J.over(spots["경계의 점"][1]) <= 2 * J.KEPT
''', '''    assert not p.gap or 0 < spots["경계의 점"][0] <= TOL and 0 < J.over(spots["경계의 점"][1]) <= J.KEPT
'''),
    ('''            spots["끝", k] = p.maxcv(y), nine[k][0]
            if p.maxcv(y):                                                # 되돌리면 같은 점이 되는 옮긴 점은 여럿이다
                spots["끝", k, "덜 어김"] = p.maxcv(y) - 3 * HAIR, nine[k][0]
    ties = [(k, j) for k, j in itertools.combinations(range(len(nine)), 2) if p.gap and nine[k][-1] and nine[j][-1] and nine[k][0][2:] != nine[j][0][2:] and abs(nine[k][-1] - nine[j][-1]) <= 2 * J.KEPT]
''', '''            spots["끝", k] = (k, cvs[k] - p.maxcv(y)), nine[k][0]
            if p.maxcv(y) and any(nine[k][3]):                            # 되돌리면 같은 점이 되는 옮긴 점은 여럿이다
                spots["끝", k, "덜 어김"] = (k, 3 * HAIR), nine[k][0]
    for k, z in enumerate(scaled):
        if cvs[k] and nine[k][0][2:] not in [nine[j][0][2:] for j in range(k)]:
            spots.update(beside(p, k, z, nine[k][3]))
    assert len({marshal.dumps(x, 2) for name, (_, x) in spots.items() if type(name) is str} | {key for _, key, *_ in nine}) == len(nine) + sum(type(name) is str for name in spots)
    ties = [(k, j) for k, j in itertools.combinations(range(len(nine)), 2) if p.gap and nine[k][-1] and nine[j][-1] and nine[k][0][2:] != nine[j][0][2:] and abs(nine[k][-1] - nine[j][-1]) <= J.HAIR]
'''),
    ('''def comes_out(cvs, spots, classes, more):
    """그 갈래에서 나올 수 있는 결과 {(돌려준 점, 값의 갈래, 뒤의 평가의 수, 비유한의 수)} — 뒤의 평가는 more 번까지, 유한한 것 가운데 가장 나은 점도 하나씩 바꿔 가며. 같은 점을 다시 평가하면 값은 같고 어긴 만큼은 끝자리에서 덜할 수 있다."""
''', '''def comes_out(cvs, spots, classes, more, less):
    """그 갈래에서 나올 수 있는 결과 {(돌려준 점, 값의 갈래, 뒤의 평가의 수, 비유한의 수)} — 뒤의 평가는 more 번까지, 유한한 것 가운데 가장 나은 점도 하나씩 바꿔 가며. 같은 점을 다시 평가하면 값은 같고 어긴 만큼은 끝자리에서 덜할 수 있다
    (less = 두 어긋남이 덜 어긴 좌표에서도 나와 그럴 수 있는 점들)."""
'''),
    ('''    every = [(k, None) for k in range(size)] + [(-1 - k, None) for k in range(size) if cvs[k]] + [(name, c) for name in spots for c in WORTH]
''', '''    every = [(k, None) for k in range(size)] + [(-1 - k, None) for k in range(size) if k in less] + [(name, c) for name in spots for c in WORTH]
'''),
    ('''                        tail.append((spots[name][0], WORTH[c] if c or name == best else 1e9, name))
''', '''                        tail.append((broke(spots[name][0], cvs), WORTH[c] if c or name == best else 1e9, name))
'''),
    ('''def asked_for(region, run, more):
''', '''def asked_for(region, run, more, spots):
'''),
    ('''    points = [(k, p) for k, (p, *_) in enumerate(nine)] + [(name, x) for name, (_, x) in around(region, run)[1].items() if type(name) is str]
    return [((name, c, m, n), J.asked(0, {"region": region, "x0": x0, "x": x, "fun": WORTH[c], "nfev": len(nine) + m, "n_eval": len(nine) + m, "n_nonfinite": n}, nine))
''', '''    points = [(k, p) for k, (p, *_) in enumerate(nine)] + [(name, x) for name, (_, x) in spots.items() if type(name) is str]
    return [((name, c, m, n), J.asked(0, {"region": region, "x0": x0, "x": x, "fun": WORTH[c], "nfev": len(nine) + m, "n_eval": len(nine) + m, "nit": m + 1, "n_nonfinite": n}, nine))
'''),
    ('''    (tilts, spots), wants, got = around(region, run), asked_for(region, run, more), [0, 0, 0, 0]
''', '''    (tilts, spots), got, (*_, ways) = around(region, run), [0, 0, 0, 0], shape(region, run)
    if more > 1:
        spots = {name: v for name, v in spots.items() if not (name if type(name) is str else str(name[-1])).startswith(CLOSE[1:])}
    wants, less = asked_for(region, run, more, spots), [k for k, w in ways if any(w)]
'''),
    ('''        out = set().union(*(comes_out(cvs, spots, classes, more) for cvs in tilts))
''', '''        out = set().union(*(comes_out(cvs, spots, classes, more, less) for cvs in tilts))
'''),
    ('''    """아는 값 하나와 견주는 것 → [받는 것, 거부하는 것, 어긋난 것] — 두 점만 놓고, 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가."""
''', '''    """아는 값 하나와 견주는 것 → [받는 것, 거부하는 것, 어긋난 것] — 두 점만 놓고, 벌점을 훑어 그 점을 돌려받는 벌점이 하나라도 있는가 (반복을 시작하기 앞에 돌아온 행이면 벌점은 0 하나다). 아홉의 한 점이나 그 곁의 점을 뒤에서 얻은 것은 `against_one_again` 이 본다."""
'''),
    ('''    late = {name: v for name, v in spots.items() if type(name) is str}
    for (at, k), f, v in itertools.product([(at, k) for at in (*range(size), *late) for k in range(size) if k != at], (1.0, INF), (0.5, 1.0, 2.0, INF)):
        r = {"region": region, "x0": x0, "x": late[at][1] if at in late else nine[at][0], "fun": f, "nfev": size + (at in late), "n_eval": size + (at in late), "n_nonfinite": 0}
''', '''    late = {name: v for name, v in spots.items() if type(name) is str and type(v[0]) is not tuple}
    for soon, at, k, f, v in ((soon, at, k, f, v) for soon in (False, True) for at in (*range(size), *(() if soon else late)) for k in range(size) if k != at for f in (1.0, INF) for v in (0.5, 1.0, 2.0, INF)):
        r = {"region": region, "x0": x0, "x": late[at][1] if at in late else nine[at][0], "fun": f, "nfev": size + (at in late), "n_eval": size + (at in late), "nit": 0 if soon else 1, "n_nonfinite": 0}
'''),
    ('''        takes = J.branch(v) in steps[k][1]
        can = any(play(sorted([(cvs[k], v, k), (late[at][0] if at in late else cvs[at], f, at)], key=lambda q: size if q[2] in late else q[2]), penalty)[0] == at for cvs in tilts for penalty in (0.0, 1.0, 1e3, 1e6, 1e18))
''', '''        takes = J.branch(v) in steps[k][2]
        can = any(play(sorted([(cvs[k], v, k), (late[at][0] if at in late else cvs[at], f, at)], key=lambda q: size if q[2] in late else q[2]), penalty)[0] == at for cvs in tilts for penalty in ((0.0,) if soon else (0.0, 1.0, 1e3, 1e6, 1e18)))
'''),
    ('''        got[2] += takes is not can
    return got

''', '''        got[2] += takes is not can
    return got


def against_one_again(job):
    """평가 열 번의 행이 아홉의 한 점이나 그 곁의 점 (`beside`) 을 돌려받았을 때, 아홉의 다른 점 하나의 아는 값과 견주는 것 → [받는 것, 거부하는 것, 나오는데 거부한 것, 받는데 나오지 않는 것].
    거부한 것은 식 전체 (나머지 점의 값과 비유한의 수는 무엇이든) 로 세고, 그런 것마다 아홉 점을 모두 놓은 평가열 가운데 그 결과가 나오는 것을 찾는다 — 하나라도 있으면 잘못 거부한 것이다. 받는 것은 목록이 값을 받은 뒤의
    몫을 두 점과 뒤의 평가만 놓고 벌점을 훑어 본 것과 견준다 (목록이 NaN 뿐인 동안의 몫은 `both_ways` 가 견준다)."""
    region, run = job
    (x0, _, _, nine), (tilts, spots), got = of(region, run), around(region, run), [0, 0, 0, 0]
    size = len(nine)
    others = [lambda i, k, a=a, b=b: a if i < k else b for a, b in ((NAN, NAN), (1e9, 1e9), (INF, INF), (NAN, 1e9), (1e9, NAN))]
    for at in (*range(size), *(name for name, (cv, _) in spots.items() if type(name) is str and type(cv) is tuple)):
        x = nine[at][0] if type(at) is int else spots[at][1]
        early = [None] if type(at) is str else ["같음", 0.25, 3.0, INF, NAN] if nine[at][2] else ["같음"]      # 아홉에서 그 점의 값 — 끝자리가 갈리는 좌표면 뒤의 것과 다를 수 있다
        for k, f, v in itertools.product([k for k in range(size) if k != at], (1.0, INF), (0.5, 1.0, 2.0, INF)):
            r, knows = {"region": region, "x0": x0, "x": x, "fun": f, "nfev": size + 1, "n_eval": size + 1, "nit": 1}, [v if i == k else None for i in range(size)]
            held = any(J.branch(v) in steps[k][2] for _, steps, _ in J.asked(0, dict(r, n_nonfinite=0), nine, knows))
            there = tuple(((J.branch(v),),) if i == k else ((0,), (1,), (2,)) for i in range(size))
            takes = any(J.some_way((way,), there) for n in range(size + 2) for way in J.asked(0, dict(r, n_nonfinite=n), nine, knows))
            two = whole = False
            for cvs in tilts:
                if type(at) is int:
                    ends = [cvs[at]] + [cvs[at] - 3 * HAIR] * (cvs[at] > 0 and any(nine[at][3])) + [broke(spots[name][0], cvs) for name in (("끝", at), ("끝", at, "덜 어김")) if name in spots]
                else:
                    ends = [broke(cv, cvs) for name, (cv, _) in spots.items() if name == at or type(name) is tuple and name[1] == at]
                for w in early:
                    w = f if w == "같음" else w
                    if w is None or not isnan(w):
                        before = sorted([(cvs[k], v, k)] + ([] if w is None else [(cvs[at], w, at)]), key=lambda q: q[2])
                        for order in ([] if w is None else [before]) + [before + [(cv, f, at)] for cv in ends]:
                            two = two or any(J.eq([*play(order, penalty)], [at, f]) for penalty in (0.0, 1.0, 1e3, 1e6, 1e18))
                    if not takes:
                        for other in others:
                            nine_first = [(cvs[i], v if i == k else w if i == at else other(i, k), i) for i in range(size)]
                            whole = whole or any(J.eq([*play(nine_first + [late], penalty)], [at, f]) for late in [(cv, f, at) for cv in ends] + [(cvs[0] + 9.0, NAN, "뒤")] for penalty in (0.0, 1.0, 1e18))
            got[not held] += 1
            got[2] += whole
            got[3] += held and not two
    return got


def rounding(job):
    """(씨, 수) → 두 점의 어긴 만큼의 차이가, 최적화기가 축척한 좌표에서 잰 것 (곱과 더하기를 하나씩 · 곱과 더하기를 한 번에 반올림하는 두 차례) 과 되돌린 좌표에서 정확히 잰 것 사이에서 달라질 수 있는 끝을 상자마다 → [A0, A1]."""
    (seed, n), out = job, []
    g, F = random.Random(seed), J.Fraction
    for region in ("A0", "A1"):
        p, off = problem(region), [[], [], []]
        (f, h), ub = p.factor[2:], p.excess([0.0] * 4)
        for _ in range(n):
            z = [0.0, 0.0, *(g.choice((-1.0, 1.0, BELOW, -BELOW)) if g.random() < 0.1 else g.uniform(-1, 1) for _ in range(2))]
            exact = J.GAP - F(p.build([min(max(v, -1.0), 1.0) for v in z])[2]) + F(p.build([min(max(v, -1.0), 1.0) for v in z])[3])
            for k, ev in enumerate((-f * z[2] + h * z[3], float(-F(f) * F(z[2]) + F(h * z[3])), float(F(h) * F(z[3]) - F(f * z[2])))):
                off[k].append(F(ev + ub) - exact)
        out.append(max(float(max(v) - min(v)) for v in off))
    return out

'''),
    ('''        return any(all(c in was and (c == 2 or first is not True) for c, (was, _, first) in zip(got[:e], steps))
                   and (e == len(steps) or got[e] < 2 and got[e] in steps[e][1] and steps[e][2] is not False)
                   and all(c in then for c, (_, then, _) in zip(got[e + 1:], steps[e + 1:]))
''', '''        return any(all(c in was for c, (was, *_) in zip(got[:e], steps)) and (e == len(steps) or got[e] in steps[e][1]) and all(c in then for c, (*_, then) in zip(got[e + 1:], steps[e + 1:]))
'''),
    ('''        rows = tuple((g.randrange(3), tuple((g.choice(kinds), g.choice(kinds), g.choice((True, True, False, None))) for _ in range(own)),
''', '''        rows = tuple((g.randrange(3), tuple((g.choice(kinds), g.choice(kinds), g.choice(kinds)) for _ in range(own)),
'''),
    ('''NINE_RULE, INPUTS = ("first_nine", "nearer", "asked", "step", "some_way"), ("nine_agree", "finished", "best_of_nine", "returned_ok", "stays_in_a_row", "twin_rows")
''', '''NINE_RULE, INPUTS = ("first_nine", "ways_to", "closer", "nearer", "asked", "step", "some_way"), ("nine_agree", "finished", "best_of_nine", "returned_ok", "stays_in_a_row", "failed_at", "twin_rows", "rated_ok", "at_most")
'''),
    ('''    ('끝자리가 가르는 것을 덜 어긴 것으로', 'first_nine', 'else None if None in near else True', 'else True', 'infinite_value_on_an_edge_beside_finite_ones'),
''', '''    ('끝자리가 가르는 것을 덜 어긴 것으로', 'first_nine', 'else None if None in near else True', 'else True', 'infinite_value_on_another_edge_beside_finite_ones'),
'''),
    ('''    ('첫 점과만 견줌', 'first_nine', 'for q, *_, gap in NINE[key]}', 'for q, *_, gap in NINE[key][:1]}', 'infinite_value_beside_three_finite_ones'),
''', ''''''),
    ('''    ('끝자리 좌표를 모름', 'first_nine', 'on_the_edge(p, (lo, hi)), False if', 'False, False if', 'infinite_value_on_an_edge_beside_finite_ones'),
    ('어긴 만큼을 모두 0 으로', 'first_nine', 'else True, over(p)))', 'else True, Fraction(0)))', 'gap_broken_beside_both_lost_values_of_one_objective'),
''', '''    ('덜 어긴 좌표에서도 늘 나온다고', 'first_nine', 'closer(z, lo, hi), False if', '(True, True), False if', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('덜 어긴 좌표에서는 늘 나오지 않는다고', 'first_nine', 'closer(z, lo, hi), False if', '(False, False), False if', 'evaluated_again_a_little_closer'),
    ('끝자리 좌표를 모름', 'first_nine', 'on_the_edge(p, (lo, hi)), closer', 'False, closer', 'infinite_value_on_another_edge_beside_finite_ones'),
    ('어긴 만큼을 모두 0 으로', 'first_nine', 'else True, over(p)))', 'else True, Fraction(0)))', 'gap_broken_beside_both_lost_values_of_one_objective'),
    ('나올 수 있는 수를 하나 적게 셈', 'ways_to', 'return first(lambda y: y > v) - first(lambda y: y >= v)', 'return max(0, first(lambda y: y > v) - first(lambda y: y >= v) - 1)', 'returned_beside_a_number_that_nothing_gives'),
    ('이웃한 수까지 셈', 'ways_to', 'first(lambda y: y >= v)', 'first(lambda y: y >= math.nextafter(v, -math.inf))', 'returned_number_that_nothing_gives'),
    ('축척한 좌표를 0 이상에서만 찾음', 'ways_to', 'low, top = -ONE_BITS, ONE_BITS + 1', 'low, top = 0, ONE_BITS + 1', 'complete'),
    ('더 어긴 쪽의 좌표를 봄', 'closer', '(math.inf, -math.inf)', '(-math.inf, math.inf)', 'value_lost_where_the_ninth_was_already_the_closest'),
'''),
    ('''    ('끝자리가 가르는 폭을 뺌', 'nearer', 'None if abs(g - h) <= 2 * KEPT else 1 if g < h else -1', '1 if g < h else -1', 'a1_infinite_value_left_after_nine_evaluations'),
''', '''    ('끝자리가 가르는 폭을 뺌', 'nearer', 'None if abs(g - h) <= HAIR else 1 if g < h else -1', '1 if g < h else -1', 'a1_infinite_value_left_after_nine_evaluations'),
'''),
    ('''    ('끝자리가 가르는 폭을 크게', 'nearer', 'abs(g - h) <= 2 * KEPT', 'abs(g - h) <= Fraction(1, 20)', 'value_lost_after_the_nine_with_one_loss_too_few'),
''', '''    ('끝자리가 가르는 폭을 최적화기의 폭으로', 'nearer', 'abs(g - h) <= HAIR', 'abs(g - h) <= 2 * KEPT', 'value_a_little_beyond_the_ninth_that_was_smaller'),
    ('끝자리가 가르는 폭을 크게', 'nearer', 'abs(g - h) <= HAIR', 'abs(g - h) <= Fraction(1, 20)', 'value_lost_after_the_nine_with_one_loss_too_few'),
'''),
    ('''    ('어김을 안 봄', 'asked', 'out, here, ways = far > 2 * KEPT,', 'out, here, ways = False,', 'gap_broken_from_a_start_that_kept_it'),
    ('어김 = 0 넘으면', 'asked', 'out, here, ways = far > 2 * KEPT,', 'out, here, ways = far > 0,', 'many_starts_with_one_point_on_an_edge'),
''', '''    ('어김 — 폭을 두 배로', 'asked', 'far > KEPT + HAIR', 'far > 2 * KEPT', 'gap_broken_a_little_from_a_start_that_kept_it'),
    ('어김 — 끝자리를 안 봐줌', 'asked', 'far > KEPT + HAIR', 'far > KEPT', 'converged_a_hair_over_the_tolerance'),
    ('어김을 안 봄', 'asked', 'out, here, ways = far > KEPT + HAIR,', 'out, here, ways = False,', 'gap_broken_from_a_start_that_kept_it'),
    ('어김 = 0 넘으면', 'asked', 'out, here, ways = far > KEPT + HAIR,', 'out, here, ways = far > 0,', 'many_starts_with_one_point_on_an_edge'),
'''),
    ('''    ('A2 — 덜 어긴 점을 제약대로', 'asked', 'k == 0 if free else f for', 'f for', 'a1_worse_than_a_point_that_broke_the_gap_less'),
''', ''''''),
    ('''    ('무한대끼리 안 견줌', 'asked', 'v = math.inf if b else known[k] if known else None', 'v = None if b else known[k] if known else None', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('아는 값과 안 견줌', 'asked', 'v = math.inf if b else known[k] if known else None', 'v = math.inf if b else None', 'better_value_at_its_seventh_point'),
    ('어긴 점끼리 — 어긴 만큼을 안 봄', 'asked', 'r["x"][2:] if at < size else None)) if out else 0', 'r["x"][2:] if at < size else None)) if False else 0', 'equal_value_at_a_point_that_broke_the_gap_less'),
    ('경계의 점도 어긴 만큼을 견줌', 'asked', ' if out else 0', '', 'worse_value_on_the_edge_of_the_gap'),
''', ''''''),
    ('''    ('더 작은 값 — 덜 어긴 점만', 'asked', 'v < fun and near in (0, 1)', 'v < fun and near == 1', 'better_value_at_its_seventh_point'),
    ('더 작은 값 — 똑같이 어긴 점만', 'asked', 'v < fun and near in (0, 1)', 'v < fun and near == 0', 'a1_worse_than_a_point_that_broke_the_gap_less'),
    ('더 작은 값 — 더 어긴 점도', 'asked', 'v < fun and near in (0, 1)', 'v < fun', 'rows_that_came_back_in_rare_ways'),
    ('더 작은 값 — 분명히 더 어긴 점도', 'asked', 'near in (0, 1) or', 'near is not None or', 'rows_that_came_back_in_rare_ways'),
    ('더 작은 값을 안 봄', 'asked', 'v < fun and near in (0, 1) or ', '', 'better_value_at_its_seventh_point'),
''', ''''''),
    ('''    ('뒤에서 다시 평가한 것을 모름', 'asked', '[here] * (here < size) + [size] * (after > 0)', '[here] * (here < size) + [size] * (after > 0 and here == size)', 'infinite_value_on_an_edge_beside_finite_ones'),
''', '''    ('뒤에서 다시 평가한 것을 모름', 'asked', '[here] * (here < size) + [size] * (after > 0)', '[here] * (here < size) + [size] * (after > 0 and here == size)', 'infinite_value_on_another_edge_beside_finite_ones'),
'''),
    ('''    ('뒤에서 — 덜 어겼는지 안 봄', 'asked', '(far <= low + 2 * KEPT or c == 0 and after > 1)', 'True', 'value_lost_at_a_point_worse_than_the_start'),
''', '''    ('뒤에서 — 덜 어겼을 수 없는 점을 모름', 'asked', ' and True not in no_less', '', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('뒤에서 — 폭을 최적화기의 폭으로', 'asked', 'far <= low + HAIR', 'far <= low + 2 * KEPT', 'value_lost_a_little_beyond_the_ninth'),
    ('뒤에서 — 폭을 뺌', 'asked', 'far <= low + HAIR', 'far < low', 'evaluated_again_a_little_closer'),
    ('d_P 가 덜 어긴 쪽이어도', 'asked', '(x_P < p[2] or x_P == p[2] and not up) and ', '', 'evaluated_again_a_little_closer'),
    ('d_N 이 덜 어긴 쪽이어도', 'asked', ' and (x_N > p[3] or x_N == p[3] and not down)', '', 'evaluated_again_a_little_closer'),
    ('d_P 가 더 어긴 쪽인 것을 모름', 'asked', 'x_P < p[2] or x_P == p[2] and not up', 'x_P == p[2] and not up', 'value_lost_one_step_beyond_the_ninth'),
    ('d_N 이 더 어긴 쪽인 것을 모름', 'asked', 'x_N > p[3] or x_N == p[3] and not down', 'x_N == p[3] and not down', 'value_lost_one_step_beyond_the_ninth'),
    ('d_P 가 같은 것을 모름', 'asked', 'x_P < p[2] or x_P == p[2] and not up', 'x_P < p[2]', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('d_N 이 같은 것을 모름', 'asked', 'x_N > p[3] or x_N == p[3] and not down', 'x_N > p[3]', 'value_lost_where_the_ninth_broke_the_gap_as_much'),
    ('같은 d_P — 덜 어긴 좌표에서도 나오는지 안 봄', 'asked', 'x_P == p[2] and not up', 'x_P == p[2]', 'evaluated_again_a_little_closer'),
    ('같은 d_N — 덜 어긴 좌표에서도 나오는지 안 봄', 'asked', 'x_N == p[3] and not down', 'x_N == p[3]', 'evaluated_again_a_little_closer'),
    ('뒤에서 — 덜 어겼는지 안 봄', 'asked', '(far <= low + HAIR and True not in no_less or c == 0 and after > 1)', 'True', 'value_lost_at_a_point_worse_than_the_start'),
'''),
    ('''    ('뒤에서 — 앞의 다른 점을 모름', 'asked', '(far <= low + 2 * KEPT or c == 0 and after > 1)', 'far <= low + 2 * KEPT', 'rows_that_came_back_in_rare_ways'),
''', '''    ('뒤에서 — 앞의 다른 점을 모름', 'asked', '(far <= low + HAIR and True not in no_less or c == 0 and after > 1)', 'far <= low + HAIR and True not in no_less', 'rows_that_came_back_in_rare_ways'),
'''),
    ('''    ('끝자리 좌표에서도 값이 같다고', 'asked', 'if k == at or k == here and not nine[k][2] else ANY_VALUE', 'if k == at or k == here else ANY_VALUE', 'infinite_value_on_an_edge_beside_finite_ones'),
''', '''    ('끝자리 좌표에서도 값이 같다고', 'asked', 'if k == at or k == here and not nine[k][2] else ANY_VALUE', 'if k == at or k == here else ANY_VALUE', 'infinite_value_on_another_edge_beside_finite_ones'),
'''),
    ('''    ('돌려받은 점이 못 들었어도', 'asked', '(() if k == at and c < 2 else may, tuple(', '(may, tuple(', 'infinite_value_on_an_edge_beside_finite_ones'),
    ('못 들 때의 돌려받은 점', 'asked', '(() if k == at and c < 2 else may, tuple(', '(() if k == at and c < 2 else ANY_VALUE, tuple(', 'infinite_value_at_the_fourth_point_beside_finite_ones'),
    ('뒤의 점을 아홉의 것으로', 'asked', 'far, r["x"][2:] if at < size else None', 'far, r["x"][2:]', 'rows_that_came_back_in_rare_ways'),
''', ''''''),
    ('''    ('NaN 만 셈', 'step', 'n += c > 0', 'n += c == 2', 'ratio_never_finite_while_its_parts_were'),
    ('값이 들어온 뒤의 갈래를 안 봄', 'step', 'return ((n, True),) * (c in taken)', 'return ((n, True),)', 'gap_broken_although_the_fourth_point_kept_it'),
    ('덜 어긴 점의 값이 못 들 수 있다고', 'step', '(c in blocked and (c == 2 or first is not True))', '(c in blocked)', 'value_lost_after_the_nine_with_one_loss_too_few'),
    ('못 들 때의 갈래를 안 봄', 'step', '(c in blocked and (c == 2 or first is not True))', '(c == 2 or first is not True)', 'infinite_value_at_the_start_and_no_other'),
    ('덜 어기지 않은 점의 값도 듦', 'step', '(c < 2 and c in taken and first is not False)', '(c < 2 and c in taken)', 'infinite_value_at_the_second_of_nine_evaluations'),
    ('끝자리가 가르는 점은 못 듦', 'step', '(c < 2 and c in taken and first is not False)', '(c < 2 and c in taken and first is True)', 'a1_infinite_value_left_after_nine_evaluations'),
    ('끝자리가 가르는 점은 늘 듦', 'step', '(c == 2 or first is not True)', '(c == 2 or first is False)', 'infinite_value_on_an_edge_beside_finite_ones'),
    ('들 때의 갈래를 안 봄', 'step', '(c < 2 and c in taken and first is not False)', '(c < 2 and first is not False)', 'value_lost_away_from_the_start'),
''', ''''''),
    ('''    ('ρ 의 값을 모른다고', 'nine_agree', 'known.append((*two, ratio))', 'known.append((*two, None))', 'worse_ratio_than_its_parts_gave_at_the_start'),
    ('ρ 의 값을 성분 하나만으로', 'nine_agree', 'or None in two else max(v / d for v, d in zip(two, dens[row])) if all(map(num, two)) else math.nan',
     'or two == [None, None] else max(v / d for v, d in zip(two, dens[row]) if v is not None) if all(v is None or num(v) for v in two) else math.nan', 'rows_that_came_back_in_rare_ways'),
''', ''''''),
    ('''    ('ρ 의 아는 갈래를 안 씀', 'nine_agree', '(branch(ratio),) if ratio is not None else', '', 'ratio_that_never_overflowed'),
''', ''''''),
    ('''    ('다른 칸이 말한 값을 안 봄', 'nine_agree', 'two = [told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]', 'two = [None, None]', 'better_value_at_its_seventh_point'),
    ('다른 칸 — J_V 만', 'nine_agree', 'two = [told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]', 'two = [told.get((row, key, "J_V"), (None,))[0], None]', 'better_value_of_the_second_objective'),
    ('다른 칸 — J_D 만', 'nine_agree', 'two = [told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]', 'two = [None, told.get((row, key, "J_D"), (None,))[0]]', 'better_value_at_its_seventh_point'),
    ('ρ 의 값을 작은 쪽으로', 'nine_agree', 'max(v / d for v, d in zip(two, dens[row]))', 'min(v / d for v, d in zip(two, dens[row]))', 'own_start_returned_by_all_three'),
    ('ρ 의 값을 나누지 않고', 'nine_agree', 'max(v / d for v, d in zip(two, dens[row]))', 'max(two)', 'worse_ratio_than_its_parts_gave_at_the_start'),
    ('분모 둘을 바꿔', 'nine_agree', 'zip(two, dens[row])', 'zip(two, dens[row][::-1])', 'worse_ratio_than_its_parts_gave_at_the_start'),
    ('아는 값의 갈래를 안 씀', 'nine_agree', 'both = [ANY_VALUE if v is None else (branch(v),) for v in two]', 'both = [ANY_VALUE for v in two]', 'infinite_part_at_the_start_counted_nowhere'),
    ('ρ 의 갈래가 성분을 안 따름', 'nine_agree', 'for c in (ONLY_NAN if a or b else', 'for c in (ANY_VALUE if a or b else', 'start_without_a_value_for_one_objective_only'),
    ('ρ 가 넘칠 수 있음을 뺌', 'nine_agree', '(0, 1) if rated and min(dens[row]) < 1e-154 else (0,)', '(0,)', 'ratio_over_a_denominator_near_zero'),
    ('ρ 가 언제나 넘칠 수 있음', 'nine_agree', '(0, 1) if rated and min(dens[row]) < 1e-154 else (0,)', '(0, 1)', 'one_ratio_not_finite_among_nine_evaluations'),
    ('분모 — J_V 만 봄', 'nine_agree', 'min(dens[row]) < 1e-154', 'dens[row][0] < 1e-154', 'ratio_over_a_denominator_near_zero'),
    ('분모 — J_D 만 봄', 'nine_agree', 'min(dens[row]) < 1e-154', 'dens[row][1] < 1e-154', 'ratio_over_a_denominator_near_zero'),
''', ''''''),
    ('''    ('적지 못한 마지막 하나를 안 봐줌', 'finished', 'done + (not e) - len(nine[:done])', 'done - len(nine[:done])', 'stopped_just_after_a_value_was_lost'),
    ('언제나 하나를 봐줌', 'finished', 'done + (not e) - len(nine[:done])', 'done + 1 - len(nine[:done])', 'value_lost_by_a_row_that_failed_in_the_tenth_evaluation'),
    ('아홉에서 끊긴 것을 못 봄', 'finished', 'return nine[:done], done + (not e) - len(nine[:done])', 'return nine, max(0, done + (not e) - len(nine))', 'value_lost_in_the_evaluation_that_failed'),
''', ''''''),
    ('''    ('그 꼴 — 평가 수를 안 봄', 'best_of_nine', '[r["nfev"], r["n_eval"]] == [1, 2] and ', '', 'infinite_value_at_the_start_and_no_other'),
''', '''    ('그 꼴 — 평가 수를 안 봄', 'best_of_nine', '[r["nfev"], r["n_eval"]] == [1, 2] and ', '', 'infinite_value_at_the_start_and_no_other'),
    ('나올 수 없는 수를 안 봄', 'returned_ok', ' and ways_to(v, a, b) > 0', '', 'returned_number_that_nothing_gives'),
'''),
    ('''    ('끊긴 행을 안 넣음', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not early:', 'if kind != "J_Vs" and told_by.get("n_eval") and not early and returned:', 'values_lost_by_a_row_that_failed_later'),
    ('끊긴 행은 아홉을 마친 것만', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not early:', 'if kind != "J_Vs" and told_by.get("n_eval") and not early and (returned or n > POINTS):', 'values_lost_by_one_of_the_rows_that_failed_together'),
    ('부분 기록을 안 넣음', 'twin_rows', 'if kind != "J_Vs" and told_by.get("n_eval") and not early:', 'if kind != "J_Vs" and told_by.get("n_eval") and not early and whole:', 'values_lost_in_a_partial_alone'),
''', ''''''),
    ('''    ('처음 아홉 평가 — 아홉째 뒤의 것도', 'twin_rows', '(n < POINTS or n == POINTS and called_by(e))', '(n <= POINTS)', 'values_lost_before_the_failures'),
''', ''''''),
    ('''    ('같은 점의 값 — 성분을 안 봄', 'twin_rows', '(r["components"] if kind == "rho" else {kind: r["value"]})', '({} if kind == "rho" else {kind: r["value"]})', 'ratio_piece_unlike_the_value_at_the_same_point'),
    ('같은 점의 값 — 라벨을 안 봄', 'twin_rows', '"라벨": [r["n_out_PE"], r["n_out_NE"], r.get("label_error")]', '"라벨": None', 'one_point_with_two_labels'),
    ('같은 점의 값 — 재평가의 오류를 안 봄', 'twin_rows', '{**seen, f"{kind} 의 재평가": r["reeval_error"]}', 'seen', 'one_point_that_failed_again_in_one_row_only'),
''', '    (\'둘째 평가의 오류가 난 점의 값 — 안 봄\', \'twin_rows\', \'not broke[True] & valued\', \'True\', \'value_at_a_second_point_that_failed\'),\n    (\'오류가 난 점 — 하나 뒤의 점으로 봄\', \'failed_at\', \'return {nine[n - 1]}\', \'return {nine[n % POINTS]}\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점 — 하나 앞의 점으로 봄\', \'failed_at\', \'return {nine[n - 1]}\', \'return {nine[n - 2]}\', \'linear_algebra_failure_in_the_ninth_evaluation_left_in_the_rows\'),\n    (\'오류가 난 점 — 그 뒤의 점도 모두\', \'failed_at\', \'return {nine[n - 1]}\', \'return set(nine[n - 1:])\', \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점 — 그 앞의 점도 모두\', \'failed_at\', \'return {nine[n - 1]}\', \'return set(nine[:n])\', \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점 — 첫 점을 적힌 시작점으로\', \'failed_at\', \'return {nine[n - 1]}\', \'return {marshal.dumps(x0, 2) if n == 1 else nine[n - 1]}\', \'value_at_a_start_that_failed\'),\n    (\'오류가 난 점 — 첫 점을 옮기기 앞의 시작점으로\', \'failed_at\', \'return {nine[n - 1]}\', \'return {marshal.dumps(unmoved(x0, *box), 2) if n == 1 else nine[n - 1]}\', \'value_at_a_start_that_failed\'),\n    (\'오류가 난 점 — 좌표마다 올리고 내린 차례로\', \'failed_at\', \'return {nine[n - 1]}\', \'return {nine[(0, 1, 5, 2, 6, 3, 7, 4, 8)[n - 1]]}\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점 — 둘째의 선형 계산 오류도 둘째 점의 것으로\', \'failed_at\', \'return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}\', \'return {nine[1]}\', \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점 — 둘째면 언제나 세 점\', \'failed_at\', \'return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}\', \'return {nine[0], nine[1], marshal.dumps(unmoved(x0, *box), 2)}\', \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점 — 옮기기 앞의 시작점을 안 봄\', \'failed_at\', \'{nine[0], marshal.dumps(unmoved(x0, *box), 2)}\', \'{nine[0]}\', \'value_at_an_unmoved_start_that_failed_in_linear_algebra\'),\n    (\'오류가 난 점 — 옮기기 앞의 시작점만 봄\', \'failed_at\', \'{nine[0], marshal.dumps(unmoved(x0, *box), 2)}\', \'{marshal.dumps(unmoved(x0, *box), 2)}\', \'value_at_a_start_that_failed_in_linear_algebra\'),\n    (\'오류가 난 점 — 옮기기 앞의 시작점을 적힌 시작점으로\', \'failed_at\', \'{nine[0], marshal.dumps(unmoved(x0, *box), 2)}\', \'{nine[0], marshal.dumps(x0, 2)}\', \'value_at_an_unmoved_start_that_failed_in_linear_algebra\'),\n    (\'오류가 난 점 — 둘째의 다른 오류도 첫 점의 것으로\', \'failed_at\', \' if e["type"] == "LinAlgError" else {nine[1]}\', \'\', \'value_at_a_second_point_that_failed\'),\n    (\'오류가 난 점 — 끊긴 채 돌아온 것은 늘 첫 점에서\', \'failed_at\', \'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}\', \'return {nine[0]}\', \'linear_algebra_failed_in_the_second_evaluation\'),\n    (\'오류가 난 점 — 끊긴 채 돌아온 것은 늘 둘째 점에서\', \'failed_at\', \'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}\', \'return {nine[1]}\', \'value_at_a_start_where_a_partial_failed_in_linear_algebra\'),\n    (\'오류가 난 점 — 돌려받은 점을 옮기기 앞의 시작점과 견줌\', \'failed_at\', \'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}\', \'return {nine[0] if marshal.dumps(x, 2) == marshal.dumps(unmoved(x0, *box), 2) else nine[1]}\', \'linear_algebra_failed_in_the_second_evaluation\'),\n    (\'오류가 난 점 — 돌려받은 점을 적힌 시작점과 견줌\', \'failed_at\', \'return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}\', \'return {nine[0] if marshal.dumps(x, 2) == marshal.dumps([float(v) for v in x0], 2) else nine[1]}\', \'linear_algebra_failed_in_the_second_evaluation\'),\n    (\'오류가 난 점의 값 — 완료 행의 오류만\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if whole and called_by(e):\\n\', \'value_at_a_point_where_a_partial_failed_in_linear_algebra\'),\n    (\'오류가 난 점의 값 — 부분 기록의 오류를 안 봄\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if early or whole and called_by(e):\\n\', \'value_at_a_point_where_a_partial_had_failed\'),\n    (\'오류가 난 점의 값 — 완료 행의 오류를 안 봄\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if early or not whole and called_by(e):\\n\', \'value_at_a_second_point_that_failed\'),\n    (\'오류가 난 점의 값 — 끊긴 채 돌아온 것을 안 봄\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if not early and called_by(e):\\n\', \'value_at_a_point_where_a_partial_failed_in_linear_algebra\'),\n    (\'오류가 난 점의 값 — 최적화기 자신의 오류도 그 점의 것으로\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if True:\\n\', \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점의 값 — 아홉째는 뺌\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if early or n < POINTS and called_by(e):\\n\', \'ratio_at_a_ninth_point_that_failed\'),\n    (\'오류가 난 점의 값 — 영역 A0 의 오류만\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if (early or called_by(e)) and region == "A0":\\n\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 이름이 ValueError 인 것만\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    if early or called_by(e) and e["type"] in ("ValueError", "LinAlgError"):\\n\', \'value_of_the_second_objective_at_a_fifth_point_that_failed\'),\n    (\'오류가 난 점의 값 — 아홉 뒤의 오류도 아홉째 점의 것으로\', \'twin_rows\', (\'                    if early or called_by(e):\\n\', \'failed_at(k, e,\'), (\'                    pass\\n                if early or e and n and called_by(e):\\n                    if True:\\n\', \'failed_at(min(k, POINTS), e,\'), \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점의 값 — 작업을 멈춘 오류도 그 점의 것으로\', \'twin_rows\', \'                    if early or called_by(e):\\n\', \'                    pass\\n                w = q.get("stop_error")\\n                if early or e and n and (n < POINTS or n == POINTS and called_by(e)) or w and 0 < n <= POINTS and called_by(w) and q.get("nfev") is None:\\n                    e = e or (None if early else w)\\n                    if early or called_by(e):\\n\', \'values_lost_in_a_partial_before_its_fourth_point\'),\n    (\'오류가 난 점의 값 — 끊긴 채 돌아온 것은 마지막에 마친 점의 것으로\', \'twin_rows\', \'k = told_by["nfev"] + 1 if early else n\', \'k = told_by["nfev"] if early else n\', \'linear_algebra_failed_in_the_second_evaluation\'),\n    (\'오류가 난 점의 값 — 둘째 평가의 것도 거부\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[False].update(\', \'value_at_a_second_point_that_failed\'),\n    (\'오류가 난 점의 값 — 첫째 평가의 것도 보류\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[k <= 2].update(\', \'value_at_a_start_that_failed\'),\n    (\'오류가 난 점의 값 — 둘째의 다른 이름은 거부\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[k == 2 and (early or e["type"] == "LinAlgError")].update(\', \'value_at_a_second_point_that_failed\'),\n    (\'오류가 난 점의 값 — 부분 기록이 만난 오류는 보류\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[k == 2 or not whole].update(\', \'value_at_a_point_where_a_partial_failed_in_linear_algebra\'),\n    (\'오류가 난 점의 값 — 처음 본 행의 것만\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[k == 2] or broke[k == 2].update(\', \'value_of_the_second_objective_at_a_fifth_point_that_failed\'),\n    (\'오류가 난 점의 값 — 마지막에 본 행의 것만\', \'twin_rows\', \'broke[k == 2].update(\', \'broke[k == 2].clear() or broke[k == 2].update(\', \'value_at_a_start_that_failed\'),\n    (\'오류가 난 점의 값 — 상자를 늘 A0 의 것으로\', \'twin_rows\', \'task[r["task_id"]]["x0"], boxes[region]))\', \'task[r["task_id"]]["x0"], boxes["A0"]))\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 자료 행을 안 가림\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'("", p) for p in failed_at(\', \'valued.add(("", key))\', \'valued.update(("", p) for _, p, *_ in nine)\', \'broke[False].add(("", key))\'), \'failures_in_linear_algebra_left_in_the_rows\'),\n    (\'오류가 난 점의 값 — 같은 unit 안에서만\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'(u, p) for p in failed_at(\', \'valued.add((u, key))\', \'valued.update((u, p) for _, p, *_ in nine)\', \'broke[False].add((u, key))\'), \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 같은 영역에서만\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'((row, region), p) for p in failed_at(\', \'valued.add(((row, region), key))\', \'valued.update(((row, region), p) for _, p, *_ in nine)\', \'broke[False].add(((row, region), key))\'), \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 같은 목적함수에서만\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'((row, kind), p) for p in failed_at(\', \'valued.add(((row, kind), key))\', \'valued.update(((row, kind), p) for _, p, *_ in nine)\', \'broke[False].add(((row, kind), key))\'), \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 같은 상자에서만\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'((row, BOX_OF[region]), p) for p in failed_at(\', \'valued.add(((row, BOX_OF[region]), key))\', \'valued.update(((row, BOX_OF[region]), p) for _, p, *_ in nine)\', \'broke[False].add(((row, BOX_OF[region]), key))\'), \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'오류가 난 점의 값 — 소수 열두 자리로 견줌\', \'twin_rows\', (\'(row, p) for p in failed_at(\', \'valued.add((row, key))\', \'valued.update((row, p) for _, p, *_ in nine)\', \'broke[False].add((row, key))\'), (\'(row, tuple(round(v, 12) for v in marshal.loads(p))) for p in failed_at(\', \'valued.add((row, tuple(round(v, 12) for v in told_by["x"])))\', \'valued.update((row, tuple(round(v, 12) for v in marshal.loads(p))) for _, p, *_ in nine)\', \'broke[False].add((row, tuple(round(v, 12) for v in told_by["x"])))\'), \'values_beside_the_points_that_failed\'),\n    (\'오류가 난 점의 값 — 견주지 않음\', \'twin_rows\', \'not broke[False] & valued\', \'True\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'둘째 평가의 오류가 난 점의 값 — 견주지 않음\', \'twin_rows\', \'not broke[True] & valued\', \'True\', \'value_at_a_second_point_that_failed\'),\n    (\'값이 있는 점 — 재평가가 실패한 행도\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if (seen or whole) and kind != "J_Vs":\', \'reevaluation_failed_at_a_point_that_had_failed\'),\n    (\'값이 있는 점 — 증인인 행만\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind != "J_Vs" and (not whole or r["witness"] == "valid"):\', \'value_lost_at_a_fourth_point_that_failed\'),\n    (\'값이 있는 점 — 값이 유한한 행만\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind != "J_Vs" and num(told_by["fun"]):\', \'value_lost_at_a_fourth_point_that_failed\'),\n    (\'값이 있는 점 — 수렴한 행만\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind != "J_Vs" and told_by["termination"] == "converged":\', \'value_lost_at_a_fourth_point_that_failed\'),\n    (\'값이 있는 점 — ρ 의 행을 뺌\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind in ("J_V", "J_D"):\', \'ratio_at_a_ninth_point_that_failed\'),\n    (\'값이 있는 점 — J_D 의 행을 뺌\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind in ("J_V", "rho"):\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'값이 있는 점 — J_V 의 행을 뺌\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind in ("J_D", "rho"):\', \'value_at_a_second_point_that_failed\'),\n    (\'값이 있는 점 — 영역 A2 의 행을 뺌\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if seen and kind != "J_Vs" and region != "A2":\', \'a2_value_at_a_point_that_failed\'),\n    (\'값이 있는 점 — 돌려준 점 대신 시작점\', \'twin_rows\', \'valued.add((row, key))\', \'valued.add((row, marshal.dumps(told_by["x_base"], 2)))\', \'linear_algebra_failed_in_the_first_evaluation\'),\n    (\'값이 있는 점 — 오류를 먼저 본 것만\', \'twin_rows\', \'valued.add((row, key))\', \'valued.add((row, key)) if (row, key) in broke[False] | broke[True] else None\', \'value_at_a_third_point_that_failed_in_the_other_region\'),\n    (\'부분 기록의 값 — 안 봄\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = []\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'부분 기록의 값 — 오류가 난 점과 안 견줌\', \'twin_rows\', \'if seen and kind != "J_Vs":\', \'if whole and seen and kind != "J_Vs":\', \'recalculation_of_a_partial_failed_where_it_had_a_value\'),\n    (\'부분 기록의 값 — 다른 행의 값과 안 견줌\', \'twin_rows\', \'for k, v in seen:\', \'for k, v in seen if whole else ():\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'부분 기록의 값 — 끝자리가 갈리는 좌표에서도\', \'twin_rows\', \'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]\', \'q["fun"]\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'부분 기록의 값 — 비를 J_V 의 값으로\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = [("J_V" if k == "rho" else k, v) for k, v in said if v is not None]\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'부분 기록의 값 — 비를 J_D 의 값으로\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = [("J_D" if k == "rho" else k, v) for k, v in said if v is not None]\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'부분 기록의 값 — J_V 의 값을 안 봄\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = [(k, v) for k, v in said if v is not None and kind != "J_V"]\', \'recalculation_of_a_partial_failed_where_it_had_a_value\'),\n    (\'부분 기록의 값 — J_D 의 값을 안 봄\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = [(k, v) for k, v in said if v is not None and kind != "J_D"]\', \'value_of_a_partial_unlike_the_second_part_at_the_same_point\'),\n    (\'부분 기록의 값 — 다시 계산한 값을 안 봄\', \'twin_rows\', \'(kind, q.get("value")), \', \'\', \'value_of_a_partial_unlike_its_own_recalculation\'),\n    (\'부분 기록의 값 — 두 성분을 안 봄\', \'twin_rows\', \', *(q.get("components") or {}).items()\', \'\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'부분 기록의 값 — 두 성분 가운데 J_V 만\', \'twin_rows\', \'*(q.get("components") or {}).items()\', \'*list((q.get("components") or {}).items())[:1]\', \'second_part_told_by_a_partial_unlike_the_value_at_the_same_point\'),\n    (\'부분 기록의 값 — 두 성분 가운데 J_D 만\', \'twin_rows\', \'*(q.get("components") or {}).items()\', \'*list((q.get("components") or {}).items())[1:]\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'부분 기록의 값 — 다시 계산한 것도 끝자리가 갈리는 좌표에서는 안 봄\', \'twin_rows\', \'seen = [(k, v) for k, v in said if v is not None]\', \'seen = [(k, v) for k, v in said if v is not None and not on_the_edge(q["x"], boxes[region])]\', \'part_told_by_a_partial_on_an_edge_unlike_the_value_there\'),\n    (\'부분 기록의 값 — 다시 계산한 값이 있으면 최적화기의 것은 안 봄\', \'twin_rows\', \'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]\', \'None if q.get("value") is not None or q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]\', \'value_of_a_partial_unlike_its_own_recalculation\'),\n    (\'부분 기록의 값 — 아홉 안에서 돌아온 것도 끝자리가 갈리는 좌표에서는 안 봄\', \'twin_rows\', \'None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]\', \'None if on_the_edge(q["x"], boxes[region]) else q["fun"]\', \'value_returned_early_on_an_edge_unlike_the_value_there\'),\n    (\'지나온 점 — 안 봄\', \'twin_rows\', \'valued.update((row, p) for _, p, *_ in nine)\', \'pass\', \'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed\'),\n    (\'지나온 점 — 하나만 마친 것도\', \'twin_rows\', \'if len(nine) > 1:\', \'if nine:\', \'failures_in_linear_algebra_left_in_the_rows\'),\n    (\'지나온 점 — 완료 행의 것만\', \'twin_rows\', \'if len(nine) > 1:\', \'if whole and len(nine) > 1:\', \'recalculation_of_a_partial_failed_at_a_point_it_had_passed\'),\n    (\'지나온 점 — 부분 기록의 것만\', \'twin_rows\', \'if len(nine) > 1:\', \'if not whole and len(nine) > 1:\', \'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed\'),\n    (\'지나온 점 — 아홉을 다 마친 행의 것만\', \'twin_rows\', \'if len(nine) > 1:\', \'if len(nine) == POINTS:\', \'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed\'),\n    (\'지나온 점 — 마지막에 마친 점은 뺌\', \'twin_rows\', \'valued.update((row, p) for _, p, *_ in nine)\', \'valued.update((row, p) for _, p, *_ in nine[:-1])\', \'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed\'),\n    (\'지나온 점 — 돌려받은 행의 것만\', \'twin_rows\', \'if len(nine) > 1:\', \'if returned and len(nine) > 1:\', \'recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed\'),\n    (\'더 작은 값 — 반복 앞에 돌아온 것도 벌점을 모른다고\', \'asked\', \'v < fun and (soon or near in (0, 1))\', \'v < fun and near in (0, 1)\', \'value_returned_before_the_first_turn_where_a_point_further_out_was_better\'),\n    (\'더 작은 값 — 아홉을 다 마쳤으면 반복 앞이어도 벌점을 모른다고\', \'asked\', \'soon = r["nfev"] < POINTS or r.get("nit") == 0\', \'soon = r["nfev"] < POINTS\', \'value_returned_before_the_first_turn_where_a_point_further_out_was_better\'),\n    (\'더 작은 값 — 반복 수가 0 이라고 적은 것만 벌점 0 으로\', \'asked\', \'soon = r["nfev"] < POINTS or r.get("nit") == 0\', \'soon = r.get("nit") == 0\', \'value_returned_early_in_cells_cut_before_the_turns\'),\n    (\'더 작은 값 — 반복 수가 없으면 벌점 0 으로\', \'asked\', \'soon = r["nfev"] < POINTS or r.get("nit") == 0\', \'soon = r["nfev"] < POINTS or not r.get("nit")\', \'value_returned_late_in_cells_cut_before_the_turns\'),\n    (\'처음 아홉 점 — 아홉을 마치기 앞에 돌아온 것을 안 봄\', \'twin_rows\', \'not (early and told_by["nfev"] == 1)\', \'not early\', \'value_returned_early_where_the_third_was_better\'),\n    (\'처음 아홉 점 — 하나만 마치고 돌아온 것도\', \'twin_rows\', \'not (early and told_by["nfev"] == 1)\', \'True\', \'linear_algebra_failed_in_the_first_evaluation\'),\n    (\'처음 아홉 점 — 이른 것도 아홉을 다 마친 것으로\', \'finished\', \'return nine[:r["nfev"]], None\', \'return nine, None\', \'value_at_a_point_where_a_partial_failed_in_linear_algebra\'),\n    (\'처음 아홉 점 — 이른 것은 하나 더 마친 것으로\', \'finished\', \'return nine[:r["nfev"]], None\', \'return nine[:r["n_eval"]], None\', \'value_at_a_point_where_a_partial_failed_in_linear_algebra\'),\n    (\'오류가 난 점의 값 — 다시 계산하다 난 오류를 안 봄\', \'twin_rows\', \'if told_by.get("reeval_error") and kind != "J_Vs":\', \'if False:\', \'recalculation_of_a_partial_failed_where_it_had_a_value\'),\n    (\'오류가 난 점의 값 — 다시 계산하다 난 것은 부분 기록의 것만\', \'twin_rows\', \'if told_by.get("reeval_error") and kind != "J_Vs":\', \'if not whole and told_by.get("reeval_error") and kind != "J_Vs":\', \'recalculation_failed_where_another_objective_had_a_value\'),\n    (\'오류가 난 점의 값 — 다시 계산하다 난 것은 완료 행의 것만\', \'twin_rows\', \'if told_by.get("reeval_error") and kind != "J_Vs":\', \'if whole and told_by.get("reeval_error") and kind != "J_Vs":\', \'recalculation_of_a_partial_failed_where_it_had_a_value\'),\n    (\'오류가 난 점의 값 — 다시 계산하다 난 것은 보류\', \'twin_rows\', \'broke[False].add((row, key))\', \'broke[True].add((row, key))\', \'recalculation_of_a_partial_failed_where_it_had_a_value\'),\n    (\'적지 못한 부분 기록 — util 안에서 멈췄어도 모른다고\', \'finished\', \'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")\', \'unsure = not e\', \'value_lost_in_the_evaluation_that_stopped_inside_util\'),\n    (\'적지 못한 부분 기록 — 우리 코드에서 멈췄어도 안다고\', \'finished\', \'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")\', \'unsure = not e and stop.get("stage") != "optimize"\', \'stopped_just_after_a_value_was_lost\'),\n    (\'같은 점의 값 — 멈춘 작업의 비를 두 성분과 안 견줌\', \'twin_rows\', \'for (row, key, k), v in told.items() if k == "rho"\', \'for (row, key, k), v in told.items() if False\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'같은 점의 값 — 분모를 J_V 의 것 하나로\', \'twin_rows\', \'v[0], dens(row))\', \'v[0], [dens(row)[0]] * 2)\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'같은 점의 값 — 분모를 J_D 의 것 하나로\', \'twin_rows\', \'v[0], dens(row))\', \'v[0], [dens(row)[1]] * 2)\', \'stopped_where_other_rows_had_a_value\'),\n    (\'같은 점의 값 — 분모 둘을 바꿔\', \'twin_rows\', \'v[0], dens(row))\', \'v[0], dens(row)[::-1])\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'같은 점의 값 — 성분이 J_V 뿐이라고\', \'twin_rows\', \'rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]\', \'rated_ok([told.get((row, key, "J_V"), (None,))[0], None]\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'같은 점의 값 — 성분이 J_D 뿐이라고\', \'twin_rows\', \'rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")]\', \'rated_ok([None, told.get((row, key, "J_D"), (None,))[0]]\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'비가 맞는가 — NaN 이면 언제나\', \'rated_ok\', \'return len(have) < 2 or not all(num(v) for v, _ in have)\', \'return True\', \'ratio_of_a_partial_lost_where_its_parts_were_not\'),\n    (\'비가 맞는가 — NaN 이면 한 성분만 유한해도 틀리다고\', \'rated_ok\', \'return len(have) < 2 or not all(num(v) for v, _ in have)\', \'return not have or not all(num(v) for v, _ in have)\', \'stopped_where_other_rows_had_a_value\'),\n    (\'비가 맞는가 — NaN 을 따로 안 봄\', \'rated_ok\', \'if ratio != ratio:\', \'if False:\', \'stopped_where_other_rows_had_a_value\'),\n    (\'비가 맞는가 — 성분보다 꼭 커야 한다고\', \'rated_ok\', \'v / d <= ratio\', \'v / d < ratio\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'비가 맞는가 — 성분보다 작아도\', \'rated_ok\', \'num(v) and v / d <= ratio\', \'num(v)\', \'ratio_of_a_partial_below_its_first_part\'),\n    (\'비가 맞는가 — 유한하지 않은 성분도\', \'rated_ok\', \'num(v) and v / d <= ratio\', \'v / d <= ratio\', \'infinite_ratio_of_a_partial_where_a_part_was_infinite\'),\n    (\'비가 맞는가 — 나누지 않고\', \'rated_ok\', \'num(v) and v / d <= ratio\', \'num(v) and v <= ratio\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'비가 맞는가 — 두 성분을 알 때만\', \'rated_ok\', \'return all(num(v) and v / d <= ratio for v, d in have) and (len(have) < 2 or ratio in [v / d for v, d in have])\', \'return len(have) < 2 or max(v / d if num(v) else math.inf for v, d in have) == ratio\', \'infinite_ratio_of_a_partial_where_a_part_was_infinite\'),\n    (\'비가 맞는가 — 큰 쪽과 같은지 안 봄\', \'rated_ok\', \'(len(have) < 2 or ratio in [v / d for v, d in have])\', \'True\', \'ratio_of_a_partial_unlike_its_own_parts\'),\n    (\'비가 맞는가 — 하나만 알아도 같아야 한다고\', \'rated_ok\', \'(len(have) < 2 or ratio in [v / d for v, d in have])\', \'(not have or ratio in [v / d for v, d in have])\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'비가 맞는가 — 큰 쪽은 언제나 J_V 라고\', \'rated_ok\', \'ratio in [v / d for v, d in have])\', \'ratio == have[0][0] / have[0][1])\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'비가 맞는가 — 큰 쪽은 언제나 J_D 라고\', \'rated_ok\', \'ratio in [v / d for v, d in have])\', \'ratio == have[-1][0] / have[-1][1])\', \'stopped_where_other_rows_had_a_value\'),\n    (\'멈춘 작업의 비 — 아홉 점에서 안 봄\', \'nine_agree\', \'*two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "rho"))\', \'*two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "없음"))\', \'infinite_ratio_of_a_partial_where_both_parts_were_finite\'),\n    (\'멈춘 작업의 비 — ρ 의 행이 함께 있을 때만\', \'nine_agree\', \'den = dens(row) if rated or said is not None else ()\', \'said = said if rated else None\\n            den = dens(row) if rated or said is not None else ()\', \'infinite_ratio_of_a_partial_where_both_parts_were_finite\'),\n    (\'멈춘 작업의 비 — 모르는 성분의 위를 안 봄\', \'nine_agree\', \'[at_most(said, d) if v is None else v for v, d in zip(two, den)]\', \'two\', \'first_part_worse_than_the_ratio_of_a_partial_allows\'),\n    (\'멈춘 작업의 비 — 모르는 성분이 바로 그 위라고\', \'nine_agree\', \'both = [ANY_VALUE if v is None else (branch(v),) for v in two]\', \'two = two if said is None else [at_most(said, d) if v is None else v for v, d in zip(two, den)]\\n            both = [ANY_VALUE if v is None else (branch(v),) for v in two]\', \'infinite_ratio_of_a_partial_where_both_parts_were_finite\'),\n    (\'멈춘 작업의 비 — 분모로 안 곱함\', \'nine_agree\', \'at_most(said, d) if v is None\', \'said if v is None\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'멈춘 작업의 비 — 분모 둘을 바꿔 곱함\', \'nine_agree\', \'else v for v, d in zip(two, den)]\', \'else v for v, d in zip(two, den[::-1])]\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'멈춘 작업의 비 — 갈래를 안 봄\', \'nine_agree\', \' if said is None or c == branch(said)))\', \'))\', \'infinite_ratio_of_a_partial_where_both_parts_were_finite\'),\n    (\'멈춘 작업의 비 — 넘친 비를 그대로 받음\', \'nine_agree\', \'(branch(ratio),) if said is None and ratio is not None else\', \'(branch(ratio),) if ratio is not None else\', \'infinite_ratio_of_a_partial_where_both_parts_were_finite\'),\n    (\'멈춘 작업의 비 — ρ 의 행이 그 값을 모른다고\', \'nine_agree\', \'ratio = said if said is not None else None if\', \'ratio = None if said is not None or\', \'ratio_worse_than_the_ratio_of_a_partial_allows\'),\n    (\'비가 허락하는 위 — 바로 그 값으로\', \'at_most\', \'math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)\', \'ratio * den\', \'ratio_of_a_partial_that_multiplies_back_to_less_than_its_part\'),\n    (\'비가 허락하는 위 — 나누기로\', \'at_most\', \'math.nextafter(ratio, math.inf) * den\', \'math.nextafter(ratio, math.inf) / den\', \'partials_that_came_back_to_the_points_of_other_rows\'),\n    (\'ρ 의 값을 모른다고\', \'nine_agree\', \'for v, d in zip(two, den)]), ratio))\', \'for v, d in zip(two, den)]), None))\', \'ratio_worse_than_the_ratio_of_a_partial_allows\'),\n    (\'ρ 의 값을 성분 하나만으로\', \'nine_agree\', \'or None in two else max(v / d for v, d in zip(two, den)) if all(map(num, two)) else math.nan\', \'or two == [None, None] else max(v / d for v, d in zip(two, den) if v is not None) if all(v is None or num(v) for v in two) else math.nan\', \'rows_that_came_back_in_rare_ways\'),\n    (\'ρ 의 아는 갈래를 안 씀\', \'nine_agree\', \'(branch(ratio),) if said is None and ratio is not None else\', \'\', \'ratio_that_never_overflowed\'),\n    (\'다른 칸이 말한 값을 안 봄\', \'nine_agree\', \'den = dens(row) if rated\', \'two = [None, None]\\n            den = dens(row) if rated\', \'better_value_at_its_seventh_point\'),\n    (\'다른 칸 — J_V 만\', \'nine_agree\', \'den = dens(row) if rated\', \'two = [two[0], None]\\n            den = dens(row) if rated\', \'equal_value_of_the_second_objective_at_the_start\'),\n    (\'다른 칸 — J_D 만\', \'nine_agree\', \'den = dens(row) if rated\', \'two = [None, two[1]]\\n            den = dens(row) if rated\', \'better_value_at_its_seventh_point\'),\n    (\'ρ 의 값을 작은 쪽으로\', \'nine_agree\', \'max(v / d for v, d in zip(two, den))\', \'min(v / d for v, d in zip(two, den))\', \'one_ratio_not_finite_among_nine_evaluations\'),\n    (\'ρ 의 값을 나누지 않고\', \'nine_agree\', \'max(v / d for v, d in zip(two, den))\', \'max(two)\', \'worse_ratio_than_its_parts_gave_at_the_start\'),\n    (\'분모 둘을 바꿔\', \'nine_agree\', \'max(v / d for v, d in zip(two, den))\', \'max(v / d for v, d in zip(two, den[::-1]))\', \'rows_that_came_back_in_rare_ways\'),\n    (\'ρ 가 넘칠 수 있음을 뺌\', \'nine_agree\', \'(0, 1) if den and (wide or min(den) < 1e-154) else (0,)\', \'(0,)\', \'one_ratio_not_finite_among_nine_evaluations\'),\n    (\'넘친 비를 보류하지 않고 거부함\', \'nine_agree\', \'(wide or min(den) < 1e-154)\', \'min(den) < 1e-154\', \'one_ratio_not_finite_among_nine_evaluations\'),\n    (\'ρ 가 언제나 넘칠 수 있음\', \'nine_agree\', \'(0, 1) if den and (wide or min(den) < 1e-154) else (0,)\', \'(0, 1)\', \'one_ratio_not_finite_among_nine_evaluations\'),\n    (\'분모 — J_V 만 봄\', \'nine_agree\', \'min(den) < 1e-154\', \'den[0] < 1e-154\', \'ratio_over_a_denominator_near_zero\'),\n    (\'분모 — J_D 만 봄\', \'nine_agree\', \'min(den) < 1e-154\', \'den[1] < 1e-154\', \'ratio_over_a_denominator_near_zero\'),\n    (\'아는 값의 갈래를 안 씀\', \'nine_agree\', \'both = [ANY_VALUE if v is None else (branch(v),) for v in two]\', \'both = [ANY_VALUE for v in two]\', \'infinite_value_on_another_edge_beside_finite_ones\'),\n    (\'ρ 의 갈래가 성분을 안 따름\', \'nine_agree\', \'for c in (ONLY_NAN if a or b else\', \'for c in (ANY_VALUE if a or b else\', \'gap_broken_beside_both_lost_values_of_one_objective\'),\n    (\'끊긴 행을 안 넣음\', \'twin_rows\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and returned:\', \'value_lost_by_a_row_that_failed_in_the_tenth_evaluation\'),\n    (\'끊긴 행은 아홉을 마친 것만\', \'twin_rows\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and (returned or n > POINTS):\', \'values_lost_by_one_of_the_rows_that_failed_together\'),\n    (\'부분 기록을 안 넣음\', \'twin_rows\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):\', \'if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1) and whole:\', \'ratio_left_at_a_point_worse_than_the_ninth\'),\n    (\'적지 못한 마지막 하나를 안 봐줌\', \'finished\', \'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")\', \'unsure = 0\', \'stopped_just_after_a_value_was_lost\'),\n    (\'언제나 하나를 봐줌\', \'finished\', \'unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")\', \'unsure = 1\', \'value_lost_by_a_row_that_failed_in_the_tenth_evaluation\'),\n    (\'아홉에서 끊긴 것을 못 봄\', \'finished\', \'return nine[:done], done + unsure - len(nine[:done])\', \'return nine, max(0, done + unsure - len(nine))\', \'values_lost_in_a_partial_before_its_fourth_point\'),\n    (\'같은 점의 값 — 재평가의 오류를 안 봄\', \'twin_rows\', \'seen.append((f"{kind} 의 재평가", r["reeval_error"]))\', \'pass\', \'one_point_that_failed_again_in_one_row_only\'),\n    (\'같은 점의 값 — 성분을 안 봄\', \'twin_rows\', \'*(r["components"].items() if kind == "rho" else\', \'*([] if kind == "rho" else\', \'better_value_at_its_seventh_point\'),\n    (\'같은 점의 값 — 라벨을 안 봄\', \'twin_rows\', \', ("라벨", [r["n_out_PE"], r["n_out_NE"], r.get("label_error")])]\', \']\', \'one_point_with_two_labels\'),\n    (\'더 작은 값 — 덜 어긴 점만\', \'asked\', \'v < fun and (soon or near in (0, 1))\', \'v < fun and (soon or near == 1)\', \'better_value_at_its_seventh_point\'),\n    (\'더 작은 값 — 똑같이 어긴 점만\', \'asked\', \'v < fun and (soon or near in (0, 1))\', \'v < fun and (soon or near == 0)\', \'value_a_little_beyond_the_ninth_that_was_smaller\'),\n    (\'더 작은 값 — 더 어긴 점도\', \'asked\', \'v < fun and (soon or near in (0, 1))\', \'v < fun\', \'evaluated_again_a_little_closer\'),\n    (\'더 작은 값 — 분명히 더 어긴 점도\', \'asked\', \'v < fun and (soon or near in (0, 1))\', \'v < fun and (soon or near is not None)\', \'rows_that_came_back_in_rare_ways\'),\n    (\'더 작은 값을 안 봄\', \'asked\', \'v < fun and (soon or near in (0, 1)) or \', \'\', \'better_value_at_its_seventh_point\'),\n    (\'처음 드는 값 — 앞의 점들을 안 봄\', \'asked\', \'return first[k] is not False and not (v is not None and v <= fun and any(to(i, at) in (0, 1) for i in range(k)))\', \'return first[k] is not False\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 더 나쁜 값이어도 앞의 점들을 봄\', \'asked\', \'not (v is not None and v <= fun and any(\', \'not (v is not None and any(\', \'better_value_than_the_ninth_that_was_closer\'),\n    (\'처음 드는 값 — 모르는 값이어도 앞의 점들을 봄\', \'asked\', \'not (v is not None and v <= fun and any(\', \'not (any(\', \'better_value_than_the_ninth_that_was_closer\'),\n    (\'처음 드는 값 — 같은 값이면 앞의 점들을 안 봄\', \'asked\', \'v <= fun and any(\', \'v < fun and any(\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 바로 앞의 점만\', \'asked\', \'for i in range(k)))\', \'for i in range(max(0, k - 1), k)))\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 첫 점만\', \'asked\', \'for i in range(k)))\', \'for i in range(min(k, 1))))\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 그 점 자신까지\', \'asked\', \'for i in range(k)))\', \'for i in range(k + 1)))\', \'a1_infinite_value_left_after_nine_evaluations\'),\n    (\'처음 드는 값 — 앞의 점이 덜 어겼을 때만\', \'asked\', \'to(i, at) in (0, 1) for i\', \'to(i, at) == 1 for i\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 앞의 점이 똑같이 어겼을 때만\', \'asked\', \'to(i, at) in (0, 1) for i\', \'to(i, at) == 0 for i\', \'infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth\'),\n    (\'처음 드는 값 — 앞의 점과 끝자리에서 갈려도\', \'asked\', \'to(i, at) in (0, 1) for i\', \'to(i, at) != -1 for i\', \'a1_infinite_value_left_after_nine_evaluations\'),\n    (\'처음 드는 값 — 무한대는 안 봄\', \'asked\', \'v = math.inf if b else known[k] if known else None\\n        return first[k]\', \'v = None if b else known[k] if known else None\\n        return first[k]\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'처음 드는 값 — 아는 값은 안 봄\', \'asked\', \'v = math.inf if b else known[k] if known else None\\n        return first[k]\', \'v = math.inf if b else None\\n        return first[k]\', \'value_that_the_ninth_beat_or_shut_out\'),\n    (\'처음 드는 값 — 앞의 점보다 더 어겨도\', \'asked\', \'return first[k] is not False and not (\', \'return not (\', \'infinite_value_beside_three_finite_ones\'),\n    (\'처음 드는 값 — 끝자리가 가르는 점은 못 듦\', \'asked\', \'return first[k] is not False and not (\', \'return first[k] and not (\', \'a1_infinite_value_left_after_nine_evaluations\'),\n    (\'무한대끼리 안 견줌\', \'asked\', \'v = math.inf if b else known[k] if known else None\\n        near =\', \'v = None if b else known[k] if known else None\\n        near =\', \'infinite_value_at_the_second_of_nine_evaluations\'),\n    (\'아는 값과 안 견줌\', \'asked\', \'v = math.inf if b else known[k] if known else None\\n        near =\', \'v = math.inf if b else None\\n        near =\', \'better_value_at_its_seventh_point\'),\n    (\'어긴 점끼리 — 어긴 만큼을 안 봄\', \'asked\', \'near = to(k, at) if out else 0\', \'near = 0\', \'equal_value_at_a_point_that_broke_the_gap_less\'),\n    (\'경계의 점도 어긴 만큼을 견줌\', \'asked\', \'near = to(k, at) if out else 0\', \'near = to(k, at)\', \'worse_value_a_hair_beyond_the_edge_of_the_gap\'),\n    (\'견줄 때 — 덜 어겼을 수 없는 점을 모름\', \'asked\', \'return 0 if at == size and no_less[k] else nearer(\', \'return nearer(\', \'infinite_value_that_broke_the_gap_as_much_as_the_fourth\'),\n    (\'견줄 때 — 아홉에서 든 점에도\', \'asked\', \'0 if at == size and no_less[k] else\', \'0 if no_less[k] else\', \'equal_value_at_the_eighth_point_that_broke_the_gap_more\'),\n    (\'뒤의 점을 아홉의 것으로\', \'asked\', \'(far, r["x"][2:] if at < size else None)\', \'(far, r["x"][2:])\', \'evaluated_again_a_little_closer\'),\n    (\'돌려받은 점이 못 들었어도\', \'asked\', \'(() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True)\', \'(tuple(b for b in may if b == 2 or first[k] is not True)\', \'infinite_value_on_another_edge_beside_finite_ones\'),\n    (\'못 들 때의 돌려받은 점\', \'asked\', \'(() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True)\', \'(() if k == at and c < 2 else tuple(b for b in ANY_VALUE if b == 2 or first[k] is not True)\', \'infinite_value_at_the_fourth_point_beside_finite_ones\'),\n    (\'덜 어긴 점의 값이 못 들 수 있다고\', \'asked\', \'tuple(b for b in may if b == 2 or first[k] is not True)\', \'may\', \'equal_value_at_a_point_that_broke_the_gap_less\'),\n    (\'끝자리가 가르는 점은 늘 듦\', \'asked\', \'b == 2 or first[k] is not True\', \'b == 2 or first[k] is False\', \'infinite_value_on_another_edge_beside_finite_ones\'),\n    (\'처음 들 때 — 돌려받은 점을 이기는지 안 봄\', \'asked\', \'opens(k, b, at) and not beats(k, b, at)), tuple(\', \'opens(k, b, at)), tuple(\', \'equal_value_of_the_second_objective_at_the_start\'),\n    (\'처음 들 때 — 들 수 있는지 안 봄\', \'asked\', \'b < 2 and opens(k, b, at) and not beats\', \'b < 2 and not beats\', \'infinite_value_at_the_second_of_nine_evaluations\'),\n    (\'처음 들 때 — NaN 도 값으로\', \'asked\', \'if b < 2 and opens(k, b, at)\', \'if opens(k, b, at)\', \'infinite_value_at_the_second_of_nine_evaluations\'),\n    (\'값이 있을 때 — 돌려받은 점을 이기는지 안 봄\', \'asked\', \'tuple(b for b in may if not beats(k, b, at))))\', \'may))\', \'better_value_at_its_seventh_point\'),\n    (\'NaN 만 셈\', \'step\', \'n += c > 0\', \'n += c == 2\', \'infinite_value_at_the_start_and_no_other\'),\n    (\'값이 들어온 뒤의 갈래를 안 봄\', \'step\', \'return ((n, True),) * (c in taken)\', \'return ((n, True),)\', \'better_value_at_its_seventh_point\'),\n    (\'못 들 때의 갈래를 안 봄\', \'step\', \'((n, False),) * (c in blocked)\', \'((n, False),)\', \'equal_value_at_a_point_that_broke_the_gap_less\'),\n    (\'처음 들 때의 갈래를 안 봄\', \'step\', \'((n, True),) * (c in entry)\', \'((n, True),) * (c < 2)\', \'equal_value_of_the_second_objective_at_the_start\'),\n    (\'처음 들 때를 값이 있을 때와 같게\', \'step\', \'((n, True),) * (c in entry)\', \'((n, True),) * (c < 2 and c in taken)\', \'infinite_value_at_the_second_of_nine_evaluations\'),\n    (\'첫 점과만 견줌\', \'first_nine\', \'for q, *_, gap in NINE[key]}\', \'for q, *_, gap in NINE[key][:1]}\', \'infinite_value_on_another_edge_beside_finite_ones\'),\n    (\'A2 — 덜 어긴 점을 제약대로\', \'asked\', \'k == 0 if free else f for\', \'f for\', \'a2_value_never_seen\'),\n    (\'처음 아홉 평가 — 아홉째 뒤의 것도\', \'twin_rows\', \'(n < POINTS or n == POINTS and called_by(e))\', \'(n <= POINTS)\', \'ratio_that_went_on_after_the_ninth\'),\n'),
    ('''    assert text.count(was) == 1, (name, text.count(was))
    exec(compile(text.replace(was, now), fn, "exec"), vars(J))            # noqa: S102 — 옆에 있는 우리 모형의 글이다
''', '''    for a, b in zip(was, now) if type(was) is tuple else ((was, now),):   # 한 조각이 두 글을 함께 바꾸기도 한다
        assert text.count(a) == 1, (name, text.count(a))
        text = text.replace(a, b)
    exec(compile(text, fn, "exec"), vars(J))                              # noqa: S102 — 옆에 있는 우리 모형의 글이다
'''),
    ('''    J.NINE.clear(), J.CALM.clear(), J.PASSED.clear(), J.some_way.cache_clear(), J.step.cache_clear()
''', '''    J.NINE.clear(), J.CALM.clear(), J.PASSED.clear(), J.some_way.cache_clear(), J.step.cache_clear(), J.ways_to.cache_clear()
'''),
    ('''
def noticed(i):
''', '''
CASES = {case[0]: case for case in J.EVERY}


def noticed(i):
'''),
    ('''    want, (rec, pin) = (J.wanted_of(who), (J.NORMAL[who](), J.PIN_SMALL)) if who in J.NORMAL else next((case[1], J.build(case)) for case in J.EVERY if case[0] == who)
''', '''    want, (rec, pin) = (J.wanted_of(who), (J.NORMAL[who](), J.PIN_SMALL)) if who in J.NORMAL else (CASES[who][1], J.build(CASES[who]))      # 없는 이름이면 KeyError 다
'''),
    ('''    return answer(right), answer(got), not J.holds(want, got), next((J.why(v) for v in got.values() if v[5] != "받음"), "")
''', '''    return answer(right), answer(got), not J.holds(want, got), next((J.why(v) for v in got.values() if v[5] != "받음"), "")


def enough(job):
    """(씨, 수) → 두 비 가운데 큰 것만 아는 점에서, 모르는 성분의 위라고 본 것 (`at_most`) 보다 그 성분이 큰 것의 수와, 그 위가 참값의 몇 배까지 넓은가."""
    (seed, n), out, wide = job, 0, 0.0
    g = random.Random(seed)
    for _ in range(n):
        v, d = (math.ldexp(g.uniform(0.5, 1.0), g.randrange(-200, 200)) for _ in range(2))
        top = J.at_most(v / d, d)
        out, wide = out + (top < v), max(wide, top / v - 1)
    return out, wide


def alone(job):
    """(영역, run) → 평가 2,000 번을 다 쓴 행 하나를 다른 행 없이 놓아 볼 때 받는 것 {(돌려받은 자리, 값, 유한하지 않던 평가의 수)}. 자리는 처음 아홉과, 그 가운데 간격 제약을 어긴 점의 바로 곁이다."""
    (x0, *_, nine), n, free = of(*job), J.MAXFEV, (((0,), (1,), (2,)),) * J.POINTS
    where = {**{k: p for k, (p, *_) in enumerate(nine)}, **{name: x for name, (_, x) in around(*job)[1].items() if type(name) is str}}
    return {(name, v, lost) for name, x in where.items() for v in (INF, 3.5) for lost in range(n - 10, n + 1)
            if any(J.some_way((one,), free) for one in J.asked(0, {"region": job[0], "x0": x0, "x": x, "fun": v, "nfev": n, "n_eval": n, "nit": n, "n_nonfinite": lost}, nine))}
'''),
    ('''        assert [marshal.dumps(p.build(z), 2) for z in scaled] == [key for _, key, *_ in nine] and p.build(was) == J.unmoved(x0, p.lo, p.hi)
''', '''        assert [marshal.dumps(p.build(z), 2) for z in scaled] == [key for _, key, *_ in nine] and p.build(was) == J.unmoved(x0, p.lo, p.hi)
        assert [easier(p, z) for z in scaled] == [ways for _, _, _, ways, *_ in nine]
'''),
    ('''
    parts = J.pooled(batch, [(seed + k, n // 200) for k in range(200)])
    (returned, one, nine), seen = [sum(v) for v in zip(*(got for got, _ in parts))], sum((v for _, v in parts), Counter())
''', '''
    ways = [(z, J.box_of(region), one[3]) for region, run in every for z, one in zip(*of(region, run)[2:])]
    with altered(("축척한 좌표를 넣지 않음", "closer", "min(max(v, -1.0), 1.0) * (0.5", "v * (0.5", "")):
        loose = sum(J.closer(z, *box) != was for z, box, was in ways)
    print(f"덜 어긴 좌표에서도 나오는가 (`closer`) — 같은 수가 나오는 끝까지 찾은 것과 아홉 점 {len(ways):,} 모두에서 같다. 그 셈에서 축척한 좌표를 −1 과 1 사이에 넣는 것을 빼면 답이 달라지는 점 {loose} (0 이면 어느 기록도 알아챌 수 없어 조각으로 세지 않는다)")
    ends = [max(v) for v in zip(*J.pooled(rounding, [(seed + 900 + k, 6_000) for k in range(16)]))]
    print(f"두 점의 어긴 만큼의 차이가 셈의 반올림으로 달라지는 끝 — A0 {ends[0]:.3g} · A1 {ends[1]:.3g} (무작위 96,000 점씩 · 곱과 더하기의 차례 셋) · 모형이 끝자리가 가른다고 보는 폭 {float(J.HAIR):.3g}")
    assert max(ends) < 2.0e-15 < J.HAIR

    parts = J.pooled(batch, [(seed + k, n // 200) for k in range(200)])
    (returned, one, nine, ratio), seen = [sum(v) for v in zip(*(got for got, _ in parts))], sum((v for _, v in parts), Counter())
'''),
    ('''    print(f"   '돌려준 점' 에 걸린 행 {one} · '처음 아홉 점' 에 걸린 묶음 {nine}")
    assert not one and not nine and len(seen) == 8 + len(CUT) and all(v > 0 for v in seen.values())
''', '''    print(f"   '돌려준 점' 이나 나올 수 없는 수에 걸린 행 {one} · '처음 아홉 점' 이나 '넘친 비' 에 걸린 묶음 {nine} · 멈춘 작업의 비가 다른 행의 두 성분과 맞지 않는다고 본 점 {ratio}")
    assert not one and not nine and not ratio and len(seen) == 16 + len(CUT) and all(v > 0 for v in seen.values())
'''),
    ('''        kinds.setdefault(shape(region, run), (region, run))
''', '''        kinds.setdefault(shape(region, run), (region, run))
    few = {shape(*at)[:-1]: at for at in kinds.values()}                  # 뒤의 평가 두 번까지 놓는 것은 어긋남의 차례와 끝자리 좌표만 다른 꼴마다 하나
'''),
    ('''    out, takes, refused, extra = total(both_ways, [(*at, some[k:k + 20], 1) for at in kinds.values() for k in range(0, len(some), 20)] + [(*at, some[k:k + 5], 2) for at in kinds.values() for k in range(0, TWICE, 5)])
    print(f"둘. 시작점 {len(every)} — 꼴 {len(kinds)}, 꼴마다 갈래 {len(some)} (그 가운데 {TWICE} 은 뒤의 평가 두 번까지, 나머지는 한 번까지) — 나올 수 있는 결과 {out:,} · 식이 받는 결과 {takes:,} · 나오는데 거부한 것 {refused} · 받는데 나오지 않는 것 {extra}")
''', '''    out, takes, refused, extra = total(both_ways, [(*at, some[k:k + 20], 1) for at in kinds.values() for k in range(0, len(some), 20)] + [(*at, some[k:k + 5], 2) for at in few.values() for k in range(0, TWICE, 5)])
    print(f"둘. 시작점 {len(every)} — 꼴 {len(kinds)}, 꼴마다 갈래 {len(some)} (뒤의 평가 한 번까지 · 어긋남의 차례와 끝자리 좌표만 다른 꼴 {len(few)} 에서는 갈래 {TWICE} 을 두 번까지도) — 나올 수 있는 결과 {out:,} · 식이 받는 결과 {takes:,} · "
          f"나오는데 거부한 것 {refused} · 받는데 나오지 않는 것 {extra}")
'''),
    ('''    assert not wrong and min(yes, no) > 1000
''', '''    assert not wrong and min(yes, no) > 1000
    yes, no, refused, extra = total(against_one_again, list(kinds.values()))
    print(f"   뒤에서 다시 얻은 점과 그 곁의 점을 아는 값 하나와 견주기 {yes + no:,} — 받는 것 {yes:,} · 거부하는 것 {no:,} · 나오는데 거부한 것 {refused} · 받는데 나오지 않는 것 {extra}")
    assert not refused and not extra and min(yes, no) > 1000

    those = [at for at in every if at[0] != "A2"]
    tight = J.pooled(alone, those)
    with altered(next(p for p in PIECES if p[0] == "처음 드는 값 — 앞의 점들을 안 봄")):
        loose = J.pooled(alone, those)
    more = {(*at, name): sorted((v, lost) for spot, v, lost in b - a if spot == name) for at, a, b in zip(those, tight, loose) for name in {spot for spot, *_ in b - a}}
    lost = sorted({one[1] for v in more.values() for one in v})
    print(f"   처음 드는 값의 식 (정정 기록의 R11) 을 빼고 행을 하나씩 놓아 보면 — 더 받는 꼴 {len(more)} (영역 {' · '.join(sorted({k[0] for k in more}))} 의 시작점 {len({k[:2] for k in more})}) · 돌려받은 값 {' · '.join(sorted({repr(one[0]) for v in more.values() for one in v}))} · "
          f"평가 {J.MAXFEV:,} 번 가운데 유한하지 않은 것 {lost[0]:,} – {lost[-1]:,} 번 · 덜 받는 꼴 {sum(len(a - b) for a, b in zip(tight, loose))}")
    assert more and all(a <= b for a, b in zip(tight, loose))

    jobs = [(seed + 700 + k, 50_000) for k in range(16)]
    low, wide = zip(*J.pooled(enough, jobs))
    with altered(("비가 허락하는 위를 바로 그 값으로", "at_most", *TOP, "")):
        short = sum(v for v, _ in J.pooled(enough, jobs))
    print(f"   멈춘 작업의 비가 허락하는 성분의 위 (`at_most`) — 무작위 {16 * 50_000:,} 쌍에서 참값보다 작은 것 {sum(low)} · 참값보다 큰 만큼은 많아야 {max(wide):.2g} 배 · 반올림의 몫을 빼면 작은 것 {short:,}")
    assert not sum(low) and max(wide) < 1e-15 and short > 1000
'''),
    ('''    n = Counter((right, got) for right, got, *_ in found)
''', '''    n = Counter((right, got) for right, got, *_ in found)
    missed = [name for (name, *_), (*_, other, _) in zip(PIECES, found) if not other]
'''),
    ('''        assert other, name
''', '''    print(f"   알아채지 못한 조각 {len(missed)}")
    assert not missed, missed
'''),
    ('''
FREE, TWICE = 200, 40                                                     # 꼴마다 무작위로 놓는 갈래의 수 · 뒤의 평가를 두 번까지 놓는 갈래의 수
''', '''
TOP = ('math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)', 'ratio * den')
FREE, TWICE = 200, 40                                                     # 꼴마다 무작위로 놓는 갈래의 수 · 뒤의 평가를 두 번까지 놓는 갈래의 수
'''),
]

# ================================================================ 6. 확인의 표
TABLE = [
    ('''거기서 고른 점을 돌려준다 — 그 아홉 점의 값이 무엇이었든 이 행이 나올 수 없는 것만 어긋난 것으로 본다", "",
''', '''거기서 고른 점을 돌려준다 — 그 아홉 점의 값이 무엇이었든 이 행이 나올 수 없는 것만 어긋난 것으로 본다. 제약은 축척한 d_P · d_N 으로만 재고 그 셈은 수의 차례를 지키므로, 뒤에 평가한 점의 두 수가 아홉의 어느 점의 것보다 덜 어긴 쪽이 아니면 그 점보다 덜 어겼을 수 없다. NaN 뿐이던 목록에 처음 드는 값의 점은 그 앞의 모든 점보다 덜 어긴 것이라, 그 값이 돌려준 값보다 나쁘지 않으면 돌려준 점은 그 앞의 모든 점보다도 덜 어겨야 한다", "",
'''),
    ('''"settings:75 :: Options.FILTER_SIZE.value: sys.maxsize", "problem:1130–1148 :: return self._orig_bounds.project(x_full)"),
''', '''"settings:75 :: Options.FILTER_SIZE.value: sys.maxsize", "problem:1130–1148 :: return self._orig_bounds.project(x_full)",
     "problem:742–749 :: self._linear.a_ub @ np.diag(self._scaling_factor)", "problem:809 :: maxcv_val = self.maxcv(x, cub_val, ceq_val)"),
'''),
    ('''행의 칸은 이 함수 하나가 넣는 것이 전부이고 (라벨만 실패한 행에 하나 더), 상태와 시작한 때는 감시가 붙인다", "",
     'mon:199–201 :: "t_start_rel": rel',      "h:815–877 :: row = {k: task[k] for k in _ROW_KEYS}", 'h:791–803 :: out.update(lab)',''', '''행의 칸은 이 함수 하나가 넣는 것이 전부이고 (라벨만 실패한 행에 하나 더), 상태와 시작한 때는 감시가 붙인다. 재평가가 실패한 행에서는 라벨을 세지 않는다", "",
     'mon:199–201 :: "t_start_rel": rel',      "h:815–877 :: row = {k: task[k] for k in _ROW_KEYS}", "h:795 :: if rerr is None and resid is not None:", 'h:791–803 :: out.update(lab)','''),
    ('''점은 0 이 아닌 수를 더해 상자로 되돌린 것이라 상자 안에 있고 −0.0 이 없다. 처음 아홉 점''', '''점은 [−1, 1] 에 넣은 축척한 좌표에 0 이 아닌 수를 더해 상자로 되돌린 것이라, 좌표마다 그것을 내는 축척한 좌표가 있고 상자 안이며 −0.0 이 없다. 처음 아홉 점'''),
    ('''"h:877 :: cpu=time.process_time() - c0", "problem:1130–1148 :: return self._orig_bounds.project(x_full)",
     "models:655–677''', '''"h:877 :: cpu=time.process_time() - c0", "problem:1130–1148 :: return self._orig_bounds.project(x_full)",
     "problem:1292–1296 :: self.bounds.project(x_filter[i, :])", "main:1446 :: x, fun, maxcv = pb.best_eval(penalty)", "main:1471 :: result.x = pb.build_x(x)",
     "models:655–677'''),
    ('''그 아홉 점의 값이 무엇이었든 이 행들이 함께 나올 수 없는 것만 어긋난 것으로 본다. 오류로 끝난 행은 마친 점까지만 말한다", "나",
     "models:655–677''', '''그 아홉 점의 값이 무엇이었든 이 행들이 함께 나올 수 없는 것만 어긋난 것으로 본다. 오류로 끝난 행은 마친 점까지만 말한다 — 아홉을 마치기 앞에 돌아온 부분 기록도 그렇고 (하나만 마친 것은 보지 않는다. 반복을 시작하기 앞에 돌아올 때는 벌점이 0 이라, 간격을 어긴 점끼리는 더 어겼어도 값이 작은 쪽이 돌아온다), util 안에서 멈춘 평가는 마치지 못한 것이다. 뒤에 평가한 점이 덜 어겼는지와 목록에 처음 드는 값은 6 의 '돌려준 점' 과 같다 (두 성분이 유한한데 비가 넘친 것은 아래의 보류로 뺀다). 그 점의 값을 같은 자료 행의 다른 칸이 말하면 그 값으로 놓는다 — 돌려받은 뒤에 멈춘 작업의 부분 기록이 적은 것도 그런 칸이고, 비만 알면 비가 유한할 때 두 성분도 유한하고 저마다 비에 분모를 곱한 것보다 크지 않다 (나눗셈과 곱셈의 반올림만큼 넉넉히 본다)", "나",
     "problem:742–749 :: self._linear.a_ub @ np.diag(self._scaling_factor)", "problem:809 :: maxcv_val = self.maxcv(x, cub_val, ceq_val)", 'h:854–855 :: fun=float(res.fun)', "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))", "main:565–576 :: except np.linalg.LinAlgError:", "problem:1250–1252 :: fun_filter[finite_idx] + penalty * maxcv_filter[finite_idx]", "models:655–677'''),
    ('''"main:1441–1470 :: result.success = success", 'h:868–872 ::''', '''"main:1441–1470 :: result.success = success", "main:1447–1449 :: success = success and maxcv <= options[Options.FEASIBILITY_TOL]", 'h:868–872 ::'''),
    ('''    (S, 6, "row_result", ("끝자리 좌표의 재평가 오류",), None,''', '''    (S, 6, "row_result", ("값이 없던 행",), None, "", "problem:901–905 :: fun_val = max(min(fun_val, BARRIER), -BARRIER)", "framework:1061–1062 :: self.radius *= self._constants[Constants.DECREASE_RADIUS_FACTOR]",
     "main:785–799 :: ill_conditioned", "models:568–571 :: ill_conditioned = ~np.all(large_eig_values, 0)", "main:1447 :: success = success and np.isfinite(fun) and np.isfinite(maxcv)", 'c5:187–194 :: return "unclassified"', 'h:868–872 :: if row["termination"] == "unclassified":'),
    (S, 6, "row_result", ("끝자리 좌표의 재평가 오류",), None,'''),
    ('''    (S, 6, "row_type", ("프로세서 시간",), None,''', '''    (S, 6, "row_type", ("제곱근의 크기",), None, "", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:590 :: val = float(np.sqrt(np.mean((v_sim - v_exp) ** 2)))"),
    (S, 6, "row_type", ("프로세서 시간",), None,'''),
    ('''    (S, 7, "twin_rows", ("불리지 않음",), None,''', '''    (S, 7, "twin_rows", ("넘친 비",), None, "", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))"),
    (S, 7, "twin_rows", ("불리지 않음",), None,'''),
    ('''    (S, 7, "twin_rows", ("다른 시작점의 같은 점",), None,''', '''    (S, 7, "twin_rows", ("오류가 난 점의 값",), "평가가 보는 것은 점과 자료 행뿐이고 J_V · J_D · ρ 가 같은 계산을 부르므로, 거기서 오류가 난 점은 같은 자료 행의 어느 행에도 값을 주지 못한다 — 끝까지 간 행에도, 돌려받은 뒤에 멈춘 작업의 부분 기록에도 (끝자리가 갈리는 좌표에 놓인 점이면 최적화기가 적은 값은 바로 그 점의 것인지 모르므로 보지 않는다 — 평가가 아홉을 넘지 않았으면 안다). 다시 계산하다 오류가 난 점도 그렇고, 거기서는 처음 아홉에서 그 점을 오류 없이 지나간 행도 있을 수 없다. 처음 아홉 점은 차례가 정해져 있어 몇째 평가에서 났는지가 그 점을 말한다 (둘째 평가의 것은 아래의 보류로 뺀다)", "나",
     "h:712–724 :: jv, jd = jv_jd(util, x, model, hc)", "h:468–471 :: return float(np.sqrt(f[1])), float(np.sqrt(f[3]))", "h:780–791 :: rerr = info", "models:655–677 :: x_eval = self.interpolation.point(k)"),
    (S, 7, "twin_rows", ("둘째 평가의 오류가 난 점의 값",), None, "", "main:565–576 :: except np.linalg.LinAlgError:", "problem:1213–1215 :: self(self.x0)"),
    (S, 7, "twin_rows", ("다른 시작점의 같은 점",), None,'''),
    ('''재평가가 실패했으면 같은 목적함수의 같은 점에서도 실패한다", "나",
     "h:717 :: jv, jd = jv_jd(util, x, model, hc)", ''', '''재평가가 실패했으면 같은 목적함수의 같은 점에서도 실패한다. 돌려받은 뒤에 멈춘 작업의 부분 기록은 최적화기가 적은 값을 남긴다 — 끝자리가 갈리는 좌표에 놓인 점이 아니면 (평가가 아홉을 넘지 않았으면 거기서도) 바로 그 점의 값이고, ρ 면 두 성분을 저마다의 분모로 나눈 것 가운데 큰 쪽이다 (하나라도 유한하지 않으면 NaN). 재평가의 칸까지 적은 뒤에 멈췄으면 다시 계산한 값과 두 성분도 남고, 그것은 늘 바로 그 점의 것이다", "나",
     'h:737–748 :: part = dict(acc.get("row") or {})', 'h:854–855 :: fun=float(res.fun)', "h:780–791 :: value, comp = _evaluate(task, ctx, np.asarray(x, dtype=float)", "h:875–877 :: row.update(_assess(task, ctx, x, prob, acc))", "h:474–480 :: return max(float(jv) / float(jhat_v), float(jd) / float(jhat_d))", "h:717 :: jv, jd = jv_jd(util, x, model, hc)", '''),
    ('''    (S, 9, "post_items", REST, "사후 검사의 항목과 값은 같은 줄의 칸 · 행 · 다시 잰 용량에서 차례로 만든다", "", ''', '''    (S, 9, "post_items", ("세지 않은 용량 표본",), None, "", "run:172–179 :: except Exception:", "run:954–970 :: _finite(d[0]) and _finite(d[1])", 'run:1244–1246 :: if c1["by_reason"] or c1["samples_over"]:'),
    (S, 9, "post_items", REST, "사후 검사의 항목과 값은 같은 줄의 칸 · 행 · 다시 잰 용량에서 차례로 만든다 (세지 못한 디스크 표본은 위의 보류로 뺀다)", "", '''),
    ('''for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE) if c[0] == name))
''', '''for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE, *J.FIXED_REFUSE) if c[0] == name))
'''),
    ('''for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE)]
''', '''for c in (*J.PARTIAL_REFUSE, *J.V6_REFUSE, *J.FIXED_REFUSE)]
'''),
    ('''usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v6_20261228/checks_table_v6.py''', '''usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/checks_table_v6.py'''),
]

# ================================================================ 7. 칸 표 · 사본 표 · 사실 표 · 실제 기록의 재계산
FIELDS = [
    ("""         "stopped_after_an_early_failure_was_recorded", "rows_without_labels")      # 이 묶음과 아래의 둘이 정상 기록 모두의 칸을 덮는다
""", """         "stopped_after_an_early_failure_was_recorded", "rows_without_labels", "stopped_after_the_value_was_recalculated")      # 이 묶음과 아래의 둘이 정상 기록 모두의 칸을 덮는다
"""),
    ("""끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다. 여기서는 세 곳을 함께 바꿨다",
       [CUT + r"(n_eval|n_nonfinite|t_start|warnings\\[\\]|warnings_n_total|x\\[\\]|fun|nit|error\\.(type|message|traceback\\[\\]))"])
""", """끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다. 재평가와 라벨의 칸은 값 · 두 성분과 오류가 났다는 것만 같은 점의 다른 행과 견주고, 나머지는 보지 않는다. 여기서는 세 곳을 함께 바꿨다",
       [CUT + r"(n_eval|n_nonfinite|t_start|warnings\\[\\]|warnings_n_total|x\\[\\]|fun|nit|error\\.(type|message|traceback\\[\\]))",
        CUT + r"(components\\.J_[VD]|reeval_error\\.(kind|message|origin|stage|traceback(\\[\\])?|type)|residuals\\.(box|box_by_coord(\\[\\])?|g)|active\\.(bounds(\\[\\]\\[\\])?|g))"])
"""),
    ('''    ("start_match", 7, "partial_eval_count"): "앞의 partial_eval_bound 가 정수가 아니거나 음수인 평가 수를 먼저 막는다 — 완료 행과 같은 함수를 쓰므로 남는다",
''', ""),
    ('''    ("start_match", 7, "partial_eval_count", ""): (CLASSES, "앞의 partial_eval_bound 가 그런 평가 수를 먼저 막는다 (위의 목록에도 있다)"),
''', ""),
    ('''    ("start_match", 9, "stop_text", "수 대신 적힌 이름"): (("중지 없이 끝난 wave",),''', '''    ("start_match", 9, "post_items", "세지 않은 용량 표본"): (("중지 없이 끝난 wave",), "한도를 넘은 디스크 표본이 있는 wave 는 늘 멈춘다 — 중지 없이 끝난 wave 에 그런 표본이 적혀 있으면 바로 뒤의 stop_text ('감시') 가 거부한다"),
    ("start_match", 9, "stop_text", "수 대신 적힌 이름"): (("중지 없이 끝난 wave",),'''),
    ("""    for job, some in zip(jobs, failed):
        for p in some & pairs:
""", """    for job, some in sorted(zip(jobs, failed), key=lambda v: len(v[1])):      # 어긋난 확인이 적은 기록부터 — 다른 확인도 함께 걸린 기록은 그 하나를 빼도 답이 그대로다
        for p in some & pairs:
"""),
]
COPIES = [
    ("""         for k in ("n_nonfinite", "nit")}                              # {자리의 이름들: 까닭} — 값은 같지만 다른 사실인 것
""", """         for k in ("n_nonfinite", "nit")} | {                          # {자리의 이름들: 까닭} — 값은 같지만 다른 사실인 것
         tuple(f"{f}.error.{k}" for f in ("ROWS_A.rows[]", "STORE_A.phase_a.<unit>[]")): "완료 행이 최적화 중에 만난 오류다. 그대로 둔 셋은 멈춘 작업이 다른 점을 다시 계산하다 만난 오류이고, 글이 같을 뿐이다"
         for k in ("message", "traceback[]", "type")}
"""),
    ("""structural_partial\\.(warnings|n_|nit$|fun|x\\[\\]|stop_error)")),
""", """structural_partial\\.(warnings|n_(?!out_)|nit$|fun|x\\[\\]|stop_error|reeval_error\\.(type|message|traceback))")),
    ("멈춘 작업이 돌려받은 점에 대해 적은 것", "실행기가 그 점에서 셈해 적은 칸 — 증인 · 외삽 라벨 · 오류의 단계 — 이다. 부분 기록에서는 세 사본이 같은지만 본다 (한계로 적었다)", (r"^ROWS_A\\.rows\\[\\]\\.structural_partial\\.(witness|n_out_[NP]E|reeval_error\\.stage)$",)),
"""),
]
REPLAY = [
    ('''import json
import re
''', '''import json
import marshal
import re
'''),
    ('''(봐주는 것 {float(2 * J.KEPT):g})''', '''(봐주는 것 {float(J.KEPT):g} 과 실수의 끝자리 {float(J.HAIR):.2g})'''),
    ('''and not outside and max(over) <= 2 * J.KEPT
''', '''and not outside and max(over) <= J.KEPT + J.HAIR
    unmade = sum(not J.ways_to(v, a, b) for _, r in back for v, a, b in zip(r["x"], *J.box_of(r["region"])))
    unrooted = sum(not J.rooted(v) for _, r in back for v in ((r["components"] or {}).values() if r["objective"] == "rho" else (r["fun"], r["value"])))
    print(f"정정 기록의 확인 — 돌려준 좌표 {4 * len(back):,} 가운데 어느 축척한 좌표에서도 나오지 않는 것 {unmade} · J_V · J_D · J_Vs 의 값 가운데 배정도 실수의 제곱근이 아닌 것 {unrooted} · 값이 하나도 없던 행 {sum(J.never_a_value(r) for _, r in back)}")
    assert not unmade and not unrooted and not any(J.never_a_value(r) for _, r in back)
'''),
    ('''"처음 아홉 점": True, "불리지 않음": True, "같은 점의 값": True, ''', '''"처음 아홉 점": True, "넘친 비": True, "불리지 않음": True, "같은 점의 값": True, "오류가 난 점의 값": True, "둘째 평가의 오류가 난 점의 값": True, '''),
    ('''    nine = [(r, J.first_nine(r["x0"], *boxes[r["region"]])) for _, r in back]
''', '''    fell, went = {}, set()                                              # 오류가 난 (자료 행, 점) → 그것을 만난 (상자, run, 몇째 평가) · 처음 아홉에서 마쳤거나 값과 함께 돌려받은 (자료 행, 점)
    for u, r in rows:
        (_, region, row), n, at = u.split("|"), r["n_eval"], [key for _, key, *_ in J.first_nine(r["x0"], *boxes[r["region"]])]
        inner = r["error"] is not None and J.called_by(r["error"])
        if inner and n <= J.POINTS:
            fell.setdefault((row, at[n - 1]), set()).add((J.BOX_OF[region], r["run_id"], n))
        went.update((row, key) for key in at[:n - inner] + ([] if r["x"] is None else [marshal.dumps(r["x"], 2)]))
    print(f"처음 아홉 평가에서 util 이 오류를 낸 (자료 행, 점) {len(fell)} — 둘 이상의 시작점이 만난 것 {sum(len({v[:2] for v in who}) > 1 for who in fell.values())} · 몇째 평가인지가 서로 다른 것 {sum(len({v[2] for v in who}) > 1 for who in fell.values())} · "
          f"같은 자료 행의 어느 행이든 그 점을 마쳤거나 값과 함께 돌려받은 것 {len(fell.keys() & went)}")
    assert len(fell) > 100 and not fell.keys() & went
    nine = [(r, J.first_nine(r["x0"], *boxes[r["region"]])) for _, r in back]
'''),
    ('''    for run, f, title in ((next(n for n, v in base.items() if v[0] and not all(v)), lambda r: (J.over_the_gap(r), r.update(n_nonfinite=J.POINTS)), "시작점만 어긴 run {} 을 그렇게 적고 유한하지 않은 값이 아홉이었다고 적으면"),
                          (next(n for n, v in base.items() if n and not v[0]), J.no_value, "지킨 시작점의 run {} 을 첫 평가부터 끝까지 NaN 이었다고 적으면")):
''', '''    inside = next(n for n, v in base.items() if n and not v[0])
    for run, f, alone, title in ((next(n for n, v in base.items() if v[0] and not all(v)), lambda r: (J.over_the_gap(r), r.update(n_nonfinite=J.POINTS)), "받음", "시작점만 어긴 run {} 을 그렇게 적고 유한하지 않은 값이 아홉이었다고 적으면"),
                                 (inside, J.no_value, "받음", "지킨 시작점의 run {} 에서 그 점은 NaN 이었고 값은 다른 점에만 있었다고 적으면"),
                                 (inside, J.never(), "보류", "지킨 시작점의 run {} 을 첫 평가부터 끝까지 NaN 이었다고 적으면")):
'''),
    ('''        assert not whole["start_match"][0] and all(v[0] for v in short.values())
''', '''        assert whole["start_match"][5] == "거부" and short["options_binding"][0] and (short["start_match"][0] if alone == "받음" else short["start_match"][5] == alone and [h[2] for h in short["start_match"][6]] == ["값이 없던 행"])
'''),
]
FACTS = [
    ('''          "unit 이 다 끝났는가 (마지막 작업 하나)": (set(), {IN_A_STOP})}      # 멈춘 바로 뒤에 다 끝난 unit 도 멈춘 wave 의 것이다
''', '''          "unit 이 다 끝났는가 (마지막 작업 하나)": (set(), {IN_A_STOP}),      # 멈춘 바로 뒤에 다 끝난 unit 도 멈춘 wave 의 것이다
          "완료 행의 값이 유한한가": (set(), {("start_match", 6, "row_result", "값이 없던 행")})}      # 유한하지 않은 쪽은 값을 한 번도 얻지 못한 행이다 — 한 번이라도 얻었으면 유한하지 않던 평가의 수가 이 사실을 말하지 못한다
'''),
    ('''J.at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])))), lambda: J.folder(tweak=one(141, J.no_value)))
''', '''J.at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])))), lambda: J.folder(tweak=one(141, lambda r: J.no_value(r, n=J.MAXFEV))))
'''),
]

# ================================================================ 8. 넣기
HERE = Path(__file__).resolve().parent
SENT = HERE.parent / "reil_opts2_impl_request_v6_20261228"
FILES = {"judge_model_v6.py": [e for edits in STEPS.values() for e in edits], "filter_v6.py": FILTER, "checks_table_v6.py": TABLE, "field_table_v6.py": FIELDS, "copies_v6.py": COPIES, "facts_v6.py": FACTS, "replay_v6.py": REPLAY, "random_runs_v6.py": []}
SAME = ("loop_v6.py", "cases_v6.py", "cost_v6.py")      # 바이트까지 옛 폴더의 것과 같은 도구
PINNED = {"judge_model_v6.py": "9fd5b319ac1e92ef3ebee2605cb2a10f9352a80dfff41349ad17354e414c51e9", "checks_table_v6.py": "7f8dbff4f1a76e88dbc4641b8fa051df565b01ec964a6a6bafc06b7ac1e6096a",
          "field_table_v6.py": "fa97c1066d9fdc32f688675fcae418cd72c23c7ec575dfc1314582605203d8a8", "copies_v6.py": "eb90f1f3eb2d706ebe6e083f55eafc61775c1d0b727699be8931294f0b107207",
          "facts_v6.py": "7295e4aef02f7da848567f266047608c23b41f7a0ae74db624f0de5bda20c4c7"}      # 요청서 v6 §2 가 고정한 바이트


def made(name, upto=None):
    """그 도구의 글 — upto 를 주면 판정 모형의 그 단계까지만."""
    raw = (SENT / name).read_bytes()
    assert name not in PINNED or hashlib.sha256(raw).hexdigest() == PINNED[name], name
    text = raw.decode("utf-8")
    for step, edits in STEPS.items() if name == "judge_model_v6.py" else (("", FILES[name]),):
        for old, new in edits:
            assert text.count(old) == 1, (name, step, text.count(old), old[:120])
            text = text.replace(old, new)
        if step and step == upto:
            break
    return text.replace(f"evidence/{SENT.name}/", f"evidence/{HERE.name}/")


def main():
    for name in FILES:
        text = made(name)
        assert text.encode("utf-8") == (HERE / name).read_bytes(), name
        print(f"{name}: 바꾸기 {len(FILES[name])} — 옛 파일 {hashlib.sha256((SENT / name).read_bytes()).hexdigest()[:8]}… 에서 이 폴더의 파일 {hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]}… 이 된다")
    for name in SAME:
        assert (SENT / name).read_bytes() == (HERE / name).read_bytes(), name
    print(f"옛 폴더의 것과 바이트까지 같은 도구 {len(SAME)}: {' · '.join(SAME)}")


if __name__ == "__main__":
    main()
