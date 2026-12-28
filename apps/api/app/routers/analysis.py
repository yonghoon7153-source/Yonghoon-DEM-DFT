"""Cycle tables, profiles, cell reports and comparisons.

Every capacity leaves this module tagged with the basis it is in, and every
request may override the sample's mass/area for a what-if without saving.
"""

from __future__ import annotations

import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from wrdkit import Basis, ResolvedCell, basis_label, c_rate
from wrdkit.deltas import previous_cycle_deltas
from wrdkit.ica import (
    DEFAULT_POLY_ORDER,
    DEFAULT_SMOOTHER,
    DEFAULT_SMOOTHING,
    DEFAULT_VOLTAGE_STEP,
    SMOOTHERS,
)
from wrdkit.phases import PhasePlan

from ..db import get_session
from ..deps import (
    get_run,
    get_sample,
    group_scope,
    order_by_date_anchor,
    resolved_cell_out,
    validate_basis,
)
from ..models import CycleRecord, ExperimentGroup, Run, Sample
from ..schemas import (
    CycleOut,
    CycleTableOut,
    DqdvOut,
    DqdvSeriesOut,
    DvdqOut,
    DvdqSeriesOut,
    PartialCycleOut,
    ProfileOut,
    ProfileSeriesOut,
    ReportOut,
)
from ..services import (
    build_cell_report,
    cycle_label,
    cycle_records,
    dqdv_series,
    dvdq_series,
    effective_basis,
    knee_payload,
    leading_records,
    normalized,
    phases_out,
    profile_series,
    resolve_cell,
    sample_cycle_records,
    sample_phase_plan,
    with_cycle_records,
)
from ..settings import settings
from ..together import Together


def _validate_smoother(smoother: str) -> None:
    """Refuse an unknown filter by name instead of falling back silently.

    Falling back would put "savgol" on the screen and a moving average in the
    numbers, and the two differ enough at order 2 to change what a reader
    concludes about a peak (ADR 0015).
    """
    if smoother not in SMOOTHERS:
        raise HTTPException(
            422, f"unknown smoother {smoother!r}; expected one of "
                 f"{', '.join(SMOOTHERS)}")


#: How many cells one comparison may hold.  Both compare endpoints share it:
#: /compare/cycles used to 422 past thirty while /compare/profiles silently
#: dropped everything after the thirtieth, so selecting thirty-one cells gave
#: an error on one tab and a quietly incomplete plot on the other.
_COMPARE_LIMIT = 30

#: 한 비교에 담을 수 있는 **곡선** 수 (셀 × 사이클 × 브랜치).
#:
#: 셀 수와 따로 세는 이유는 곱이기 때문이다: 셀 여섯에 사이클 열이면 브랜치
#: 하나라도 예순 줄이고, 범례가 그림보다 커진다.  잘라서 그리지 않고 **거절
#: 하고 몇 개인지 말한다** -- 조용히 앞의 몇 개만 그리면 그 그림은 "이게
#: 전부" 로 읽힌다.
_COMPARE_CURVE_LIMIT = 60


#: `cycles=all` 이 한 번에 겹칠 사이클 수의 위쪽.  곡선 수 한도와 별개로 두는
#: 이유는 읽는 쪽 한계이기 때문이다 -- 열두 곡선을 넘으면 색이 돌기 시작하고,
#: 프로파일처럼 서로 가까운 곡선은 그 지점에서 이미 구분되지 않는다.
_ALL_CYCLE_CAP = 12


def _even_pick(values: list[int], count: int) -> list[int]:
    """`values` 에서 `count` 개를 **고르게**.  양 끝은 반드시 들어간다.

    앞의 몇 개를 자르는 것과 다르다.  "전체" 를 누른 사람이 보려는 것은 전
    구간의 모습이지 앞부분이 아니고, 첫 사이클과 마지막 사이클이 곧 비교의
    두 끝이라 둘 중 하나라도 빠지면 그림이 답을 못 준다.
    """
    if count >= len(values):
        return values
    if count <= 1:
        return values[-1:]
    span = len(values) - 1
    picked = {values[round(i * span / (count - 1))] for i in range(count)}
    return sorted(picked)


def _compare_cycles(session, ids: list[int], spec: str | None,
                    fallback: int | None,
                    branches: int) -> tuple[list[int], str]:
    """비교 화면이 그릴 사이클 번호들, 그리고 전부가 아니면 그 이유 한 줄.

    `"3,4"` · `"1-5"` · `"3, 7-9"` 를 받는다 -- 사람이 실제로 그렇게 적고,
    열 개를 겹쳐 보려고 쉼표로 열 번 쓰지는 않기 때문이다.  문법은 내보내기
    쪽과 같은 `_parse_cycles` 를 쓴다: 한 화면에서 되는 표기가 다른 화면에서
    안 되면 그것이 곧 버그로 보고된다.

    **적어 낸 것과 `"all"` 을 다르게 다룬다.**  번호나 범위를 적었으면 그것이
    요청이므로 다 그리거나 거절한다 (`_check_curve_count`).  `"all"` 은 번호가
    아니라 "전 구간을 보여 달라" 이므로, 많으면 고르게 뽑고 무엇을 뽑았는지
    함께 낸다.  950 사이클짜리를 950줄로 그리면 범례가 그림보다 크다.

    `"all"` 의 후보는 **고른 셀들이 실제로 가진** 완료 사이클이다.  1..N 을
    지어내지 않는다 -- 없는 사이클을 세면 뽑는 간격이 실제와 어긋난다.
    """
    if spec is None or not spec.strip():
        if fallback is None:
            raise HTTPException(
                422, "그릴 사이클을 정해 주세요 -- cycle=3 또는 cycles=3,4")
        return [fallback], ""

    wanted = _parse_cycles(spec)
    if wanted is not None:                              # 사람이 적어 낸 것
        if any(number < 1 for number in wanted):
            raise HTTPException(422, "사이클 번호는 1 부터입니다")
        ordered = sorted(wanted)
        _check_curve_count(len(ids), len(ordered), branches)
        return ordered, ""

    available: set[int] = set()
    for sample_id in ids:
        sample = session.get(Sample, sample_id)
        if sample is None:
            continue
        available.update(r.cycle_number for r in sample_cycle_records(session, sample)
                         if r.complete)
    ordered = sorted(available)
    if not ordered:
        # 완료된 사이클이 하나도 없다.  없는 것을 지어내지 않는다: 빈 응답이
        # 나가고 화면이 "이 사이클을 낼 수 없는 셀" 로 셈한다 (§0.4).
        return ([] if fallback is None else [fallback]), ""

    room = _COMPARE_CURVE_LIMIT // max(1, len(ids) * max(1, branches))
    count = max(1, min(_ALL_CYCLE_CAP, room))
    picked = _even_pick(ordered, count)
    if len(picked) == len(ordered):
        return picked, ""
    note = (f"사이클 {len(ordered)}개 중 {len(picked)}개를 고르게 뽑았습니다 "
            f"({ordered[0]}번부터 {ordered[-1]}번까지). "
            f"특정 사이클을 보려면 번호를 직접 적어 주세요 -- 3,4 나 1-5.")
    return picked, note


def _check_curve_count(cells: int, cycles: int, branches: int) -> None:
    total = cells * cycles * branches
    if total > _COMPARE_CURVE_LIMIT:
        raise HTTPException(
            422, f"곡선이 {total}개입니다 (셀 {cells} × 사이클 {cycles} × "
                 f"{branches}) -- 한 번에 {_COMPARE_CURVE_LIMIT}개까지 그립니다. "
                 f"셀이나 사이클을 줄이거나, 전체 를 눌러 고르게 뽑아 보세요.")


