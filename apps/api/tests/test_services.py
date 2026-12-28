"""Service-layer behaviour that no router exposes directly."""

import os
import re
import time
from datetime import datetime, timedelta

import pytest
from sqlalchemy import event
from sqlmodel import Session, select

from app import memo, services
from app.db import engine
from app.models import CycleRecord, Run, Sample

import synthetic


@pytest.fixture
def instrument_clock(monkeypatch):
    """Run the test as if the lab PC were on KST, as it is in Yongin."""
    if not hasattr(time, "tzset"):
        pytest.skip("changing the process time zone needs a POSIX platform")
    # Put back whatever was there, not "nothing".  CI runs this suite under a
    # timezone matrix (TZ=Asia/Seoul, America/Los_Angeles); popping the
    # variable would leave every later test on UTC, so a zone-sensitive bug
    # would pass or fail depending on which test ran first.
    previous = os.environ.get("TZ")
    monkeypatch.setenv("TZ", "KST-9")
    time.tzset()
    yield
    # monkeypatch restores the variable, but only tzset re-reads it.
    if previous is None:
        os.environ.pop("TZ", None)
    else:
        os.environ["TZ"] = previous
    time.tzset()


def _report(client, sample_id, wrd_bytes, end_time: datetime):
    client.post("/api/runs/upload", params={"sample_id": sample_id},
                files={"file": ("c_012.wrd", wrd_bytes, "application/octet-stream")})
    with Session(engine) as session:
        sample = session.get(Sample, sample_id)
        for run in sample.runs:
            run.end_time = end_time
            session.add(run)
        session.commit()
        session.refresh(sample)
        return services.build_cell_report(session, sample)


def _recency(report):
    return [e for e in report.evidence if e.signal == "recency"]


def test_a_run_with_no_schedule_keeps_formation_uncertain():
    """스케줄을 못 읽은 파일은 "모름" 이지 무표가 아니다 (§0.4).

    건너뛰면 남은 파일 하나의 "no" 가 셀 전체의 "no" 가 되고, 기준이 1 로
    옮겨 간다 -- formation 을 담은 파일이 바로 그 못 읽은 쪽일 수 있다.
    """
    from types import SimpleNamespace as NS
    no = NS(schedule_json='{"formation": "no"}')
    silent = NS(schedule_json="")
    assert services.sample_formation(NS(runs=[no, silent])) == "unclear"
    assert services.sample_formation(NS(runs=[no])) == "no"
    yes = NS(schedule_json='{"formation": "yes"}')
    assert services.sample_formation(NS(runs=[yes, silent])) == "yes"
    assert services.sample_formation(NS(runs=[])) == "unclear"


def test_a_cell_silent_for_hours_is_not_called_running(
        client, sample_id, wrd_bytes, instrument_clock):
    """The file's clock is the lab PC's, so ours has to be read the same way.

    Subtracting a KST wall clock from a naive UTC "now" makes every record
    look nine hours younger, which keeps a stopped cell "running" for a whole
    working day.
    """
    report = _report(client, sample_id, wrd_bytes,
                     datetime.now() - timedelta(hours=3))

    assert [e.points_to for e in _recency(report)] == ["finished"]
    assert report.state == "finished"


def test_a_timestamp_from_a_clock_we_do_not_share_gives_no_recency_evidence(
        client, sample_id, wrd_bytes):
    """A future last sample would read as fresh and print a negative age."""
    report = _report(client, sample_id, wrd_bytes,
                     datetime.now() + timedelta(hours=9))

    assert _recency(report) == []
    assert not any(re.search(r"-\d", e.detail) for e in report.evidence)


def test_a_timestamp_a_minute_ahead_still_counts_as_just_now(
        client, sample_id, wrd_bytes):
    """Two PCs drift by seconds; that is not a reason to withhold a verdict."""
    report = _report(client, sample_id, wrd_bytes,
                     datetime.now() + timedelta(minutes=1))

    assert [e.points_to for e in _recency(report)] == ["running"]
    assert "0.0 h" in _recency(report)[0].detail


# --- 셀 전부를 훑는 화면 (ADR 0048 보완 5) ---------------------------------------


