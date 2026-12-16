"""Where the main run starts, and how its cycles are numbered (ADR 0049)."""

from __future__ import annotations

import dataclasses

import pytest

from wrdkit import read_wrd_bytes
from wrdkit.cycles import summarize_cycles
from wrdkit.health import build_report, resolve_reference_cycle
from wrdkit.phases import (
    DEFAULT_REFERENCE_CYCLE,
    MAX_FORMATION_CYCLES,
    CycleFacts,
    facts_from_summaries,
    plan_phases,
)

from synthetic import Sample, build_wrd, make_cycles

MA = 1e-3


def _cycles(*specs) -> list[CycleFacts]:
    """``"r"`` is a rest-only cycle; a number is a cycle charged at that many mA."""
    out = []
    for number, spec in enumerate(specs, start=1):
        if spec == "r":
            out.append(CycleFacts(number, False, False, None))
        else:
            out.append(CycleFacts(number, True, True, spec * MA))
    return out


def _from(first: int, count: int) -> list[CycleFacts]:
    return [CycleFacts(n, True, True, 0.5 * MA) for n in range(first, first + count)]


# --- the convention and the rest that is not formation ---------------------

def test_two_formation_cycles_put_main_one_on_cycle_three():
    plan = plan_phases(_cycles(*[0.5] * 8), formation="yes")
    assert (plan.main_start, plan.reason) == (DEFAULT_REFERENCE_CYCLE, "default")
    assert plan.formation == (1, 2)
    assert plan.rest == ()


def test_a_cycle_that_only_rests_is_not_counted_as_formation():
    """랩 제안 (2026-12-16): 1번이 휴지뿐이면 메인 첫 방전은 4번이다."""
    plan = plan_phases(_cycles("r", *[0.5] * 8), formation="yes")
    assert plan.main_start == 4
    assert plan.rest == (1,)
    assert plan.formation == (2, 3)


def test_a_rest_between_formation_cycles_is_stepped_over_too():
    plan = plan_phases(_cycles(0.5, "r", 0.5, 0.5, 0.5), formation="unclear")
    assert plan.main_start == 4
    assert plan.formation == (1, 3)
    assert plan.rest == (2,)


def test_a_running_cell_still_resting_counts_forward():
    """1번 휴지만 기록된 구동 중인 셀 -- 다음 사이클들이 충방전이라고 보고 센다."""
    assert plan_phases(_cycles("r"), formation="yes").main_start == 4
    assert plan_phases(_cycles("r", 0.5), formation="yes").main_start == 4
    assert plan_phases(_cycles(0.5), formation="yes").main_start == 3


# --- formationless schedules (ADR 0018) -------------------------------------

def test_no_formation_starts_main_at_the_first_cycle_with_a_branch():
    assert plan_phases(_cycles(*[0.5] * 5), formation="no").main_start == 1
    plan = plan_phases(_cycles("r", *[0.5] * 5), formation="no")
    assert (plan.main_start, plan.reason) == (2, "formationless")
    assert plan.rest == (1,)
    assert plan.formation == ()


# --- what the instrument recorded: the currents -----------------------------

