"""같은 물음을 한 번만 계산해 같이 받는 자리 (``app/together.py``, ADR 0048 보완 6).

틀리면 예외가 아니라 **낡은 답** 이 온다 -- 방금 저장한 사람이 저장하기 전의 표를 본다.
그래서 "몇 번 계산했나" 보다 "누가 어느 계산의 답을 받았나" 를 먼저 본다.
"""

from __future__ import annotations

import threading
import time
from concurrent.futures import Future

import pytest

from app import together
from app.routers import analysis
from app.together import Together


class Slow:
    """우리가 놓아 줄 때까지 끝나지 않는 계산.  답은 몇 번째 계산인지다."""

    def __init__(self) -> None:
        self.started = 0
        self.gates = [threading.Event() for _ in range(9)]

    def __call__(self) -> int:
        self.started += 1
        mine = self.started
        assert self.gates[mine].wait(5)
        return mine


def _until(condition) -> None:
    deadline = time.monotonic() + 5
    while not condition():
        assert time.monotonic() < deadline, "기다리던 일이 일어나지 않았다"
        time.sleep(0.002)


class Asker(threading.Thread):
    def __init__(self, call) -> None:
        super().__init__(daemon=True)
        self.call, self.got, self.error = call, None, None
        self.start()

    def run(self) -> None:
        try:
            self.got = self.call()
        except Exception as error:  # noqa: BLE001 -- 무엇이 왔는지가 시험의 대상이다
            self.error = error


@pytest.fixture
def waiting(monkeypatch):
    """남의 계산을 기다리기 시작한 사람 수."""
    count = [0]

    class Counted(Future):
        def result(self, timeout=None):
            count[0] += 1
            return super().result(timeout)

    monkeypatch.setattr(together, "Future", Counted)
    return lambda: count[0]


def test_an_answer_is_never_older_than_the_question(waiting):
    """돌고 있던 계산에는 올라타지 않는다: 그 계산은 내가 저장하기 전에 읽었을 수 있다."""
    shared, compute = Together(), Slow()
    first = Asker(lambda: shared.ask("표", compute))
    _until(lambda: compute.started == 1)

    # 첫 계산이 도는 동안 셋이 묻는다.
    late = [Asker(lambda: shared.ask("표", compute)) for _ in range(3)]
    _until(lambda: waiting() == 2)       # 셋 중 하나는 다음 계산을 맡으려고 줄을 섰다
    compute.gates[1].set()
    first.join(5)
    assert first.got == 1

    _until(lambda: compute.started == 2)
    compute.gates[2].set()
    for asker in late:
        asker.join(5)
    assert [asker.got for asker in late] == [2, 2, 2]
    assert compute.started == 2          # 넷이 물었고 두 번 계산했다


def test_different_questions_get_their_own_answers():
    shared = Together()
    assert shared.ask("a", lambda: 1) == 1
    assert shared.ask("b", lambda: 2) == 2
    assert shared.ask("a", lambda: 3) == 3   # 담아 두지 않는다


def test_a_failure_reaches_everyone_who_waited_and_nobody_after(waiting):
    shared = Together()
    gate, busy = threading.Event(), threading.Event()

    def hold():
        busy.set()
        assert gate.wait(5)

    def broken():
        raise RuntimeError("디스크가 빠졌다")

    running = Asker(lambda: shared.ask("다른 것", hold))
    assert busy.wait(5)
    both = [Asker(lambda: shared.ask("표", broken)) for _ in range(2)]
    _until(lambda: waiting() == 1)
    gate.set()
    for asker in (running, *both):
        asker.join(5)
    assert [str(asker.error) for asker in both] == ["디스크가 빠졌다"] * 2
    assert shared.ask("표", lambda: "괜찮다") == "괜찮다"


def test_screens_that_ask_together_cost_one_board_not_one_each(client, monkeypatch, waiting):
    """누가 무엇을 바꾸면 켜 둔 화면이 모두 같은 순간에 대시보드를 다시 묻는다."""
    client.post("/api/samples", json={"name": "A"}).raise_for_status()
    made, gate = [], threading.Event()
    real = analysis._board

    def counted(*args):
        made.append(args[1:])
        assert gate.wait(5)
        return real(*args)

    monkeypatch.setattr(analysis, "_board", counted)
    ask = lambda: client.get("/api/dashboard?basis=mAh").json()  # noqa: E731
    first = Asker(ask)
    _until(lambda: made)
    late = [Asker(ask) for _ in range(5)]
    _until(lambda: waiting() == 4)
    gate.set()
    for asker in (first, *late):
        asker.join(5)
        assert [row["sample_name"] for row in asker.got["rows"]] == ["A"]
    assert len(made) == 2                # 여섯이 물었고 두 번 계산했다
