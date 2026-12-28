"""새 셀은 파일을 받아들인 뒤에만 생긴다 (ADR 0024 보완).

화면이 셀을 **먼저** 만들고 파일을 올렸다.  그래서 파일이 거절되거나 (읽을 수 없는
파일) 이미 다른 셀에 있으면 파일 0 개짜리 셀이 남았다 -- 올린 사람은 "인식이 안
된다" 고 하고, 그 빈 셀은 목록·대시보드·고르개에 쌓인다 (랩 2026-12-28).

세 업로드(충방전 · EIS · GITT)가 같은 규칙이어야 하므로 시험도 셋에 똑같이 돈다.
"""

from __future__ import annotations

from functools import cache

import numpy as np
import pytest
import synthetic_eis

import synthetic


@cache                      # 시작 시각이 '지금' 에서 나온다 -- 두 번 만들면 다른 파일이다
def _wrd(seed: int) -> bytes:
    start = synthetic.ticks_ago(86_400 + seed * 5_000)
    return synthetic.build_wrd(
        synthetic.make_cycles(n_cycles=3, points_per_branch=10, start_ticks=start,
                              capacity_mah=4.0 + seed), start_ticks=start)


@cache
def _mpr(seed: int) -> bytes:
    frequency = np.logspace(5, -1, 25)
    return synthetic_eis.build_mpr(synthetic_eis.spectrum_columns(
        frequency, synthetic_eis.randles(frequency, r1=20.0 + seed)))


DOORS = {
    "cycling": ("/api/runs/upload", _wrd, "cell_011.wrd"),
    "eis": ("/api/eis/spectra/upload", _mpr, "cell.mpr"),
    "gitt": ("/api/gitt/runs/upload", _wrd, "gitt.wrd"),
}


@pytest.fixture(params=sorted(DOORS))
def door(request, client):
    """한 업로드 창구: ``send(내용, **쿼리)`` 와, 서로 다른 파일을 만드는 ``make(번호)``."""
    path, make, name = DOORS[request.param]

    def send(content: bytes, **params):
        return client.post(path, params=params, files={
            "file": (name, content, "application/octet-stream")})

    send.make = make
    return send


def _cells(client) -> list[tuple[str, int | None]]:
    return sorted((cell["name"], cell["group_id"]) for cell in client.get("/api/samples").json())


def test_the_new_cell_comes_with_its_file(client, door):
    group = client.post("/api/groups", json={"name": "고Ni"}).json()["id"]
    response = door(door.make(0), new_cell="  새 셀 ", group_id=group)
    assert response.status_code == 201, response.text
    body = response.json()
    assert (body["cell_created"], body["sample_name"]) == (True, "새 셀")
    assert _cells(client) == [("새 셀", group)]


def test_a_file_that_already_has_a_cell_makes_no_new_one(client, door):
    first = door(door.make(0), new_cell="원래 셀").json()
    again = door(door.make(0), new_cell="또 만든 셀")
    assert again.status_code in (200, 201), again.text
    body = again.json()
    assert (body["id"], body["sample_name"]) == (first["id"], "원래 셀")
    assert body["cell_created"] is False
    assert _cells(client) == [("원래 셀", None)]


def test_a_file_nobody_could_read_makes_no_cell(client, door):
    assert door(b"this is not a measurement" * 40, new_cell="빈 셀").status_code == 422
    assert door(b"", new_cell="빈 셀").status_code == 422
    assert _cells(client) == []


def test_a_file_that_was_waiting_without_a_cell_moves_into_the_new_one(client, door):
    waiting = door(door.make(0)).json()
    assert waiting["sample_id"] is None
    body = door(door.make(0), new_cell="나중에 만든 셀").json()
    assert (body["id"], body["cell_created"], body["sample_name"]) == (
        waiting["id"], True, "나중에 만든 셀")
    assert _cells(client) == [("나중에 만든 셀", None)]


def test_a_request_that_makes_no_sense_makes_no_cell(client, door):
    own = client.post("/api/samples", json={"name": "있던 셀"}).json()["id"]
    assert door(door.make(0), new_cell="새 셀", sample_id=own).status_code == 422
    assert door(door.make(0), new_cell="   ").status_code == 422
    assert door(door.make(0), new_cell="새 셀", group_id=9999).status_code == 404
    assert _cells(client) == [("있던 셀", None)]


def test_a_cell_made_by_an_upload_is_like_one_made_by_hand(client):
    """기본값이 한쪽에만 다르게 박히면, 만든 길에 따라 같은 셀이 다르게 계산된다."""
    by_hand = client.post("/api/samples", json={"name": "손"}).json()
    path, make, name = DOORS["eis"]           # 스케줄이 칸을 채우지 않는 창구
    body = client.post(path, params={"new_cell": "업로드"}, files={
        "file": (name, make(0), "application/octet-stream")}).json()
    by_upload = client.get(f"/api/samples/{body['sample_id']}").json()
    differ = {key for key in by_hand if by_hand[key] != by_upload[key]}
    assert differ <= {"id", "name", "created_at", "updated_at", "spectrum_count",
                      "impedance_ohm"}, differ


def test_the_answer_says_a_waiting_file_was_attached(client):
    """셀 없이 올려 둔 파일을 다시 올려 셀에 붙였다 — "바뀐 것이 없다" 가 아니다."""
    path, make, name = DOORS["cycling"]
    files = {"file": (name, make(0), "application/octet-stream")}
    assert client.post(path, files=files).json()["outcome"] == "new"
    body = client.post(path, params={"new_cell": "새 셀"}, files=files).json()
    assert (body["outcome"], body["sample_name"]) == ("attached", "새 셀")


def test_the_refusal_names_the_cell_that_has_the_file(client):
    """있는 셀을 골라 올렸는데 그 파일이 남의 셀에 있으면 옮기지 않는다 — 어디 있는지 말한다."""
    path, make, name = DOORS["cycling"]
    files = {"file": (name, make(0), "application/octet-stream")}
    client.post(path, params={"new_cell": "주인 셀"}, files=files)
    other = client.post("/api/samples", json={"name": "다른 셀"}).json()["id"]
    refused = client.post(path, params={"sample_id": other}, files=files)
    assert refused.status_code == 409
    assert "'주인 셀'" in refused.json()["detail"]
