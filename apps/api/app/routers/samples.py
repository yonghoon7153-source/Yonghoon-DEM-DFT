"""Cells: their composition, their normalisation inputs, their state."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from wrdkit import BASES
from wrdkit.eis import total_resistance
from wrdkit.health import DEFAULT_REFERENCE_CYCLE

from .. import storage
from ..db import get_session
from ..deps import (
    get_sample,
    group_scope,
    order_by_date_anchor,
    resolved_cell_out,
    validate_basis,
)
from ..models import (
    CycleRecord,
    ExperimentGroup,
    GittRun,
    Run,
    Sample,
    SpectrumRecord,
)
from ..schemas import (
    ComponentOut,
    MeasurementOut,
    MeasurementsOut,
    SampleIn,
    SampleOut,
    SampleUpdate,
)
from ..services import (
    apply_composition,
    leading_records,
    phases_out,
    resolve_cell,
    sample_composition,
    sample_formation,
    sample_phase_plan,
)
from .eis import _best_fit, _fits_by_spectrum, _FitStub, _in_use, _ParameterStub

router = APIRouter(prefix="/api/samples", tags=["samples"])

VALID_STATES = {"auto", "running", "finished"}


def _impedance(session: Session, sample_id: int | None) -> tuple[int, float | None]:
    """이 셀에 붙은 스펙트럼 수와, 그중 가장 잘 맞은 피팅의 전체 저항.

    셀 라이브러리에서 임피던스는 "있다/없다" 조차 안 보였다.  저항 하나가
    붙으면 셀 목록에서 바로 견줄 수 있고, **비어 있는 것도 뜻이 된다**:
    스펙트럼 수가 0 이면 아직 안 쟀고, 0 이 아닌데 저항이 없으면 잰 것이
    아직 안 맞았다는 뜻이다 — 그 둘은 다른 다음 행동을 부른다.

    피팅은 화면과 같은 것 — 스펙트럼마다 **쓰는 맞춤** (`_best_fit`: 고른 것,
    없으면 χ² 최소, ADR 0045) — 이고, 그중 χ² 가 작은 스펙트럼부터 본다.  전에는
    모든 피팅을 χ² 로 줄 세워, 사람이 고른 맞춤 대신 옛 맞춤의 저항이 나올 수
    있었다.
    """
    if sample_id is None:
        return 0, None
    spectra = session.exec(
        select(SpectrumRecord.id).where(SpectrumRecord.sample_id == sample_id)).all()
    if not spectra:
        return 0, None
    in_use = [fit for fit in (_best_fit(session, spectrum_id) for spectrum_id in spectra)
              if fit is not None]
    return len(spectra), _lowest_total(in_use)


def _impedances(session: Session, sample_ids) -> dict[int, tuple[int, float | None]]:
    """`_impedance` 를 셀 목록 전체에 — 조회 두세 번으로 (ADR 0048 보완 2).

    셀 라이브러리는 화면 열세 곳이 부르는 요청인데, 셀마다 스펙트럼을 묻고 그
    스펙트럼마다 맞춤을 다시 물었다 (합성 셀 40 · 스펙트럼 440 에서 조회 500
    번, 목록 시간의 80 %).  답은 `_impedance` 와 같다: 스펙트럼은 id 순, 맞춤은
    `_in_use` 의 규칙으로 고른다.
    """
    wanted = sorted({int(i) for i in sample_ids if i is not None})
    by_sample: dict[int, list[int]] = {i: [] for i in wanted}
    for start in range(0, len(wanted), 500):
        for spectrum_id, owner in session.exec(
                select(SpectrumRecord.id, SpectrumRecord.sample_id).where(
                    SpectrumRecord.sample_id.in_(wanted[start:start + 500]))):
            by_sample[owner].append(spectrum_id)
    fits = _fits_by_spectrum(session, (i for ids in by_sample.values() for i in ids))
    out: dict[int, tuple[int, float | None]] = {}
    for sample_id, spectra in by_sample.items():
        spectra.sort()
        in_use = [fit for fit in (_in_use(fits.get(i, [])) for i in spectra)
                  if fit is not None]
        out[sample_id] = (len(spectra), _lowest_total(in_use) if spectra else None)
    return out


def _lowest_total(in_use) -> float | None:
    """χ² 가 작은 스펙트럼부터, 전체 저항이 나오는 첫 맞춤의 그 값."""
    for fit in sorted(in_use, key=lambda f: f.chi_squared):
        stub = _FitStub(circuit=fit.circuit, parameters=[
            _ParameterStub(**p) for p in json.loads(fit.parameters_json or "[]")])
        total = total_resistance(stub)
        if total is not None:
            return float(total)
    return None


def _out(session: Session, sample: Sample, *,
         impedance: tuple[int, float | None] | None = None,
         leading: list | None = None) -> SampleOut:
    """``impedance`` 를 주면 그 셀의 스펙트럼을 다시 묻지 않는다 (목록이 한꺼번에 센 것).

    ``leading`` 도 같다 -- 메인 1번 판정에 쓰는 앞쪽 사이클 (ADR 0049 §4).
    """
    cycles = sum(run.complete_cycle_count for run in sample.runs)
    group_name = None
    parent_name = ""
    if sample.group_id:
        group = session.get(ExperimentGroup, sample.group_id)
        group_name = group.name if group else None
        if group is not None and group.parent_id:
            parent = session.get(ExperimentGroup, group.parent_id)
            parent_name = parent.name if parent else ""
    composition = sample_composition(sample)
    # 저장된 기준 사이클과 **실제로 쓰이는** 기준 사이클은 다를 수 있다:
    # formation 이 없는 스케줄은 1번에 앵커하고 (ADR 0018), 휴지로 시작하는
    # 셀은 한 칸 밀린다 (ADR 0049).  둘 다 낸다 -- 입력란은 저장값을 보여 줘야
    # 하고, 화면 문구는 쓰이는 값을 말해야 한다.
    formation = sample_formation(sample)
    if leading is None:
        leading = leading_records(session, [sample]).get(sample.id or 0, [])
    plan = sample_phase_plan(sample, leading)
    spectrum_count, impedance_ohm = (impedance if impedance is not None
                                     else _impedance(session, sample.id))
    return SampleOut(
        **sample.model_dump(exclude={"composition_json"}),
        group_name=group_name,
        group_parent_name=parent_name,
        run_count=len(sample.runs),
        cycle_count=cycles,
        spectrum_count=spectrum_count,
        impedance_ohm=impedance_ohm,
        composition=[ComponentOut(**c) for c in composition.to_json()],
        composition_label=composition.label(),
        resolved_cell=resolved_cell_out(resolve_cell(sample)),
        reference_cycle_effective=plan.main_start,
        reference_cycle_reason=plan.reason,
        phases=phases_out(plan),
        formation=formation,
    )


@router.get("", response_model=list[SampleOut])
def list_samples(
    session: Session = Depends(get_session),
    group_id: int | None = None,
    cathode_type: str | None = None,
    process: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    c_rate: float | None = None,
    search: str | None = None,
):
    """Filter the library the way the bench does: by group, chemistry, date."""
    # 파일은 셀마다 한 번씩이 아니라 한꺼번에 (ADR 0048 보완 5).
    statement = select(Sample).options(selectinload(Sample.runs))
    if group_id is not None:
        # 상위 그룹을 고르면 소그룹의 셀도 같이 나온다 (ADR 0025).
        statement = statement.where(Sample.group_id.in_(group_scope(session, group_id)))
    if cathode_type:
        statement = statement.where(Sample.cathode_type == cathode_type)
    if process:
        statement = statement.where(Sample.process == process)
    if date_from:
        statement = statement.where(Sample.test_date >= date_from)
    if date_to:
        statement = statement.where(Sample.test_date <= date_to)
    if c_rate is not None:
        statement = statement.where(Sample.c_rate == c_rate)
    # **SQL 로 날짜 내림차순을 걸지 않는다.**  SQLite 의 `ORDER BY x DESC` 는
    # NULL 을 맨 뒤로 보내는데, 시험일을 아직 안 적은 셀이야말로 위에 있어야
    # 하는 것이다 (할 일이 남은 줄이다).  대시보드와 같은 규칙을 쓴다.
    samples = list(session.exec(statement.order_by(Sample.name)).all())
    if search:
        needle = search.lower()
        samples = [
            s for s in samples
            if needle in s.name.lower()
            or needle in (s.cathode_detail or "").lower()
            or needle in (s.notes or "").lower()
        ]
    # 무리 안의 차례는 **올린 때**다 — "방금 손댄 것" 이 곧 지금 보려는 것이고,
    # 셀 자체에는 그 시각이 없으므로 그 셀의 파일 중 가장 늦게 올라온 것으로
    # 센다.  파일이 아직 없는 셀은 `datetime.min` 이라 제 무리의 아래로 간다.
    newest: dict[int, datetime] = {}
    for run_sample_id, uploaded_at in session.exec(
            select(Run.sample_id, Run.uploaded_at).where(Run.sample_id.is_not(None))):
        if run_sample_id is None or uploaded_at is None:
            continue
        if uploaded_at > newest.get(run_sample_id, datetime.min):
            newest[run_sample_id] = uploaded_at
    samples = order_by_date_anchor(
        samples,
        anchor=lambda s: s.test_date or "",
        recency=lambda s: newest.get(s.id or 0, datetime.min),
    )
    impedances = _impedances(session, (sample.id for sample in samples))
    leading = leading_records(session, samples)
    return [_out(session, sample, impedance=impedances.get(sample.id or 0, (0, None)),
                 leading=leading.get(sample.id or 0, []))
            for sample in samples]


@router.get("/facets")
def sample_facets(session: Session = Depends(get_session)):
    """Distinct values for the filter controls, so the UI need not guess."""
    samples = session.exec(select(Sample)).all()

    def distinct(attribute: str) -> list:
        values = {getattr(s, attribute) for s in samples}
        return sorted(v for v in values if v not in (None, ""))

    return {
        "cathode_type": distinct("cathode_type"),
        "cathode_detail": distinct("cathode_detail"),
        "process": distinct("process"),
        "electrolyte": distinct("electrolyte"),
        "anode": distinct("anode"),
        "c_rate": distinct("c_rate"),
        "temperature_c": distinct("temperature_c"),
        "test_date": distinct("test_date"),
        "bases": list(BASES),
    }


@router.post("", response_model=SampleOut, status_code=201)
def create_sample(payload: SampleIn, session: Session = Depends(get_session)):
    if not payload.name.strip():
        raise HTTPException(422, "sample name cannot be empty")
    if payload.declared_state not in VALID_STATES:
        raise HTTPException(422, f"declared_state must be one of {sorted(VALID_STATES)}")
    values = payload.model_dump(exclude={"composition", "composition_text"})
    values["name"] = payload.name.strip()
    if "reference_cycle" in payload.model_fields_set:
        # 스키마 기본값 3 도 model_dump 에 실려 오므로, 보낸 값과 기본값은
        # model_fields_set 으로만 구별된다.  적어 두지 않으면 formation 없는
        # 스케줄이 POST 로 준 기준을 영원히 1 로 덮어쓴다 (ADR 0018).
        values["reference_cycle_source"] = "user"
    sample = Sample(**values)
    apply_composition(sample, payload.composition, payload.composition_text,
                      explicit_wt_percent=payload.active_wt_percent is not None)
    session.add(sample)
    session.commit()
    session.refresh(sample)
    return _out(session, sample)


@router.get("/{sample_id}", response_model=SampleOut)
def read_sample(sample_id: int, session: Session = Depends(get_session)):
    return _out(session, get_sample(session, sample_id))


@router.patch("/{sample_id}", response_model=SampleOut)
def update_sample(sample_id: int, payload: SampleUpdate,
                  session: Session = Depends(get_session)):
    """Correcting a mass here re-normalises every reading instantly (ADR 0001)."""
    sample = get_sample(session, sample_id)
    sent = payload.model_dump(exclude_unset=True)
    values = payload.model_dump(exclude_unset=True,
                                exclude={"clear", "composition", "composition_text"})
    if "declared_state" in values and values["declared_state"] not in VALID_STATES:
        raise HTTPException(422, f"declared_state must be one of {sorted(VALID_STATES)}")
    # POST refuses an empty name; PATCH has to refuse it too.  A blank name
    # leaves a row that is a link with nothing to click on every screen, and
    # nothing else identifies the cell -- the id is not shown anywhere.
    if "name" in values:
        name = (values["name"] or "").strip()
        if not name:
            raise HTTPException(422, "sample name cannot be empty")
        values["name"] = name
    reference = values.get("reference_cycle")
    if reference is not None and reference < 1:
        raise HTTPException(422, "reference_cycle must be 1 or greater")
    if reference is not None:
        # 사람이 친 값이라고 적어 둔다.  저장된 3 이 기본값인지 입력인지
        # 구별되지 않으면, formation 없는 스케줄이 그것을 영원히 1 로
        # 덮어쓴다 (ADR 0018).
        values["reference_cycle_source"] = "user"
    for key, value in values.items():
        setattr(sample, key, value)
    # Clearing happens first so a request that drops a hand-typed wt% and
    # sends a composition in the same breath ends with the composition's
    # value stored, not a null.
    for field in payload.clear:
        if field == "composition":
            sample.composition_json = ""
        elif field == "reference_cycle":
            # 고정 해제이지 NULL 이 아니다.  컬럼은 NOT NULL 이고 SampleOut 도
            # int 라 None 은 500 이 된다.  기본값으로 되돌리고 출처를 지워서
            # 자동 해석(기본 3, formation 없으면 1)이 다시 일하게 한다.
            sample.reference_cycle = DEFAULT_REFERENCE_CYCLE
            sample.reference_cycle_source = ""
        elif hasattr(sample, field):
            setattr(sample, field, None)
    if "composition" in sent or "composition_text" in sent:
        apply_composition(sample, payload.composition, payload.composition_text,
                          explicit_wt_percent="active_wt_percent" in sent)
    sample.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    session.add(sample)
    session.commit()
    session.refresh(sample)
    return _out(session, sample)


@router.delete("/{sample_id}", status_code=204)
def delete_sample(sample_id: int, session: Session = Depends(get_session),
                  delete_runs: bool = Query(False,
                                            description="also delete the sample's files")):
    """Detach the sample's runs by default; the uploads themselves are never removed."""
    sample = get_sample(session, sample_id)
    runs = session.exec(select(Run).where(Run.sample_id == sample_id)).all()
    for run in runs:
        if delete_runs:
            for cycle in session.exec(
                    select(CycleRecord).where(CycleRecord.run_id == run.id)).all():
                session.delete(cycle)
            # Same promise as DELETE /api/runs/{id}: the row goes, the parse
            # cache goes with it (the original .wrd stays).  Without this the
            # npz -- megabytes per file, and the largest thing we write -- is
            # orphaned the moment its run id stops resolving.
            storage.drop_run_cache(run.id)
            session.delete(run)
        else:
            run.sample_id = None
            session.add(run)
    # Spectra too.  A row left pointing at a deleted sample id is a live wire:
    # SQLite reuses row ids, so the next cell created inherited the dead
    # cell's impedance as its own measurement (review #9).  Detach, never
    # delete -- the spectrum is a measurement in its own right.
    for spectrum in session.exec(
            select(SpectrumRecord).where(SpectrumRecord.sample_id == sample_id)).all():
        spectrum.sample_id = None
        session.add(spectrum)
    session.delete(sample)
    session.commit()


