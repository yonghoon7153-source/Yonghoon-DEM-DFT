"""메인 1번과 화성 번호가 API 끝까지 가는가 (ADR 0049).

랩 제안 (2026-12-16): 1번 사이클이 휴지뿐이면 메인의 첫 방전은 4번이다.  유지율의
분모, 표의 번호, 리포트와 비교 화면이 모두 같은 판정을 써야 한다 -- 한 곳만 4 를
말하고 다른 곳이 3 을 말하면 같은 셀이 화면마다 다른 유지율을 낸다.
"""

from __future__ import annotations

import csv
import io

import pytest
from sqlalchemy import event

from app.db import engine

import synthetic

PHASES = {"main_start": 4, "reason": "default", "formation": [2, 3], "rest": [1]}


@pytest.fixture
def rest_first(client, sample_id, rest_first_wrd_bytes):
    response = client.post("/api/runs/upload", params={"sample_id": sample_id},
                           files={"file": ("rest_first.wrd", rest_first_wrd_bytes,
                                           "application/octet-stream")})
    assert response.status_code == 201, response.text
    return sample_id


def test_a_cell_whose_first_cycle_only_rests_starts_main_at_four(client, rest_first):
    out = client.get(f"/api/samples/{rest_first}").json()
    assert out["reference_cycle_effective"] == 4
    assert out["reference_cycle_reason"] == "default"
    assert out["phases"] == PHASES
    # 저장값은 그대로다 -- 판정은 읽을 때 푼다 (ADR 0049 §4).
    assert out["reference_cycle"] == 3


def test_the_cell_list_says_the_same_as_the_cell(client, rest_first):
    row = next(s for s in client.get("/api/samples").json() if s["id"] == rest_first)
    assert row["reference_cycle_effective"] == 4
    assert row["phases"] == PHASES


def test_the_cycle_table_numbers_formation_apart_and_anchors_at_main_one(client, rest_first):
    body = client.get(f"/api/samples/{rest_first}/cycles").json()
    assert body["reference_cycle"] == 4
    assert body["reference_cycle_used"] == 4
    assert body["phases"] == PHASES

    rows = body["cycles"]
    assert [(r["cycle"], r["label"], r["phase"], r["main_cycle"]) for r in rows[:4]] == [
        (2, "F1", "formation", None),
        (3, "F2", "formation", None),
        (4, "1", "main", 1),
        (5, "2", "main", 2),
    ]
    assert rows[2]["retention_pct"] == pytest.approx(100.0)
    # 휴지뿐인 1번은 완료된 사이클이 아니다 -- 미완료 목록에 '휴지' 로 남는다.
    rest = [p for p in body["partial_cycles"] if p["cycle"] == 1]
    assert rest and rest[0]["label"] == "휴지" and rest[0]["phase"] == "rest"


def test_the_retention_denominator_is_the_first_main_cycle_not_the_second_formation(
        client, rest_first):
    rows = client.get(f"/api/samples/{rest_first}/cycles").json()["cycles"]
    by_cycle = {r["cycle"]: r for r in rows}
    main_one = by_cycle[4]["discharge_capacity_mah"]
    later = by_cycle[6]
    assert later["retention_pct"] == pytest.approx(
        100.0 * later["discharge_capacity_mah"] / main_one)


def test_one_file_of_the_cell_is_numbered_by_the_cell(client, rest_first):
    run = client.get("/api/runs").json()[0]
    body = client.get(f"/api/runs/{run['id']}/cycles").json()
    assert body["reference_cycle"] == 4
    assert body["phases"] == PHASES
    # 파일 하나의 표는 미완료 행도 보인다 (complete_only 기본 False) -- 휴지가 첫 줄.
    assert [r["label"] for r in body["cycles"][:4]] == ["휴지", "F1", "F2", "1"]


def test_the_report_anchors_where_the_table_does(client, rest_first):
    body = client.get(f"/api/samples/{rest_first}/report").json()
    assert body["reference"]["cycle"] == 4
    assert body["reference_cycle_reason"] == "default"
    assert body["phases"] == PHASES


def test_compare_carries_the_numbering_per_series(client, rest_first):
    body = client.get("/api/compare/cycles", params={"sample_ids": str(rest_first),
                                                     "metric": "retention"}).json()
    series = body["series"][0]
    assert series["reference_cycle_used"] == 4
    assert series["phases"] == PHASES
    first = series["points"][0]
    assert (first["cycle"], first["label"]) == (2, "F1")