def test_one_formation_cycle_at_a_lower_current_moves_main_to_two():
    plan = plan_phases(_cycles(0.1, *[0.5] * 6), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (2, "currents")
    assert plan.formation == (1,)


def test_three_formation_cycles_move_main_to_four():
    plan = plan_phases(_cycles(0.1, 0.1, 0.1, *[0.5] * 6), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (4, "currents")


def test_rest_first_and_currents_agree():
    plan = plan_phases(_cycles("r", 0.1, 0.1, *[0.5] * 6), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert plan.main_start == 4
    assert plan.rest == (1,)
    assert plan.formation == (2, 3)


def test_a_current_a_few_percent_off_the_set_value_is_still_the_loop():
    plan = plan_phases(_cycles(0.1, 0.1, 0.52, 0.49, 0.5), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert plan.main_start == 3


@pytest.mark.parametrize("formation_ma, cycling_ma", [(0.5, 0.5), (0.45, 0.5), (None, 0.5),
                                                      (0.1, None)])
def test_currents_that_cannot_tell_the_phases_apart_leave_the_convention(formation_ma,
                                                                        cycling_ma):
    plan = plan_phases(
        _cycles(0.1, *[0.5] * 6), formation="yes",
        formation_current_a=formation_ma * MA if formation_ma else None,
        cycling_current_a=cycling_ma * MA if cycling_ma else None)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_the_schedule_must_say_there_is_formation_before_currents_are_read():
    plan = plan_phases(_cycles(0.1, *[0.5] * 6), formation="unclear",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_record_that_opens_at_the_loop_current_is_not_believed():
    """스케줄은 화성이 있다는데 기록은 루프 전류로 시작한다 -- 엇갈리면 관례."""
    plan = plan_phases(_cycles(*[0.5] * 6), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_record_at_neither_current_is_not_read_as_still_forming():
    """스케줄은 0.25·1.23 mA 인데 기록은 1.0 mA -- 둘이 엇갈린다.

    "아직 화성 중" 으로 읽으면 메인 1번이 기록 끝 너머로 밀려 셀 전체의
    유지율이 사라진다.  모르면 관례로 간다.
    """
    plan = plan_phases(_cycles(1.0, 1.0, 1.0, 1.0), formation="yes",
                       formation_current_a=0.25 * MA, cycling_current_a=1.23 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_formation_that_steps_up_through_slower_rates_is_still_formation():
    """스케줄의 루프 앞 전류는 그중 가장 센 것이다 -- 그보다 느린 사이클도 화성."""
    plan = plan_phases(_cycles(0.05, 0.1, 0.1, *[0.5] * 4), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (4, "currents")
    assert plan.formation == (1, 2, 3)


def test_a_pre_loop_faster_than_the_loop_is_not_read_as_formation():
    """루프 앞에 루프보다 센 충전이 있으면 화성만 있는 것이 아니다 (율속 시험 등)."""
    plan = plan_phases(_cycles(0.1, 1.0, 0.5, *[0.5] * 4), formation="yes",
                       formation_current_a=1.0 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_missing_current_on_an_early_cycle_leaves_the_convention():
    facts = _cycles(0.1, *[0.5] * 6)
    facts[0] = dataclasses.replace(facts[0], charge_current_a=None)
    plan = plan_phases(facts, formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_loop_current_no_cycle_reaches_is_not_a_long_formation():
    plan = plan_phases(_cycles(*[0.1] * (MAX_FORMATION_CYCLES + 3)), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (3, "default")


def test_a_cell_still_forming_past_two_cycles_does_not_anchor_inside_formation():
    plan = plan_phases(_cycles(0.1, 0.1, 0.1), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA)
    assert (plan.main_start, plan.reason) == (4, "currents")
    # 두 사이클까지는 관례와 같다.
    assert plan_phases(_cycles(0.1, 0.1), formation="yes", formation_current_a=0.1 * MA,
                       cycling_current_a=0.5 * MA).main_start == 3


# --- a person, and a record that starts later -------------------------------

def test_what_a_person_typed_wins_over_everything():
    plan = plan_phases(_cycles("r", 0.1, 0.1, *[0.5] * 6), formation="yes",
                       formation_current_a=0.1 * MA, cycling_current_a=0.5 * MA,
                       stored=6, by_user=True)
    assert (plan.main_start, plan.reason) == (6, "user")
    assert plan.formation == (2, 3, 4, 5)
    assert plan.rest == (1,)


def test_an_old_row_holding_something_other_than_three_was_typed():
    assert plan_phases(_cycles(*[0.5] * 6), stored=5).reason == "user"
    assert plan_phases(_cycles("r", *[0.5] * 6), stored=3).main_start == 4


def test_a_continuation_file_alone_keeps_the_old_rule():
    """201번부터 시작하는 파일만 있으면 앞을 셀 수 없다 -- 3 (또는 1) 그대로."""
    plan = plan_phases(_from(201, 5), formation="yes")
    assert (plan.main_start, plan.reason) == (3, "default")
    assert plan.main_number(201) == 199
    assert plan_phases(_from(201, 5), formation="no").main_start == 1
    assert plan_phases([], formation="unclear").main_start == 3


def test_the_old_resolver_answers_what_it_always_did():
    """사이클을 안 보여 준 판정은 ADR 0018 의 표 그대로다."""
    assert resolve_reference_cycle(3, formation="yes") == (3, "default")
    assert resolve_reference_cycle(3, formation="no") == (1, "formationless")
    assert resolve_reference_cycle(5, formation="no") == (5, "user")
    assert resolve_reference_cycle(7, formation="yes", by_user=True) == (7, "user")
    assert resolve_reference_cycle(None, formation="unclear") == (3, "default")


# --- numbering --------------------------------------------------------------

def test_numbers_read_f1_f2_then_one_two_three():
    plan = plan_phases(_cycles("r", *[0.5] * 6), formation="yes")
    assert [plan.phase(n) for n in range(1, 6)] == [
        "rest", "formation", "formation", "main", "main"]
    assert [plan.formation_number(n) for n in (2, 3)] == [1, 2]
    assert [plan.main_number(n) for n in (3, 4, 5)] == [None, 1, 2]
    # 그래프: 화성은 0 이하에 놓인다.
    assert [plan.axis(n) for n in (2, 3, 4, 5)] == [-1, 0, 1, 2]


def test_a_formation_cycle_the_plan_was_not_shown_has_no_number():
    plan = plan_phases(_cycles(*[0.5] * 4), stored=30, by_user=True)
    assert plan.phase(20) == "formation"
    assert plan.formation_number(20) is None
    assert plan.formation_number(4) == 4


# --- the whole path, from bytes ---------------------------------------------

def _opening_rest(samples: list[Sample], points: int = 6) -> list[Sample]:
    """Put a rest-only cycle in front: the shape of a plan that logs its OCV rest
    as cycle 1 (랩 제안, 2026-12-16)."""
    step_ticks = samples[1].date_ticks - samples[0].date_ticks
    rest = []
    for point in range(points):
        rest.append(dataclasses.replace(
            samples[0], date_ticks=samples[0].date_ticks + point * step_ticks,
            test_ticks=point * step_ticks, step_ticks=point * step_ticks,
            cycle_ticks=point * step_ticks, step_index=1, total_step=1,
            cycle_index=0, cell_status=1, voltage=2.9, current=0.0,
            charge_q=0.0, discharge_q=0.0, charge_e=0.0, discharge_e=0.0))
    shift = points * step_ticks
    moved = [dataclasses.replace(
        s, date_ticks=s.date_ticks + shift, test_ticks=s.test_ticks + shift,
        total_step=s.total_step + 1, cycle_index=s.cycle_index + 1,
        step_index=s.step_index + 1) for s in samples]
    return rest + moved


def test_a_file_whose_first_cycle_only_rests_anchors_at_four():
    wrd = read_wrd_bytes(build_wrd(_opening_rest(make_cycles(n_cycles=8))))
    summaries = summarize_cycles(wrd)
    facts = facts_from_summaries(summaries)
    assert [f.has_branch for f in facts[:3]] == [False, True, True]

    plan = plan_phases(facts, formation="unclear")
    assert plan.main_start == 4

    report = build_report(summaries, reference_cycle=plan.main_start)
    assert report.reference_available is True
    assert report.reference.cycle == 4
    # 휴지만 있는 1번은 사이클 용량이 없는 사이클이다 -- 그래서 화성으로도 안 센다.
    assert summaries[0].complete is False