router = APIRouter(prefix="/api", tags=["analysis"])


def _overrides(active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
               active_wt_percent, nominal_specific_capacity_mah_g,
               thickness_um) -> dict:
    return {
        "active_mass_mg": active_mass_mg,
        "area_cm2": area_cm2,
        "diameter_mm": diameter_mm,
        "total_mass_mg": total_mass_mg,
        "active_wt_percent": active_wt_percent,
        "nominal_specific_capacity_mah_g": nominal_specific_capacity_mah_g,
        "thickness_um": thickness_um,
    }


def _parse_cycles(spec: str | None) -> set[int] | None:
    """``1,3,10-20`` -> the set of cycle numbers it names."""
    if not spec or spec.strip().lower() == "all":
        return None
    wanted: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                start, stop = part.split("-", 1)
                if int(stop) < int(start):
                    raise ValueError
                wanted.update(range(int(start), int(stop) + 1))
            else:
                wanted.add(int(part))
        except ValueError as exc:
            raise HTTPException(
                422, f"could not read cycle selection {part!r}; "
                     "use forms like 1,3,10-20") from exc
    return wanted


def _parse_branches(branches: str) -> list[str]:
    """``charge,discharge`` -> the branches it names.

    A typo has to come back as a 422 from every endpoint that takes it; left
    unchecked it reaches ``extract_profile`` and surfaces as a 500.
    """
    parsed = [b.strip() for b in branches.split(",") if b.strip()]
    for branch in parsed:
        if branch not in ("charge", "discharge"):
            raise HTTPException(422, f"branch must be charge or discharge, got {branch!r}")
    return parsed


def _numbering(plan: PhasePlan | None, cycle: int) -> dict:
    """한 사이클의 화면 번호 세 칸 (ADR 0049)."""
    if plan is None:
        return {"label": str(cycle), "phase": "main", "main_cycle": None}
    return {"label": cycle_label(plan, cycle), "phase": plan.phase(cycle),
            "main_cycle": plan.main_number(cycle)}


def _reference_note(requested: int | None, used_cycle: int | None) -> str:
    """Why retention is not anchored where the caller asked (ADR 0004)."""
    if used_cycle is None:
        return "no completed cycle, so retention cannot be measured"
    if requested is None:
        return ("no reference cycle is set for this file, so retention is "
                f"measured from cycle {used_cycle}")
    return (f"cycle {requested} is not in this record, so retention is "
            f"measured from cycle {used_cycle}")


def _cycle_rows(records: list[CycleRecord], cell, basis: str,
                reference_cycle: int | None,
                plan: PhasePlan | None = None) -> tuple[list[CycleOut], dict]:
    """The rows, plus what the retention column was actually anchored to.

    ``plan`` numbers the rows the way the screen reads them (ADR 0049) -- F1,
    F2, then 1, 2, 3.  Without one (a file attached to no cell) every row is
    main and keeps its file number.
    """
    used = effective_basis(cell, basis)
    reference = None
    if reference_cycle is not None:
        reference = next((r for r in records
                          if r.cycle_number == reference_cycle and r.complete), None)
    reference_available = reference is not None
    if reference is None:
        # ADR 0004: a missing reference cycle must not quietly anchor on
        # formation.  Prefer the earliest complete cycle *after* the requested
        # one -- a continuation file starting at cycle 201 carries no formation
        # at all -- and tell the caller which cycle stood in, the same way
        # health.build_report does.
        later = [r for r in records
                 if r.complete and reference_cycle is not None
                 and r.cycle_number > reference_cycle]
        reference = (min(later, key=lambda r: r.cycle_number) if later
                     else next((r for r in records if r.complete), None))
    reference_info = {
        "reference_cycle_used": reference.cycle_number if reference else None,
        "reference_available": reference_available,
        "retention_note": "" if reference_available else _reference_note(
            reference_cycle, reference.cycle_number if reference else None),
    }

    # One fixed denominator for the whole column.  Dividing each row by its own
    # capacity makes a constant-current protocol look like an accelerating one
    # as the cell fades (1 mA / 5 mAh = 0.20C -> 1 mA / 2.5 mAh = 0.40C).
    rate_reference_mah = reference.discharge_capacity_mah if reference else None
    if not rate_reference_mah:
        rate_reference_mah = next(
            (r.discharge_capacity_mah for r in records if r.discharge_capacity_mah), None)

    # 단차는 표 전체를 한 번에 봐야 한다 — 앞 행을 보고 계산하는 것이라
    # 행마다 따로 구할 수 없다.  잘린 사이클이 기준이 되지 않게 하는 규칙도
    # 여기 한 곳(wrdkit/deltas.py)에만 둔다.
    #
    # 정규화된 값으로 계산한다.  표에 보이는 열과 그 열의 차가 같아야 하기
    # 때문이다 — mAh 로 빼고 mAh/g 로 보여 주면, 사람이 두 행을 직접 빼 본
    # 값과 단차 열이 어긋난다.
    numbers = [r.cycle_number for r in records]
    flags = [r.complete for r in records]
    discharge_steps = previous_cycle_deltas(
        numbers,
        [normalized(r.discharge_capacity_mah, cell, used) if r.complete else None
         for r in records],
        flags)
    charge_steps = previous_cycle_deltas(
        numbers,
        [normalized(r.charge_capacity_mah, cell, used) if r.complete else None
         for r in records],
        flags)

    rows: list[CycleOut] = []
    for record, discharge_step, charge_step in zip(
            records, discharge_steps, charge_steps, strict=True):
        # 잘린 사이클의 파생 수치는 내보내지 않는다.  complete_only=false 는
        # "그 행을 보여 달라" 이지 "부분값을 측정값으로 달라" 가 아니다 —
        # JSON 의 숫자 칸은 complete 플래그가 뭐라고 하든 측정값으로 읽힌다.
        # CSV writer 가 같은 자리를 비우므로 두 출력이 같은 말을 한다.
        partial = not record.complete

        def kept(value, _partial=partial):
            return None if _partial else value

        hysteresis = None
        if record.mean_charge_voltage is not None and record.mean_discharge_voltage is not None:
            hysteresis = record.mean_charge_voltage - record.mean_discharge_voltage
        retention = None
        if reference and reference.discharge_capacity_mah:
            retention = 100.0 * record.discharge_capacity_mah / reference.discharge_capacity_mah
        rate = None
        if record.max_discharge_current_a:
            rate = c_rate(record.max_discharge_current_a, cell,
                          measured_capacity_mah=rate_reference_mah)
        rows.append(CycleOut(
            cycle=record.cycle_number,
            cycle_index=record.cycle_index,
            run_id=record.run_id,
            **_numbering(plan, record.cycle_number),
            charge_capacity=kept(normalized(record.charge_capacity_mah, cell, used)),
            discharge_capacity=kept(normalized(record.discharge_capacity_mah, cell, used)),
            charge_capacity_mah=kept(record.charge_capacity_mah),
            discharge_capacity_mah=kept(record.discharge_capacity_mah),
            coulombic_efficiency=kept(record.coulombic_efficiency),
            energy_efficiency=kept(record.energy_efficiency),
            charge_energy_mwh=kept(record.charge_energy_wh * 1000.0),
            discharge_energy_mwh=kept(record.discharge_energy_wh * 1000.0),
            # 전위는 옮기고, 차이는 그대로 둔다.  이력(hysteresis)은 두 전위의
            # 차라 오프셋이 양쪽에서 상쇄된다 — 여기에 또 더하면 있지도 않은
            # 0.62 V 의 분극을 만들어 낸다.  에너지도 건드리지 않는다
            # (wrdkit/reference.py 참고).
            mean_charge_voltage=kept(cell.potential(record.mean_charge_voltage)),
            mean_discharge_voltage=kept(cell.potential(record.mean_discharge_voltage)),
            voltage_hysteresis=kept(hysteresis),
            voltage_max=kept(cell.potential(record.voltage_max)),
            voltage_min=kept(cell.potential(record.voltage_min)),
            retention_pct=kept(retention),
            # `kept` 를 다시 씌우지 않는다.  deltas 가 이미 잘린 사이클에
            # None 을 넣었고, 그 판정이 한 곳에만 있어야 두 규칙이 어긋나지
            # 않는다.
            discharge_delta=discharge_step.delta,
            charge_delta=charge_step.delta,
            discharge_delta_pct=discharge_step.delta_pct,
            delta_base_cycle=discharge_step.previous_cycle,
            delta_span=discharge_step.span,
            discharge_delta_per_cycle=discharge_step.per_cycle,
            c_rate=rate,
            temperature_mean=record.temperature_mean,
            duration_h=record.duration_s / 3600.0,
            n_points=record.n_points,
            complete=record.complete,
        ))
    return rows, reference_info


