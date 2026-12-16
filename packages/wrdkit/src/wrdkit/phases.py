"""Formation and the main run: where the run proper starts (ADR 0049).

The reference cycle of ADR 0004 and "main cycle 1" are one question -- where
does the run proper start? -- so one function answers both, and the same
answer numbers the cycles the way a person reads them: F1, F2 for formation,
1, 2, 3 ... for the main run.

Order of evidence, first that speaks wins:

1. **A person typed it** (ADR 0018's rule for rows older than the source
   column included).
2. **The record does not start at cycle 1.**  A continuation file on its own
   (``..._012.wrd`` from cycle 201) carries none of the cycles before the
   loop, so nothing here can be counted and the old rule stands: 3, or 1 when
   the schedule declares no formation.
3. **The schedule declares no formation** (ADR 0018) -> the first cycle that
   charges or discharges.
4. **The schedule's pre-loop charge current is lower than the loop's** by
   more than ``CURRENTS_DIFFER`` -> the first cycle whose *recorded* charge
   current is within ``CURRENT_MATCHES`` of the loop's.  This is the
   instrument saying which cycles were formation (CLAUDE.md §0.3).  Every
   cycle before it must have charged at or below the pre-loop current; one
   that charged at neither rate means the schedule and the record disagree,
   and then the currents say nothing.
5. **Otherwise** the third cycle that charges or discharges: two formation
   cycles, the convention of ADR 0004.

**A cycle with neither a charge nor a discharge step is neither formation nor
main.**  It is a rest, and a rest makes no capacity and loses none -- the
reasoning ADR 0018 applied to schedule steps, applied here to whole cycles.
Plans that open with an OCV rest logged as cycle 1 put formation on cycles 2-3
and the first main discharge on cycle 4; anchoring at 3 there divides by the
second formation cycle, which ran at a lower rate and so holds more capacity.

Nothing here is stored.  The API re-plans on every read (ADR 0018 §결정): a
file attached later or a better rule must move the answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from .cycles import CycleSummary

__all__ = ["CycleFacts", "PhasePlan", "plan_phases", "facts_from_summaries",
           "DEFAULT_REFERENCE_CYCLE", "FORMATIONLESS_REFERENCE_CYCLE",
           "LEADING_CYCLES", "CURRENTS_DIFFER", "CURRENT_MATCHES",
           "MAX_FORMATION_CYCLES"]

#: Formation normally takes two cycles, so cycle 3 is the first that reflects
#: steady-state behaviour (ADR 0004).  Overridable per sample.
DEFAULT_REFERENCE_CYCLE = 3

#: Where to anchor when the schedule declares no formation at all.  There is
#: nothing to step over, and cycles 1-3 of such a cell are already degradation
#: -- folding them into the baseline flatters the retention (ADR 0018).
FORMATIONLESS_REFERENCE_CYCLE = 1

#: The loop's charge current and the pre-loop one must differ by more than
#: this fraction (of the larger) before recorded currents can tell the two
#: phases apart.  A schedule that forms and cycles at the same rate gives the
#: currents nothing to say, and rule 5 answers instead.
CURRENTS_DIFFER = 0.2

#: A cycle whose largest charge current is within this fraction of the loop's
#: charge current ran the loop.  Cyclers hold a set current to well under 1 %;
#: 10 % leaves room for a current range switch without reaching a formation
#: rate, which is a round fraction (1/2, 1/5, 1/10) of the cycling one.
CURRENT_MATCHES = 0.1

#: More "formation" cycles than this means the currents are not separating
#: the phases (a loop current that no cycle reaches), not a long formation.
MAX_FORMATION_CYCLES = 10

#: How many leading cycles a plan ever reads before it is decided: a few rests,
#: ``MAX_FORMATION_CYCLES`` of formation, then the first main cycle.  Lists of
#: many cells read only this much per cell (ADR 0049 §4).
LEADING_CYCLES = 16


@dataclass(frozen=True)
class CycleFacts:
    """What the plan needs to know about one cycle."""

    cycle: int
    has_charge: bool
    has_discharge: bool
    #: The largest charge current of the cycle (A), ``None`` when not recorded.
    charge_current_a: float | None = None

    @property
    def has_branch(self) -> bool:
        return self.has_charge or self.has_discharge


@dataclass(frozen=True)
class PhasePlan:
    """Where the main run starts, who decided, and what came before it."""

    #: Main cycle 1, as a file cycle number.  Also the retention reference.
    main_start: int
    #: ``user`` | ``formationless`` | ``currents`` | ``default``.
    reason: str
    #: Cycles before ``main_start`` that charge or discharge (F1, F2, ...).
    formation: tuple[int, ...] = ()
    #: Cycles before ``main_start`` with neither branch -- rests.
    rest: tuple[int, ...] = ()
    #: One line saying how the answer was reached, for logs and the CLI.
    note: str = ""

    def phase(self, cycle: int) -> str:
        """``main``, ``rest`` or ``formation``."""
        if cycle >= self.main_start:
            return "main"
        if cycle in self.rest:
            return "rest"
        return "formation"

    def main_number(self, cycle: int) -> int | None:
        """1, 2, 3 ... from ``main_start``; ``None`` before it."""
        return cycle - self.main_start + 1 if cycle >= self.main_start else None

    def formation_number(self, cycle: int) -> int | None:
        """1 for F1, 2 for F2 ...; ``None`` when the cycle is not formation.

        A cycle before ``main_start`` that the plan was not shown is still
        formation, but its number among the others is unknown -- ``None``.
        """
        if cycle in self.formation:
            return self.formation.index(cycle) + 1
        return None

    def axis(self, cycle: int) -> int:
        """Where a plot draws this cycle: main numbering, formation at <= 0."""
        return cycle - self.main_start + 1

    def label(self, cycle: int) -> str:
        """The number a person reads (ADR 0049 §3).

        ``1``, ``2`` ... from ``main_start``; ``F1``, ``F2`` ... for formation;
        ``rest`` for a cycle with neither branch.  A formation cycle the plan
        was not shown is ``F`` alone -- which one it was is unknown, and a
        guessed ``F3`` would read as a fact.
        """
        phase = self.phase(cycle)
        if phase == "main":
            return str(self.main_number(cycle))
        if phase == "rest":
            return "rest"
        number = self.formation_number(cycle)
        return f"F{number}" if number else "F"


def facts_from_summaries(summaries: Iterable[CycleSummary]) -> list[CycleFacts]:
    """Read the facts off parsed cycles: a branch exists when a step does.

    Steps, not currents or capacities, decide (the same rule as the stored
    ``has_*_step`` columns): one -2e-12 A sample is not a discharge, and a
    CV-only branch is one even with no CC capacity.
    """
    out = []
    for summary in summaries:
        modes = {step.mode for step in summary.steps}
        out.append(CycleFacts(
            cycle=summary.cycle_number,
            has_charge="charge" in modes,
            has_discharge="discharge" in modes,
            charge_current_a=summary.max_charge_current_a,
        ))
    return out


def _typed_by_person(stored: int | None, by_user: bool | None) -> int | None:
    if by_user and stored:
        return stored
    if by_user is None and stored and stored != DEFAULT_REFERENCE_CYCLE:
        # 옛 행이다.  3 이 아닌 값은 기본값일 수 없으므로 사람이 친 것이다
        # (ADR 0018).
        return stored
    return None


def _third_branch(ordered: Sequence[CycleFacts], branch: Sequence[CycleFacts]) -> int:
    """The convention: the third cycle that charges or discharges.

    While fewer have been recorded, the next cycles are taken to carry
    branches and the count runs forward -- a running cell whose cycle 1 was a
    rest and whose cycle 2 is still forming anchors at 4, not at 3.
    """
    need = DEFAULT_REFERENCE_CYCLE
    if len(branch) >= need:
        return branch[need - 1].cycle
    last = branch[-1].cycle if branch else ordered[-1].cycle
    return last + need - len(branch)


def _by_currents(branch: Sequence[CycleFacts], formation: str,
                 formation_current_a: float | None,
                 cycling_current_a: float | None) -> tuple[str, int] | None:
    """Rule 4.  ``("start", n)``, ``("forming", last)`` or ``None`` to pass.

    A cycle is formation when it charged **at or below** the schedule's
    pre-loop current -- a formation may step up through slower rates first,
    and the schedule reports the fastest of them.  It is main when it charged
    within ``CURRENT_MATCHES`` of the loop's.  A cycle that is neither means
    the record and the schedule disagree (a misread step, or data that did
    not come from this schedule), and then the currents decide nothing:
    reading such a record as "still forming" would push main cycle 1 past
    every cycle there is, and the cell would have no retention at all.

    ``forming`` means every cycle so far charged at the formation rate: the
    cell is still in formation and the first main cycle has not been logged.
    """
    if formation != "yes" or not formation_current_a or not cycling_current_a:
        return None
    loop = abs(cycling_current_a)
    pre = abs(formation_current_a)
    if pre >= loop or loop - pre <= CURRENTS_DIFFER * loop:
        # 같은 전류면 전류가 가를 것이 없다.  루프 앞이 더 세면 그 앞에 있는
        # 것은 화성만이 아니다 (율속 시험 같은 것) -- 화성은 느리게 한다.
        return None
    forming: list[int] = []
    for facts in branch:
        current = facts.charge_current_a
        if current is None or current <= 0:
            # 앞쪽 사이클의 충전 전류를 모르면 어디까지가 화성인지도 모른다.
            return None
        if abs(current - loop) <= CURRENT_MATCHES * loop:
            # 스케줄은 화성이 있다는데 기록은 루프 전류로 시작한다 -- 둘이
            # 엇갈리면 어느 쪽도 믿지 않는다.
            return ("start", facts.cycle) if forming else None
        if current > pre * (1 + CURRENT_MATCHES):
            # 화성 전류도 루프 전류도 아니다 -- 기록과 스케줄이 엇갈린다.
            return None
        forming.append(facts.cycle)
        if len(forming) > MAX_FORMATION_CYCLES:
            return None
    return ("forming", forming[-1]) if forming else None


def plan_phases(facts: Iterable[CycleFacts], *, formation: str = "unclear",
                formation_current_a: float | None = None,
                cycling_current_a: float | None = None,
                stored: int | None = None,
                by_user: bool | None = None) -> PhasePlan:
    """Decide main cycle 1 (= the reference cycle) for one cell (ADR 0049).

    ``facts`` are the cell's cycles in any order -- all of them, or at least
    the first ``LEADING_CYCLES``.  ``formation`` is the schedule's verdict
    (``yes`` / ``no`` / ``unclear``, ADR 0018), the two currents are the
    schedule's pre-loop and loop charge currents, ``stored`` the sample's
    saved reference cycle and ``by_user`` whether a person typed it (``None``
    when the record predates that being written down).
    """
    ordered = sorted(facts, key=lambda f: f.cycle)

    typed = _typed_by_person(stored, by_user)
    if typed is not None:
        return _plan(ordered, typed, "user",
                     f"main cycle 1 is cycle {typed}, as typed")

    if not ordered or ordered[0].cycle != 1:
        # 앞이 없는 기록이다 -- 이어 붙인 파일만 있다.  셀 수 있는 것이 없으니
        # 예전 규칙 그대로 (ADR 0004 · 0018).
        if formation == "no":
            return _plan(ordered, FORMATIONLESS_REFERENCE_CYCLE, "formationless",
                         "no formation in the schedule; the record starts later")
        return _plan(ordered, DEFAULT_REFERENCE_CYCLE, "default",
                     "the record starts after cycle 1; formation taken as two cycles")

    branch = [f for f in ordered if f.has_branch]
    if formation == "no":
        start = branch[0].cycle if branch else ordered[-1].cycle + 1
        return _plan(ordered, start, "formationless",
                     f"no formation in the schedule; first cycle with a branch is {start}")

    default = _third_branch(ordered, branch)
    by_current = _by_currents(branch, formation, formation_current_a,
                              cycling_current_a)
    if by_current is not None:
        kind, cycle = by_current
        if kind == "start":
            return _plan(ordered, cycle, "currents",
                         f"cycle {cycle} is the first at the loop's charge current")
        if cycle + 1 > default:
            # 아직 화성 중이고 이미 두 사이클을 넘겼다 -- 관례대로 3번째에
            # 두면 화성 한가운데가 기준이 된다.
            return _plan(ordered, cycle + 1, "currents",
                         f"cycles up to {cycle} ran below the loop's charge current")
    return _plan(ordered, default, "default",
                 f"formation taken as two cycles; main cycle 1 is cycle {default}")


def _plan(ordered: Sequence[CycleFacts], start: int, reason: str, note: str) -> PhasePlan:
    before = [f for f in ordered if f.cycle < start]
    return PhasePlan(
        main_start=start,
        reason=reason,
        formation=tuple(f.cycle for f in before if f.has_branch),
        rest=tuple(f.cycle for f in before if not f.has_branch),
        note=note,
    )