def _cell(client, name: str, *, files: int = 1, seed: int = 0) -> int:
    """파일 *files* 개가 붙은 셀 하나.  내용이 겹치면 중복으로 거절되므로 용량을 달리한다."""
    sample = client.post("/api/samples", json={"name": name}).json()["id"]
    for index in range(files):
        start = synthetic.ticks_ago((files - index) * 40_000)
        payload = synthetic.build_wrd(
            synthetic.make_cycles(n_cycles=5, points_per_branch=10, start_ticks=start,
                                  capacity_mah=4.0 + seed + index / 10),
            start_ticks=start)
        response = client.post("/api/runs/upload", params={"sample_id": sample},
                               files={"file": (f"{name}_{index + 1:03d}.wrd", payload,
                                               "application/octet-stream")})
        assert response.status_code == 201, response.text
    return sample


def test_reading_every_cell_at_once_gives_each_cell_the_rows_it_had(client, monkeypatch):
    """한꺼번에 읽어도 셀마다 물은 것과 같은 행, 같은 차례여야 한다.

    틀리면 예외가 아니라 남의 셀의 용량이 온다.  대체된 파일(ADR 0032)이 끼지 않는
    것, 번호가 겹친 두 파일의 앞뒤, 파일 없는 셀이 빠지지 않는 것까지 본다.
    """
    split = _cell(client, "A-split", files=3)
    _cell(client, "B-one", seed=1)
    _cell(client, "C-empty", files=0)
    _cell(client, "D-one", seed=2)
    columns = [column.key for column in CycleRecord.__table__.columns]
    monkeypatch.setattr(services, "_RUNS_PER_READ", 2)      # 묶음의 경계도 지나가게

    with Session(engine) as session:
        first, second, third = session.exec(
            select(Run).where(Run.sample_id == split).order_by(Run.id)).all()
        third.superseded_by = second.id
        for record in session.exec(select(CycleRecord).where(CycleRecord.run_id == second.id)):
            record.cycle_number = record.cycle_index + 1     # 첫 파일과 번호가 겹친다
        session.commit()

    for _turn in ("데이터베이스에서", "메모리에서"):
        with Session(engine) as session:
            samples = list(session.exec(select(Sample).order_by(Sample.name)).all())
            seen = []
            for sample, rows in services.with_cycle_records(session, samples):
                alone = services.sample_cycle_records(session, sample)
                assert ([tuple(getattr(row, name) for name in columns) for row in rows]
                        == [tuple(getattr(row, name) for name in columns) for row in alone])
                seen.append((sample.name, len(rows)))
        assert seen == [("A-split", 10), ("B-one", 5), ("C-empty", 0), ("D-one", 5)]


def _rows_read(call) -> int:
    """``call`` 이 도는 동안 사이클 행을 물은 횟수."""
    count = 0

    def record(_connection, _cursor, statement, *_rest):
        nonlocal count
        count += "FROM cycle_record" in statement

    event.listen(engine, "before_cursor_execute", record)
    try:
        call()
    finally:
        event.remove(engine, "before_cursor_execute", record)
    return count


@pytest.mark.parametrize("path", ["/api/dashboard", "/api/samples"])
def test_cycle_rows_are_read_from_the_database_once(client, path):
    """행을 읽는 한 줄 한 줄이 다른 계산에게 자리를 내준다 -- 옆에서 업로드 하나가 돌면
    0.3 초짜리 대시보드가 일 분을 넘겼다 (ADR 0048 보완 6).  안 읽는 것이 가장 빠르다."""
    _cell(client, "A", files=2)
    _cell(client, "B", seed=1)
    ask = lambda: client.get(path).raise_for_status()  # noqa: E731
    assert _rows_read(ask) > 0
    assert _rows_read(ask) == 0