def _partial_cycles(records: list[CycleRecord],
                    plan: PhasePlan | None = None) -> list[PartialCycleOut]:
    """The cycles that carry no numbers, and why.

    ``incomplete_reason`` is stored at parse time.  Rows written before that
    column existed hold "", and rather than guess, they are reported as "" and
    the screen says "이유 미상 — 재파싱하면 나옵니다".  Guessing here would be
    wrong in the case that matters most: a running cell cut off during its
    charge looks exactly like a charge-only protocol from the stored numbers,
    and the two need opposite readings.
    """
    out: list[PartialCycleOut] = []
    for record in records:
        if record.complete:
            continue
        numbering = _numbering(plan, record.cycle_number)
        out.append(PartialCycleOut(
            cycle=record.cycle_number,
            run_id=record.run_id,
            reason=record.incomplete_reason,
            # 용량도 전류도 아닌 **스텝**으로 본다.  용량으로 보면 CV 홀드만
            # 있는 브랜치가 없는 것이 되고, 전류로 보면 -2e-12 A 짜리 잡음
            # 한 점이 "방전이 있었다" 가 된다 -- 뒤쪽은 incomplete_reason 과
            # 정면으로 어긋난다.  옛 행(NULL)만 예전처럼 전류로 읽는다.
            has_charge=(record.has_charge_step if record.has_charge_step is not None
                        else record.max_charge_current_a is not None),
            has_discharge=(record.has_discharge_step if record.has_discharge_step is not None
                           else record.max_discharge_current_a is not None),
            label=numbering["label"],
            phase=numbering["phase"],
        ))
    return out


@router.get("/samples/{sample_id}/cycles", response_model=CycleTableOut)
def sample_cycles(
    sample_id: int,
    session: Session = Depends(get_session),
    basis: str = Query(Basis.ABSOLUTE),
    complete_only: bool = Query(True, description="hide the cycle still in progress"),
    active_mass_mg: float | None = None,
    area_cm2: float | None = None,
    diameter_mm: float | None = None,
    total_mass_mg: float | None = None,
    active_wt_percent: float | None = None,
    nominal_specific_capacity_mah_g: float | None = None,
    thickness_um: float | None = None,
):
    """The cycle table for one cell, across every file it owns."""
    validate_basis(basis)
    sample = get_sample(session, sample_id)
    cell = resolve_cell(sample, _overrides(
        active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
        active_wt_percent, nominal_specific_capacity_mah_g, thickness_um))

    records = sample_cycle_records(session, sample)
    # 저장된 값이 아니라 **푼** 값이다 (ADR 0018 · 0049).  누가 정했는지도
    # 함께 낸다 -- 기준선이 조용히 움직이면 이 표의 유지율이 전부 달라진다.
    # 걸러내기 **전에** 푼다: 휴지뿐인 사이클은 미완료 행이라, 빼고 나면
    # 2번이 1번처럼 보인다.
    plan = sample_phase_plan(sample, records)
    anchor, anchor_reason = plan.main_start, plan.reason
    # 걸러내기 **전에** 센다.  complete_only 는 표에서 그 행을 빼라는 뜻이지,
    # 그런 사이클이 없다고 말하라는 뜻이 아니다.
    partial = _partial_cycles(records, plan)
    if complete_only:
        records = [r for r in records if r.complete]

    used = effective_basis(cell, basis)
    rows, reference_info = _cycle_rows(records, cell, basis, anchor, plan)
    return CycleTableOut(
        basis=used,
        basis_label=basis_label(used),
        requested_basis=basis,
        basis_fallback_reason=cell.missing_for(basis) if used != basis else None,
        reference_cycle=anchor,
        reference_cycle_reason=anchor_reason,
        phases=phases_out(plan),
        resolved_cell=resolved_cell_out(cell),
        cycles=rows,
        partial_cycles=partial,
        **reference_info,
    )


@router.get("/runs/{run_id}/cycles", response_model=CycleTableOut)
def run_cycles(
    run_id: int,
    session: Session = Depends(get_session),
    basis: str = Query(Basis.ABSOLUTE),
    complete_only: bool = Query(False),
):
    """The cycle table for a single file."""
    validate_basis(basis)
    run = get_run(session, run_id)
    sample = session.get(Sample, run.sample_id) if run.sample_id else None
    cell = resolve_cell(sample)
    records = cycle_records(session, [run.id])
    # 파일 하나를 봐도 판정은 **셀 전체**로 한다 -- 이어 붙인 파일만 보면 앞이
    # 없어서 화성을 셀 수 없다 (ADR 0049).
    plan = (sample_phase_plan(sample, leading_records(session, [sample])[sample.id])
            if sample else None)
    partial = _partial_cycles(records, plan)
    if complete_only:
        records = [r for r in records if r.complete]
    used = effective_basis(cell, basis)
    reference, reference_reason = ((plan.main_start, plan.reason) if plan
                                   else (None, "default"))
    rows, reference_info = _cycle_rows(records, cell, basis, reference, plan)
    return CycleTableOut(
        basis=used,
        basis_label=basis_label(used),
        requested_basis=basis,
        basis_fallback_reason=cell.missing_for(basis) if used != basis else None,
        reference_cycle=reference,
        reference_cycle_reason=reference_reason,
        phases=phases_out(plan) if plan else None,
        resolved_cell=resolved_cell_out(cell),
        cycles=rows,
        partial_cycles=partial,
        **reference_info,
    )


#: How many cycles may be drawn at once.  The old ceiling was 60 and a 196-cycle
#: cell could not show its own record: "all" quietly stopped at cycle 41.
_PROFILE_CYCLE_LIMIT = 400
#: Points across *every* curve in one response.  What has to stay bounded is the
#: payload, not the number of curves, so a request for four hundred curves gets
#: fewer samples of each rather than a refusal.  1,200 points per curve times
#: 400 curves is ten megabytes of JSON; this is about one.
_PROFILE_POINT_BUDGET = 120_000
#: Below this a curve stops being a curve.
_MIN_POINTS_PER_CURVE = 80