@router.get("/{sample_id}/bases")
def sample_bases(sample_id: int, session: Session = Depends(get_session),
                 basis: str = Query("mAh")):
    """Which capacity axes this sample can currently express, and why not."""
    validate_basis(basis)
    sample = get_sample(session, sample_id)
    return resolved_cell_out(resolve_cell(sample)).model_dump()


# --------------------------------------------------------------------------
# 이 셀에 무엇이 붙어 있나
# --------------------------------------------------------------------------
def _frequency_span(record: SpectrumRecord) -> str:
    """`7 MHz–10 mHz`.  둘 중 하나라도 없으면 빈 문자열이다 (§0.4)."""
    start, end = record.frequency_start_hz, record.frequency_end_hz
    if start is None or end is None:
        return ""
    return f"{_hz(start)}–{_hz(end)}"


def _hz(value: float) -> str:
    for scale, unit in ((1e6, "MHz"), (1e3, "kHz"), (1.0, "Hz"), (1e-3, "mHz")):
        if abs(value) >= scale:
            return f"{value / scale:g} {unit}"
    return f"{value:g} Hz"


@router.get("/{sample_id}/measurements", response_model=MeasurementsOut)
def sample_measurements(sample_id: int, session: Session = Depends(get_session)):
    """이 셀의 충방전·임피던스·GITT 를 한 번에.

    세 섹션은 서로 독립이지만 셀은 하나다.  같은 셀을 세 번 재 놓고 세 화면을
    따로 열어야 한다면 그건 나눈 것이 아니라 흩어 놓은 것이다.  각 상세
    페이지가 이 한 번의 물음으로 "이 셀의 다른 측정" 을 그린다.

    붙어 있지 않은 측정은 여기 없다.  `sample_id` 가 비어 있는 파일은 이름이
    비슷해도 같은 셀이라고 단정하지 않는다 -- 이름은 기록이지 관계가 아니다.
    """
    sample = session.get(Sample, sample_id)
    if sample is None:
        raise HTTPException(404, f"sample {sample_id} not found")

    runs = session.exec(
        select(Run).where(Run.sample_id == sample_id)
        .order_by(Run.start_time, Run.id)).all()
    spectra = session.exec(
        select(SpectrumRecord).where(SpectrumRecord.sample_id == sample_id)).all()
    spectra = sorted(spectra, key=lambda r: (r.at_cycle is None,
                                             r.at_cycle if r.at_cycle is not None else 0,
                                             r.uploaded_at, r.sweep_index))
    gitt = session.exec(
        select(GittRun).where(GittRun.sample_id == sample_id)
        .order_by(GittRun.start_time, GittRun.id)).all()

    return MeasurementsOut(
        sample_id=sample_id,
        sample_name=sample.name,
        cycling=[MeasurementOut(
            kind="cycling", id=run.id or 0,
            name=run.original_name or f"run {run.id}",
            detail=(f"{run.complete_cycle_count} 사이클"
                    if run.complete_cycle_count else "사이클 없음"),
            measured_at=run.start_time,
        ) for run in runs],
        eis=[MeasurementOut(
            kind="eis", id=record.id or 0,
            name=record.name or record.original_name,
            # 스윕이 여럿인 파일은 몇 번째인지가 곧 SOC 다 (ADR 0022).
            detail=" · ".join(part for part in (
                _frequency_span(record),
                f"{record.sweep_index}/{record.sweep_count}"
                if record.sweep_count > 1 else "",
                record.purpose,
            ) if part),
            measured_at=record.measured_at,
        ) for record in spectra],
        gitt=[MeasurementOut(
            kind="gitt", id=record.id or 0,
            name=record.name or record.original_name,
            detail=f"펄스 {record.n_pulses}개",
            measured_at=record.start_time,
        ) for record in gitt],
    )
