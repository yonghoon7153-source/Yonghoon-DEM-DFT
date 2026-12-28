"""Request and response shapes.

Capacity fields carry the basis they were computed in, so the client never
has to guess whether a number is mAh or mAh/g.
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, Field, field_validator

from wrdkit import BASES, Basis


class GroupIn(BaseModel):
    name: str
    #: 이 그룹을 담을 상위 그룹.  None 이면 최상위 그룹이다 (ADR 0025).
    parent_id: int | None = None
    description: str = ""
    color: str = ""


class GroupUpdate(BaseModel):
    """Every field optional -- a PATCH only touches what it names.

    ``GroupIn`` cannot serve here: its defaults are real values, so
    ``model_dump()`` turns "you did not mention description" into "set
    description to the empty string" and a colour-only edit wipes the text
    somebody wrote.
    """

    name: str | None = None
    #: 여기만 ``null`` 이 뜻을 갖는다: "최상위로 꺼내라".  나머지 세 열은
    #: NOT NULL 이라 아래 검사기가 막는다.
    parent_id: int | None = None
    description: str | None = None
    color: str | None = None

    @field_validator("name", "description", "color")
    @classmethod
    def _no_explicit_null(cls, value: str | None) -> str | None:
        """`null` is not the same as leaving a field out.

        Omitting a field means "keep it".  These columns are NOT NULL, so
        writing None reaches SQLite as an IntegrityError and the client sees a
        500 for what is really bad input.  Clearing a field is what the empty
        string is for, and that already works.
        """
        if value is None:
            raise ValueError('send "" to clear this field, or omit it to keep it')
        return value


class GroupOut(BaseModel):
    id: int
    name: str
    parent_id: int | None = None
    #: 상위 그룹 이름.  화면이 그룹 목록만 받고도 "부모 · 자식" 을 그릴 수
    #: 있도록 같이 낸다 -- 안 그러면 매 행마다 그룹을 한 번 더 물어야 한다.
    parent_name: str = ""
    subgroup_count: int = 0
    description: str
    color: str
    created_at: datetime
    updated_at: datetime
    #: 소그룹에 든 셀까지 센다.  그래야 드롭다운의 수와 그걸 골랐을 때 보이는
    #: 목록이 같다 -- 상위 그룹은 제 셀을 하나도 직접 갖지 않을 수 있다.
    sample_count: int = 0
    run_count: int = 0
    created_by: str = ""
    updated_by: str = ""


# --- 물리량 입력의 문지기 ------------------------------------------------------
#
# 여기가 데이터 계약의 입구다.  음수 질량, NaN, 800 wt% 는 wrdkit 이 뒤에서
# 걸러 주더라도 DB 에는 그대로 남고, 나중에 조회할 때마다 같은 잘못된 수를
# 다시 만들어 낸다.  raw 만 저장한다는 원칙(ADR 0001)은 저장된 raw 가 물리적으로
# 가능한 값일 때만 성립한다.
#
# allow_inf_nan=False 가 핵심이다.  JSON 의 NaN 은 파이썬 float 로 조용히
# 들어와서 모든 산술을 NaN 으로 물들이고, 화면에는 빈칸으로 보인다.
PositiveMass = Annotated[float, Field(gt=0, allow_inf_nan=False)]
NonNegativeMass = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Percent = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]
PositiveLength = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Finite = Annotated[float, Field(allow_inf_nan=False)]


class ComponentIn(BaseModel):
    """One ingredient of the electrode film."""

    name: str
    #: 0 wt% is legitimate -- a formulation that lists PTFE at zero is
    #: recording that it has none, and that record is worth keeping.
    wt_percent: Percent = 0.0
    role: str = "other"


class ComponentOut(BaseModel):
    """What comes back, with no input bounds attached.

    Inheriting ``ComponentIn`` looked tidy and made the API unable to show a
    row it had itself stored before the bounds existed: a composition saved
    with wt% 150 then failed *output* validation, so GET /samples/{id} 500'd
    and the one screen that could correct the value refused to open.  Input is
    where a contract is enforced; output has to be able to describe what is
    already there.
    """

    name: str
    wt_percent: float = 0.0
    role: str = "other"


class ActivityOut(BaseModel):
    """One line of "누가 무엇을 했는지".

    ``actor`` is a display name nobody verified (ADR 0012); "" means the
    person did not say who they were, or the row predates the feature.
    """

    id: int
    at: datetime
    actor: str = ""
    action: str = ""
    entity: str = ""
    entity_id: int | None = None
    #: What it was called at the time -- kept so a deleted thing is still
    #: readable, which is exactly when somebody goes looking for it.
    label: str = ""
    fields: list[str] = Field(default_factory=list)


class PresetSettings(BaseModel):
    """Cell settings a preset may carry.

    These are properties of the *build*, not of the individual cell: the same
    recipe is punched with the same die, rated at the same nominal specific
    capacity, and cycled against the same counter electrode.  Masses are
    deliberately absent -- they are measured per cell, and a preset that
    carried one would put it silently under another cell's mAh/g (ADR 0010).

    Every field is optional and ``None`` means "this preset does not carry
    it", so applying leaves that field alone rather than clearing it.
    """

    area_cm2: PositiveLength | None = None
    diameter_mm: PositiveLength | None = None
    thickness_um: PositiveLength | None = None
    nominal_specific_capacity_mah_g: PositiveMass | None = None
    reference_electrode: str | None = None
    reference_offset_v: Finite | None = None

    def filled(self) -> dict[str, Any]:
        """Only the settings actually set, ready to PATCH onto a sample."""
        return {key: value for key, value in self.model_dump().items()
                if value is not None and value != ""}


class CompositionPresetIn(BaseModel):
    name: str
    composition: list[ComponentIn] = Field(default_factory=list)
    settings: PresetSettings = Field(default_factory=PresetSettings)
    #: Replace a preset that already has this name.  Off by default: saving
    #: over somebody's recipe is a deliberate act, not a side effect of
    #: reusing a name.
    overwrite: bool = False


class CompositionPresetOut(BaseModel):
    id: int
    name: str
    created_by: str = ""
    updated_by: str = ""
    #: ``AM:SE:VGCF = 80:17:3`` -- the blend, as a lab says it.
    text: str
    #: What the dropdown shows: ``이름 · AM:SE:VGCF = 80:17:3``.
    label: str
    composition: list[ComponentOut] = Field(default_factory=list)
    settings: PresetSettings = Field(default_factory=PresetSettings)
    created_at: datetime
    updated_at: datetime


class CellSpecIn(BaseModel):
    """The inputs that turn mAh into mAh/g and mAh/cm2."""

    #: The blend, component by component.  Takes precedence over
    #: ``composition_text`` when both are sent.
    composition: list[ComponentIn] | None = None
    #: The shorthand a researcher types: ``AM:SE:VGCF:PTFE = 80:17:3:0``.
    composition_text: str | None = None
    total_mass_mg: PositiveMass | None = None
    #: Zero is meaningful here: a free-standing film has no collector.
    current_collector_mass_mg: NonNegativeMass | None = None
    active_wt_percent: Percent | None = None
    active_mass_mg: PositiveMass | None = None
    area_cm2: PositiveLength | None = None
    diameter_mm: PositiveLength | None = None
    thickness_um: PositiveLength | None = None
    nominal_specific_capacity_mah_g: PositiveMass | None = None
    #: "Li" | "Li-In" | "LTO" | "" (기록 그대로)
    reference_electrode: str | None = None
    #: 직접 특성화한 오프셋. 표보다 우선한다.
    reference_offset_v: Finite | None = None


class SampleIn(CellSpecIn):
    name: str
    group_id: int | None = None
    test_date: str | None = None
    cathode_type: str = ""
    cathode_detail: str = ""
    anode: str = ""
    electrolyte: str = ""
    process: str = ""
    notes: str = ""
    temperature_c: Finite | None = None
    pressure_mpa: NonNegativeMass | None = None
    cutoff_upper_v: Finite | None = None
    cutoff_lower_v: Finite | None = None
    c_rate: PositiveMass | None = None
    c_rate_formation: PositiveMass | None = None
    #: Cycle numbering starts at 1; cycle 0 does not exist.
    reference_cycle: int = Field(3, ge=1)
    declared_state: str = "auto"


class SampleUpdate(BaseModel):
    """Every field optional -- a PATCH only touches what it names."""

    composition: list[ComponentIn] | None = None
    composition_text: str | None = None
    name: str | None = None
    group_id: int | None = None
    test_date: str | None = None
    cathode_type: str | None = None
    cathode_detail: str | None = None
    anode: str | None = None
    electrolyte: str | None = None
    process: str | None = None
    notes: str | None = None
    total_mass_mg: PositiveMass | None = None
    #: Zero is meaningful here: a free-standing film has no collector.
    current_collector_mass_mg: NonNegativeMass | None = None
    active_wt_percent: Percent | None = None
    active_mass_mg: PositiveMass | None = None
    area_cm2: PositiveLength | None = None
    diameter_mm: PositiveLength | None = None
    thickness_um: PositiveLength | None = None
    nominal_specific_capacity_mah_g: PositiveMass | None = None
    #: "Li" | "Li-In" | "LTO" | "" (기록 그대로)
    reference_electrode: str | None = None
    #: 직접 특성화한 오프셋. 표보다 우선한다.
    reference_offset_v: Finite | None = None
    temperature_c: Finite | None = None
    pressure_mpa: NonNegativeMass | None = None
    cutoff_upper_v: Finite | None = None
    cutoff_lower_v: Finite | None = None
    c_rate: PositiveMass | None = None
    # POST 와 같은 제약이어야 한다.  한쪽만 걸어 두면 저장할 때는 막히는
    # 값이 고칠 때는 통과해, 결국 같은 잘못된 수가 DB 에 들어간다.
    c_rate_formation: PositiveMass | None = None
    reference_cycle: int | None = None
    declared_state: str | None = None
    #: Send null explicitly to clear a numeric field.
    clear: list[str] = Field(default_factory=list)


class ResolvedCellOut(BaseModel):
    active_mass_g: float | None = None
    active_wt_percent: float | None = None
    composition: list[ComponentOut] = Field(default_factory=list)
    composition_label: str = ""
    composition_compact_label: str = ""
    composition_problems: list[str] = Field(default_factory=list)
    area_cm2: float | None = None
    volume_cm3: float | None = None
    loading_mg_cm2: float | None = None
    nominal_capacity_mah: float | None = None
    nominal_specific_capacity_mah_g: float | None = None
    available_bases: list[str] = Field(default_factory=list)
    unavailable: dict[str, str] = Field(default_factory=dict)
    notes: dict[str, str] = Field(default_factory=dict)


class CyclePhasesOut(BaseModel):
    """메인 1번(= 기준 사이클)과 그 앞 (ADR 0049).

    화면이 번호를 다시 매기는 데 필요한 것 전부다 -- knee 처럼 행이 아닌 자리에
    나오는 사이클 번호도 이것으로 F1 · 1 · 2 로 바꾼다 (``lib/cycleplan.ts``).
    """

    #: 메인 1번의 파일 번호.
    main_start: int
    #: ``user`` | ``formationless`` | ``currents`` | ``default``.
    reason: str = "default"
    #: 메인 앞의 충방전 사이클 (F1, F2 …) 과 휴지뿐인 사이클의 파일 번호.
    formation: list[int] = []
    rest: list[int] = []


class SampleOut(BaseModel):
    id: int
    name: str
    #: 이 셀의 파일이 마지막으로 올라온 때 (똑같은 파일을 다시 올린 것도).  파일이
    #: 없으면 ``None``.  폴더가 지난번에 본 뒤로 갱신된 셀을 이것으로 안다.
    uploaded_at: datetime | None = None
    group_id: int | None
    group_name: str | None = None
    #: 그룹이 소그룹이면 그 위 그룹의 이름.  최상위 그룹이면 빈 문자열이다.
    group_parent_name: str = ""
    test_date: str | None
    cathode_type: str
    cathode_detail: str
    anode: str
    electrolyte: str
    process: str
    notes: str
    total_mass_mg: float | None
    current_collector_mass_mg: float | None
    active_wt_percent: float | None
    active_mass_mg: float | None
    area_cm2: float | None
    diameter_mm: float | None
    thickness_um: float | None
    nominal_specific_capacity_mah_g: float | None
    # The counter electrode and its offset were stored and never sent back, so
    # the editor's 기준전극 select re-opened on "환산 안 함" for a cell saved as
    # Li-In -- and looked clean while doing it, because `dirty` compares the
    # draft against exactly this field.  0.62 V is the difference between a
    # 4.40 V cutoff and a 3.78 V one.
    reference_electrode: str = ""
    reference_offset_v: float | None = None
    composition: list[ComponentOut] = Field(default_factory=list)
    composition_label: str = ""
    temperature_c: float | None
    pressure_mpa: float | None
    cutoff_upper_v: float | None
    cutoff_lower_v: float | None
    c_rate: float | None
    c_rate_formation: float | None
    reference_cycle: int
    #: 저장된 값이 아니라 **실제로 쓰이는** 기준 사이클과 그 이유 (ADR 0018).
    #: ``user`` | ``formationless`` | ``currents`` | ``default``.  formation 이 없는 스케줄은
    #: 1번에 앵커하고, 사람이 입력한 값은 언제나 그대로다.
    reference_cycle_effective: int = 3
    reference_cycle_reason: str = "default"
    #: 그 판정의 전부 -- 화성·휴지 사이클까지 (ADR 0049).
    phases: CyclePhasesOut | None = None
    #: 스케줄이 말하는 formation 유무 -- ``yes`` | ``no`` | ``unclear``.
    formation: str = "unclear"
    declared_state: str
    created_at: datetime
    updated_at: datetime
    run_count: int = 0
    cycle_count: int = 0
    #: 이 셀에 붙은 임피던스 스펙트럼 수와, 그중 가장 잘 맞은 피팅의 전체 저항.
    #: **비어 있는 것도 뜻이 된다**: 스펙트럼이 0 이면 아직 안 쟀고, 0 이 아닌데
    #: 저항이 없으면 잰 것이 아직 안 맞았다 — 다음 행동이 다르다.
    spectrum_count: int = 0
    impedance_ohm: float | None = None
    resolved_cell: ResolvedCellOut
    created_by: str = ""
    updated_by: str = ""


class RunOut(BaseModel):
    id: int
    sample_id: int | None
    sample_name: str | None = None
    original_name: str
    sha256: str
    size_bytes: int
    uploaded_at: datetime
    #: 누가 올렸는지.  파일 카드에 이름이 붙는 이유다 — 20 MB 짜리가 열 개
    #: 쌓이면 "이거 누가 올린 거지" 가 첫 질문이 된다.
    created_by: str = ""
    #: 똑같은 파일이 다시 올라온 마지막 때와 올린 사람.  없었으면 ``None``.
    reuploaded_at: datetime | None = None
    reuploaded_by: str = ""
    device_model: str
    serial_no: str
    channel: int | None
    app_version: str
    firmware_version: str
    start_time: datetime | None
    end_time: datetime | None
    row_count: int
    cycle_count: int
    complete_cycle_count: int
    unit_coulomb: bool
    data_format: int
    instrument_path: str
    schedule_path: str
    cycle_offset: int
    cycle_offset_source: str
    #: 같은 계측을 더 길게 담은 파일의 id — 이 파일은 그것에 포함된다.
    #: 목록에는 남지만 셀의 사이클 표에서는 빠진다 (ADR 0032).
    superseded_by: int | None = None
    parse_error: str
    schedule: dict[str, Any] = Field(default_factory=dict)
    #: 이 업로드가 셀에 무엇을 했는가 -- **올린 답에만** 실린다 (ADR 0032).
    #:
    #: ``new`` 새 계측이다 | ``extended`` 같은 계측의 더 긴 파일이라 앞서 올린 것을
    #: 대신한다 | ``attached`` 셀 없이 올라와 있던 같은 파일을 이번에 셀에 붙였다 |
    #: ``covered`` 같은 계측을 그만큼 담은 파일이 이미 있어 셀은 그대로다 |
    #: ``duplicate`` 바이트까지 같은 파일이 이미 있다.
    #:
    #: 뒤의 둘은 화면에서 바뀌는 것이 없다.  그렇다고 말하지 않으면 올린 사람은
    #: 인식이 안 된 줄 안다 (랩 2026-12-28).
    outcome: str = ""
    #: 이 업로드가 ``new_cell`` 로 셀을 만들었는가.  파일이 이미 다른 셀에 있으면
    #: 만들지 않는다 -- 빈 셀이 남기 때문이다 (ADR 0024 보완).
    cell_created: bool = False
    #: 그 계측이 지금 셀에 보여 주는 완료 사이클 수.
    active_cycles: int | None = None
    #: 올리기 전에 보여 주던 수 -- ``extended`` 일 때만.
    before_cycles: int | None = None


class ReparseFailure(BaseModel):
    run_id: int
    name: str
    #: 왜 못 읽었나.  "실패 1건" 만 세면 어느 파일인지 알 길이 없다.
    reason: str


class RefitAllOut(BaseModel):
    """맞춤을 전부 다시 한 결과.  실패는 세는 것이 아니라 **이름을 적는다.**"""
    total: int
    refitted: int
    #: 다시 맞췄지만 **수렴하지 않은** 것.  덮어쓰지 않고 옛 행을 남긴 수다 —
    #: 새 규칙으로는 미결정이지만 값은 그대로 보인다.
    not_converged: int = 0
    failed: list[ReparseFailure] = []


class ReparseAllOut(BaseModel):
    """전부 다시 읽은 결과.  실패는 세는 것이 아니라 **이름을 적는다.**"""
    total: int
    reparsed: int
    failed: list[ReparseFailure] = []


class RunUpdate(BaseModel):
    sample_id: int | None = None
    cycle_offset: int | None = None
    detach_sample: bool = False


class CycleOut(BaseModel):
    #: 파일 번호 (offset 적용).  API 에 사이클을 말할 때는 언제나 이것이다.
    cycle: int
    cycle_index: int
    run_id: int
    #: 화면 번호 (ADR 0049): 메인은 ``"1"`` ``"2"`` …, 그 앞은 ``"F1"`` … 과 ``"휴지"``.
    label: str = ""
    #: ``main`` | ``formation`` | ``rest``.
    phase: str = "main"
    #: 메인 몇 번째인가 -- 메인 앞이면 None.
    main_cycle: int | None = None
    charge_capacity: float | None
    discharge_capacity: float | None
    charge_capacity_mah: float | None
    discharge_capacity_mah: float | None
    coulombic_efficiency: float | None
    energy_efficiency: float | None
    charge_energy_mwh: float | None
    discharge_energy_mwh: float | None
    mean_charge_voltage: float | None
    mean_discharge_voltage: float | None
    voltage_hysteresis: float | None
    voltage_max: float | None
    voltage_min: float | None
    retention_pct: float | None = None
    #: Step against the most recent *complete* cycle before this one, in the
    #: table's basis.  Retention answers "how much is left against cycle 3";
    #: this answers "how much went this cycle", and the two are not
    #: interchangeable -- a cell can hold 92 % for forty cycles and then drop
    #: four points in one, which a retention column renders as the same small
    #: step formation makes at the start.
    discharge_delta: float | None = None
    charge_delta: float | None = None
    #: The same discharge step as a percentage of that base cycle.  None when
    #: the base is zero: the relative change from nothing is undefined, not
    #: enormous.
    discharge_delta_pct: float | None = None
    #: Which cycle the step was measured against, and how many cycle numbers
    #: back that is.  A gap means the step covers several cycles' fade -- 1 is
    #: adjacent.  Both are None/0 when there is no base yet.
    delta_base_cycle: int | None = None
    delta_span: int = 0
    #: ``discharge_delta / delta_span`` -- the honest per-cycle rate when
    #: cycles are missing from the record.
    discharge_delta_per_cycle: float | None = None
    c_rate: float | None = None
    temperature_mean: float | None = None
    duration_h: float
    n_points: int
    complete: bool


class PartialCycleOut(BaseModel):
    """A cycle that exists in the record but carries no cycle-level numbers.

    The table hides these on purpose -- a truncated cycle's capacity is
    whatever had accumulated when the file stopped, and printing it puts a
    point on the fade curve that drops for no physical reason.  Hiding the
    *row* also hid the *fact*, though, and a screen of em-dashes with no
    explanation reads as a parse failure.  This says they are there and why
    they are empty, without quoting a number.
    """

    cycle: int
    run_id: int
    #: ``truncated`` | ``no_discharge`` | ``no_charge`` | ``no_steps`` | ``""``
    #: (unknown -- written before the parser recorded a reason).
    reason: str
    has_charge: bool
    has_discharge: bool
    #: 화면 번호 (ADR 0049) -- 숫자 없는 사이클도 고르개에서 같은 이름으로 부른다.
    label: str = ""
    phase: str = "main"


class CycleTableOut(BaseModel):
    basis: str
    basis_label: str
    requested_basis: str
    basis_fallback_reason: str | None = None
    #: What was asked for, and what the retention column is really anchored to.
    #: They differ when the reference cycle is not in the record (ADR 0004).
    reference_cycle: int | None = None
    #: 그 기준을 누가 정했나 (ADR 0018): ``user`` | ``formationless`` |
    #: ``default``.  1번에 앵커한 표를 보고 "왜 3번이 아니지" 를 묻게 두지 않는다.
    reference_cycle_reason: str = "default"
    reference_cycle_used: int | None = None
    reference_available: bool = True
    retention_note: str = ""
    #: 메인 1번과 그 앞 (ADR 0049).  파일 하나만 볼 때도 셀 전체로 판정한다.
    phases: CyclePhasesOut | None = None
    resolved_cell: ResolvedCellOut
    cycles: list[CycleOut]
    #: Cycles left out of ``cycles`` because they carry no numbers.  Always
    #: reported, whatever ``complete_only`` says -- their existence is not a
    #: number, and hiding it is what made an empty table unreadable.
    partial_cycles: list[PartialCycleOut] = []


class ProfileSeriesOut(BaseModel):
    cycle: int
    branch: str
    basis: str
    points: int
    capacity: list[float]
    voltage: list[float]
    run_id: int
    label: str
    #: Why this one curve is not in the requested unit, when it is not.
    basis_fallback_reason: str | None = None
    #: False when this curve comes from a cycle with no cycle-level numbers.
    #: The trace itself is measured data and worth drawing; what it must not do
    #: is sit on the plot looking like a finished cycle.
    complete: bool = True
    #: Why, when it is not complete.  Same codes as ``PartialCycleOut``.
    incomplete_reason: str = ""


class ProfileOut(BaseModel):
    basis: str
    basis_label: str
    requested_basis: str
    resolved_cell: ResolvedCellOut
    series: list[ProfileSeriesOut]
    #: 실제로 그린 사이클 번호들.  `cycles=all` 은 골라 뽑을 수 있으므로
    #: (아래 `cycles_note`), 무엇이 그려졌는지는 요청만 봐서는 알 수 없다.
    cycles: list[int] = []
    #: 전부를 그리지 못했을 때 무엇을 어떻게 골랐는지 한 줄.  비어 있으면
    #: 고른 것이 곧 전부다 -- 조용히 줄이지 않는다.
    cycles_note: str = ""
    #: True when the curves are not all in the same unit, so one axis label
    #: cannot describe them and the client has to annotate each curve.
    mixed_basis: bool = False


class DqdvSeriesOut(BaseModel):
    """One branch's dQ/dV, and what it was computed with.

    ``voltage_step`` and ``smoothing`` ride along because they change the
    curve: smoothing lowers and widens a peak, so peak *heights* only compare
    between curves built the same way (ADR 0013).

    A curve that could not be computed still comes back -- empty, with
    ``reason``.  Dropping it would leave a cycle missing from the plot with
    nothing on screen to say why.
    """

    cycle: int
    branch: str
    basis: str
    points: int
    voltage: list[float]
    #: mAh/V, or (mAh/g)/V etc. once normalised.  Negative on discharge, which
    #: is the answer and not a bug: capacity rises while voltage falls.
    dqdv: list[float]
    run_id: int
    label: str
    voltage_step: float
    smoothing: int
    #: Which filter ran, and its polynomial order when that filter is
    #: Savitzky-Golay.  Peak *heights* only compare between curves whose
    #: window, filter and order all match, so all three travel with the
    #: numbers (ADR 0015).
    smoother: str = "moving"
    poly_order: int = 2
    #: Samples excluded by the monotonic filter -- the CV hold and any
    #: noise-driven backtracking.
    points_dropped: int = 0
    reason: str = ""


class DqdvOut(BaseModel):
    basis: str
    basis_label: str
    requested_basis: str
    resolved_cell: ResolvedCellOut
    series: list[DqdvSeriesOut]
    #: 실제로 그린 사이클 번호들.  `cycles=all` 은 골라 뽑을 수 있으므로
    #: (아래 `cycles_note`), 무엇이 그려졌는지는 요청만 봐서는 알 수 없다.
    cycles: list[int] = []
    #: 전부를 그리지 못했을 때 무엇을 어떻게 골랐는지 한 줄.  비어 있으면
    #: 고른 것이 곧 전부다 -- 조용히 줄이지 않는다.
    cycles_note: str = ""
    voltage_step: float
    smoothing: int
    smoother: str = "moving"
    poly_order: int = 2
    mixed_basis: bool = False


class DvdqSeriesOut(BaseModel):
    """One branch's dV/dQ, and what it was computed with.

    The sibling of ``DqdvSeriesOut`` and deliberately its mirror image: the
    x axis is capacity, the y axis is V per capacity, and the useful reading is
    the **distance between two peaks**, which is the capacity between two stage
    boundaries (ADR 0015).

    ``capacity_step`` is the resolved grid spacing in the series' own capacity
    unit.  It is reported rather than assumed because the default step is a
    fraction of each branch's own span, so two cells do not share a grid unless
    the caller pinned one.
    """

    cycle: int
    branch: str
    basis: str
    points: int
    #: The grid, in ``basis`` units.
    capacity: list[float]
    #: V/mAh, or V/(mAh/g) etc. once normalised.  Negative on discharge --
    #: voltage falls while capacity rises, and erasing that sign would erase
    #: the hysteresis a charge/discharge overlay exists to show.
    dvdq: list[float]
    run_id: int
    label: str
    capacity_step: float
    smoothing: int
    smoother: str = "moving"
    poly_order: int = 2
    #: Samples excluded because capacity stopped advancing -- the CV hold and
    #: any rest.
    points_dropped: int = 0
    reason: str = ""


class DvdqOut(BaseModel):
    basis: str
    basis_label: str
    requested_basis: str
    resolved_cell: ResolvedCellOut
    series: list[DvdqSeriesOut]
    #: 실제로 그린 사이클 번호들.  `cycles=all` 은 골라 뽑을 수 있으므로
    #: (아래 `cycles_note`), 무엇이 그려졌는지는 요청만 봐서는 알 수 없다.
    cycles: list[int] = []
    #: 전부를 그리지 못했을 때 무엇을 어떻게 골랐는지 한 줄.  비어 있으면
    #: 고른 것이 곧 전부다 -- 조용히 줄이지 않는다.
    cycles_note: str = ""
    smoothing: int
    smoother: str = "moving"
    poly_order: int = 2
    #: The step the caller pinned, in mAh, or None when each branch used a
    #: fraction of its own span.
    capacity_step: float | None = None
    mixed_basis: bool = False


class ReportOut(BaseModel):
    sample_id: int
    sample_name: str
    state: str
    state_confidence: str
    state_summary: str
    evidence: list[dict[str, str]]
    cycles_observed: int
    cycles_complete: int
    planned_cycles: int | None
    in_progress_cycle: int | None
    reference_cycle_requested: int
    #: 그 기준을 누가 정했나 (ADR 0018): ``user`` | ``formationless`` | ``default``.
    reference_cycle_reason: str = "default"
    #: 메인 1번과 그 앞 (ADR 0049) -- knee 의 사이클 번호를 화면 번호로 바꾸는 데.
    phases: CyclePhasesOut | None = None
    reference_available: bool
    retention_pct: float | None
    retention_note: str
    #: Why there is no completed cycle, when there is none.  Empty otherwise.
    #: ``no_discharge`` | ``no_charge`` | ``truncated`` | ``no_steps`` |
    #: ``no_cycles``.
    no_complete_reason: str = ""
    basis: str
    basis_label: str
    reported: dict[str, Any] | None
    reference: dict[str, Any] | None
    first_cycle: dict[str, Any] | None
    knee: dict[str, Any] | None
    resolved_cell: ResolvedCellOut


class ChangeNoteOut(BaseModel):
    """`docs/log.md` 의 한 항목.

    `action` 을 Enum 으로 좁히지 않는다 -- 파일에 있는 그대로 낸다.  목록에 없는
    action 을 거르면 그 커밋만 패치노트에서 조용히 빠지고, 화면은 그 사실을
    말할 방법이 없다.
    """

    date: str
    action: str
    subject: str
    body: str


class BasisInfo(BaseModel):
    value: str
    label: str


def basis_choices() -> list[BasisInfo]:
    from wrdkit import basis_label

    return [BasisInfo(value=b, label=basis_label(b)) for b in BASES]


DEFAULT_BASIS = Basis.ABSOLUTE


# --------------------------------------------------------------------------
# 임피던스 (ADR 0019)
# --------------------------------------------------------------------------
class SpectrumOut(BaseModel):
    #: True when the upload was the same bytes as an existing record and
    #: that record was returned -- "올렸습니다" 와 "이미 있었습니다" 는
    #: 다른 일이고, 화면이 구별해 말해야 한다 (Codex #22).
    duplicate: bool = False
    #: 이 업로드가 ``new_cell`` 로 셀을 만들었는가 (ADR 0024 보완).
    cell_created: bool = False
    #: 이번 수정이 같은 파일의 다른 스윕 몇 개까지 따라갔는가 (SOC 스캔).
    #:
    #: 한 스캔은 파일 하나이고 셀 하나라 지름·면적·그룹은 스윕이 나눠 갖는다.
    #: **말없이 열한 줄을 고치지는 않는다** — 몇 줄이 따라갔는지 화면이 적는다.
    spread_to_sweeps: int = 0
    #: 무엇을 보려고 잰 측정인가 (자유 입력).
    purpose: str = ""
    #: 한 파일 안에서 몇 번째 스윕인지와 전부 몇 개인지 (ADR 0022).
    sweep_index: int = 1
    sweep_count: int = 1
    #: 그 스윕의 셀 상태 — SOC 스캔의 x축.
    potential_v: float | None = None
    capacity_mah: float | None = None
    id: int
    sample_id: int | None
    sample_name: str | None = None
    name: str
    #: "liquid" | "solid" — 같은 두 아크가 무엇으로 불릴지를 정한다.
    kind: str
    #: "sym" | "full" | "half" | "" — 무엇을 쟀나.  전해질과는 다른 질문이고,
    #: 대칭셀이 아니면 전도도를 내지 않는다.
    cell_config: str = ""
    original_name: str
    sha256: str
    size_bytes: int
    source_format: str
    #: 함께 올라온 `.mps` 의 원래 이름.  비어 있으면 안 올라온 것이고, 화면은
    #: 그때 설정 파일 내려받기를 내지 않는다.
    settings_name: str = ""
    uploaded_at: datetime
    n_points: int
    frequency_start_hz: float | None
    frequency_end_hz: float | None
    amplitude_mv: float | None
    device: str
    technique: str
    #: 몇 번째 사이클의 임피던스인가.  None 은 "안 적음", 0 은 "구동 전".
    at_cycle: int | None = None
    measured_at: datetime | None
    thickness_um: float | None
    area_cm2: float | None
    #: 원형 펠릿의 지름.  면적이 비어 있으면 면적이 여기서 나온다.
    diameter_mm: float | None = None
    #: 이 측정 자신의 조건 (ADR 0027).  비어 있으면 붙은 셀의 것이 `*_effective`
    #: 로 나온다 -- 적어 넣은 값이 늘 이긴다.
    group_id: int | None = None
    test_date: str = ""
    cathode_type: str = ""
    process: str = ""
    temperature_c: float | None = None
    #: 실제로 쓰이는 값 (자기 것 → 셀 것 순).  화면이 회색으로 그릴 수 있게
    #: 어디서 왔는지도 함께 낸다.
    group_id_effective: int | None = None
    group_label: str = ""
    #: 폴더 트리는 부모와 자식을 따로 알아야 한다 (ADR 0035).  `group_label`
    #: 을 `·` 로 갈라 쓰면 이름에 `·` 가 든 그룹에서 조용히 틀린다.
    group_name_effective: str = ""
    group_parent_name_effective: str = ""
    test_date_effective: str = ""
    cathode_type_effective: str = ""
    process_effective: str = ""
    temperature_c_effective: float | None = None
    #: 위 값 중 셀에서 빌려 온 칸들의 이름.  화면이 "이건 셀에서 온 값" 이라고
    #: 적을 수 있어야 사람이 덮어쓸지 말지를 안다.
    inherited: list[str] = []
    last_circuit: str
    parse_error: str
    created_by: str = ""
    updated_by: str = ""
    updated_at: datetime
    fit_count: int = 0
    best_chi_squared: float | None = None
    best_circuit: str = ""
    #: 실제로 쓰이는 면적 (자기 값 → 지름에서 → 셀의 것).  목록에도 싣는 이유는
    #: **비교 화면이 Ω·cm² 로 바꿀 수 있어야** 해서다: 어느 스펙트럼에 면적이
    #: 없는지를 상세를 하나씩 열어 봐야 알 수 있으면, 그 화면은 면적이 없는
    #: 것을 조용히 섞게 된다 (§0.4).  없으면 `None` 이다.
    area_cm2_effective: float | None = None
    #: 셀 구성으로 **읽는** 것 (ADR 0047 결정 4) — 적힌 것, 비었으면 목적이
    #: 이온전도도 스윕인 전고체는 ``sym``.  기록(`cell_config`)은 그대로다.
    cell_config_effective: str = ""


class SpectrumFitOut(BaseModel):
    id: int
    spectrum_id: int
    circuit: str
    #: 이것이 그 스펙트럼의 **쓰는 맞춤**인가 — σ·스캔·검수가 읽는 것 (ADR 0045).
    in_use: bool = False
    #: 누가 이것을 쓰기로 고른 때.  비면 고른 적 없다 (χ² 최소로 쓰일 수는 있다).
    chosen_at: datetime | None = None
    #: 비면 화면·API, ``refit-…`` 면 그 묶음의 `bml refit`.
    origin: str = ""
    #: 피팅 당시의 종류.  스펙트럼의 현재 종류(``kind_now``)와 다를 수 있고,
    #: 다르면 화면이 그렇게 말해야 한다 — 이름이 달라진다는 뜻이므로.
    kind: str
    kind_now: str = ""
    converged: bool
    chi_squared: float | None
    reason: str
    #: [{"name","value","unit","stderr","determined","relative_error"}, ...]
    parameters: list[dict[str, Any]] = []
    #: 그 저항들이 이 셀에서 무엇인지.  읽을 때 붙인다 (이름은 고정값이 아니다).
    arcs: list[dict[str, Any]] = []
    #: 맞춘 회로를 **맞추는 데 쓴 주파수 위에서** 서버가 계산한 곡선 (ADR 0019).
    #: 화면이 회로를 다시 해석하면 서버와 조용히 어긋난다 — L·Ws·Wo·중첩을 못
    #: 그리는 근사 재구성이 실제로 다른 곡선을 "맞춤" 으로 그렸다 (리뷰 #6).
    #: 회로를 못 읽으면 null 이고 ``fitted_note`` 가 이유를 말한다.
    #:
    #: 한때 저장된 **전체** 주파수 위에서 그렸다.  창을 좁혀 맞추면 그 밖은
    #: 외삽인데, 모델이 거기서 되돌아 나오며 저주파 끝에 갈고리를 만들었다 —
    #: 맞춤이 실패한 것처럼 보이지만 사실은 아무 점도 없는 곳의 그림이다.
    fitted_frequency_hz: list[float] | None = None
    fitted_z_re: list[float] | None = None
    fitted_z_im: list[float] | None = None
    fitted_note: str = ""
    #: 오차가 저주파 끝에 몰렸을 때, 거기를 빼려면 하한에 무엇을 적어야 하나.
    #: 값이 있으면 그 자체가 "몰려 있다" 는 뜻이다 (`reason` 이 같은 것을
    #: 문장으로 말한다).  읽을 때 다시 재므로 옛 피팅에도 붙는다.
    suggested_low_hz: float | None = None
    suggested_low_drops: int = 0
    #: 이 피팅이 실제로 쓸 수 있는 상한 — 유도성 점을 뺀 뒤의 최고 주파수.
    suggested_high_hz: float | None = None
    #: 전고체일 때의 전도도.  두께·면적이 없으면 무엇이 없는지 말한다.
    conductivity: dict[str, Any] = {}
    #: 이 셀이 저주파에서 이온을 막는가 — 스펙트럼의 저주파 위상으로 본다
    #: (`blocking_verdict`).  ``{"blocking": True|False|None, "phase_deg",
    #: "reason"}``.  셀 구성 "대칭셀" 은 막는 셀과 안 막는 셀을 가르지 않는다.
    blocking: dict[str, Any] = {}
    dropped_inductive: int = 0
    dropped_out_of_range: int = 0
    frequency_low_hz: float | None = None
    frequency_high_hz: float | None = None
    starts: int = 0
    starts_converged: int = 0
    created_at: datetime
    created_by: str = ""


class SpectrumDetailOut(SpectrumOut):
    settings: dict[str, Any] = {}
    #: 실제로 쓰이는 기하 — 스펙트럼 자신의 값이 없으면 셀에서 온다.
    thickness_cm: float | None = None
    fits: list[SpectrumFitOut] = []


class SpectrumPointsOut(BaseModel):
    id: int
    name: str
    kind: str
    at_cycle: int | None = None
    #: raw 만 (ADR 0001): Hz 와 Ω.  z_im 은 **허수부 자체**이고 그 음수가 아니다.
    frequency_hz: list[float]
    z_re: list[float]
    z_im: list[float]
    magnitude: list[float]
    phase_deg: list[float]


class SpectrumUpdate(BaseModel):
    """PATCH 는 이름을 댄 필드만 건드린다."""

    name: str | None = None
    kind: str | None = None
    #: 빈 문자열은 "아직 안 정함" 이다.
    cell_config: str | None = None
    at_cycle: int | None = Field(default=None, ge=0)
    sample_id: int | None = None
    thickness_um: PositiveLength | None = None
    area_cm2: PositiveLength | None = None
    #: 원형 펠릿의 지름.  면적이 비어 있을 때 면적이 여기서 나온다.
    diameter_mm: PositiveLength | None = None
    measured_at: datetime | None = None
    #: 이 측정 자신의 조건 (ADR 0027).  빈 문자열이 "안 적음" 이다.
    group_id: int | None = None
    test_date: str | None = None
    cathode_type: str | None = None
    process: str | None = None
    temperature_c: float | None = None

    #: 무엇을 보려고 잰 측정인가.  빈 문자열이 "안 적음" 이므로 clear 는 필요 없다.
    purpose: str | None = None
    #: 숫자 필드를 비우려면 이름을 여기에 담는다.
    clear: list[str] = Field(default_factory=list)


class ScanSocIn(BaseModel):
    """스캔 하나의 SOC 를 한 번에 — 스윕 차례대로.

    한 줄 입력(`0, 10, 20 …`)을 화면이 숫자 목록으로 바꿔 보낸다.  **개수가
    스윕 수와 달라도 앞에서부터 채우지 않는다** (ADR 0038): 어느 스윕이 빠진
    것인지 알 방법이 없고, 한 칸 밀린 SOC 축은 그림이 멀쩡해 보이므로 제일
    나쁜 실패다.  라우터가 두 수를 함께 적어 422 로 돌려준다.
    """

    #: 스윕 수와 **같은 길이**여야 한다.  `null` 은 "그 스윕은 모른다".
    soc_percent: list[float | None]


class ScanSocOut(BaseModel):
    """적어 넣은 결과 — 몇 개를 채웠고 몇 개를 비웠나."""

    sweeps: int
    filled: int
    cleared: int


class SymDashboardRow(BaseModel):
    """대칭셀 대시보드의 한 줄 — 전해질 한 파일과, 거기서 나온 두 수.

    EIS 대시보드는 **셀**이 한 줄이지만 여기는 **파일**이 한 줄이다.  대칭셀
    측정은 셀 하나에 파일 하나이고, 묻는 것이 "이 전해질의 활성화에너지" 라
    파일이 곧 답의 단위다.
    """

    sha256: str
    name: str
    original_name: str = ""
    sample_id: int | None = None
    sample_name: str = ""
    group_id: int | None = None
    group_name: str = ""
    group_parent_name: str = ""
    owner: str = ""
    purpose: str = ""
    cell_config: str = ""
    sweeps: int = 0
    fitted: int = 0
    #: 온도가 적힌 스윕 수와 그 범위.  안 적혔으면 ``None`` 이고, 그것이 다음에
    #: 할 일이다 (§0.4).
    temperatures_written: int = 0
    temperature_high_c: float | None = None
    temperature_low_c: float | None = None
    #: 저항이 적힌 스윕 수 — σ 는 여기서만 나온다.
    resistances_written: int = 0
    thickness_mm: float | None = None
    area_cm2: float | None = None
    #: 가장 높은 온도의 이온전도도.  표의 첫 줄에 오는 수이고, 전해질끼리
    #: 견주는 자리에서 제일 먼저 보는 값이다.
    sigma_top_ms_cm: float | None = None
    activation_energy_ev: float | None = None
    activation_stderr_ev: float | None = None
    r_squared: float | None = None
    points_used: int = 0
    #: 활성화에너지가 없으면 왜인지.  빈 문자열이면 있다.
    reason: str = ""
    uploaded_at: datetime | None = None


class SymDashboardOut(BaseModel):
    rows: list[SymDashboardRow] = []
    #: 대칭셀로 보이지 않아 빠진 스캔 수 — 화면이 "왜 내 파일이 없지" 에
    #: 답할 수 있게.
    other_scans: int = 0


class ScanTemperatureIn(BaseModel):
    """이 스캔의 온도를 스윕 차례대로 (ADR 0039).

    SOC 와 같은 모양인 이유는 같은 종류의 값이라서다: 계측기가 모르고, 파일
    어디에도 없고, 사람이 챔버를 돌린 기억에만 있다.
    """

    temperature_c: list[float | None]


class ScanResistanceIn(BaseModel):
    """스윕마다 눈으로 읽은 전해질 저항 (Ω).

    맞춤이 있으면 총저항이 저절로 나오지만, 블로킹 대칭셀의 반원은 닫히기 전에
    꼬리가 올라오는 일이 잦아 랩은 ZView 에서 절편을 눈으로 읽는다.  적어
    넣으면 그 값이 이긴다.
    """

    resistance_ohm: list[float | None]


class ScanValuesOut(BaseModel):
    """스윕 차례대로 적어 넣은 결과 — 몇 개를 채웠고 몇 개를 비웠나."""

    sweeps: int
    filled: int
    cleared: int


class LinearFitOut(BaseModel):
    """Origin 의 ``Linear Fit`` 보고서와 같은 칸들.

    기울기만 내면 사람은 그 표를 만들려고 Origin 을 다시 연다.  ``None`` 인
    칸은 "이 점들로는 말할 수 없다" 이지 0 이 아니다.
    """

    slope: float
    intercept: float
    slope_stderr: float | None = None
    intercept_stderr: float | None = None
    n_points: int
    dof: int
    rss: float
    pearson_r: float | None = None
    r_squared: float | None = None
    adj_r_squared: float | None = None
    slope_t: float | None = None
    slope_p: float | None = None
    intercept_t: float | None = None
    intercept_p: float | None = None
    f_value: float | None = None
    f_p: float | None = None


class ActivationEnergyOut(BaseModel):
    """Arrhenius 직선 하나와 거기서 읽은 활성화에너지."""

    activation_energy_ev: float | None = None
    stderr_ev: float | None = None
    #: ``sigma`` | ``sigma_t`` — 무엇의 로그를 세로축에 놓았는가.  0.33 과 0.35
    #: 는 표에 나란히 놓이면 다른 물질처럼 보이므로 늘 함께 낸다.
    basis: str = "sigma"
    points_used: int = 0
    reason: str = ""
    #: 값은 나왔지만 **먼저 봐야 할 것**.  `reason` 과 다르다: 저쪽은 "값이
    #: 없다" 이고 이쪽은 "값은 있는데 이것부터 보라" 다.  R² 0.27 짜리
    #: 직선에서 나온 0.415 eV 가 화면 맨 위에 결과처럼 앉아 있던 자리다.
    warnings: list[str] = []
    fit: LinearFitOut | None = None
    #: 직선을 그리는 데 쓴 두 열 — x = 1000/T, y = ln σ.  화면이 다시 계산하지
    #: 않게 그대로 보낸다 (계산이 두 군데 있으면 언젠가 갈라진다).
    inverse_temperature: list[float] = []
    log_sigma: list[float] = []


class ConductivityRowOut(BaseModel):
    """표의 한 줄 — 온도 하나에서 읽은 저항과 거기서 나온 이온전도도."""

    spectrum_id: int
    sweep_index: int
    name: str = ""
    temperature_c: float | None = None
    thickness_mm: float | None = None
    area_cm2: float | None = None
    resistance_ohm: float | None = None
    #: ``typed`` 사람이 적었다 · ``""`` 아직 없다.  표에 함께 적는다 -- 적힌
    #: 저항과 제안이 한 열에 섞이면, 나중에 그 표를 보는 사람은 어느 쪽인지
    #: 알 방법이 없다.
    resistance_source: str = ""
    #: 읽을 수 있는 두 수 — **제안이고, 저절로 들어가지 않는다** (ADR 0039).
    #:
    #: ``crossing_ohm`` 은 ``-Im`` 이 아래에서 위로 0 을 지나는 자리의 ``Re``,
    #: ``fit_ohm`` 은 가장 잘 맞은 맞춤의 총저항이다.  나란히 내보내는 이유는
    #: **둘이 크게 어긋날 수 있어서**다: 회로에 블로킹 꼬리를 담을 요소가
    #: 없으면 맞춤은 `p(R1,CPE1)` 로 꼬리를 흉내내고, 그 총저항은 실측 파일에서
    #: 교점의 4710~8193배로 나왔다 (60 °C 에서 4.82 Ω 대 22687 Ω).  나란히
    #: 놓으면 그 어긋남이 눈에 보인다.
    crossing_ohm: float | None = None
    fit_ohm: float | None = None
    sigma_ms_cm: float | None = None
    #: 쓰는 맞춤의 **전해질 저항** — σ 에 쓰는 것 (ADR 0041·0047: 막는 펠릿은 R0,
    #: 전극 계면 크기 아크는 뺀다).  ``fit_ohm`` (총저항)과 다르다.  `fit_activation`
    #: 이 이것으로 나온다 (ADR 0039 보완 1).  미결정·안 막음·맞춤 없음이면 비었다.
    fit_electrolyte_ohm: float | None = None


class ScanConductivityOut(BaseModel):
    """한 `.mpt` 의 온도별 이온전도도와, 그 아홉 점이 그리는 활성화에너지."""

    sha256: str
    name: str
    sweeps: int
    rows: list[ConductivityRowOut] = []
    activation: ActivationEnergyOut
    #: 같은 온도·기하·기준을 **맞춤의 전해질 저항**으로 낸 것 — 옆에 적는 값이다
    #: (ADR 0039 보완 1).  `activation` (적은 저항) 이 이 스캔의 Ea 다.
    fit_activation: ActivationEnergyOut | None = None
    #: 아직 없는 것들 — ``온도`` ``두께`` ``면적`` ``저항``.  화면이 "무엇을 더
    #: 적어야 표가 서는가" 를 그대로 말할 수 있게 (§0.4).
    missing: list[str] = []


class ScanDeleteOut(BaseModel):
    """스캔 하나를 통째로 지운 결과 — 스윕 몇 개와 맞춤 몇 개가 사라졌나.

    수를 돌려주는 이유는 화면이 "몇 개를 지웠다" 를 말할 수 있어야 해서다.
    한 번 누른 것이 스무 줄을 없앴는데 화면이 조용하면, 되돌릴 수 없는 일을
    했는지조차 모른다.
    """

    sweeps: int
    fits: int


class ScanPointOut(BaseModel):
    """한 스윕과, 그 스윕에서 맞춘 값들."""

    spectrum_id: int
    sweep_index: int
    name: str
    #: SOC 축이 되는 두 값.  둘 다 없으면 이 점은 x 축에 놓을 자리가 없다.
    capacity_mah: float | None = None
    potential_v: float | None = None
    #: 사람이 적어 둔 SOC (%).  계측기가 모르는 값이라 비어 있는 것이 정상이다
    #: (ADR 0038).  3D 의 깊이축을 전위 대신 이것으로 세울 수 있다.
    soc_percent: float | None = None
    #: 사람이 적어 둔 온도 (°C) 와 눈으로 읽은 저항 (Ω).  이온전도도 스윕의
    #: x 축과 분모다 (ADR 0039).  SOC 와 같은 이유로 비어 있는 것이 정상이다.
    temperature_c: float | None = None
    resistance_ohm: float | None = None
    #: 가장 잘 맞은 피팅 (수렴한 것 중 χ² 최소).  없으면 나머지가 전부 비어 있다.
    fit_id: int | None = None
    circuit: str = ""
    chi_squared: float | None = None
    #: 파라미터 이름 → 값.  미결정 파라미터는 **넣지 않는다** — SOC 추세선에
    #: 못 믿을 점이 섞이면 추세 자체가 거짓이 된다 (§0.4).
    values: dict[str, float] = {}
    #: 그 저항들이 이 셀에서 무엇인지 (파라미터 이름 → 라벨).
    labels: dict[str, str] = {}
    #: 파라미터 이름 → **단위**.  화면이 면적 정규화를 결정하는 근거다.
    #:
    #: 전에는 안 보냈고, 화면이 이름으로 (`/^R\d+$/`) 저항을 알아맞혔다.
    #: 그런데 회로 문법은 번호를 선택으로 두므로 `R-p(R1,CPE1)` 의 **`R`** 이
    #: 정식 이름이고, 그 정규식은 그것을 놓친다 — 한 표 안에서 `R` 만 Ω 로
    #: 남고 `R1`·`R2` 는 Ω·cm² 가 됐다 (Codex 그림 리뷰 #3).  회로가 아는
    #: 단위를 그대로 실어 보내면 알아맞힐 일이 없다.
    units: dict[str, str] = {}
    #: 이 스윕의 점 수와 대역 — 스캔 안에서도 스윕마다 다를 수 있다 (중간에
    #: 대역을 바꿔 잰 파일이 있다).  표에서 그것이 보여야 한다.
    n_points: int = 0
    frequency_start_hz: float | None = None
    frequency_end_hz: float | None = None
    #: 회로 이름이 달라도 뜻이 같은 둘.  스윕 표는 이 둘로 SOC 를 따라가는데,
    #: 파라미터 이름은 회로마다 달라서 (`R0`/`Rs`) 표의 열이 될 수 없다.
    series_resistance_ohm: float | None = None
    total_resistance_ohm: float | None = None


class ScanOut(BaseModel):
    """한 파일에서 나온 스윕들 — SOC 스캔 하나 (ADR 0022)."""

    sha256: str
    name: str
    original_name: str = ""
    kind: str
    cell_config: str = ""
    purpose: str = ""
    sample_id: int | None = None
    sample_name: str | None = None
    sweeps: int
    fitted: int
    #: 이 스캔에서 추세선을 그릴 수 있는 파라미터 이름들 (한 점이라도 있는 것).
    parameters: list[str] = []
    #: Ω → Ω·cm² 로 바꿀 면적.  **스윕 전부가 같은 면적일 때만 값이 있다** —
    #: 한 스캔은 한 파일이고 한 셀이라 보통 같지만, 스윕 하나의 면적을 손으로
    #: 고쳤으면 다르다.  그때 대표값 하나로 전부를 나누면 섞인 수가 나온다.
    area_cm2_effective: float | None = None
    points: list[ScanPointOut] = []


class DrtPeakOut(BaseModel):
    tau_s: float
    frequency_hz: float
    gamma_ohm: float
    #: 봉우리 아래 넓이 — 그 과정이 감당하는 저항.  DRT 를 그림이 아니라 수로
    #: 만드는 것이 이것이다.
    resistance_ohm: float
    tau_low_s: float
    tau_high_s: float


class DrtOut(BaseModel):
    spectrum_id: int
    #: 이 답을 만든 벌점 가중치.  결과의 일부다 — λ 가 답을 정한다 (ADR 0005).
    regularisation: float
    derivative_order: int
    tau_s: list[float]
    gamma_ohm: list[float]
    r_inf_ohm: float
    inductance_h: float | None = None
    chi_squared: float
    residual_norm: float
    penalty_norm: float
    peaks: list[DrtPeakOut] = []
    total_polarisation_ohm: float = 0.0
    dropped_inductive: int = 0


class DrtSweepOut(BaseModel):
    spectrum_id: int
    results: list[DrtOut] = []
    #: L 곡선 모서리가 가리키는 결과의 자리.  없으면 -1 이고 이유가 붙는다.
    suggested_index: int = -1
    suggested_reason: str = ""


# --------------------------------------------------------------------------
# GITT (ADR 0020)
# --------------------------------------------------------------------------
class GittRunOut(BaseModel):
    id: int
    #: 올린 답에만 뜻이 있다: 이미 있던 기록이 돌아온 것인가, 그리고 이 업로드가
    #: ``new_cell`` 로 셀을 만들었는가 (ADR 0024 보완).
    duplicate: bool = False
    cell_created: bool = False
    #: 어느 셀의 것인가.  `None` 은 "아직 안 붙였다" 이고, 그 상태로도 분석은
    #: 다 된다 -- 소속은 비교와 상호 링크를 위한 것이지 계산의 입력이 아니다.
    sample_id: int | None = None
    sample_name: str | None = None
    name: str
    original_name: str
    sha256: str
    size_bytes: int
    uploaded_at: datetime
    n_points: int
    n_pulses: int
    duration_h: float | None
    start_time: datetime | None
    molar_volume_cm3: float | None
    molar_mass_g: float | None
    active_mass_g: float | None
    #: 저울이 읽는 전극 전체와 그 안의 활물질 비율.  둘이 있으면 활물질 질량이
    #: 여기서 나온다 -- 적어 넣은 `active_mass_g` 가 늘 이긴다.
    electrode_mass_g: float | None = None
    active_wt_percent: float | None = None
    area_cm2: float | None
    #: 캘리퍼가 읽는 지름.  면적이 비어 있으면 여기서 나온다.
    diameter_mm: float | None = None
    #: 실제로 계산에 들어가는 두 값.  화면이 "지름에서: 0.7854 cm²" 처럼
    #: 적을 수 있게 계산 결과를 함께 낸다 -- 없으면 `None` 이다 (§0.4).
    active_mass_g_effective: float | None = None
    area_cm2_effective: float | None = None
    min_rest_s: float
    #: 무엇을 보려고 잰 측정인가 (자유 입력).  비어 있는 것이 정상이다.
    purpose: str = ""
    #: 이 측정 자신의 조건 (ADR 0027).  비어 있으면 붙은 셀의 것이 `*_effective`
    #: 로 나온다 -- 적어 넣은 값이 늘 이긴다.
    group_id: int | None = None
    test_date: str = ""
    cathode_type: str = ""
    process: str = ""
    temperature_c: float | None = None
    #: 실제로 쓰이는 값 (자기 것 → 셀 것 순).  화면이 회색으로 그릴 수 있게
    #: 어디서 왔는지도 함께 낸다.
    group_id_effective: int | None = None
    group_label: str = ""
    #: 폴더 트리는 부모와 자식을 따로 알아야 한다 (ADR 0035).  `group_label`
    #: 을 `·` 로 갈라 쓰면 이름에 `·` 가 든 그룹에서 조용히 틀린다.
    group_name_effective: str = ""
    group_parent_name_effective: str = ""
    test_date_effective: str = ""
    cathode_type_effective: str = ""
    process_effective: str = ""
    temperature_c_effective: float | None = None
    #: 위 값 중 셀에서 빌려 온 칸들의 이름.  화면이 "이건 셀에서 온 값" 이라고
    #: 적을 수 있어야 사람이 덮어쓸지 말지를 안다.
    inherited: list[str] = []

    parse_error: str
    #: 펄스 수에 대한 관찰 한 줄.  비어 있으면 할 말이 없다는 뜻이다.
    pulse_note: str = ""
    created_by: str = ""
    updated_by: str = ""
    updated_at: datetime
    #: 확산계수를 내려면 아직 무엇이 필요한가.  비어 있으면 낼 수 있다.
    missing_for_diffusion: list[str] = []


class GittRunUpdate(BaseModel):
    name: str | None = None
    sample_id: int | None = None
    purpose: str | None = None
    #: 이 측정 자신의 조건 (ADR 0027).  빈 문자열이 "안 적음" 이다.
    group_id: int | None = None
    test_date: str | None = None
    cathode_type: str | None = None
    process: str | None = None
    temperature_c: float | None = None

    molar_volume_cm3: PositiveMass | None = None
    molar_mass_g: PositiveMass | None = None
    active_mass_g: PositiveMass | None = None
    electrode_mass_g: PositiveMass | None = None
    active_wt_percent: Percent | None = None
    area_cm2: PositiveLength | None = None
    diameter_mm: PositiveLength | None = None
    min_rest_s: NonNegativeMass | None = None
    clear: list[str] = Field(default_factory=list)


class PocvPointOut(BaseModel):
    capacity_mah: float
    voltage_v: float
    #: 그 휴지가 얼마나 길었나, 그리고 끝에서도 얼마나 움직이고 있었나.
    #: 짧은 휴지의 전압은 OCV 가 아니고, 얼마나 아닌지를 이 둘이 말한다.
    rest_s: float
    drift_mv: float


class RawTraceOut(BaseModel):
    """pOCV 곡선 밑에 깔리는 실제 측정 전압.  같은 x 축이다."""

    capacity_mah: list[float] = []
    voltage_v: list[float] = []


class PocvOut(BaseModel):
    gitt_id: int
    charge: list[PocvPointOut] = []
    discharge: list[PocvPointOut] = []
    #: 위 두 곡선의 원본.  점선으로 겹쳐 그리면 각 점에 **어떻게** 도달했는지
    #: (펄스의 분극과 그 뒤의 완화) 가 보인다 -- 평형 곡선이 버리는 것이다.
    charge_raw: RawTraceOut = RawTraceOut()
    discharge_raw: RawTraceOut = RawTraceOut()
    #: 휴지가 뒤따르지 않아 뺀 펄스 수.  조용히 버리면 잘린 파일과 정상 파일이
    #: 곡선에서 구분되지 않는다.
    skipped_charge: int = 0
    skipped_discharge: int = 0
    skipped_reasons: list[str] = []


class DiffusionPointOut(BaseModel):
    capacity_mah: float
    voltage_v: float
    #: cm²/s, 또는 낼 수 없으면 null 과 이유.
    d_cm2_s: float | None
    delta_es_v: float
    delta_et_v: float
    pulse_s: float
    #: √t 에 대한 직선성.  Weppner-Huggins 의 가정이 곧 이것이다.
    sqrt_t_r_squared: float
    reason: str = ""
    #: ΔE_s 가 기대는 휴지의 길이와, 그 끝에서 전압이 아직 움직인 양 (mV).
    #: D 와 같은 행에 있어야 하는 증거다 (ADR 0020, 리뷰 #17).
    rest_s: float | None = None
    drift_mv: float | None = None


class DiffusionOut(BaseModel):
    gitt_id: int
    points: list[DiffusionPointOut] = []
    #: 없는 재료 상수의 이름들.  추정한 몰부피로 계산한 D 는 그 추정의
    #: 제곱만큼 틀린다 (§0.4).
    missing: list[str] = []
    molar_volume_cm3: float | None = None
    molar_mass_g: float | None = None
    mass_g: float | None = None
    area_cm2: float | None = None
    #: 숫자가 나온 점의 수와 전체 점의 수.
    usable: int = 0
    total: int = 0


# --------------------------------------------------------------------------
# 한 셀의 측정들 — 세 섹션이 서로를 찾는 길
# --------------------------------------------------------------------------
class MeasurementOut(BaseModel):
    """한 셀에 붙어 있는 측정 하나.

    세 종류를 한 모양으로 줄인다.  상세 페이지들이 서로를 가리킬 때 필요한
    것은 "무엇이 있고, 어디로 가면 되고, 한 줄로 뭐라고 적을까" 뿐이라,
    각 종류의 전체 스키마를 세 번 실어 보낼 이유가 없다.
    """

    #: "cycling" | "eis" | "gitt".  화면이 어느 섹션으로 보낼지 정한다.
    kind: str
    id: int
    name: str
    #: 그 종류에서만 뜻이 있는 한 줄 (사이클 수 · 주파수 범위 · 펄스 수).
    detail: str = ""
    measured_at: datetime | None = None


class MeasurementsOut(BaseModel):
    """`GET /api/samples/{id}/measurements` 의 답."""

    sample_id: int
    sample_name: str
    cycling: list[MeasurementOut] = []
    eis: list[MeasurementOut] = []
    gitt: list[MeasurementOut] = []

    @property
    def total(self) -> int:
        return len(self.cycling) + len(self.eis) + len(self.gitt)


# --------------------------------------------------------------------------
# EIS 대시보드 — 셀 한 줄
# --------------------------------------------------------------------------
class EisDashboardRow(BaseModel):
    """임피던스를 가진 셀 하나.

    충방전 대시보드가 "이 셀이 지금 어디쯤인가" 를 한 줄로 말하듯, 이쪽은
    "이 셀의 임피던스가 몇 개 있고, 맞췄고, 저항이 얼마인가" 를 한 줄로 말한다.
    """

    sample_id: int | None = None
    sample_name: str = ""
    #: 이 줄이 무엇에서 온 것인가 -- 붙은 줄은 가장 최근 스펙트럼의 원래 이름,
    #: 안 붙은 줄은 그 파일 자신의 이름이다.  파일 이름에 조건이 적혀 있는
    #: 일이 많아서, 셀 이름만으로는 어느 측정인지 모른다.
    name: str = ""
    #: 그 이름이 가리키는 스펙트럼.  이름을 눌러 바로 갈 수 있게, 그리고 안 붙은
    #: 줄을 그 자리에서 지울 수 있게 함께 낸다.
    spectrum_id: int | None = None
    #: 그 스펙트럼이 SOC 스캔의 한 스윕이면 그 파일의 sha256, 아니면 빈 문자열.
    #:
    #: 이름을 누르면 **스윕 하나가 아니라 스캔 화면**으로 가야 한다.  대시보드에
    #: `SOC 스캔 1` 이라고 적어 놓고 이름은 1번 스윕으로 보내면, 누른 사람은
    #: 열한 개 중 하나만 보고 나머지 열을 찾아 다시 헤맨다.
    scan_sha256: str = ""
    #: 셀에 붙어 있는가.  안 붙은 것도 줄로 나온다 -- 배너로만 세면 "하나
    #: 있습니다" 만 알고 그게 무엇인지는 다른 화면에 가야 안다.
    attached: bool = True
    #: 소속 그룹.  id 는 화면이 그룹·소그룹으로 거를 수 있게, 이름 둘은 그걸
    #: 다시 물어보지 않고 "부모 · 자식" 으로 적을 수 있게 함께 낸다.
    group_id: int | None = None
    group_name: str = ""
    group_parent_name: str = ""
    owner: str = ""
    #: "liquid" | "solid" | "" (한 셀에 둘이 섞여 있으면 빈 문자열)
    kind: str = ""
    cell_config: str = ""
    #: 스펙트럼 몇 개, 그중 스윕이 여럿인 **파일**(SOC 스캔)이 몇 개.
    spectra: int = 0
    scans: int = 0
    fitted: int = 0
    #: 이 셀에 적힌 목적들 — 자유 입력이라 목록이 아니라 모아 보여 준다.
    purposes: list[str] = []
    #: 가장 최근 스펙트럼의 가장 잘 맞은 피팅에서.  없으면 전부 `None` 이다:
    #: 안 맞췄다는 것과 저항이 0 이라는 것은 다른 말이다 (§0.4).
    last_circuit: str = ""
    last_at_cycle: int | None = None
    series_resistance_ohm: float | None = None
    total_resistance_ohm: float | None = None
    measured_at: datetime | None = None
    #: 이 줄에 딸린 것 중 **가장 늦게 올라온** 때.  표의 기본 정렬이다.
    #:
    #: `measured_at` 과 다르다: 지난달에 잰 파일을 오늘 올릴 수 있고, 그때
    #: 사람이 찾는 것은 "방금 올린 것" 이지 "가장 최근에 잰 것" 이 아니다.
    uploaded_at: datetime | None = None
    #: 이 줄의 **시험일** — 가장 최근 것의 값 (ADR 0027 의 측정 조건).
    #:
    #: 표에 열로 뜨지는 않지만 **차례를 정한다**: 아직 안 적은 줄이 맨 위다
    #: (`deps.order_by_date_anchor`).  안 적은 것은 할 일이 남은 줄이라, 날짜
    #: 정렬의 끝으로 밀면 채워 넣으라고 보여 주는 자리가 가장 안 보이는 자리가
    #: 된다.  값을 함께 내보내는 이유는 그 차례가 **왜 그런지** 를 화면과
    #: 시험이 확인할 수 있어야 해서다.
    test_date: str = ""


class EisDashboardOut(BaseModel):
    rows: list[EisDashboardRow] = []
    #: 셀에 안 붙은 스펙트럼의 수.  0 이면 안 보여 준다 -- 붙이는 것은 일이고,
    #: 그 일이 남아 있다는 사실은 여기서만 보인다.
    unattached: int = 0


# --------------------------------------------------------------------------
# GITT 대시보드 — 셀 한 줄
# --------------------------------------------------------------------------
class GittDashboardRow(BaseModel):
    """GITT 를 가진 셀 하나.

    확산계수가 이 섹션의 답이므로 한 줄의 요점도 그것이다: 낼 수 있는가,
    낼 수 없다면 무엇이 없어서인가.
    """

    sample_id: int | None = None
    sample_name: str = ""
    #: EIS 대시보드와 같은 셋 -- 안 붙은 기록도 이름으로 한 줄 나오고,
    #: 그 이름은 기록으로 가는 길이자 지울 대상이다.
    name: str = ""
    gitt_id: int | None = None
    attached: bool = True
    #: EIS 대시보드와 같은 셋 -- 화면이 그룹·소그룹으로 거를 수 있게.
    group_id: int | None = None
    group_name: str = ""
    group_parent_name: str = ""
    owner: str = ""
    #: 이 셀의 GITT 기록들에 적힌 목적들 (자유 입력).
    purposes: list[str] = []
    records: int = 0
    pulses: int = 0
    #: D 를 낼 수 있는 기록의 수.  재료 상수가 없으면 못 낸다 (ADR 0020).
    ready: int = 0
    #: 아직 없는 재료 상수의 이름들 -- 이 셀에서 다음에 할 일이 곧 이것이다.
    missing: list[str] = []
    #: 낼 수 있는 기록들의 D 중 최소·최대 (cm²/s).  하나뿐이면 둘이 같다.
    #: 평균을 내지 않는 이유는 D 가 SOC 를 따라 자릿수로 움직이기 때문이다 --
    #: 한 숫자로 줄이면 그 숫자가 아무 SOC 도 뜻하지 않는다.
    diffusion_low: float | None = None
    diffusion_high: float | None = None
    measured_at: datetime | None = None
    #: `EisDashboardRow.uploaded_at` 과 같은 뜻 — 표의 기본 정렬.
    uploaded_at: datetime | None = None
    #: `EisDashboardRow.test_date` 와 같은 뜻 — 안 적은 줄이 맨 위로 간다.
    test_date: str = ""


class GittDashboardOut(BaseModel):
    rows: list[GittDashboardRow] = []
    unattached: int = 0


class FeedbackReplyOut(BaseModel):
    id: int
    note_id: int
    created_at: datetime
    created_by: str = ""
    body: str


class FeedbackNoteOut(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: str = ""
    kind: str
    body: str
    resolved_at: datetime | None = None
    resolved_by: str = ""
    replies: list[FeedbackReplyOut] = []


class FeedbackNoteIn(BaseModel):
    kind: str = "issue"
    body: str


class FeedbackNoteUpdate(BaseModel):
    """빈 값은 "안 건드림" 이다 — 셋 다 따로 눌린다."""
    kind: str | None = None
    body: str | None = None
    #: True 면 정리됨으로 접고, False 면 다시 연다.
    resolved: bool | None = None


class FeedbackReplyIn(BaseModel):
    body: str


# -- EIS 검수 (ADR 0040) ---------------------------------------------------------

class AuditFindingOut(BaseModel):
    """판정 하나.  ``severity`` 는 기계가, ``label`` 은 사람이 읽는다."""

    severity: str
    label: str
    code: str
    message: str
    #: 이 판정이 기대는 논문 기록의 id (ADR 0042) — 내용은 ``references`` 에.
    refs: list[str] = []
    #: 다시 맞추면 이 판정이 풀리는 회로, 권하는 순서로 (ADR 0045).  `bml refit`
    #: 이 이것을 맞춰 본다 — 문장에서 회로를 긁어내지 않는다.
    circuits: list[str] = []
    #: 다시 맞출 때 둘 주파수 하한 (Hz) — 저주파 끝이 KK 를 어긴 판정만, 쓰는
    #: 맞춤이 아직 그 아래 점을 쓸 때만 싣는다 (ADR 0045 보완 4).
    low_hz: float | None = None
    #: 무엇에 대한 판정인가 (ADR 0046): ``points`` 는 점 자체(Kramers–Kronig ·
    #: 잡음 · 저주파 유도성 — 측정의 사정), ``fit`` 은 쓰는 맞춤, ``record`` 는
    #: 기록(두께·면적·원본).  스펙트럼 화면이 이것으로 칸을 나눈다.
    scope: str = ""


class AuditReferenceOut(BaseModel):
    """보고서가 인용한 논문 기록 하나."""

    id: str
    #: "Irvine–Sinclair–West 1990, p. 135 (Sect. 2.2; Fig. 4b,c)"
    citation: str
    claim_ko: str
    #: 그 쪽에서 찾을 수 있는 원문 (25 단어까지).
    quote: str = ""


class AuditSpectrumOut(BaseModel):
    """스펙트럼 하나의 검수 — 판정과, 판정을 다시 따져 볼 수 있는 수들."""

    id: int
    name: str
    kind: str
    cell_config: str = ""
    purpose: str = ""
    sweep_index: int = 1
    sweep_count: int = 1
    sha256: str
    n_points: int = 0
    thickness_um: float | None = None
    area_cm2: float | None = None
    circuit: str = ""
    chi_squared: float | None = None
    #: ``|Z_fit − Z| / |Z|`` — 맞춘 구간의 평균·최대, 그리고 최대가 난 주파수.
    misfit_mean: float | None = None
    misfit_max: float | None = None
    misfit_at_hz: float | None = None
    parameters: list[dict[str, Any]] = []
    blocking: dict[str, Any] = {}
    arcs: list[dict[str, Any]] = []
    #: 선형 Kramers–Kronig 검사 (ADR 0043) — ``judged``, 잔차 최대·그 주파수,
    #: 잡음 σ, Voigt 수.  ``judged`` 가 거짓이면 ``reason``.
    kk: dict[str, Any] = {}
    #: 스윕 동안의 직류 수준 (ADR 0043 보완 7) — 셀이 쉬었는지.  ``judged``,
    #: 시작·끝의 ``current_ua`` (µA) · ``potential_v`` (V), ``duration_s``, 한
    #: 주기 동안 교류 진폭 대비 가장 크게 움직인 몫 ``share`` 와 그 ``at_hz``.
    #: ``judged`` 가 거짓이면 ``reason`` (파일에 그 열이 없다).  판정은 아직 없다.
    dc: dict[str, Any] = {}
    findings: list[AuditFindingOut] = []
    #: 가장 무거운 판정 (``problem`` / ``check`` / ``note``), 없으면 ``None``.
    worst: str | None = None


class AuditResidualsOut(BaseModel):
    """점마다 얼마나 어긋났나 — ``|ΔZ| / |Z|`` (비율), 낮은 주파수부터.

    ``kk`` 는 선형 KK 모델이 못 그린 몫이다: 회로와 상관없이 **점 자체**가 선형·
    시불변 계와 안 맞는 정도.  ``fit`` 은 쓰는 맞춤이 맞춘 구간에서 못 그린 몫이다.
    둘을 한 그림에 놓으면 어긋남이 측정 탓인지 회로 탓인지가 보인다 (ADR 0043).
    """

    frequency_hz: list[float] = []
    kk: list[float] = []
    fit_frequency_hz: list[float] = []
    fit: list[float] = []
    #: KK 잔차의 잡음 (1.4826 × 중앙 절댓값).
    sigma: float | None = None
    #: 이 선을 넘은 점을 KK 어긋남으로 본다 — ``max(2 %, 6σ)``.
    limit: float | None = None


class SpectrumAuditDetailOut(BaseModel):
    """스펙트럼 화면의 검수 칸 — `bml audit` 이 그 스펙트럼에 대해 하는 말 그대로."""

    audit: AuditSpectrumOut
    references: list[AuditReferenceOut] = []
    residuals: AuditResidualsOut = AuditResidualsOut()


class AuditScanOut(BaseModel):
    """스윕 여럿이 든 파일 하나 — 스윕마다가 아니라 **파일로** 봐야 보이는 것."""

    sha256: str
    name: str
    purpose: str = ""
    sweeps: int
    symmetric: bool = False
    #: 대칭셀 스캔이면 스윕마다 ``{index, temperature_c, typed_ohm, crossing_ohm,
    #: re_min_ohm, re_max_ohm}`` — 마지막 둘은 그 스윕의 Re(Z) 가 지나간 범위.
    rows: list[dict[str, Any]] = []
    findings: list[AuditFindingOut] = []
    worst: str | None = None


class EisAuditOut(BaseModel):
    generated_at: datetime
    total: int
    #: 스펙트럼을 **가장 무거운 판정**으로 센 것 — ``problem`` / ``check`` /
    #: ``note`` / ``clean``.
    counts: dict[str, int]
    spectra: list[AuditSpectrumOut] = []
    scans: list[AuditScanOut] = []
    #: 판정들이 인용한 논문 기록, 처음 나온 순서로.
    references: list[AuditReferenceOut] = []


class RefitTryOut(BaseModel):
    """권한 회로 하나를 한 시작점에서 맞춰 본 것 (ADR 0045)."""

    circuit: str
    #: ``seeded`` = 쓰던 맞춤의 값에서, ``default`` = 화면과 같은 기본 시작점에서.
    start: str
    converged: bool
    chi_squared: float | None = None
    misfit_mean: float | None = None
    #: σ 에 쓰는 저항 (Ω) — 전고체 막는 대칭셀에서만.
    sigma_ohm: float | None = None
    accepted: bool = False
    #: 받아들이지 않은 까닭 — 검수의 문장 그대로.
    reason: str = ""
    #: 받아들였을 때 남은 문제 판정의 수.
    problems_left: int | None = None
    #: 맞춘 창의 하한 (Hz) — 저주파 끝이 KK 를 어겨 판정이 권한 것 (보완 4).
    #: 비면 쓰는 맞춤의 창 그대로다.
    low_hz: float | None = None
    #: 맞춘 창의 상한 (Hz) — 구간 위에 아크가 걸쳐 판정이 권한 것 (보완 10).
    #: 비면 쓰는 맞춤의 창 그대로다.
    high_hz: float | None = None
    #: 아크를 더한 맞춤이 그 아크를 어떻게 그렸나 — ``R0 97.5 Ω + R1 30.4 Ω (고주파
    #: 아크, 꼭지 1.03e+06 Hz, n 0.90)``.  왜 안 받았는지 사람이 볼 수 있게 (보완 10).
    detail: str = ""


class RefitValueOut(BaseModel):
    """같은 회로로 하한만 올려 다시 맞췄을 때, 파라미터 하나의 옛 값 → 새 값."""

    name: str
    old: float | None = None
    new: float | None = None
    #: 새 맞춤에서 정해졌나 — 검수 글의 ``?`` 와 같은 규칙.
    determined: bool = True
    #: 옛 맞춤에서 정해졌었나.
    was_determined: bool = True
    #: 새 맞춤이 저장한 미결정 사유 (``seed_spread`` 등, `wrdkit.eis.fit`).
    reason: str = ""


class RefitSpectrumOut(BaseModel):
    """스펙트럼 하나를 권한 회로·하한으로 다시 맞춰 본 결과."""

    id: int
    name: str
    old_fit_id: int
    old_circuit: str
    old_chi_squared: float | None = None
    old_misfit_mean: float | None = None
    #: 옛 맞춤의 σ 에 쓰는 저항 (Ω).  전고체 막는 대칭셀이 아니면 비었다.
    old_sigma_ohm: float | None = None
    #: 이 스펙트럼을 대상으로 만든 문제 판정 — 회로를 실은 것.
    problems: list[AuditFindingOut] = []
    #: 옛 맞춤의 문제 판정 **전부** (회로를 안 실은 것까지) — 새 것과 견주는 수.
    old_problems: list[AuditFindingOut] = []
    #: 이 스펙트럼을 대상으로 만든 확인 — 배선 인덕턴스가 빠졌다는 판정 (보완 8),
    #: 구간 위에 아크가 걸쳤다는 판정 (보완 10).
    checks: list[AuditFindingOut] = []
    #: 옛 맞춤이 쓴 가장 낮은 점 (Hz).
    old_low_hz: float | None = None
    #: 저주파 끝이 KK 를 어겨 판정이 권한 하한 (Hz) — 비면 하한은 그대로 두었다.
    low_hz: float | None = None
    #: 옛 맞춤이 쓴 가장 높은 점 (Hz).
    old_high_hz: float | None = None
    #: 구간 위에 아크가 걸쳐 판정이 권한 상한 (Hz) — 비면 상한은 그대로 두었다.
    high_hz: float | None = None
    tries: list[RefitTryOut] = []
    #: 고른 새 맞춤.  비면 아무것도 받아들여지지 않아 그대로 뒀다.
    new_circuit: str = ""
    #: 저장된 새 맞춤의 id.  맞춰 보기만 했으면(``dry_run``) 비었다.
    new_fit_id: int | None = None
    new_chi_squared: float | None = None
    new_misfit_mean: float | None = None
    new_sigma_ohm: float | None = None
    #: 새 맞춤에 남은 문제 판정.
    new_problems: list[AuditFindingOut] = []
    #: 새 맞춤에 남은 그 확인들 — ``checks`` 와 견주어 풀린 것을 적는다.
    new_checks: list[AuditFindingOut] = []
    #: 새 맞춤이 쓴 가장 낮은 점 (Hz).
    new_low_hz: float | None = None
    #: 하한을 올려 맞춤에서 뺀 점의 수와 그 주파수 범위 ``[낮은, 높은]``.
    dropped_points: int = 0
    dropped_band_hz: list[float] = []
    #: 새 맞춤이 쓴 가장 높은 점 (Hz).
    new_high_hz: float | None = None
    #: 상한을 올려 맞춤에 더한 점의 수와 그 주파수 범위 ``[낮은, 높은]`` (보완 10).
    added_points: int = 0
    added_band_hz: list[float] = []
    #: 더한 아크를 새 맞춤이 어떻게 그렸나 (`RefitTryOut.detail`).
    added_arc: str = ""
    #: 회로가 그대로일 때 파라미터마다 옛 값 → 새 값.  회로가 바뀌면 이름이
    #: 가리키는 소자가 달라 견주지 않는다 (비었다).
    values: list[RefitValueOut] = []


class RefitSkipOut(BaseModel):
    id: int
    name: str
    reason: str


class EisRefitOut(BaseModel):
    """`bml refit` 한 번 — 검수가 권한 회로로 한꺼번에 다시 맞춘 결과 (ADR 0045)."""

    #: 이 묶음의 이름 (``refit-…``).  저장된 새 맞춤의 ``origin`` 이다.
    origin: str
    dry_run: bool
    generated_at: datetime
    #: 쓰는 맞춤이 있는 스펙트럼 수 — 본 것.
    total: int
    #: 회로를 실은 문제 판정이 있거나, 저주파 끝이 KK 를 어겨 하한이 권해졌거나,
    #: 배선 인덕턴스가 빠졌거나, 구간 위에 아크가 걸친 것 — 맞춰 본 것.
    targets: int
    #: 대상 중 하한이 권해진 것 (보완 4).  회로를 권한 문제도 있으면 둘 다 센다.
    windows: int = 0
    #: 대상 중 배선 인덕턴스가 빠져 ``L1-`` 를 붙여 맞춘 것 (보완 8).
    wiring: int = 0
    #: 대상 중 구간 위에 아크가 걸쳐 아크 하나를 더한 회로로 맞춘 것 (보완 10).
    arcs: int = 0
    #: 맞춤 판정에 문제가 있지만 권할 회로가 없는 것 — 건드리지 않았다.
    unoffered: int = 0
    changed: int = 0
    kept: int = 0
    spectra: list[RefitSpectrumOut] = []
    #: 점을 못 읽어 검수도 못 한 것.
    skipped: list[RefitSkipOut] = []


class RefitUndoneOut(BaseModel):
    id: int
    name: str
    #: 지운 묶음의 회로.
    removed_circuit: str
    #: 이제 쓰는 맞춤의 회로 — 비면 쓸 맞춤이 없다.
    now_circuit: str = ""
    #: 지운 맞춤과 이제 쓰는 맞춤이 쓴 가장 낮은 점 (Hz) — 하한만 올린 묶음은
    #: 회로가 같아 이것으로 무엇이 돌아갔는지 적는다.
    removed_low_hz: float | None = None
    now_low_hz: float | None = None


class EisRefitUndoOut(BaseModel):
    """마지막 묶음을 지운 결과 — 또는 지우면 어떻게 되는지 (``dry_run``).
    묶음이 없으면 ``origin`` 이 비었다."""

    origin: str = ""
    removed: int = 0
    spectra: list[RefitUndoneOut] = []
    #: 보기만 했다 — 아무것도 지우지 않았다 (`GET …/refit/undo`).
    dry_run: bool = False


class EisReparseChange(BaseModel):
    id: int
    name: str
    #: 무엇이 달라졌나 — 점 수, 주파수 범위, 가장 크게 달라진 |Z| 의 비율.
    detail: str


class EisReparseOut(BaseModel):
    """EIS 원본을 전부 다시 읽은 결과 (ADR 0040).  실패는 이름을 적는다."""

    total: int
    reparsed: int
    #: 옛 캐시와 **다른** 점이 나온 스펙트럼.  맞춤은 옛 점으로 한 것이므로
    #: 다시 맞춰야 값과 점이 짝이 맞는다 — `bml reparse` 는 바로 이어서 한다.
    changed: list[EisReparseChange] = []
    failed: list[ReparseFailure] = []