def _points_per_curve(requested: int | None, curves: int) -> int:
    """Share the point budget out over however many curves were asked for."""
    limit = requested or settings.default_plot_points
    if curves <= 0:
        return limit
    return max(min(limit, _PROFILE_POINT_BUDGET // curves), _MIN_POINTS_PER_CURVE)


@router.get("/samples/{sample_id}/profile", response_model=ProfileOut)
def sample_profile(
    sample_id: int,
    session: Session = Depends(get_session),
    cycles: str = Query("1", description="cycle numbers, e.g. 1,3,10-20 or all"),
    branches: str = Query("charge,discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    include_partial: bool = Query(
        False, description="also draw cycles that carry no cycle-level numbers"),
    max_points: int | None = Query(None, ge=50, le=20000),
    active_mass_mg: float | None = None,
    area_cm2: float | None = None,
    diameter_mm: float | None = None,
    total_mass_mg: float | None = None,
    active_wt_percent: float | None = None,
    nominal_specific_capacity_mah_g: float | None = None,
    thickness_um: float | None = None,
):
    """Voltage-vs-capacity curves for the requested cycles."""
    validate_basis(basis)
    sample = get_sample(session, sample_id)
    cell = resolve_cell(sample, _overrides(
        active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
        active_wt_percent, nominal_specific_capacity_mah_g, thickness_um))

    wanted = _parse_cycles(cycles)
    requested_branches = _parse_branches(branches)

    # 잘리거나 한쪽 브랜치가 없는 사이클도 **곡선은 실측이다.**  숫자를 내는
    # 것과 그리는 것은 다르다 -- 사이클 용량은 여전히 안 내고(표가 비운다),
    # 그린 곡선에는 complete=false 를 달아 화면이 그렇게 그리게 한다.
    #
    # 기본이 False 인 이유: 완료 사이클들 사이에 잘린 곡선이 아무 표시 없이 끼면
    # 셀이 갑자기 용량을 잃은 것처럼 보인다.  달라고 해야 준다.
    records = sample_cycle_records(session, sample)
    if not include_partial:
        records = [r for r in records if r.complete]
    if wanted is not None:
        records = [r for r in records if r.cycle_number in wanted]
    if len(records) > _PROFILE_CYCLE_LIMIT:
        raise HTTPException(
            422, f"{len(records)} cycles requested; ask for at most "
                 f"{_PROFILE_CYCLE_LIMIT} at a time")

    runs = {run.id: run for run in sample.runs}
    limit = _points_per_curve(max_points, len(records) * len(requested_branches))
    series: list[ProfileSeriesOut] = []
    for record in records:
        run = runs.get(record.run_id)
        if run is None:
            continue
        for branch in requested_branches:
            payload = profile_series(run, record, branch, cell, basis,
                                     max_points=limit)
            if not payload["points"]:
                continue
            series.append(ProfileSeriesOut(
                **payload, run_id=run.id,
                complete=record.complete,
                incomplete_reason=record.incomplete_reason,
                label=f"{sample.name} · cycle {record.cycle_number} {branch}"))

    used = effective_basis(cell, basis)
    return ProfileOut(basis=used, basis_label=basis_label(used),
                      requested_basis=basis,
                      resolved_cell=resolved_cell_out(cell), series=series)


@router.get("/samples/{sample_id}/dqdv", response_model=DqdvOut)
def sample_dqdv(
    sample_id: int,
    session: Session = Depends(get_session),
    cycles: str = Query("1", description="cycle numbers, e.g. 1,3,10-20 or all"),
    branches: str = Query("charge,discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    voltage_step: float = Query(DEFAULT_VOLTAGE_STEP, gt=0.0001, le=0.2),
    smoothing: int = Query(DEFAULT_SMOOTHING, ge=1, le=101),
    smoother: str = Query(DEFAULT_SMOOTHER,
                          description="moving | savgol (ADR 0015)"),
    poly_order: int = Query(DEFAULT_POLY_ORDER, ge=0, le=6,
                            description="savgol only; 1 reproduces the lab "
                                        "script and equals a moving average"),
    max_points: int | None = Query(None, ge=50, le=20000),
    active_mass_mg: float | None = None,
    area_cm2: float | None = None,
    diameter_mm: float | None = None,
    total_mass_mg: float | None = None,
    active_wt_percent: float | None = None,
    nominal_specific_capacity_mah_g: float | None = None,
    thickness_um: float | None = None,
):
    """dQ/dV for the requested cycles -- the same cycles the profile takes.

    Deliberately its own endpoint rather than a mode of ``/profile``: the two
    have different axes (volts across, mAh/V up) and different point budgets,
    and a client that had to guess which shape came back would guess wrong on
    the first empty result.
    """
    validate_basis(basis)
    _validate_smoother(smoother)
    sample = get_sample(session, sample_id)
    cell = resolve_cell(sample, _overrides(
        active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
        active_wt_percent, nominal_specific_capacity_mah_g, thickness_um))

    records, requested_branches = _differential_records(
        session, sample, cycles, branches)
    runs = {run.id: run for run in sample.runs}
    limit = _points_per_curve(max_points, len(records) * len(requested_branches))
    series: list[DqdvSeriesOut] = []
    for record in records:
        run = runs.get(record.run_id)
        if run is None:
            continue
        for branch in requested_branches:
            payload = dqdv_series(run, record, branch, cell, basis,
                                  voltage_step=voltage_step, smoothing=smoothing,
                                  smoother=smoother, poly_order=poly_order,
                                  max_points=limit)
            # 계산이 안 된 곡선도 이유와 함께 돌려준다.  빼 버리면 화면에서 그
            # 사이클이 왜 없는지 알 방법이 없다.
            series.append(DqdvSeriesOut(
                **payload, run_id=run.id,
                label=f"{sample.name} · cycle {record.cycle_number} {branch}"))

    used = effective_basis(cell, basis)
    return DqdvOut(basis=used, basis_label=basis_label(used),
                   requested_basis=basis,
                   resolved_cell=resolved_cell_out(cell), series=series,
                   voltage_step=voltage_step, smoothing=smoothing,
                   smoother=smoother, poly_order=poly_order,
                   mixed_basis=_mixed(series))


def _differential_records(session, sample, cycles: str, branches: str):
    """The complete cycles and branches a dQ/dV or dV/dQ request asked for.

    Shared by both so the two endpoints can never disagree about which cycles
    exist -- they are drawn one above the other and a cycle present on one
    plot and absent on the other reads as a data problem in the cell.
    """
    wanted = _parse_cycles(cycles)
    requested_branches = _parse_branches(branches)
    records = [r for r in sample_cycle_records(session, sample) if r.complete]
    if wanted is not None:
        records = [r for r in records if r.cycle_number in wanted]
    if len(records) > _PROFILE_CYCLE_LIMIT:
        raise HTTPException(
            422, f"{len(records)} cycles requested; ask for at most "
                 f"{_PROFILE_CYCLE_LIMIT} at a time")
    return records, requested_branches


def _mixed(series) -> bool:
    """Do the curves that actually carry data disagree about their unit?

    Empty curves have a basis but no numbers, so counting them would report a
    mixed axis for a plot that draws in one unit.
    """
    return len({item.basis for item in series if item.points}) > 1


@router.get("/samples/{sample_id}/dvdq", response_model=DvdqOut)
def sample_dvdq(
    sample_id: int,
    session: Session = Depends(get_session),
    cycles: str = Query("1", description="cycle numbers, e.g. 1,3,10-20 or all"),
    branches: str = Query("charge,discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    capacity_step: float | None = Query(
        None, gt=0,
        description="grid spacing in mAh; omit to use 1/400 of each branch's "
                    "own span (ADR 0015)"),
    smoothing: int = Query(DEFAULT_SMOOTHING, ge=1, le=101),
    smoother: str = Query(DEFAULT_SMOOTHER, description="moving | savgol"),
    poly_order: int = Query(DEFAULT_POLY_ORDER, ge=0, le=6),
    max_points: int | None = Query(None, ge=50, le=20000),
    active_mass_mg: float | None = None,
    area_cm2: float | None = None,
    diameter_mm: float | None = None,
    total_mass_mg: float | None = None,
    active_wt_percent: float | None = None,
    nominal_specific_capacity_mah_g: float | None = None,
    thickness_um: float | None = None,
):
    """dV/dQ for the requested cycles -- dQ/dV's mirror, on a capacity grid.

    Its own endpoint for the same reason dQ/dV is: the axes are different
    (capacity across, V per capacity up) and so is the point budget, and a
    client made to guess which shape came back would guess wrong on the first
    empty result.

    ``capacity_step`` matters more than it looks.  Left out, every branch gets
    a grid sized to its own span, which is right for one curve and wrong for an
    overlay -- pin it in mAh when comparing cycles or cells.
    """
    validate_basis(basis)
    _validate_smoother(smoother)
    sample = get_sample(session, sample_id)
    cell = resolve_cell(sample, _overrides(
        active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
        active_wt_percent, nominal_specific_capacity_mah_g, thickness_um))

    records, requested_branches = _differential_records(
        session, sample, cycles, branches)
    runs = {run.id: run for run in sample.runs}
    limit = _points_per_curve(max_points, len(records) * len(requested_branches))
    series: list[DvdqSeriesOut] = []
    for record in records:
        run = runs.get(record.run_id)
        if run is None:
            continue
        for branch in requested_branches:
            payload = dvdq_series(run, record, branch, cell, basis,
                                  capacity_step=capacity_step,
                                  smoothing=smoothing, smoother=smoother,
                                  poly_order=poly_order, max_points=limit)
            series.append(DvdqSeriesOut(
                **payload, run_id=run.id,
                label=f"{sample.name} · cycle {record.cycle_number} {branch}"))

    used = effective_basis(cell, basis)
    return DvdqOut(basis=used, basis_label=basis_label(used),
                   requested_basis=basis,
                   resolved_cell=resolved_cell_out(cell), series=series,
                   smoothing=smoothing, smoother=smoother,
                   poly_order=poly_order, capacity_step=capacity_step,
                   mixed_basis=_mixed(series))


@router.get("/samples/{sample_id}/report", response_model=ReportOut)
def sample_report(
    sample_id: int,
    session: Session = Depends(get_session),
    basis: str = Query(Basis.ABSOLUTE),
    threshold_pct: float = Query(80.0, gt=0, le=100),
    slope_factor: float = Query(2.0, gt=1),
    active_mass_mg: float | None = None,
    area_cm2: float | None = None,
    diameter_mm: float | None = None,
    total_mass_mg: float | None = None,
    active_wt_percent: float | None = None,
    nominal_specific_capacity_mah_g: float | None = None,
    thickness_um: float | None = None,
):
    """Is this cell running or done, what is its capacity, where is the knee.

    For a running cell the quoted cycle is the last one that finished -- the
    cycle before the one in progress -- because the newest is truncated.
    """
    validate_basis(basis)
    sample = get_sample(session, sample_id)
    cell = resolve_cell(sample, _overrides(
        active_mass_mg, area_cm2, diameter_mm, total_mass_mg,
        active_wt_percent, nominal_specific_capacity_mah_g, thickness_um))

    records = sample_cycle_records(session, sample)
    plan = sample_phase_plan(sample, records)
    report = build_cell_report(session, sample, records=records, plan=plan, knee_options={
        "threshold_pct": threshold_pct, "slope_factor": slope_factor})
    used = effective_basis(cell, basis)

    def readout(entry) -> dict | None:
        if entry is None:
            return None
        return {
            "cycle": entry.cycle,
            "discharge_capacity": normalized(entry.discharge_mah, cell, used),
            "charge_capacity": normalized(entry.charge_mah, cell, used),
            "discharge_capacity_mah": entry.discharge_mah,
            "charge_capacity_mah": entry.charge_mah,
            "coulombic_efficiency": entry.coulombic_efficiency,
            "energy_efficiency": entry.energy_efficiency,
            "mean_discharge_voltage": cell.potential(entry.mean_discharge_voltage),
            "complete": entry.complete,
        }

    planned = None
    for run in sample.runs:
        if run.schedule_json:
            planned = json.loads(run.schedule_json).get("planned_cycles") or planned

    return ReportOut(
        sample_id=sample.id,
        sample_name=sample.name,
        state=report.state,
        state_confidence=report.state_confidence,
        state_summary=report.state_summary,
        evidence=[{"signal": e.signal, "detail": e.detail, "points_to": e.points_to}
                  for e in report.evidence],
        cycles_observed=report.cycles_observed,
        cycles_complete=report.cycles_complete,
        planned_cycles=planned,
        in_progress_cycle=report.in_progress_cycle,
        reference_cycle_requested=report.reference_cycle_requested,
        # 앵커를 누가 정했는지 (ADR 0018).  빼먹으면 스키마 기본값 "default" 가
        # 나가서, 사용자가 고정했거나 formation 이 없어 1 로 앵커된 카드도
        # 기본값이라고 말한다.
        reference_cycle_reason=plan.reason,
        phases=phases_out(plan),
        reference_available=report.reference_available,
        retention_pct=report.retention_pct,
        retention_note=report.retention_note,
        no_complete_reason=report.no_complete_reason,
        basis=used,
        basis_label=basis_label(used),
        reported=readout(report.reported),
        reference=readout(report.reference),
        first_cycle=readout(report.first_cycle),
        knee=knee_payload(report.knee),
        resolved_cell=resolved_cell_out(cell),
    )


@router.get("/compare/cycles")
def compare_cycles(
    session: Session = Depends(get_session),
    sample_ids: str = Query(..., description="comma-separated sample ids"),
    basis: str = Query(Basis.ABSOLUTE),
    metric: str = Query("discharge_capacity",
                        description="discharge_capacity | coulombic_efficiency | "
                                    "retention | energy_efficiency | "
                                    "mean_discharge_voltage | voltage_hysteresis"),
    complete_only: bool = Query(True),
):
    """One series per cell, for overlaying cycle-life curves."""
    validate_basis(basis)
    allowed = {"discharge_capacity", "charge_capacity", "coulombic_efficiency",
               "retention", "energy_efficiency", "mean_discharge_voltage",
               "voltage_hysteresis"}
    if metric not in allowed:
        raise HTTPException(422, f"metric must be one of {sorted(allowed)}")

    try:
        ids = [int(part) for part in sample_ids.split(",") if part.strip()]
    except ValueError as exc:
        raise HTTPException(422, "sample_ids must be comma-separated integers") from exc
    if not ids:
        raise HTTPException(422, "no sample ids given")
    if len(ids) > _COMPARE_LIMIT:
        raise HTTPException(
            422, f"compare at most {_COMPARE_LIMIT} samples at a time")

    series = []
    for sample_id in ids:
        sample = session.get(Sample, sample_id)
        if sample is None:
            continue
        cell = resolve_cell(sample)
        records = sample_cycle_records(session, sample)
        plan = sample_phase_plan(sample, records)   # 거르기 전에 (휴지 사이클)
        if complete_only:
            records = [r for r in records if r.complete]
        rows, reference_info = _cycle_rows(records, cell, basis, plan.main_start, plan)

        key = {"retention": "retention_pct"}.get(metric, metric)
        points = [
            # 파일 번호와 화면 번호를 함께 -- 셀마다 화성 길이가 달라도 메인
            # 번호로 줄을 세울 수 있게 (ADR 0049).
            {"cycle": row.cycle, "label": row.label, "value": getattr(row, key)}
            for row in rows if getattr(row, key) is not None
        ]
        used = effective_basis(cell, basis)
        is_capacity = metric.endswith("capacity")
        series.append({
            "sample_id": sample.id,
            "sample_name": sample.name,
            "group_id": sample.group_id,
            "cathode_type": sample.cathode_type,
            "c_rate": sample.c_rate,
            "temperature_c": sample.temperature_c,
            "basis": used if is_capacity else "",
            # A mass-less cell falls back to raw mAh.  Without this the curve
            # joins the others on one axis with nothing saying it is in a
            # different unit, and reads as a forty-times-worse cell.
            "basis_fallback_reason": (cell.missing_for(basis)
                                      if is_capacity and used != basis else None),
            **reference_info,
            "phases": phases_out(plan),
            "points": points,
        })

    # Derived from the series that were actually built.  resolve_cell(None) has
    # no mass or area, so every capacity axis came back labelled "mAh" even when
    # the points were mAh/g.
    used_bases = {s["basis"] for s in series if s["basis"]}
    mixed_basis = len(used_bases) > 1
    response_basis = next(iter(used_bases)) if len(used_bases) == 1 else basis
    unit = basis_label(response_basis)
    labels = {
        "discharge_capacity": "Discharge capacity",
        "charge_capacity": "Charge capacity",
        "coulombic_efficiency": "Coulombic efficiency (%)",
        "retention": "Capacity retention (%)",
        "energy_efficiency": "Energy efficiency (%)",
        "mean_discharge_voltage": "Mean discharge voltage (V)",
        "voltage_hysteresis": "Voltage hysteresis (V)",
    }
    return {
        "metric": metric,
        "metric_label": labels[metric],
        "basis": response_basis,
        "requested_basis": basis,
        # True means the curves are not in the same unit; the axis cannot be
        # labelled for all of them at once, so the client has to annotate.
        "mixed_basis": mixed_basis,
        "y_label": unit if metric.endswith("capacity") else labels[metric],
        "series": series,
    }


@router.get("/compare/profiles", response_model=ProfileOut)
def compare_profiles(
    session: Session = Depends(get_session),
    sample_ids: str = Query(...),
    #: 옛 이름 -- 하나만 그릴 때.  `cycles` 가 있으면 그쪽이 이긴다.
    cycle: int | None = Query(None, ge=1),
    #: 여러 사이클을 한 번에 -- `"3,4"` 나 `"1-5"`.  주면 `cycle` 대신 쓴다.
    #: `cycle` 을 남겨 두는 것은 옛 링크와 저장된 북마크를 위해서다.
    cycles: str | None = Query(None),
    branches: str = Query("discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    max_points: int | None = Query(None, ge=50, le=20000),
):
    """The same cycle(s) from several cells, overlaid."""
    validate_basis(basis)
    try:
        ids = [int(part) for part in sample_ids.split(",") if part.strip()]
    except ValueError as exc:
        raise HTTPException(422, "sample_ids must be comma-separated integers") from exc
    requested_branches = _parse_branches(branches)

    if len(ids) > _COMPARE_LIMIT:
        raise HTTPException(
            422, f"at most {_COMPARE_LIMIT} cells can be compared at once "
                 f"({len(ids)} requested)")
    wanted, cycles_note = _compare_cycles(session, ids, cycles, cycle,
                                          len(requested_branches))

    limit = max_points or settings.default_plot_points
    series: list[ProfileSeriesOut] = []
    drawn_cells: list[ResolvedCell] = []
    for sample_id in ids:
        sample = session.get(Sample, sample_id)
        if sample is None:
            continue
        cell = resolve_cell(sample)
        # 셀마다 한 번만 읽는다 -- 사이클 열 개면 이 목록을 열 번 만들게 된다.
        records = sample_cycle_records(session, sample)
        drew = False
        for number in wanted:
            record = next((r for r in records
                           if r.cycle_number == number and r.complete), None)
            if record is None:
                continue
            run = next((r for r in sample.runs if r.id == record.run_id), None)
            if run is None:
                continue
            for branch in requested_branches:
                payload = profile_series(run, record, branch, cell, basis,
                                         max_points=limit)
                if payload["points"]:
                    drew = True
                    series.append(ProfileSeriesOut(
                        **payload, run_id=run.id,
                        label=f"{sample.name} · cycle {number} {branch}",
                        basis_fallback_reason=(
                            cell.missing_for(basis)
                            if payload["basis"] != basis else None)))
        if drew:
            drawn_cells.append(cell)

    # Derived from the curves actually drawn, not from whichever sample the
    # loop happened to look at last.  Ask A (has mass) then B (has none) and
    # the old code labelled A's mAh/g axis "mAh", because B overwrote the
    # fallback cell on its way to being skipped.
    used_bases = {s.basis for s in series if s.basis}
    mixed = len(used_bases) > 1
    used = next(iter(used_bases)) if len(used_bases) == 1 else basis
    # One cell's mass and area only describe the plot when one cell is in it.
    shown_cell = drawn_cells[0] if len(drawn_cells) == 1 else resolve_cell(None)
    return ProfileOut(basis=used, basis_label=basis_label(used),
                      requested_basis=basis, mixed_basis=mixed,
                      cycles=wanted, cycles_note=cycles_note,
                      resolved_cell=resolved_cell_out(shown_cell), series=series)


def _compare_ids(sample_ids: str) -> list[int]:
    try:
        ids = [int(part) for part in sample_ids.split(",") if part.strip()]
    except ValueError as exc:
        raise HTTPException(
            422, "sample_ids must be comma-separated integers") from exc
    if len(ids) > _COMPARE_LIMIT:
        raise HTTPException(
            422, f"at most {_COMPARE_LIMIT} cells can be compared at once "
                 f"({len(ids)} requested)")
    return ids


def _compare_differential(session, ids, wanted, requested_branches, basis, build):
    """Walk the selected cells for the wanted cycles and let *build* make each curve.

    dQ/dV and dV/dQ differ only in which service function runs and which
    schema wraps it; everything around that -- skipping a cell that has no such
    cycle, tracking which units were actually drawn, deciding whose mass may
    describe the plot -- is identical, and having it twice is how the two
    screens end up disagreeing about a fallback.
    """
    out = []
    drawn_cells: list[ResolvedCell] = []
    for sample_id in ids:
        sample = session.get(Sample, sample_id)
        if sample is None:
            continue
        cell = resolve_cell(sample)
        # 셀마다 한 번만 읽는다 -- 사이클 열 개면 이 목록을 열 번 만들게 된다.
        records = sample_cycle_records(session, sample)
        drew = False
        for number in wanted:
            record = next((r for r in records
                           if r.cycle_number == number and r.complete), None)
            if record is None:
                continue
            run = next((r for r in sample.runs if r.id == record.run_id), None)
            if run is None:
                continue
            for branch in requested_branches:
                payload = build(run, record, branch, cell)
                # 비교 화면에서는 빈 곡선을 싣지 않는다.  상세 화면과 다른
                # 선택인데 이유가 있다: 거기서는 "이 사이클이 왜 없나" 를 셀
                # 하나에 대해 말해 줘야 하고, 여기서는 서른 셀의 빈 항목이
                # 범례를 덮는다.
                if not payload["points"]:
                    continue
                drew = True
                out.append((payload, run, sample, branch, cell, number))
        if drew:
            drawn_cells.append(cell)

    used_bases = {p["basis"] for p, *_ in out if p["basis"]}
    mixed = len(used_bases) > 1
    used = next(iter(used_bases)) if len(used_bases) == 1 else basis
    # 한 셀의 질량·면적은 그 셀 하나만 그려졌을 때에만 이 화면을 설명한다.
    shown_cell = drawn_cells[0] if len(drawn_cells) == 1 else resolve_cell(None)
    return out, used, mixed, shown_cell


@router.get("/compare/dqdv", response_model=DqdvOut)
def compare_dqdv(
    session: Session = Depends(get_session),
    sample_ids: str = Query(...),
    #: 옛 이름 -- 하나만 그릴 때.  `cycles` 가 있으면 그쪽이 이긴다.
    cycle: int | None = Query(None, ge=1),
    #: 여러 사이클을 한 번에 -- `"3,4"` 나 `"1-5"`.  주면 `cycle` 대신 쓴다.
    cycles: str | None = Query(None),
    branches: str = Query("discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    voltage_step: float = Query(DEFAULT_VOLTAGE_STEP, gt=0.0001, le=0.2),
    smoothing: int = Query(DEFAULT_SMOOTHING, ge=1, le=101),
    smoother: str = Query(DEFAULT_SMOOTHER, description="moving | savgol"),
    poly_order: int = Query(DEFAULT_POLY_ORDER, ge=0, le=6),
    max_points: int | None = Query(None, ge=50, le=20000),
):
    """The same cycle's dQ/dV from several cells, overlaid.

    Every cell is gridded and smoothed identically here, which is the whole
    point: peak *height* is only comparable between curves built the same way
    (ADR 0013), and a comparison screen is exactly where someone reads heights
    off against each other.
    """
    validate_basis(basis)
    _validate_smoother(smoother)
    ids = _compare_ids(sample_ids)
    requested_branches = _parse_branches(branches)
    wanted, cycles_note = _compare_cycles(session, ids, cycles, cycle,
                                          len(requested_branches))
    limit = max_points or settings.default_plot_points

    built, used, mixed, shown_cell = _compare_differential(
        session, ids, wanted, requested_branches, basis,
        lambda run, record, branch, cell: dqdv_series(
            run, record, branch, cell, basis, voltage_step=voltage_step,
            smoothing=smoothing, smoother=smoother, poly_order=poly_order,
            max_points=limit))

    series = [DqdvSeriesOut(**payload, run_id=run.id,
                            label=f"{sample.name} · cycle {number} {branch}")
              for payload, run, sample, branch, _cell, number in built]
    return DqdvOut(basis=used, basis_label=basis_label(used),
                   requested_basis=basis, mixed_basis=mixed,
                   cycles=wanted, cycles_note=cycles_note,
                   resolved_cell=resolved_cell_out(shown_cell), series=series,
                   voltage_step=voltage_step, smoothing=smoothing,
                   smoother=smoother, poly_order=poly_order)


@router.get("/compare/dvdq", response_model=DvdqOut)
def compare_dvdq(
    session: Session = Depends(get_session),
    sample_ids: str = Query(...),
    #: 옛 이름 -- 하나만 그릴 때.  `cycles` 가 있으면 그쪽이 이긴다.
    cycle: int | None = Query(None, ge=1),
    #: 여러 사이클을 한 번에 -- `"3,4"` 나 `"1-5"`.  주면 `cycle` 대신 쓴다.
    cycles: str | None = Query(None),
    branches: str = Query("discharge"),
    basis: str = Query(Basis.ABSOLUTE),
    capacity_step: float | None = Query(None, gt=0),
    smoothing: int = Query(DEFAULT_SMOOTHING, ge=1, le=101),
    smoother: str = Query(DEFAULT_SMOOTHER, description="moving | savgol"),
    poly_order: int = Query(DEFAULT_POLY_ORDER, ge=0, le=6),
    max_points: int | None = Query(None, ge=50, le=20000),
):
    """The same cycle's dV/dQ from several cells, overlaid.

    ``capacity_step`` is left free rather than forced: cells of different sizes
    each get a grid scaled to their own capacity, which is what makes their
    curves the same *shape* and comparable at all.  Pin it in mAh when the
    cells really are the same size and the absolute x positions matter.
    """
    validate_basis(basis)
    _validate_smoother(smoother)
    ids = _compare_ids(sample_ids)
    requested_branches = _parse_branches(branches)
    wanted, cycles_note = _compare_cycles(session, ids, cycles, cycle,
                                          len(requested_branches))
    limit = max_points or settings.default_plot_points

    built, used, mixed, shown_cell = _compare_differential(
        session, ids, wanted, requested_branches, basis,
        lambda run, record, branch, cell: dvdq_series(
            run, record, branch, cell, basis, capacity_step=capacity_step,
            smoothing=smoothing, smoother=smoother, poly_order=poly_order,
            max_points=limit))

    series = [DvdqSeriesOut(**payload, run_id=run.id,
                            label=f"{sample.name} · cycle {number} {branch}")
              for payload, run, sample, branch, _cell, number in built]
    return DvdqOut(basis=used, basis_label=basis_label(used),
                   requested_basis=basis, mixed_basis=mixed,
                   cycles=wanted, cycles_note=cycles_note,
                   resolved_cell=resolved_cell_out(shown_cell), series=series,
                   smoothing=smoothing, smoother=smoother,
                   poly_order=poly_order, capacity_step=capacity_step)


#: 켜 둔 화면들이 같은 순간에 묻는 대시보드를 한 번만 계산한다 (``together``).
_boards = Together()


@router.get("/dashboard")
def dashboard(session: Session = Depends(get_session),
              group_id: int | None = None,
              basis: str = Query(Basis.ABSOLUTE)):
    """One line per cell: state, latest capacity, retention, initial CE, knee."""
    validate_basis(basis)
    return _boards.ask((group_id, basis), lambda: _board(session, group_id, basis))


def _board(session: Session, group_id: int | None, basis: str) -> dict:
    statement = select(Sample).options(selectinload(Sample.runs))
    if group_id is not None:
        statement = statement.where(Sample.group_id.in_(group_scope(session, group_id)))
    samples = list(session.exec(statement.order_by(Sample.name)).all())

    # 셀마다 "가장 최근에 올린 파일이 언제냐".  한 셀이 여러 파일로 쪼개지므로
    # (`..._011.wrd`, `..._012.wrd`) 셀의 나이는 그 중 **가장 늦은** 것이다.
    #
    # 셀마다 물으면 셀 수만큼 조회가 는다.  한 번에 읽어 사전으로 만든다.
    newest: dict[int, datetime] = {}
    for run_sample_id, uploaded_at in session.exec(
            select(Run.sample_id, Run.uploaded_at).where(Run.sample_id.is_not(None))):
        if run_sample_id is None or uploaded_at is None:
            continue
        if uploaded_at > newest.get(run_sample_id, datetime.min):
            newest[run_sample_id] = uploaded_at

    rows = []
    # 사이클 행은 한 번만 읽는다.  리포트도 추세선도 같은 행을 쓰는데, 따로 물으면
    # 셀 수만큼 조회가 두 배가 된다.
    for sample, records in with_cycle_records(session, samples):
        cell = resolve_cell(sample)
        plan = sample_phase_plan(sample, records)
        report = build_cell_report(session, sample, records=records, plan=plan)
        used = effective_basis(cell, basis)
        knee = report.knee.primary if report.knee else None

        # A retention percentage says where the cell is; the shape says how it
        # got there.  A handful of points draws that inside a table cell and
        # keeps the payload small with fifty cells listed.
        complete = [r for r in records if r.complete]
        trend = _trend(complete, report.reference.cycle if report.reference else None)

        rows.append({
            "trend": trend["values"],
            "trend_cycles": trend["cycles"],
            "trend_first_cycle": trend["first_cycle"],
            "trend_last_cycle": trend["last_cycle"],
            "knee_trend_index": _trend_index(
                trend, knee.cycle if knee and knee.detected else None),
            # 이탈이 시작되는 곳도 함께 보낸다 (ADR 0021).  point 하나만 보내
            # 놓고 화면이 그것을 "급감 시작" 이라고 적으면 화면이 거짓을
            # 말하는 것이다 (Codex #8).
            "knee_onset_cycle": (knee.onset_cycle
                                 if knee and knee.detected else None),
            "knee_onset_trend_index": _trend_index(
                trend, knee.onset_cycle if knee and knee.detected else None),
            "sample_id": sample.id,
            "sample_name": sample.name,
            # 표의 기본 정렬 기준.  화면이 서버가 준 순서를 그대로 그리므로
            # 값 자체도 함께 보낸다 -- 순서만 보내면 화면 쪽에서 다시 묶거나
            # 거르는 날 조용히 이름순으로 돌아간다.
            "uploaded_at": (newest[sample.id].isoformat()
                            if sample.id in newest else None),
            "group_id": sample.group_id,
            # The group's own name, so the board can show it without a second
            # request and can count cells per group without asking the server
            # again for every chip.
            "group_name": sample.group.name if sample.group else "",
            # 소그룹이면 그 위 그룹의 이름도.  "3차" 만으로는 어느 실험의
            # 3차인지 알 수 없고, 소그룹 이름은 실험마다 되풀이된다
            # (ADR 0025 -- 셀은 언제나 잎 노드에 있다).
            "group_parent_name": _parent_name(session, sample.group),
            "group_color": sample.group.color if sample.group else "",
            "cathode_type": sample.cathode_type,
            "c_rate": sample.c_rate,
            "temperature_c": sample.temperature_c,
            "test_date": sample.test_date,
            "state": report.state,
            "state_confidence": report.state_confidence,
            "in_progress_cycle": report.in_progress_cycle,
            "cycles_complete": report.cycles_complete,
            "reported_cycle": report.reported.cycle if report.reported else None,
            "discharge_capacity": normalized(
                report.reported.discharge_mah, cell, used) if report.reported else None,
            "discharge_capacity_mah": report.reported.discharge_mah if report.reported else None,
            "retention_pct": report.retention_pct,
            "reference_cycle": report.reference.cycle if report.reference else None,
            "reference_available": report.reference_available,
            # 메인 1번과 그 앞 (ADR 0049) -- 화면이 knee·사이클 번호를 메인 번호로.
            "phases": phases_out(plan),
            "initial_coulombic_efficiency": report.initial_coulombic_efficiency,
            # `null` for anything but a confirmed knee collapsed the four
            # states the core works to keep apart back into two, on the one
            # screen that compares cells side by side.  A cell whose knee is
            # unconfirmed for want of cycles looked exactly like a cell that
            # never bent.
            "knee_cycle": knee.cycle if knee and knee.detected else None,
            "knee_method": knee.method if knee and knee.detected else None,
            "knee_status": knee.status if knee else None,
            "knee_candidate_cycle": knee.candidate_cycle if knee else None,
            "knee_reason": knee.reason if knee else "",
            "basis": used,
            # Without this a mass-less cell's raw mAh sits in the same column
            # as the other cells' mAh/g, under one mAh/g header.
            "basis_fallback_reason": cell.missing_for(basis) if used != basis else None,
            "loading_mg_cm2": cell.loading_mg_cm2,
            "composition_label": cell.composition_compact_label,
            # 이 셀이 누구 것인지.  한 서버를 여럿이 쓰면 표에서 남의 셀과 내
            # 셀이 섞이는데, 이름이 없으면 열어 봐야 안다 (ADR 0012).
            "owner": sample.created_by or "",
        })

    # 차례는 `order_by_date_anchor` 가 정한다: **시험일을 아직 안 적은 셀이 맨
    # 위** (그 안에서 올린 때 최신순), 그 아래가 시험일 최신순.  같은 규칙을
    # 셀 라이브러리와 EIS·GITT 대시보드가 함께 쓴다 — 화면마다 차례가 다르면
    # 같은 셀을 두 화면에서 찾는 데 눈이 두 번 움직인다.
    #
    # 이름순 정렬을 먼저 해 두는 것은 **동률용**이다.  파이썬의 sort 는
    # 안정적이라 그 차례가 동률 안에 남는다 (한 key 에 `reverse=True` 로
    # 묶으면 이름까지 거꾸로 간다).
    rows.sort(key=lambda row: row["sample_name"] or "")
    rows = order_by_date_anchor(
        rows,
        anchor=lambda row: row["test_date"] or "",
        # 파일이 하나도 없는 셀(방금 만들고 아직 안 올린 셀)은 `""` 이라 제
        # 무리의 맨 아래로 간다.
        recency=lambda row: row["uploaded_at"] or "",
    )

    used_bases = {row["basis"] for row in rows}
    response_basis = next(iter(used_bases)) if len(used_bases) == 1 else basis
    return {"basis": response_basis, "basis_label": basis_label(response_basis),
            "requested_basis": basis,
            "mixed_basis": len(used_bases) > 1,
            "rows": rows}


#: Points in a dashboard sparkline.  Enough to show a knee, small enough that
#: fifty cells stay a modest payload.
_TREND_POINTS = 28


def _trend(records: list[CycleRecord], reference_cycle: int | None) -> dict:
    """Retention against the reference cycle, thinned to a drawable series."""
    usable = [r for r in records if r.discharge_capacity_mah > 0]
    if not usable:
        return {"values": [], "cycles": [], "first_cycle": None, "last_cycle": None}

    reference = next(
        (r for r in usable if r.cycle_number == reference_cycle), usable[0])
    base = reference.discharge_capacity_mah or usable[0].discharge_capacity_mah
    if not base:
        return {"values": [], "cycles": [], "first_cycle": None, "last_cycle": None}

    if len(usable) <= _TREND_POINTS:
        picked = usable
    else:
        step = (len(usable) - 1) / (_TREND_POINTS - 1)
        picked = [usable[round(i * step)] for i in range(_TREND_POINTS)]

    return {
        # 반올림해서 넣지 않는다.  보기 좋게 자르는 것은 화면이 할 일이고,
        # 여기서 자르면 그 값이 곧 그 셀의 유지율로 굳는다 -- 다른 도구와
        # 맞춰 볼 때 그 차이가 어디서 왔는지 되짚을 수 없게 된다.
        "values": [100.0 * r.discharge_capacity_mah / base for r in picked],
        # The cycle each point actually belongs to.  Without it the client can
        # only assume even spacing between the first and last, and cycles
        # 3, 4, 100 get drawn at 3, 51.5, 100 -- the shape of the fade and the
        # position of the knee marker both move.  Gaps are normal: a run
        # continues in a file nobody uploaded, or early cycles were discarded.
        "cycles": [r.cycle_number for r in picked],
        "first_cycle": picked[0].cycle_number,
        "last_cycle": picked[-1].cycle_number,
    }


def _parent_name(session: Session, group) -> str:
    """소그룹을 담고 있는 그룹의 이름.  최상위거나 그룹이 없으면 빈 문자열.

    이름만 낸다 -- 대시보드는 이것으로 "부모 · 자식" 을 적을 뿐이고, 거르기는
    이미 `group_id` 로 한다 (`group_scope()` 가 부모를 자식들로 펼친다).
    """
    if group is None or not group.parent_id:
        return ""
    parent = session.get(ExperimentGroup, group.parent_id)
    return parent.name if parent else ""


def _trend_index(trend: dict, cycle: float | None) -> int | None:
    """Where a cycle number falls inside the thinned sparkline series.

    Snapped to the nearest point that is actually in the series rather than
    interpolated: the series is thinned, so the knee's own cycle may not be one
    of the points, and interpolating across a gap puts the marker where no
    measurement exists.
    """
    cycles = trend.get("cycles") or []
    if cycle is None or len(cycles) < 2:
        return None
    if cycle < cycles[0] or cycle > cycles[-1]:
        return None
    return min(range(len(cycles)), key=lambda i: abs(cycles[i] - cycle))
