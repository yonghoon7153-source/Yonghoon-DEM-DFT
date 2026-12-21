"""받기 재시도 — 2026-12-13 · 12-18 · 12-21 주간 갱신이 모두 첫 요청의 connection reset 으로 멈췄다.

같은 시각 같은 요청을 다시 보내면 받아졌다 (2026-12-18 실측: 첫 요청만 끊기고 이어진 11번은 성공).
_get 은 연결 단계의 끊김에만 잠깐 쉬고 다시 시도한다. 받은 응답의 검증(HTTP 상태 · Content-Type ·
dataset 검증 · 이력 변경)은 재시도로 우회하지 않는다.
"""
import io
import urllib.error

import pytest

import dataset
import fetch_data


class Resp(io.BytesIO):
    def __init__(self, body=b'{"ok": 1}', status=200, ctype="application/json"):
        super().__init__(body)
        self.status, self.headers = status, {"Content-Type": ctype}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def serve(monkeypatch, outcomes):
    calls, sleeps = [], []

    def urlopen(req, timeout):
        calls.append(req.full_url)
        o = outcomes[len(calls) - 1]
        if isinstance(o, BaseException):
            raise o
        return o

    monkeypatch.setattr(fetch_data.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(fetch_data.time, "sleep", sleeps.append, raising=False)
    return calls, sleeps


def reset():
    return urllib.error.URLError(ConnectionResetError(104, "Connection reset by peer"))


def test_reset_then_success_is_fetched(monkeypatch):
    calls, sleeps = serve(monkeypatch, [reset(), Resp()])
    assert fetch_data._get("https://x/a", "https://x/") == b'{"ok": 1}'
    assert len(calls) == 2 and len(sleeps) == 1 and sleeps[0] > 0


def test_gives_up_after_the_last_attempt(monkeypatch):
    calls, _ = serve(monkeypatch, [reset() for _ in range(fetch_data.ATTEMPTS)])
    with pytest.raises(urllib.error.URLError):
        fetch_data._get("https://x/a", "https://x/")
    assert len(calls) == fetch_data.ATTEMPTS


@pytest.mark.parametrize("bad", [Resp(status=500), Resp(ctype="text/html")])
def test_bad_response_is_not_retried(monkeypatch, bad):
    """응답을 받았는데 틀렸으면 재시도하지 않고 바로 실패한다 (검증은 그대로)."""
    calls, _ = serve(monkeypatch, [bad, Resp()])
    with pytest.raises(dataset.DataError):
        fetch_data._get("https://x/a", "https://x/")
    assert len(calls) == 1