def test_the_dashboard_row_carries_the_numbering(client, rest_first):
    rows = client.get("/api/dashboard").json()
    row = next(r for r in (rows["rows"] if isinstance(rows, dict) else rows)
               if r["sample_id"] == rest_first)
    assert row["reference_cycle"] == 4
    assert row["phases"] == PHASES


def test_what_a_person_types_moves_main_one_and_the_numbers_with_it(client, rest_first):
    client.patch(f"/api/samples/{rest_first}", json={"reference_cycle": 2})
    out = client.get(f"/api/samples/{rest_first}").json()
    assert (out["reference_cycle_effective"], out["reference_cycle_reason"]) == (2, "user")
    assert out["phases"] == {"main_start": 2, "reason": "user", "formation": [], "rest": [1]}
    rows = client.get(f"/api/samples/{rest_first}/cycles").json()["cycles"]
    assert [r["label"] for r in rows[:2]] == ["1", "2"]

    # 고정을 풀면 다시 판정이 일한다.
    client.patch(f"/api/samples/{rest_first}", json={"clear": ["reference_cycle"]})
    assert client.get(f"/api/samples/{rest_first}").json()["reference_cycle_effective"] == 4


def test_a_main_one_typed_far_out_still_numbers_every_formation_cycle(client, rest_first):
    """목록은 앞쪽 16 사이클만 읽는다 -- 사람이 그보다 뒤를 적었으면 거기까지 읽는다."""
    client.patch(f"/api/samples/{rest_first}", json={"reference_cycle": 7})
    row = next(s for s in client.get("/api/samples").json() if s["id"] == rest_first)
    assert row["phases"]["formation"] == [2, 3, 4, 5, 6]


def test_the_cell_list_reads_the_leading_cycles_of_every_cell_in_one_query(client, rest_first):
    """셀마다 사이클을 따로 물으면 목록이 셀 수에 비례해 느려진다 (ADR 0048 · 0049 §4)."""
    for offset, name in enumerate(("REST-02", "REST-03"), start=1):
        sample = client.post("/api/samples", json={"name": name}).json()
        start = synthetic.ticks_ago((20 + offset) * 660)   # 다른 바이트 -- sha256 중복이 아니게
        payload = synthetic.build_wrd(
            synthetic.opening_rest(synthetic.make_cycles(n_cycles=8, points_per_branch=30,
                                                         start_ticks=start)),
            start_ticks=start)
        response = client.post("/api/runs/upload", params={"sample_id": sample["id"]},
                               files={"file": (f"{name}.wrd", payload,
                                               "application/octet-stream")})
        assert response.status_code == 201, response.text

    statements: list[str] = []

    def record(_conn, _cursor, statement, *_args):
        if "FROM cycle_record" in statement:
            statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        rows = client.get("/api/samples").json()
    finally:
        event.remove(engine, "before_cursor_execute", record)
    assert [row["reference_cycle_effective"] for row in rows] == [4, 4, 4]
    assert len(statements) == 1


def test_the_cycle_csv_keeps_file_numbers_and_adds_the_screen_s_at_the_end(client, rest_first):
    """파일 번호(``cycle``)는 그대로, 화면 번호는 끝 열 — 랩 매크로는 열 번호로 읽는다."""
    response = client.get(f"/api/export/samples/{rest_first}/cycles.csv")
    assert response.status_code == 200
    text = response.content.decode("utf-8-sig")
    header = next(csv.reader(io.StringIO(text)))
    assert header[0] == "cycle"
    assert header[-2:] == ["label", "main_cycle"]
    rows = list(csv.DictReader(io.StringIO(text)))
    assert [(r["cycle"], r["label"], r["main_cycle"]) for r in rows[:4]] == [
        ("2", "F1", ""), ("3", "F2", ""), ("4", "1", "1"), ("5", "2", "2")]


def test_the_workbook_cycles_sheet_numbers_the_same_way(client, rest_first):
    openpyxl = pytest.importorskip("openpyxl")
    response = client.get(f"/api/export/samples/{rest_first}/workbook.xlsx",
                          params={"cycles": "4"})
    assert response.status_code == 200
    sheet = openpyxl.load_workbook(io.BytesIO(response.content))["cycles"]
    rows = list(sheet.iter_rows(values_only=True))
    assert rows[0][-2:] == ("label", "main_cycle")
    assert [(r[-2], r[-1] if r[-1] != "" else None) for r in rows[1:4]] == [
        ("F1", None), ("F2", None), (1, 1)]