def test_kept_rows_never_outlive_what_they_were_read_from(client):
    """메모리의 행이 낡으면 예외가 아니라 **옛 숫자** 가 화면에 남는다.

    번호를 다시 매기는 길, 원본을 다시 읽는 길, 지웠다 다시 올리는 길을 하나씩 지나며
    대시보드가 늘 데이터베이스와 같은 말을 하는지 본다.
    """
    cell = _cell(client, "A", files=2)

    def agree() -> list[int]:
        with Session(engine) as session:
            sample = session.get(Sample, cell)
            (_, kept), = services.with_cycle_records(session, [sample])
            stored = services.sample_cycle_records(session, sample)
            assert [tuple(row) for row in kept] == [
                tuple(getattr(row, name) for name in kept[0]._fields) for row in stored]
            return [row.cycle_number for row in kept]

    assert agree() == list(range(1, 11))
    runs = sorted(run["id"] for run in client.get(f"/api/runs?sample_id={cell}").json())

    # 사람이 둘째 파일의 시작 번호를 고친다.
    client.patch(f"/api/runs/{runs[1]}", json={"cycle_offset": 20}).raise_for_status()
    assert agree() == [1, 2, 3, 4, 5, 21, 22, 23, 24, 25]

    # 계산이 바뀌어 원본에서 다시 읽는다: 번호도 파일도 그대로인데 숫자만 다르다.
    with Session(engine) as session:
        for record in session.exec(select(CycleRecord).where(CycleRecord.run_id == runs[0])):
            record.discharge_capacity_mah = 0.0
        session.get(Run, runs[0]).parsed_at = None
        session.commit()
    agree()
    client.post(f"/api/runs/{runs[0]}/reparse").raise_for_status()
    agree()
    with Session(engine) as session:
        (_, kept), = services.with_cycle_records(session, [session.get(Sample, cell)])
        assert all(row.discharge_capacity_mah > 0 for row in kept[:4])

    # 앞 파일을 지운다: 뒤 파일은 제 번호를 지키고, 지운 것은 나오지 않는다.
    client.delete(f"/api/runs/{runs[0]}").raise_for_status()
    assert agree() == [21, 22, 23, 24, 25]


def test_rows_read_across_a_renumbering_are_not_kept(client):
    """파일을 읽고 나서 행을 읽기 전에 누가 번호를 다시 매기면 둘은 서로 다른 때의
    것이다.  그것을 담으면 그 뒤로 내내 틀린 번호를 낸다."""
    cell = _cell(client, "A")
    with Session(engine) as session:
        sample = session.get(Sample, cell)
        run = sample.runs[0]
        with Session(engine) as other:
            for record in other.exec(select(CycleRecord).where(CycleRecord.run_id == run.id)):
                record.cycle_number += 7
            other.commit()
        list(services.with_cycle_records(session, [sample]))
        assert memo.cycle_rows(run.id, services._rows_proof(run)) is None


def test_the_rows_in_memory_have_a_ceiling(monkeypatch):
    memo.clear()
    monkeypatch.setattr(memo, "CYCLE_ROWS_LIMIT", 5)
    for run_id in (1, 2, 3):
        memo.keep_cycle_rows(run_id, ("sha",), (0, 0))
    assert memo.cycle_rows(1, ("sha",)) is None       # 가장 오래 안 본 것부터
    assert memo.cycle_rows(3, ("sha",)) == (0, 0)
    memo.keep_cycle_rows(4, ("sha",), (0,) * 9)        # 혼자 넘치면 그것만 남긴다
    assert memo.cycle_rows(3, ("sha",)) is None
    assert memo.cycle_rows(4, ("sha",)) == (0,) * 9
    memo.clear()


@pytest.mark.parametrize("path", ["/api/dashboard", "/api/samples"])
def test_more_cells_do_not_mean_more_queries(client, path):
    """셀마다 조회가 붙으면 셀이 느는 만큼 화면이 늦게 열린다.

    외장하드의 데이터베이스는 조회 하나하나가 비싸다 (WSL 에서 `/mnt/d` 는 파일마다
    Windows 를 거친다) -- 그래서 시간이 아니라 횟수를 고정한다.
    """
    def queries() -> int:
        count = 0

        def record(*_args):
            nonlocal count
            count += 1

        event.listen(engine, "before_cursor_execute", record)
        try:
            assert client.get(path).status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", record)
        return count

    _cell(client, "one", files=2)
    few = queries()
    for index in range(4):
        _cell(client, f"more-{index}", files=2, seed=index + 1)
    assert queries() == few
