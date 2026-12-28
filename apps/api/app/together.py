"""같은 물음이 한꺼번에 오면 한 번만 계산해서 같이 받는다.

누가 무엇을 바꾸면 켜 둔 화면이 **모두 같은 순간에 같은 것을** 다시 묻는다.  세
사람이 대시보드를 켜 두었으면 똑같은 계산이 세 번 돌고, 셋이 실행권(GIL)을 놓고
다투느라 하나씩 돌 때보다 두세 배 느리다.  잇따라 바뀌면 앞엣것이 끝나기 전에 또
쌓인다 -- 44번 이어서 지운 날 그렇게 모두의 화면이 멈췄다 (ADR 0048 보완 6).

규칙은 하나다: **받는 답은 묻고 난 뒤에 시작한 계산의 것이다.**  이미 돌고 있던
계산에 올라타면 방금 저장한 사람이 저장하기 **전** 의 답을 받는다.  그래서 돌고
있는 것이 끝나기를 기다렸다가, 그동안 모인 사람들이 다음 한 번을 같이 받는다.
답을 담아 두지는 않는다 -- 언제 낡는지를 정해야 하는 것이 하나 더 는다.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from concurrent.futures import Future
from typing import Any


class Together:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        #: 계산은 물음이 달라도 한 번에 하나다.  나란히 돌아도 빨라지지 않는다 --
        #: 파이썬의 계산은 어차피 한 번에 하나이고, 나란히 돌면 다투는 값만 더 든다.
        self._turn = threading.Lock()
        #: 아직 시작하지 않은 계산을 기다리는 모임.  시작하는 순간 여기서 빠진다.
        self._gathering: dict[Hashable, Future] = {}

    def ask(self, question: Hashable, compute: Callable[[], Any]) -> Any:
        """``compute()`` 의 답.  같은 물음으로 먼저 와 기다리는 이가 있으면 그가 받을 답.

        여럿이 **같은 객체** 를 받으므로 받은 쪽은 고치지 않는다.
        """
        with self._lock:
            answer = self._gathering.get(question)
            first = answer is None
            if first:
                answer = self._gathering[question] = Future()
        if not first:
            return answer.result()
        with self._turn:
            with self._lock:
                del self._gathering[question]      # 여기부터 온 사람은 다음 모임이다
            try:
                answer.set_result(compute())
            except BaseException as error:
                # 같이 기다린 이들도 같은 까닭을 듣는다.  다음 물음은 새로 계산한다.
                answer.set_exception(error)
        return answer.result()
