"""2b 구현 요청서 v6 의 계산 근거 1 — 감시 루프의 모사와, 그 코드가 지키는 관계의 목록. 실행기도 구현도 아니다 (프로세스 · 큐 · 최적화가 없다).

v4 까지는 '정상' 기록의 칸을 손으로 채웠고, 그래서 실행기가 만들 수 없는 기록이 정상으로 등록됐다 (원장 §225 의 표 5). 여기서는 한 wave 에서 **일어난 일** 만
정한다 — 작업이 걸린 시간 · 실패 · 멈춘 작업 · 늦은 표본 · 죽은 작업자. 표본 · tick · 사건 · 작업자의 시각 · 행의 상태 · 멈춘 까닭은 모두 아래 글이 만든다.
아래 글은 `worker_loop` · `Watch` · `supervise` · `_states` (scripts/reil_c4_monitor.py:162 · :48 · :237 · :193) 와 `StopRule_A`
(scripts/reil_c4a_run.py:744) 를 읽고 그 차례대로 옮겨 적은 것이다 (그 파일들을 부르거나 import 하지 않는다). 시계만 가상이다.

`RELATIONS` = 그 코드 때문에 성립하는 관계. 정상 기록을 짓는 쪽 (judge_model_v6.py 의 `folder`) 과 판정기 (항목 13) 가 같은 목록을 쓴다. 스물둘은 시계가 맞는 한 어떤 실행에서도
성립하고, 여덟 (`HELD`) 은 그렇지 않다 — 여섯에는 우리가 고른 것 (`WIDTH` 와 그 아래의 상수) 이 들어 있어 코드가 보장하는 수가 아니고, 하나 (깨진 큐) 는 까닭을 다 헤아린 것이
아니며, 하나 (빠진 통지) 는 큐가 글을 버리지 않았을 때에만 성립한다. 판정기는 스물둘이 어긋나면 거부하고 여덟이 어긋나면 보류한다."""
import bisect
import itertools
import math
import re
from collections import Counter

INF = math.inf
GRACE, KILL_WAIT, LAST_DRAIN = 20.0, 5.0, 0.1                            # 감시가 작업자를 기다리는 두 시간과, 마지막으로 큐를 비울 때 아무것도 오지 않아야 하는 시간 (reil_c4a_run.py:71 · reil_c4_monitor.py:356 · :360)
LOST_WORDS = 306                                                       # 큐가 글 하나를 버릴 때마다 그 작업자의 stderr 에 적는 추적 글 (multiprocessing/queues.py:244 · :281 — 파이썬 3.11 의 일곱 줄 · /usr/lib/python3.11 의 경로로 센 길이)
BLOCK, FIRST_SIZE, LINE_SIZE = 1849, 159392, 87045                     # 다시 평가한 행 하나가 stderr 에 적는 바이트 · 첫 디스크 표본의 크기 · 감시 줄 하나의 길이 (2026-12-08 의 실행 — 짓는 쪽만 쓴다)
SALT = 0                                                               # 어긋남의 씨 — 0 이 여느 때의 것이고, 무작위 실행 (random_runs_v6.py) 만 실행마다 바꾼다
_PRIME = 2654435761


AS_IT_IS = "크기는 그때의 것"                                            # `cause` 의 disk 가 때나 오류만 정하고 값은 그대로 둘 때


def wobble(*key):
    """0 – 1 의 정해진 어긋남 — 시각이 2 의 거듭제곱 분수로 떨어지지 않게 한다 (끝자리 반올림이 실제처럼 생기게). 열쇠가 같으면 늘 같다."""
    h = 0x9E3779B9 ^ SALT
    for k in key:
        h = ((h ^ (hash(k) & 0xFFFFFFFF)) * _PRIME + 0x7F4A7C15) & 0xFFFFFFFF
        h ^= h >> 15
    return h / 4294967296


def crew(tasks, t0, deadline_abs, wave, row_of, cause, n_workers=4):
    """`worker_loop` (:162–190) 넷이 큐에 넣는 것 → {작업자: ([(넣은 시각, 종류, 열쇠, 내용)], 끝난 시각, 종료 코드, 큐가 잃은 것까지 모두)}. 감시가 멈추라고 하기 전까지는 감시와 무관하다.

    cause — wall(x) 걸리는 시간 (inf 면 끝나지 않음) · until {작업: 그 일이 끝나는 시각} (wall 보다 앞선다) · fails {작업: 구조 오류를 만드는 함수} · paused = 시작하기 전에 멎은 작업 ·
    broke {작업자: (작업, 사건)} 그 작업 도중 (작업이 None 이면 끝을 알리려던 자리에서) 작업자 자신의 예외 · died {작업자: (시각, 종료 코드)} · again {작업자: 사건} 마지막 말을 큐의 버퍼에 넣은 바로 그 줄에서 난 예외로 하나 더 보냄 (:182–190 · multiprocessing/queues.py:95–96) · lingers = 끝을 알리고도 끝나지 않는 작업자 · stubborn = 끝내라는 신호 (SIGTERM) 를 듣지 않아 20 s 뒤에 죽인 작업자 · garbled = 멈춘 뒤 큐에 깨진 글이 남음 (강제로 끝났거나 죽은 작업자가 있을 때만) · skew = 마감을 볼 때와 그 뒤에 작업자 시계가 앞선 정도
    (방어 분기를 보려는 것 — 시계는 하나다) · late {작업: 시작 통지가 · "작업자": 첫 통지가 늦은 시간} ·
    born {작업자: 그만큼 늦게 뜸} · gap {작업: 그 앞에서 쉰 시간} · lose {(종류, 열쇠)} 큐가 잃은 글 (하나마다 `LOST_WORDS` 가 stderr 에 적힌다) · others = 산출 폴더에 행과 무관하게 적힌 것 ((시각, 바이트, stderr 에 적혔는가), …)"""
    out = {}
    skew, paused, fails, late, until = cause.get("skew", 0.0), cause.get("paused", ()), cause.get("fails", {}), cause.get("late", {}), cause.get("until", {})
    again = cause.get("again", {})
    for w in range(n_workers):
        sent, t, code, end = [], t0 + cause.get("born", {}).get(w, 0.0) + 0.0063 + 0.0041 * w + 0.0007 * wobble(wave, w), 0, None
        broke, held, ahead = cause.get("broke", {}).get(w), t + late[str(w)] if str(w) in late else 0.0, 0.0
        sent.append((max(t, held), "worker_start", str(w), {"pid": 1000 + 4 * wave + w, "t": t}))
        for x in [x for x in tasks if x["worker"] == w]:
            tid = x["task_id"]
            t += cause.get("gap", {}).get(tid, 0.0) + 0.00009 + 0.00011 * wobble(wave, tid, 1)
            if tid in paused:
                end = INF
                break
            if t + skew >= deadline_abs:                               # :169–171 — 마감을 본 작업자는 새 작업을 시작하지 않는다
                sent.append((max(t, held), "worker_deadline", str(w), {"t": t + skew, "next_task": tid}))
                ahead = skew
                break
            begin = t + 0.000004
            held = max(held, late.get(tid, 0.0) and begin + late[tid])   # 늦은 통지는 그 작업자의 뒤 통지도 함께 늦춘다 (큐는 넣은 차례)
            sent.append((max(begin, held), "start", tid, {"worker": w, "t": begin}))
            t_start = begin + 0.000027 + 0.00002 * wobble(wave, tid, 2)
            if broke and broke[0] == tid:
                t = until[tid]
                sent.append((max(t, held), "structural", None, dict(broke[1], t=t)))    # :188–190 — 작업자 자체의 예외
                end = max(t, held) + 0.021                             # 프로세스는 큐에 넣은 것을 다 보낸 뒤에 끝난다
                break
            t_end = until[tid] if tid in until else t_start + cause["wall"](x)
            if t_end == INF:
                end = INF
                break
            if tid in fails:
                t = t_end + 0.00002
                sent.append((max(t, held), "structural", tid, fails[tid](t_start, t)))                    # :182–185 — 완료 행을 만들지 않고 끝난다
                if w in again:
                    t += 0.00001
                    sent.append((max(t, held), "structural", None, dict(again[w], t=t)))
                end = max(t, held) + 0.018
                break
            row = row_of(x, t_start, t_end)
            if row["termination"] != "solver_error":
                sent.append((max(t_end - 0.0011, held), "returned", tid, t_end - 0.0006))   # `notify("returned", …)` — 감시는 읽고 버린다. 내용 자리에는 바로 뒤에 그 점을 다시 평가하며 경고를 적는 때를 둔다 (reil_c4_h.py:873–875)
            t = t_end + 0.00003
            sent.append((max(t, held), "done", tid, row))
        if end is None:
            t += 0.00005
            sent.append((max(t, held), "worker_end", str(w), {"t": t + ahead}) if not broke else (max(t, held), "structural", None, dict(broke[1], t=t + ahead)))
            if w in again:
                t += 0.00001
                sent.append((max(t, held), "structural", None, dict(again[w], t=t + ahead)))
            end = INF if w in cause.get("lingers", ()) else max(t, held) + 0.02 + 0.03 * wobble(wave, w, 3)
        if w in cause.get("died", {}):
            at, code = cause["died"][w]
            sent, end = [m for m in sent if m[0] < at], at
        out[w] = ([m for m in sent if m[1:3] not in cause.get("lose", ())], end, code, sent)
    return out


class Watch:
    """:48–83 — 표본 하나마다 공백을 본다."""

    def __init__(self, name, gap_limit, t_start):
        self.name, self.gap_limit, self.last_valid, self.has_valid, self.samples = name, float(gap_limit), float(t_start), False, []

    def observe(self, before, value, after, error):
        gap = after - self.last_valid
        self.samples.append({"t_before": before, "t_after": after, "latency": after - before, "value": value, "error": error, "gap_since_valid": gap})
        if error is not None:
            return f"{self.name} 감시 실패 (표본 예외): {error}"
        if gap > self.gap_limit:
            kind = "첫 표본 지연" if not self.has_valid else "표본 없음" if value is None else "늦은 성공 표본"
            return f"{self.name} {kind} — 마지막 유효 표본 뒤 {gap:.2f} s > {self.gap_limit} s"
        if value is not None:
            self.last_valid, self.has_valid = after, True
        return None

    def stale(self, now):
        gap = now - self.last_valid
        return f"{self.name} 공백 (확인 · 표본 아님) — 마지막 유효 표본 뒤 {gap:.2f} s > {self.gap_limit} s" if gap > self.gap_limit else None


def n3(v):
    return f"{v:.3f}"


# ================================================================ 멈춘 까닭의 글 — 짓는 쪽과 판정기가 같은 함수를 쓴다 (글의 조각이 생산 코드에 그대로 있는지는 check_request.py 가 본다)
EDGES = ("시작 전", "한 바퀴의 처음", "메모리 표본 뒤", "디스크 표본 뒤", "작업자가 봄")


def edge_text(measure, where):
    """마감에 걸린 다섯 자리 (reil_c4_monitor.py:276 · :291 · :312 · :331 · :339)."""
    return "단계 경계 — " + {"시작 전": f"측정 마감 ({measure} s) 전에 시작하지 못했다", "한 바퀴의 처음": f"측정 마감 {measure} s · 신규 시작 중지 · 진행 중 작업 중단",
                          "메모리 표본 뒤": f"측정 마감 {measure} s (표본 수집 뒤 재검사) · 신규 시작 중지", "디스크 표본 뒤": f"측정 마감 {measure} s (디스크 표본 뒤 재검사) · 신규 시작 중지",
                          "작업자가 봄": f"작업자가 마감 ({measure} s) 을 보고 신규 시작을 멈췄다"}[where]


def dead_text(w, code):
    return f"작업자 {w} 비정상 종료 (exitcode {code}) — 종료 메시지 없음"


def wall_ok(v):
    return type(v) in (int, float) and math.isfinite(v) and v >= 0


def sample_of(row):
    """비용 표본의 판정 하나 (`h.cost_sample_judgment` reil_c4_h.py:1086) → ("적격", 평가 하나의 초) · ("뺌", None) · ("형식 오류", 글)."""
    term, wall, n = row["termination"], row["wall"], row["n_eval"]
    if term == "solver_error":
        return "뺌", None
    count = type(n) is int and n > 0
    bad = [f"wall {repr(wall)[:80]} (유한한 비음수 int · float 아님)"] * (not wall_ok(wall)) + [f"n_eval {repr(n)[:80]} (bool 아닌 양의 int 아님)"] * (not count)
    return ("형식 오류", f"termination {term} · " + " · ".join(bad)) if bad else ("적격", wall / n)


UNJUDGED = "판정 함수 예외 MemoryError: "                              # 판정 함수의 예외는 글로 바뀌어 형식 오류로 세어지고, 규칙은 그 까닭으로 멈춘다 (reil_c4a_run.py:318–321 · :858–870)


def format_text(tid, why, n, wave):
    """reil_c4a_run.py:870."""
    return f"비용 표본 형식 오류 — task {tid}: {why} · 형식 오류 {n} 행 (wave {wave})"[:400]


def misjudged(ln):
    """멀쩡한 완료를 판정하다가 메모리가 모자라 멈췄다고 적혀 있는가 — 그 부름은 그 행을 형식 오류로 세었다 (`UNJUDGED`)."""
    return re.fullmatch(f"비용 표본 형식 오류 — task [0-9]+: {re.escape(UNJUDGED)} · 형식 오류 [0-9]+ 행 .*", ln["global_stop"] or "") is not None


TYPED = "<float>"                                                      # 규칙이 까닭에 넣을 수를 글로 바꾸다가 메모리가 모자라면, 그 수 대신 형의 이름을 적고 이어 간다 (reil_c4a_run.py:199–203)


def tells(said, want):
    """want 와 같은 글인가 — 소수 셋째 자리까지 적는 수는 형의 이름으로 적혔을 수 있다 (`TYPED`)."""
    a, b = (re.split(f"(-?[0-9]+[.][0-9]{{3}}(?![0-9])|{TYPED})", str(t)) for t in (said, want))
    return len(a) == len(b) and all(x == y or x == TYPED and i % 2 for i, (x, y) in enumerate(zip(a, b)))


def cost_text(tick, params):
    """:878–880 — 수는 모두 그 tick 의 칸과 규칙의 인자다."""
    now, _, eligible, _, _, c, left, projected, _ = tick
    return (f"비용 중단 — 고정 비용 투영 now_rel {n3(now)} + ({left} × maxfev {params['maxfev']} × c {c:.6g} s/평가) / 작업자 {params['n_workers']} = {n3(projected)} s > 잔여 "
            f"{n3(params['deadline_rel'])} s (적격 표본 {eligible} · wave {params['wave_id']})")[:400]


def unit_text(kind, u, wave, first, now, left=0, low=None, skipped=0, limit=900):
    """:812–825 — 진행 중 (left = 그 unit 의 미완) · 완료 하한 (low = max(started + wall)) · 미확인 (skipped = 하한에서 뺀 wall 의 수)."""
    if kind == "in_progress":
        text = f"unit {u} {limit} s 초과 (진행 중) — 첫 시작 {n3(first)} · now_rel {n3(now)} · 미완 {left} (wave {wave})"
    elif kind == "lower_bound":
        text = f"unit {u} {limit} s 초과 (완료 하한) — max(started + wall) {n3(low)} − 첫 시작 {n3(first)} = {n3(low - first)} s (wave {wave})"
    else:
        text = (f"unit {u} {limit} s 미확인 (완료 관측 지연) — 하한 {'None' if low is None else n3(low)} · now_rel {n3(now)} − 첫 시작 {n3(first)} = {n3(now - first)} s · "
                f"하한에서 뺀 wall {skipped} (wave {wave})")
    return text[:400]


TICK_FIELDS = ("now_rel", "n_done", "n_eligible", "n_excluded_solver_error", "n_format_error", "c_upper_median", "n_remaining", "projected", "reason_kind")      # (reil_c4a_run.py:150)
RULE_TEXT = {                                                          # 규칙이 자기 기록에 늘 적는 설명 다섯 (reil_c4a_run.py:152–158)
    "samples": "N5 판정 함수 하나 (h.cost_sample_judgment) — format_error 하나라도 있으면 사유 (첫 task 는 id 순) · solver_error 는 표본 밖",
    "cost": "적격 ≥ COST_MIN_SAMPLES 일 때만 · c = 적격 c 의 위쪽 중앙 (오름차순 0-기반 ⌊n/2⌋) · now_rel + (n_remaining × maxfev × c) / n_workers > deadline_rel (엄격한 >) 이면 사유",
    "unit": "첫 시작 = snapshot started 최소 · 모든 task done 이 처음 관측된 tick 의 now_rel ≤ 첫 시작 + unit_limit_s 일 때만 닫힘 · "
            "닫히지 않았고 now_rel − 첫 시작 > unit_limit_s 이면 사유 (진행 중 · 완료 하한 · 미확인)",
    "priority": "같은 tick 의 사유가 여럿이면 형식 오류 → 비용 → unit 순의 처음 것",
    "errors": "규칙 안 예외 (꼴 밖 snapshot · 유한 아닌 now_rel · 계산 예외) 는 던지지 않고 'StopRule_A 내부 예외 — …' 사유로 멈춘다"}


class Rule:
    """`StopRule_A` (reil_c4a_run.py:744–897). 완료 행은 한 번 들어오면 바뀌지 않으므로 표본을 tick 마다 다시 모으지 않고 이어서 센다 (같은 값 — 실제 기록으로 확인한다)."""

    def __init__(self, wave, task_unit, maxfev, deadline_rel, n_workers=4, limit=900):
        self.wave, self.unit_of, self.maxfev, self.deadline_rel, self.n_workers, self.limit = wave, task_unit, maxfev, deadline_rel, n_workers, limit
        self.left, self.first, self.low = {}, {}, {}
        for u in task_unit.values():
            self.left[u] = self.left.get(u, 0) + 1
        self.units, self.closed, self.reasons, self.kinds, self.stop, self.ticks, self.errors = list(self.left), {}, {}, {}, None, [], []
        self.costs, self.excluded, self.wrong, self.n_done, self.started, self.skipped = [], 0, {}, 0, {}, Counter()
        self.calls, self.order, self.n_calls = [], [], 0               # 부른 때마다 (시각, 들어온 시작의 수, 들어온 완료의 수, 안에서 난 예외) · 완료가 들어온 차례 · 부른 수 (:833)
        self.misread = []                                              # 판정 함수가 예외를 낸 것마다 (그 부름의 번호, 행)

    def begin(self, tid, rel):
        self.started[tid] = rel
        u = self.unit_of[tid]
        self.first[u] = min(self.first.get(u, INF), rel)

    def finish(self, tid, row):
        self.n_done += 1
        self.order.append(tid)
        u, (kind, got) = self.unit_of[tid], sample_of(row)
        self.left[u] -= 1
        if wall_ok(row["wall"]):
            self.low[u] = max(self.low.get(u, -INF), self.started[tid] + row["wall"])
        else:
            self.skipped[u] += 1
        if kind == "뺌":
            self.excluded += 1
        elif kind == "적격":
            bisect.insort(self.costs, got)
        else:
            self.wrong[tid] = got

    def misjudge(self, row):
        """들어온 완료 하나의 판정 함수가 예외를 냈다 (:316–321) — 예외의 이름을 적은 글로 바뀌어 형식 오류로 세어진다. 방금 들어온 완료이거나, 앞의 판정을 다시 쓰려고 원값을 견주다 난 예외가
        삼켜져 (:329–333) 다시 판정하게 된 완료다 (:784–792)."""
        tid, (kind, got) = row["task_id"], sample_of(row)
        assert tid in self.order, "들어오지 않은 완료는 판정하지 않는다 (:853–857)"
        if kind == "적격":
            self.costs.remove(got)
        self.excluded -= kind == "뺌"
        self.wrong[tid] = UNJUDGED
        self.misread.append([len(self.calls), tid])

    def _units(self, now):
        said = None
        for u in self.units:
            if u in self.closed or u not in self.first:
                continue
            first, all_done = self.first[u], self.left[u] == 0
            if all_done and now <= first + self.limit:
                self.closed[u] = now
                continue
            if not now - first > self.limit:
                continue
            low = self.low.get(u)
            kind = "in_progress" if not all_done else "lower_bound" if low is not None and low - first > self.limit else "unobserved"
            text = unit_text(kind, u, self.wave, first, now, self.left[u], low, self.skipped[u], self.limit)
            self.kinds.setdefault(u, set()).add(kind)
            self.reasons.setdefault(u, text)
            said = said or text
        return said

    def unwritten(self, now, late):
        """안에서 난 예외의 까닭을 적다가 메모리가 한 번 더 모자란 부름 (:836–841) — 부른 수만 오른다. tick 도 예외의 글도 남기지 못한 채 예외가 감시까지 올라간다. late = 처음 예외가 unit 을 본 뒤에 났다
        (그 부름에서 닫은 unit 과 적은 까닭은 남는다 — :805–806 · :827)."""
        self.calls.append([now, len(self.started), self.n_done, [late]])
        self.n_calls += 1
        if late:
            self._units(now)

    def __call__(self, now, broken=None):
        self.calls.append([now, len(self.started), self.n_done, broken or None])
        self.n_calls += 1
        if broken:                                                     # 규칙 안의 예외 — 글로 바꾸어 멈춘다 (:836–845)
            if type(broken) is tuple:                                  # unit 을 본 뒤에 난 예외 — 그 tick 에 닫은 unit 은 닫힌 채로 남는다 (:805–806 · :881 · :885)
                self._units(now)
                broken, = broken
            text = f"StopRule_A 내부 예외 — {broken} (wave {self.wave})"[:400]
            self.errors.append(text)
            self.ticks.append([None] * 8 + ["error"])
            self.stop = self.stop or text
            return text
        said, left, c, projected = [], len(self.unit_of) - self.n_done, None, None
        if self.wrong:
            tid = min(self.wrong)
            said.append(("format", format_text(tid, self.wrong[tid], len(self.wrong), self.wave)))
        if len(self.costs) >= 8:
            c = self.costs[len(self.costs) // 2]
            projected = now + (left * self.maxfev * c) / self.n_workers
            if projected > self.deadline_rel:
                said.append(("cost", cost_text((now, self.n_done, len(self.costs), self.excluded, len(self.wrong), c, left, projected, "cost"),
                                               {"maxfev": self.maxfev, "n_workers": self.n_workers, "deadline_rel": self.deadline_rel, "wave_id": self.wave})))
        unit = self._units(now)
        if unit:
            said.append(("unit", unit))
        self.ticks.append([now, self.n_done, len(self.costs), self.excluded, len(self.wrong), c, left, projected, said[0][0] if said else None])
        if said and self.stop is None:
            self.stop = said[0][1]
        return said[0][1] if said else None

    def heard(self):
        """감시 고리가 이 규칙을 부른 것 전부 — 이것만으로 다른 규칙 (실행기의 `StopRule_A`) 을 같은 차례로 부를 수 있다."""
        return {"calls": self.calls, "started": [[tid, rel] for tid, rel in self.started.items()], "done": self.order, "misread": self.misread}

    def record(self, fixed):
        """fixed = 2026-12-08 기록에서 가져온 규칙의 글과 칸 이름 (실행마다 같다)."""
        return {"params": {**fixed, "wave_id": self.wave, "n_tasks": len(self.unit_of), "units": self.units, "maxfev": self.maxfev, "n_workers": self.n_workers, "unit_limit_s": self.limit,
                           "deadline_rel": self.deadline_rel, "min_samples": 8},
                "n_calls": self.n_calls, "stop": self.stop, "closed_units": list(self.closed), "closed_at": dict(self.closed), "unit_reasons": dict(self.reasons), "ticks": self.ticks,
                "errors": self.errors}


def supervise(tasks, t0, limits, sent, rule, cause, wave, tick=1.0, disk_every=5.0, n_workers=4):
    """`supervise` (:237–343) 의 글을 가상 시계로 → (감시 줄에 적히는 칸들, 시작 통지 {작업: 시각}, 완료 행 {작업: 행}).

    cause — rss(k, 시각) · disk(k, 시각) → (값, 걸린 시간, 오류) 또는 None (여느 때의 값) · rule(k, 시각) → "raise" 규칙이 예외를 던짐 · "error" 규칙 안의 예외 · "late" 그 예외가 unit 을 본 뒤에 남 · "twice" · "twice late" 앞의 둘에서 그 까닭을 적다가 한 번 더 남 · "misjudged" 완료를 판정하다가 메모리가 모자람 (둘째 칸 = 앞에서 이미 센 완료들, 없으면 새로 들어온 것) · deaf = 끝난 작업자를 보고 큐를 비우다가 메모리가 모자람 —
    (그 앞에 읽은 글의 수, 읽던 글을 잃었는가) · setup = 감시를 준비한 시간 ·
    asleep = (시작한 뒤의 때, 그때부터 기계가 통째로 멎은 시간) · leaving = 작업자를 거두는 데 더 걸린 시간 · choked = 모두 스스로 끝난 뒤 큐를 비우다 예외가 남 ·
    stays = 네 작업자의 마지막 말을 다 읽고도 그때까지는 멈추지 않음 (실행기는 그러지 않는다 — 거짓 기록을 짓는 데만 쓴다)"""
    now = t0 + cause.get("setup", 0.0038)
    asleep, leaving = cause.get("asleep", (INF, 0.0)), cause.get("leaving", 0.0)
    ends = {w: v[1] for w, v in sent.items()}
    codes = {w: v[2] for w, v in sent.items()}
    order = itertools.count()
    inbox = sorted(((m[0] + 0.00012, next(order), w, m) for w, (ms, *_) in sent.items() for m in ms), key=lambda v: v[:2])
    pipe, last_of, lost = cause.get("pipe", INF), {v[2]: i for i, v in enumerate(inbox)}, set()
    ev = {"started": {}, "done": {}, "worker_start": {}, "worker_end": {}, "worker_deadline": {}, "structural": []}
    state = {"at": 0, "now": now, "stop": INF, "kill": {}, "shut": set()}
    begun = {m[2]: m[3]["t"] for *_, ms in sent.values() for m in ms if m[1] == "start"}
    wrote = sorted((m[3], begun[m[2]], w) for w, (_, end, _, ms) in sent.items() for m in ms if m[1] == "returned" and m[3] < end)      # 경고를 적은 때 · 그 작업을 시작한 때 · 작업자
    dropped = sorted((m[0], begun.get(m[2], m[0]), w) for w, (_, end, _, ms) in sent.items() for m in ms if m[1:3] in cause.get("lose", ()) and m[0] < end)      # 큐가 버린 글도 같은 꼴로

    def size(at=INF):
        """그때의 산출 크기 — 멈춘 뒤에는, 멈추기 전에 시작해 죽기 전에 적은 것만 는다."""
        return cause.get("size", FIRST_SIZE) + BLOCK * told(wrote, at) + LOST_WORDS * told(dropped, at) + sum(b for t, b, _ in cause.get("others", ()) if t <= at)

    def told(which, at=INF):
        return bisect.bisect_right(which, (at, INF)) if state["stop"] == INF else sum(t <= state["kill"].get(w, INF) and began <= state["stop"] for t, began, w in which)

    def clock():
        state["now"] += 0.0000031
        return state["now"]

    def handle(kind, key, payload):
        if kind == "start":
            ev["started"][key] = payload
            rule.begin(key, payload["t"] - t0)
        elif kind == "done":
            ev["done"][key] = payload
            rule.finish(key, payload)
        elif kind in ("worker_start", "worker_end", "worker_deadline"):
            ev[kind][key] = payload
        elif kind == "structural":
            ev["structural"].append({"task_id": key, **payload})

    def cut(workers):
        """큐의 관은 통지 `pipe` 개를 담고, 넘친 것은 보낸 작업자 쪽에 남는다. 제 발로 끝나는 작업자는 다 보낸 뒤에 끝나지만, 죽거나 끝내진 작업자의 남은 것은 사라진다."""
        if pipe < INF:
            lost.update(i for i in range(state["at"] + pipe, len(inbox)) if inbox[i][2] in workers)

    def get(timeout):
        """큐에서 하나 — 그 시간 안에 오지 않으면 거짓. 멈추라고 한 뒤의 작업자는 새 작업 대신 끝을 알리고, 죽인 뒤의 것은 오지 않는다."""
        while state["at"] < len(inbox):
            when, _, w, (put, kind, key, payload) = inbox[state["at"]]
            if put > state["kill"].get(w, INF) or w in state["shut"] or state["at"] in lost:
                state["at"] += 1
                continue
            if when > state["now"] + timeout:
                break
            state["at"] += 1
            state["now"] = max(state["now"], when) + 0.000004
            if kind in ("start", "worker_deadline") and payload["t"] > state["stop"]:       # :167–168 — 정지 신호를 본 작업자 (늦게 온 통지가 아니라 그 일이 멈춘 뒤의 것일 때)
                state["shut"].add(w)
                kind, key, payload = "worker_end", str(w), {"t": payload["t"]}
            handle(kind, key, payload)
            return True
        state["now"] += timeout
        return False

    def drain(timeout=0.05):
        while get(timeout):
            pass
        return True

    def sample(which, k):
        special = cause.get(which)
        got = special(k, state["now"] - t0) if special else None
        got = got or ((880000000 + 4096 * (97 * k % 4001), 0.00021 + 0.00012 * wobble(wave, k, 4), None) if which == "rss" else (AS_IT_IS, 0.0006 + 0.0003 * wobble(wave, k, 5), None))
        new, free = got[0] if isinstance(got[0], (list, tuple)) else (got[0], 24982720512 - 28672 * k)
        return ([size(state["now"]), free], *got[1:]) if new == AS_IT_IS else got

    deadline_abs, measure = t0 + float(limits["measure"]), limits["measure"]
    rss_w, disk_w = Watch("메모리", limits["rss_gap"], clock() - t0), Watch("디스크", limits["disk_gap"], clock() - t0)
    reason, last_disk_try, running = None, -1e18, True

    def fresh(at):
        return rss_w.stale(at) or disk_w.stale(at)
    if clock() >= deadline_abs:
        reason, running = edge_text(measure, "시작 전"), False        # 작업자를 띄우기 앞에서 그친다 — 통지도 다시 평가한 것도 없다
        inbox, wrote[:], dropped[:], ends, codes = [], [], [], dict.fromkeys(range(n_workers), INF), dict.fromkeys(range(n_workers))
    while reason is None:
        get(tick)
        if state["now"] - t0 >= asleep[0]:
            state["now"], asleep = state["now"] + asleep[1], (INF, 0.0)
        if ev["structural"]:
            s = ev["structural"][0]
            reason = f"구조 오류: {s.get('type')} ({s.get('origin')} · {s.get('stage')}) {s.get('message')}"[:400]
            break
        if clock() >= deadline_abs:
            reason = edge_text(measure, "한 바퀴의 처음")
            break
        dead = [w for w in range(n_workers) if ends[w] <= state["now"] and (codes[w] or last_of.get(w, -1) < state["at"] + pipe)]
        cut([w for w in dead if codes[w]])
        gone = [w for w in dead if str(w) not in ev["worker_end"] and str(w) not in ev["worker_deadline"]]
        if gone:
            if "deaf" in cause:                                        # 예외로 그친 것을 감시는 보지 않는다 (reil_c4_monitor.py:270–271 · :296) — 읽지 못한 글은 마지막에 큐를 비울 때 (:360) 읽는다
                read, lose = cause["deaf"]
                for _ in range(read):
                    get(0.05)
                state["at"] += lose
            else:
                drain()
            gone = [w for w in gone if str(w) not in ev["worker_end"] and str(w) not in ev["worker_deadline"]]
            if ev["structural"] or gone:
                if gone and not ev["structural"]:
                    reason = dead_text(gone[0], codes[gone[0]])
                continue
        before = clock()
        v, took, err = sample("rss", len(rss_w.samples))
        state["now"] += took
        after = clock()
        reason = rss_w.observe(before - t0, v, after - t0, err)
        if reason is None and v is not None and v > limits["rss"]:
            reason = f"메모리 표본 {v} B > 상한 {limits['rss']} B"
        if reason is None and clock() >= deadline_abs:
            reason = edge_text(measure, "메모리 표본 뒤")
        if reason is None:
            reason = fresh(clock() - t0)
        if reason is None:
            broken = cause.get("rule") and cause["rule"](len(rule.ticks), state["now"] - t0)
            if broken and broken[0] in ("raise", "twice", "twice late"):      # `apply_rule` (:224–234) — 규칙이 던진 예외는 우리 구조 오류다
                if broken[0] != "raise":
                    rule.unwritten(clock() - t0, broken[0] == "twice late")
                ev["structural"].append({"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule", "type": broken[1], "message": broken[2], "t": clock()})
                reason = f"구조 오류: {broken[1]} (ours · stop_rule) {broken[2]}"[:400]
            elif broken and broken[0] == "misjudged":
                for tid in broken[1] or rule.order[rule.ticks[-1][1] if rule.ticks else 0:][-1:]:
                    rule.misjudge({**ev["done"][tid], "task_id": tid})
                reason = rule(clock() - t0)
            else:
                text = broken and f"{broken[1]}: {broken[2]}"
                reason = rule(clock() - t0, (text,) if broken and broken[0] == "late" else text)
        if reason is not None:
            break
        if after - last_disk_try >= disk_every:
            last_disk_try, before = after, clock()
            d, took, err = sample("disk", len(disk_w.samples))
            state["now"] += took
            after = clock()
            reason = disk_w.observe(before - t0, d, after - t0, err)
            if reason is None and d is not None and (d[0] > limits["disk_new"] or d[1] < limits["disk_free"]):
                reason = f"디스크 표본: 새 산출 {d[0]} B (상한 {limits['disk_new']}) · 여유 {d[1]} B (하한 {limits['disk_free']})"
            if reason is None and clock() >= deadline_abs:
                reason = edge_text(measure, "디스크 표본 뒤")
            if reason is None:
                reason = fresh(clock() - t0)
            if reason is not None:
                break
        if len(set(ev["worker_end"]) | set(ev["worker_deadline"])) == n_workers and state["now"] - t0 >= cause.get("stays", 0.0):
            drain()
            if ev["worker_deadline"] and any(x["task_id"] not in ev["started"] for x in tasks):
                reason = edge_text(measure, "작업자가 봄")
            if reason is None:
                reason = fresh(clock() - t0)
            break
    t_stop = clock()
    if reason is not None and running:
        state["stop"] = t_stop + 0.00002                               # stop.set() → terminate → join
        cut(range(n_workers))
        for w in range(n_workers):
            if ends[w] > t_stop or last_of.get(w, -1) >= state["at"] + pipe:      # 할 일을 마쳤어도 통지를 다 보내지 못한 작업자는 아직 살아 있다
                state["kill"][w] = t_stop + cause.get("grace", 0.0002) + 0.00005 * w
                if w in cause.get("stubborn", ()):
                    ends[w], codes[w] = t_stop + GRACE + 0.0031 + 0.0007 * w, -9
                elif w in cause.get("lingers", ()):
                    ends[w] = INF
                else:
                    ends[w], codes[w] = state["kill"][w] + 0.004, -15
        left = sum(v == INF for v in ends.values())                    # 모두에게 20 s 를 함께 주고, 그래도 남은 것은 하나씩 죽이며 5 s 씩 더 기다린다 (:344–356)
        state["now"] = max([state["now"], *(t_stop + GRACE for _ in range(left))] + [v for v in ends.values() if v < INF]) + KILL_WAIT * left + 0.001 + leaving
    elif running:                                                      # 끝내라고 하지 않고 하나씩 20 s 까지 기다린다 (:357–359)
        state["now"] = max([state["now"]] + [v for v in ends.values() if v < INF]) + GRACE * sum(v == INF for v in ends.values()) + 0.0005 + leaving
    cut_off = running and any(ends[w] == INF or codes[w] != 0 for w in range(n_workers))      # 쓰다 만 글은 강제로 끝났거나 죽은 작업자만 남긴다 — 스스로 끝나는 작업자는 큐에 넣은 것을 다 보낸 뒤에 끝난다
    drained = not (cause.get("garbled") and cut_off or cause.get("choked")) and drain(LAST_DRAIN)      # 그런 글이 있으면 거기서 그친다 (:264–272)
    alive = sum(v == INF for v in ends.values()) if running else 0
    line = {"global_stop": reason, "samples": {"rss": rss_w.samples, "disk": disk_w.samples}, "workers": ev["worker_start"], "worker_end": ev["worker_end"],
            "worker_deadline": ev["worker_deadline"], "structural": ev["structural"], "owned_alive_after": alive, "drain_ok": drained, "t_stop": t_stop - t0,
            "deadline_rel": deadline_abs - t0, "exitcodes": {str(w): None if ends[w] == INF else codes[w] for w in range(n_workers)}, "t_return": clock()}
    others = cause.get("others", ())                                   # 감시가 돌아온 뒤에 다시 잰 산출의 크기 (줄에는 적히지 않고 자원 기록에 적힌다 — reil_c4a_run.py:1248) · 그 가운데 행과 무관한 것 · 그 가운데 stderr 의 것
    lost_words = LOST_WORDS * told(dropped)
    rule.size = (size(), lost_words + sum(b for _, b, _ in others), lost_words + sum(b for _, b, mine in others if mine))
    return line, t_stop, ev["started"], ev["done"]


LEFT_BEHIND = "작업자가 끝난 뒤 남은 작업"                                # 중지 없이 끝난 wave 에 시작 안 한 것으로 남은 행의 까닭 (:211)


def states(tasks, line, t_stop, t0, started, done, seen):
    """`_states` (:193–212) — seen = 작업 → 진행 표지에 남은 평가 수."""
    partial, reason, out = {e["task_id"]: e["partial"] for e in line["structural"] if e.get("partial") is not None}, line["global_stop"], []
    for x in tasks:
        tid = x["task_id"]
        st = started.get(tid)
        rel = st["t"] - t0 if st else None
        if tid in done:
            out.append({**done[tid], "task_id": tid, "state": "COMPLETED", "t_start_rel": rel})
        elif st:
            row = {"task_id": tid, "worker": x["worker"], "state": "STARTED_INTERRUPTED", "t_start_rel": rel, "n_eval_observed": f"≥ {seen(tid)} · 미확인", "elapsed_s": t_stop - st["t"],
                   "interrupt_reason": reason}
            if tid in partial:
                row["structural_partial"] = partial[tid]
            out.append(row)
        else:
            out.append({"task_id": tid, "worker": x["worker"], "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": reason or LEFT_BEHIND})
    return out


# ================================================================ 실행기의 코드 때문에 성립하는 관계 — 정상 기록을 짓는 쪽과 판정기의 항목 13 이 함께 쓴다
SLACK = 1e-6                                                           # 디스크 표본의 간격 5 s 는 절대 시각으로, 기록은 wave 시작부터의 시각으로 재므로 끝자리만 다를 수 있다
WIDTH = 5.0                                                            # '곧' 의 길이 — 감시가 스스로 참는 메모리 표본의 공백 (`rss_gap` reil_c4a_run.py:71) 과 같게 우리가 골랐다. 2026-12-08 의 실행에서는 가장 긴 것이 0.89 s 였다
WITH_A_WIDTH = ("완료 통지가 늦은 정도", "쉬지 않는 작업자", "멈출 일이 난 뒤", "마지막 표본 뒤", "돌아온 때의 위쪽 끝", "스스로 끝난 작업자의 코드")      # 우리가 고른 것을 쓰는 관계
HELD = {                                                               # 어긋나면 거부가 아니라 보류인 관계 → 까닭 (코드가 막지 않는 것)
    "깨진 큐": "감시는 큐를 비우다 난 예외를 종류를 가리지 않고 잡는다 — 죽은 작업자의 깨진 글 말고 다른 까닭이 없다고 보이지 못했다",
    "빠진 통지": "파이썬의 큐는 글 하나를 싸다가 오류가 나면 그 글만 버리고 이어 간다 (multiprocessing/queues.py 의 `_feed`) — 작업자가 넣은 글이 다 왔다고 코드가 보장하지 않는다",
    "완료 통지가 늦은 정도": "보낸 통지가 읽히기까지 걸리는 시간에 코드의 상한이 없다 — 5 s 는 우리가 골랐다",
    "쉬지 않는 작업자": "작업자가 두 일 사이에 쉬는 시간에 코드의 상한이 없다 — 1 s 와 (띄울 때의) 5 s 는 우리가 골랐다",
    "멈출 일이 난 뒤": "멈출 까닭이 난 때에서 감시가 그것을 읽을 때까지에 코드의 상한이 없다 — 5 s 는 우리가 골랐다. 멈춘 때를 적고 (reil_c4_monitor.py:343) 작업자들에게 알리기 (:345) 앞의 짧은 사이에 작업자가 다음 작업을 시작할 수도 있다",
    "마지막 표본 뒤": "감시가 멎어 있을 수 있는 시간에 코드의 상한이 없다 — 7 s 는 우리가 골랐다",
    "돌아온 때의 위쪽 끝": "작업자를 하나씩 차례로 기다리므로, 저마다 한도 안에 끝나도 다 더하면 이보다 길 수 있다",
    "스스로 끝난 작업자의 코드": "마지막 말을 한 작업자도 끝나는 길에 넘어지거나 밖에서 죽을 수 있고, 감시는 그 종료 코드를 중지의 까닭으로 보지 않는다"}
assert set(HELD) == {"깨진 큐", "빠진 통지", *WITH_A_WIDTH}
SOON = 1.0                                                             # 한 작업이 끝나고 그 작업자가 다음 말을 할 때까지 · 작업의 시작을 알리고 그 시각을 적을 때까지 — 우리가 골랐다. 2026-12-08 에는 가장 긴 것이 0.011 s 였다
AFTER_LAST = WIDTH + 2.0                                               # 마지막 표본에서 멈출 때까지 — 감시가 멎은 동안에 기다림 1 s 가 두 번 더해질 수 있다 (통지를 기다리고, 끝난 작업자를 보고 큐를 비운 뒤에 또 기다린다)
PIPE_NOTICES = 16                                                      # 관은 64 KiB = 열여섯 쪽이고 한 쪽보다 작은 통지는 많아야 한 쪽을 새로 쓴다 — 이보다 적게 밀려 있으면 관이 차지 않았다 (2026-12-08 의 가장 큰 통지는 1.3 KB)
WATCH_BYTES, WATCH_EVERY = 757, 6600.0                                 # 바깥 단계 실행기가 같은 폴더에 6,600 s 마다 새로 쓰는 두 파일의 크기 (evidence/reil_c4a_20261208/00_outer.py:47 · :423 · :488 — 456 + 301 B)
BLOCK_MOST = 8192                                                      # 한 덩어리의 위쪽 끝 — 경고 일곱 줄에 경로가 하나씩 들어, 경로가 167 자이면 1,849 B 이고 1,073 자를 넘어야 이것을 넘는다
OTHER_WORDS, LAST_WORDS = 1024, 16384                                  # 산출의 크기에서 행과 무관한 글로 봐주는 바이트 — 한 덩어리 (1,849) 보다 작다 · 스스로 비정상으로 끝난 작업자가 있으면 죽을 때의 글까지 (2026-12-08 에는 0)
LONGEST_WAIT = 1.2                                                     # 1 s 를 다 기다렸으면 1.0 s 를 조금 넘긴다 (2026-12-08 에 스물여덟 번 · 1.0014 – 1.0551 s). 이보다 길면 감시 자신이 밀린 것일 수 있어 어느 쪽으로도 세지 않는다
RULE_WORDS = ("비용 중단 — ", "비용 표본 형식 오류 — ", "unit ", "StopRule_A 내부 예외 — ")


def stage_of(g, structural):
    """감시의 한 바퀴 (:281–342) 가운데 어디에서 멈췄는가 — never 시작 전 · top 통지를 읽은 바로 뒤 · rss 메모리 표본 · rule 규칙 · disk 디스크 표본 · stale 공백 확인 (표본 뒤 어디든) ·
    end 네 작업자가 모두 끝남."""
    edge = g is not None and g.startswith("단계 경계 — ")             # 다른 까닭의 글에는 오류의 글이 그대로 들어가므로, 마감의 자리를 말하는 글은 마감의 글에서만 찾는다
    if g is None or edge and "작업자가 마감" in g:
        return "end"
    if edge and g.endswith("전에 시작하지 못했다"):
        return "never"
    if g.startswith("구조 오류: "):
        return "rule" if structural and structural[0].get("stage") == "stop_rule" else "top"
    if g.startswith(("메모리 공백 ", "디스크 공백 ")):
        return "stale"
    if g.startswith("메모리 ") or edge and "(표본 수집 뒤 재검사)" in g:
        return "rss"
    if g.startswith("디스크 ") or edge and "(디스크 표본 뒤 재검사)" in g:
        return "disk"
    return "rule" if g.startswith(RULE_WORDS) else "top"


def called_again(heard, line, one, rows):
    """남겨 둔 부름 (`Rule.heard`) 만으로 새 규칙을 다시 부른다 → 규칙 기록. rows 는 그 wave 의 행이다 (고친 것을 주면 그 행으로 다시 센다)."""
    unit = {int(tid): u for tid, u in line["task_unit"].items()}
    rule, by = Rule(line["wave"], unit, one["params"]["maxfev"], line["remaining"]), {r["task_id"]: r for r in rows}
    s = d = 0
    for k, (now, n_started, n_done, broken) in enumerate(heard["calls"]):
        while s < n_started:
            rule.begin(*heard["started"][s])
            s += 1
        while d < n_done:
            rule.finish(heard["done"][d], by[heard["done"][d]])
            d += 1
        for tid in [tid for at, tid in heard["misread"] if at == k]:
            rule.misjudge(by[tid])
        rule.unwritten(now, *broken) if type(broken) is list else rule(now, broken)
    return rule.record(one["params"])


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


class View:
    """관계들이 보는 한 wave — ln 감시 줄 · one 규칙 기록 · rows 그 wave 의 행 (작업 번호의 차례)."""

    def __init__(self, ln, one, rows):
        self.ln, self.one, self.rows, self.t0, self.g = ln, one, rows, ln["t0"], ln["global_stop"]
        self.rss, self.disk, self.ticks, self.top = ln["samples"]["rss"], ln["samples"]["disk"], one["ticks"], ln["deadline_rel"]
        self.stage, self.good = stage_of(self.g, ln["structural"]), [v for v in self.ticks if v[-1] != "error"]
        self.ended = sorted((r["t_end"] - self.t0 if number(r["t_end"]) else -INF, i) for i, r in enumerate(rows) if r["state"] == "COMPLETED")
        self.of = {str(w): [r for r in rows if r["worker"] == w] for w in range(4)}
        self.units = {}
        for r in rows:
            self.units.setdefault(ln["task_unit"][str(r["task_id"])], []).append(r)
        self.wrong = self._walk()
        # 감시가 시각을 적은 때 전부 — wave 의 시작 · 표본의 앞뒤 · tick
        self.marks = sorted([0.0, *(x[k] for x in (*self.rss, *self.disk) for k in ("t_before", "t_after")), *(v[0] for v in self.ticks if v[0] is not None)])
        self.most = self._notices()
        self.waited, self.read_by = self._turns()

    def too_long(self, a, b, width=WIDTH):
        """a 에서 b 까지가 `width` 를 넘는가 — 감시가 아무것도 적지 않은 가장 긴 사이는 뺀다. 기계가 통째로 멎었다면 그동안은 작업자도 멎어 있었다."""
        if not b - a > width:
            return False
        inner = [a, *self.marks[bisect.bisect_right(self.marks, a):bisect.bisect_left(self.marks, b)], b]
        return (b - a) - max(y - x for x, y in zip(inner, inner[1:])) > width

    def _notices(self):
        """감시가 읽을 수 있던 통지의 때 (많게 센 것). 작업마다 시작 · 최적화가 돌아옴 (reil_c4_h.py:873 — 최적화 오류로 끝난 행에는 없다) · 완료의 셋이고, 작업자마다 시작 · 마감 · 끝이다.
        돌아온 때는 기록에 없으므로 작업의 시작에 넣는다. 하던 작업에서도 돌아왔다는 통지까지는 왔을 수 있다."""
        most = [x["t"] - self.t0 for x in (*(x for k in ("workers", "worker_end", "worker_deadline") for x in self.ln[k].values()), *(e for e in self.ln["structural"] if e.get("stage") != "stop_rule"))]
        for r in (r for r in self.rows if r["state"] != "NOT_STARTED"):
            began, done = r["t_start_rel"], r["state"] == "COMPLETED"
            most += [began] * (1 + (not done or r["termination"] != "solver_error")) + [r["t_end"] - self.t0 if done and number(r["t_end"]) else began] * done
        return sorted(most)

    def _turns(self):
        """바퀴마다 → (통지를 기다린 길이, 그 앞에 보낸 통지는 모두 읽었다고 말할 수 있는 때). 통지가 있으면 기다리지 않고 하나를 읽는다 (:281–285) — 그래서 1 s 를 다 기다린 바퀴는 기다리기 시작할 때
        큐가 비어 있었고, 나머지 바퀴는 하나씩 읽었다. 읽은 수가 어느 때까지 보낸 수 이상이면 그때까지의 것은 다 읽은 것이다 (들어온 차례로 읽는다). 관이 차 있었을 수 있으면 (`PIPE_NOTICES` 넘게 밀림)
        들어가는 차례가 보낸 차례와 다를 수 있으므로, 그 뒤로 `WIDTH` 가 지나야 센다."""
        waited, by, read, best, full = [], [], 0, -INF, -INF
        for x in self.rss:
            at = x["t_before"]
            began = self.marks[max(bisect.bisect_left(self.marks, at) - 1, 0)]
            waited.append(at - began)
            empty = 1.0 <= at - began < LONGEST_WAIT
            read += at - began < 1.0
            if bisect.bisect_right(self.most, at) - read >= PIPE_NOTICES:
                full = at
            heard = min(self.most[read] if read < len(self.most) else INF, at)
            best = max(best, began if empty else -INF, heard if heard >= full + WIDTH else -INF)
            by.append(best)
        return waited, by

    def more_rounds_than_notices(self, unheard):
        """기다린 길이가 1.0 s 가 안 되는 바퀴가 그때까지 보낼 수 있던 통지보다 많은가 — unheard 는 기록에 없는 통지로 봐주는 수."""
        read = itertools.accumulate(w < 1.0 for w in self.waited)
        return any(n > bisect.bisect_right(self.most, x["t_before"]) + unheard for n, x in zip(read, self.rss))

    def early(self):
        """첫 작업자가 마지막 말을 하기 전의 tick → [(tick, 몇째 바퀴인가)]."""
        gone = min((x["t"] - self.t0 for x in (*self.ln["worker_end"].values(), *self.ln["worker_deadline"].values(), *self.ln["structural"])), default=INF)
        return [(t, n) for n, t in enumerate(self.ticks, 1) if t[-1] != "error" and t[0] < gone]

    def was_read(self, t, rounds=1):
        """t 에 보낸 통지를, 뒤에서 `rounds` 째 바퀴까지는 읽었어야 하는가."""
        return len(self.read_by) >= rounds and self.read_by[-rounds] - t > WIDTH

    def _walk(self):
        """바퀴마다 — 메모리 표본 · 규칙 · (마지막으로 잰 지 5 s 가 지났으면) 디스크 표본. 어긋난 것의 이름을 모은다."""
        bad, now, last, k, n = set(), 0.0, None, 0, len(self.rss)

        def step(*times):
            nonlocal now
            for t in times:
                if t < now:
                    bad.add("차례")
                now = t
        for i, x in enumerate(self.rss):
            step(x["t_before"], x["t_after"], *(v[0] for v in self.ticks[i:i + 1] if v[0] is not None))
            final, here = i + 1 == n, k < len(self.disk) and (i + 1 == n or self.disk[k]["t_before"] <= self.rss[i + 1]["t_before"])
            since = INF if last is None else x["t_after"] - last
            must = since >= 5.0 + SLACK and (not final or self.stage in ("top", "end") or self.stage == "stale" and len(self.ticks) == n) or final and self.stage == "disk"
            if must and not here or here and (since < 5.0 - SLACK or final and self.stage in ("rss", "rule")):
                bad.add("디스크")
            if here:
                step(self.disk[k]["t_before"], self.disk[k]["t_after"])
                last, k = x["t_after"], k + 1
        step(self.ln["t_stop"])
        return bad | {"디스크"} if k != len(self.disk) else bad


def other_words(ln):
    """그 wave 에서 행과 무관한 글로 봐주는 바이트. 감시가 끝낸 작업자 (−15 · −9) 와 스스로 끝난 작업자 (0) 는 따로 적는 글이 없다."""
    return LAST_WORDS if any(c not in (0, -15, -9, None) for c in ln["exitcodes"].values()) else OTHER_WORDS


def watched(seconds):
    """그 길이의 사이에 바깥 단계 실행기가 폴더에 더 쓸 수 있는 바이트 — 한 번은 `OTHER_WORDS` 안에 든다."""
    return WATCH_BYTES * int(max(seconds, 0.0) // WATCH_EVERY)


def spare_word(e):
    """작업자의 번호 없는 사건 가운데 마지막 말 뒤에 하나 더 온 것일 수 있는 것인가 — 큐는 글을 버퍼에 넣고 나서 알리므로 (multiprocessing/queues.py:95–96), 알리는 줄에서 예외가 나면 그 글은 이미 들어갔고
    바깥의 `except` 가 사건을 하나 더 보낸다 (reil_c4_monitor.py:182–190). 그 줄에서 날 수 있는 것은 메모리 부족뿐이다."""
    return type(e) is dict and (e.get("task_id", 0), e.get("origin"), e.get("type")) == (None, "worker", "MemoryError")


def last_words(ln):
    """작업자들이 한 마지막 말의 수 — 작업의 구조 사건 · 끝 · 작업자의 번호 없는 사건."""
    return sum(e.get("stage") != "stop_rule" for e in ln["structural"]) + len(ln["worker_end"])


def unwritten_call(ln, one):
    """비용 규칙이 안에서 난 예외의 까닭을 적다가 메모리가 한 번 더 모자란 꼴인가 (reil_c4a_run.py:833–845) — 마지막 표본 뒤에 부른 수만 하나 올랐고, tick 도 예외의 글도 없이 메모리 오류가 감시까지 올라왔다."""
    first = (ln["structural"] or [{}])[0]
    return [first.get("stage"), first.get("type")] == ["stop_rule", "MemoryError"] and one["errors"] == [] and one["n_calls"] == len(one["ticks"]) + 1 == len(ln["samples"]["rss"])


def grown(v):
    """산출의 크기가 말하는 것 → (한도 안의 디스크 표본마다 [크기, 그때까지 다시 평가를 마친 행의 가장 적은 수, 가장 많은 수, 재기 시작한 때, 다 잰 때] 의 목록, 그 wave
    전체의 가장 적은 수와 가장 많은 수). 최적화가 돌아온 행은 경고를 모으는 기록기 밖에서 그 점을 한 번 더 평가하고 (reil_c4_h.py:873–875), 그때의 경고는 stderr 파일로 간다. 그 덩어리는 평가마다 같다.
    끝내진 작업자의 것은 통지가 사라졌을 수 있다 — 하던 작업은 늘, 시작도 적히지 않은 작업은 감시가 읽었다고 말할 수 없는 때부터 센다."""
    valid = [(x["t_before"], x["t_after"], x["value"][0]) for x in v.disk if x["value"] is not None and x["value"][0] <= v.ln["limits"]["disk_new"]]
    back = [r for r in v.rows if r["state"] == "COMPLETED" and r["termination"] != "solver_error"]
    sure = sorted(r["t_end"] - v.t0 for r in back if number(r["t_end"]))
    may = sorted(r["t_start_rel"] for r in (*back, *(r for r in v.rows if r["state"] == "STARTED_INTERRUPTED")))
    unheard = 0 if v.stage == "never" else sum(r["state"] == "NOT_STARTED" for r in v.rows)      # 시작하지 못한 wave 에는 작업자가 없었다
    known = v.read_by[-1] - WIDTH if v.read_by else -INF

    def least(t):
        return bisect.bisect_right(sure, t)

    def most(t):
        return bisect.bisect_right(may, t) + unheard * (t > known)
    return [(n, least(x), most(y), x, y) for x, y, n in valid], (least(INF), most(INF))


def between(old, new, spare=OTHER_WORDS):
    """두 번 잰 크기 (`grown` 의 꼴) 사이 → (는 바이트, 그사이에 적힌 덩어리의 가장 적은 수, 가장 많은 수, 봐주는 바이트)."""
    return new[0] - old[0], max(0, new[1] - old[2]), new[2] - old[1], spare + watched(new[4] - old[3])


def block_range(told, low):
    """모든 늘어남에 맞는 한 덩어리의 크기 → (가장 작은 것, 가장 큰 것) · 없으면 None. 덩어리의 크기는 실행 환경의 경로에 따라 다르므로 기록에서 찾는다 (`BLOCK_MOST` 까지 —
    끝이 없으면, 돌아온 행이 하나도 없다고 적은 기록에서 stderr 가 아무리 커도 맞는 크기가 있다). told = `between` 의 것들 · low = 행에 경고가 적혀 있으면 1 (덩어리가 비어 있을 수 없다)."""
    high = BLOCK_MOST
    for n, least, most, spare in told:
        if n < 0 or most <= 0 and n > spare:
            return None
        low = max(low, -((spare - n) // most) if most > 0 and n > spare else 0)
        high = min(high, n // least) if least > 0 else high
    return (low, high) if low <= high else None


def calls(v):
    n, m = len(v.rss), len(v.ticks)
    if v.stage in ("never", "rss"):
        return m == max(n - 1, 0) and (n > 0) == (v.stage == "rss")
    if v.stage == "stale":                                             # 공백은 규칙의 앞 (:314) · 디스크 표본의 뒤 (:333) · 네 작업자가 끝난 뒤 (:341) 에서 확인한다
        sampled = n > 0 and bool(v.disk) and v.disk[-1]["t_before"] >= v.rss[-1]["t_after"]
        return n > 0 and (m == n if sampled else m == n - 1 or m == n and len({*v.ln["worker_end"], *v.ln["worker_deadline"]}) == 4)
    maybe = v.stage == "rule" and v.g.startswith("구조 오류: ")      # 규칙이 꼴 밖의 값을 돌려주면 그 호출의 tick 이 남기도 안 남기도 한다
    return m in ((n - 1, n) if maybe else (n,)) and (n > 0 or v.stage == "top")


def inside_the_deadline(v):
    return all(x["t_after"] <= v.top for x in (*(v.rss[:-1] if v.stage == "rss" else v.rss), *(v.disk[:-1] if v.stage == "disk" else v.disk)))


def tick_sums(v):
    return all(all(type(n) is int and n >= 0 for n in (*t[1:5], t[6])) and t[1] == t[2] + t[3] + t[4] and t[6] == v.ln["n_tasks"] - t[1] for t in v.good)


def projection(v):
    par = v.one["params"]
    return par["min_samples"] == 8 and all((t[2] >= 8) == (t[5] is not None) == (t[7] is not None) and (t[7] is None or t[7] == t[0] + (t[6] * par["maxfev"] * t[5]) / par["n_workers"])
                                           for t in v.good)


def kinds_in_order(v):
    want = ["format" if t[4] else "cost" if t[7] is not None and t[7] > v.one["params"]["deadline_rel"] else None for t in v.good]
    if want and want[-1] is None and v.one["unit_reasons"] and not unwritten_call(v.ln, v.one):      # 그 부름은 까닭만 적고 tick 은 남기지 못했다
        want[-1] = "unit"
    return [t[-1] for t in v.good] == want and all(w is None for w in want[:-1]) and all(t[-1] != "error" for t in v.ticks[:-1])


def never_shrinks(v):
    """시각과 완료 · 형식 오류의 수는 줄지 않고, 적격과 뺀 것의 수도 그렇다. 끝난 행을 판정하다가 메모리가 모자라 형식 오류로 센 마지막 tick (`misjudged`) 에서만, 앞에서 이미 센 완료를 다시 판정한 것일 수 있어
    적격과 뺀 것이 그 tick 의 형식 오류의 수까지는 줄 수 있다 (reil_c4a_run.py:329–333 · :784–792)."""
    again = misjudged(v.ln)
    return all(all(a[i] <= b[i] for i in (0, 1, 4)) and all(a[i] <= b[i] + again * b[4] for i in (2, 3)) for a, b in zip(v.good, v.good[1:]))


def not_ahead_of_the_rows(v):
    """규칙이 센 완료는 그때까지 끝난 행의 일부다 — 등급마다의 수와 중앙값까지 (늦게 온 통지가 k 개면 중앙값은 그 안에서만 움직인다). 멀쩡한 행을 형식 오류로 센 부름 (`misjudged`) 에서는
    그 등급의 수만 더 많을 수 있다."""
    at, costs, count = 0, [], [0, 0, 0]
    for t in v.good:
        while at < len(v.ended) and v.ended[at][0] <= t[0]:
            kind, c = sample_of(v.rows[v.ended[at][1]])
            count[("적격", "뺌", "형식 오류").index(kind)] += 1
            if kind == "적격":
                bisect.insort(costs, c)
            at += 1
        wrong = t is v.good[-1] and misjudged(v.ln)
        if any(a > b for a, b in zip(t[2:4] if wrong else t[2:5], count)) or t[1] > sum(count) or t[5] is not None and t[5] not in costs[t[2] // 2:t[2] // 2 + count[0] - t[2] + 1]:
            return False
    return True


def closing(v):
    """unit 은 모두 끝난 것을 처음 본 tick 에서 닫힌다 — 끝난 행을 다 본 tick 에서는 늦출 수 없다. 닫히지 않은 unit 이 첫 시작에서 900 s 를 넘긴 것을 본 tick 은 그 까닭을 적고 멈춘다."""
    at, order = v.one["closed_at"], list(v.units)
    unwritten = unwritten_call(v.ln, v.one)                            # tick 을 남기지 못한 마지막 부름 — 거기서 닫은 unit 의 때는 마지막 표본과 규칙의 사건 사이이고, 센 완료는 그때까지 끝난 행보다 많을 수 없다
    final = v.good[-1][0] if v.good and v.good[-1] is v.ticks[-1] and not unwritten else None
    seen = {t[0]: t[1] for t in v.good}
    apart = {*at.values()} - {*seen}
    if unwritten and len(apart) == 1 and v.marks[-1] <= min(apart) <= v.ln["structural"][0]["t"] - v.t0:
        seen[min(apart)] = bisect.bisect_right(v.ended, (min(apart), len(v.rows)))
    whole = [t[0] for t in v.good if t[1] == bisect.bisect_right(v.ended, (t[0], len(v.rows)))]
    if set(v.one["closed_units"]) != set(at) or v.one["closed_units"] != sorted(at, key=lambda u: (at[u], order.index(u))) or set(at) & set(v.one["unit_reasons"]):
        return False
    if any(at[u] not in seen or seen[at[u]] < sum(len(v.units[w]) for w in v.one["closed_units"][:i + 1]) for i, u in enumerate(v.one["closed_units"])):
        return False
    for u, rs in v.units.items():
        if all(r["state"] == "COMPLETED" and number(r["t_end"]) for r in rs):
            i = bisect.bisect_left(whole, max(r["t_end"] - v.t0 for r in rs))
            if i < len(whole) and not (at.get(u, INF) <= whole[i] or whole[i] > min(r["t_start_rel"] for r in rs) + 900 and u in v.one["unit_reasons"] and not unwritten):
                return False
        ran = [(r["t_end"] - v.t0, r["t_start_rel"]) for r in rs if r["state"] == "COMPLETED" and number(r["t_end"])]
        for t in v.good if ran else ():
            if not (min(ran, key=lambda x: x[1])[1] + 900 <= t[0] < at.get(u, INF)) or t[0] == final and u in v.one["unit_reasons"]:
                continue
            began, late = sorted(s for e, s in ran if e <= t[0]), bisect.bisect_right(v.ended, (t[0], len(v.rows))) - t[1]
            if 0 <= late < len(began) and t[0] - began[late] > 900:   # 통지가 늦은 것이 이 unit 의 먼저 시작한 것들이었어도 이 시작은 규칙이 보았다
                return False
    return True


def worker_names(v):
    ln = v.ln
    return {*ln["workers"], *ln["worker_end"], *ln["worker_deadline"]} <= set(v.of) and set(ln["exitcodes"]) == set(v.of)


def worker_began(v):
    first = {w: next((r["t_start_rel"] for r in rs if r["state"] != "NOT_STARTED"), INF) for w, rs in v.of.items()}
    return all(v.t0 <= x["t"] <= v.ln["t_return"] and x["t"] - v.t0 <= first.get(w, INF) for w, x in v.ln["workers"].items())


def one_at_a_time(v):
    """한 작업자는 작업을 번호 차례로 하나씩 한다 — 앞의 것이 끝난 (끝이 적혀 있지 않으면 시작한) 뒤에 다음 것을 시작한다. 시작하기 바로 앞마다 마감을 보므로 (:168–171) 마감 때나 그 뒤에 끝난 것의 뒤에는
    시작한 것이 없다. 시작이 적힌 것끼리만 보므로 통지가 빠져도 성립한다."""
    for rs in v.of.values():
        began = [(r["t_start_rel"], r["t_end"] if r["state"] == "COMPLETED" and number(r["t_end"]) else None) for r in rs if r["state"] != "NOT_STARTED"]
        if any(not (start if end is None else end - v.t0) <= then or end is not None and not end < v.t0 + v.ln["limits"]["measure"] for (start, end), (then, _) in zip(began, began[1:])):
            return False
    return all(at <= v.ln["t_return"] - v.t0 for at, _ in v.ended) and all(0.0 <= r["t_start_rel"] <= v.ln["t_return"] - v.t0 for r in v.rows if r["state"] != "NOT_STARTED")


def after_its_tasks(v, w, t):
    """그때 (절대 시각) 가 그 작업자가 시작한 작업의 끝 (적혀 있지 않으면 시작) 보다 앞이 아닌가."""
    return not any(number(r["t_end"]) and r["t_end"] > t if r["state"] == "COMPLETED" else r["t_start_rel"] > t - v.t0 for r in v.of[w] if r["state"] != "NOT_STARTED")


def told_the_end(v):
    """끝은 그 작업자의 작업이 모두 끝난 (끝이 적혀 있지 않으면 시작한) 뒤에, wave 가 돌아오기 앞에 알린다."""
    return all(x["t"] <= v.ln["t_return"] and after_its_tasks(v, w, x["t"]) for w, x in v.ln["worker_end"].items())


def saw_the_deadline(v):
    """마감을 본 작업자는 두 작업 사이에 있었다 — 앞의 작업이 끝난 뒤에 보았고 다음 작업부터는 하나도 시작하지 않았다. 본 때는 그 뒤에 끝을 알린 때와 wave 가 돌아온 때를 넘지 않는다."""
    for w, x in v.ln["worker_deadline"].items():
        mine, then = [r["task_id"] for r in v.of[w]], x["next_task"]
        if type(then) is not int or then not in mine or {r["state"] for r in v.of[w][mine.index(then):]} != {"NOT_STARTED"} or not x["t"] >= v.t0 + v.ln["limits"]["measure"]:
            return False
        if not x["t"] <= min(v.ln["t_return"], v.ln["worker_end"].get(w, {"t": INF})["t"]) or not after_its_tasks(v, w, x["t"]):
            return False
    return True


def one_last_word(v):
    """작업자마다 마지막 말은 하나다 — 작업의 구조 오류로 끝난 작업자는 끝도 마감도 알리지 않고, 끝을 알린 작업자는 더 말하지 않는다. 마감을 알린 작업자는 끝을 알리려던 자리의 예외로 번호 없는 사건을 보낼 수 있다.
    메모리 부족의 번호 없는 사건만은 마지막 말 뒤에 하나 더 올 수 있다 (`spare_word`) — 그래도 번호 없는 사건은 작업자마다 하나까지다."""
    owner = {r["task_id"]: w for w, rs in v.of.items() for r in rs}
    broken = [owner.get(e["task_id"]) for e in v.ln["structural"] if e["task_id"] is not None]
    own = [spare_word(e) for e in v.ln["structural"] if e["task_id"] is None and e.get("origin") == "worker"]
    gone = {*v.ln["worker_end"], *v.ln["worker_deadline"]}
    return len(set(broken)) == len(broken) and not set(broken) & gone and len(own) <= 4 and len(broken) + own.count(False) + len(v.ln["worker_end"]) <= 4 and all(v.t0 <= e["t"] <= v.ln["t_return"] for e in v.ln["structural"]) \
        and (not (v.g or "").startswith("구조 오류: ") or v.ln["structural"][0]["t"] - v.t0 <= v.ln["t_stop"])


def exit_codes(v):
    """코드가 없는 작업자는 감시가 살아 있다고 센 것뿐이다."""
    codes, alive = list(v.ln["exitcodes"].values()), v.ln["owned_alive_after"]
    return all(c is None or type(c) is int for c in codes) and (codes == [None] * 4 and alive == 0 if v.stage == "never" else codes.count(None) <= alive <= 4)


def least_wait(ln, left):
    """끝내지 못한 작업자가 left 명일 때, 감시가 멈춘 뒤에 적어도 기다리는 시간 (:344–360)."""
    grace = ln["limits"]["grace"]
    return LAST_DRAIN * (ln["drain_ok"] is True) + (0.0 if not left else grace + KILL_WAIT * left if ln["global_stop"] is not None else grace * left)


def back_no_sooner(v):
    """멈춘 때에서 돌아온 때까지는 기다렸다고 적은 만큼보다 짧지 않다."""
    return v.ln["t_return"] - v.t0 - v.ln["t_stop"] >= least_wait(v.ln, v.ln["owned_alive_after"]) - SLACK


def back_in_time(v):
    """끝내지 못한 작업자가 한 명 더 있었으면 기다렸을 시간보다는 짧다."""
    return v.ln["t_return"] - v.t0 - v.ln["t_stop"] < least_wait(v.ln, v.ln["owned_alive_after"] + 1)


def broken_queue(v):
    """깨진 글은 보내다가 죽은 (또는 아직 끝나지 않은) 작업자의 것이다."""
    return v.ln["drain_ok"] is True or any(c != 0 for c in v.ln["exitcodes"].values())


def left_by_themselves(v):
    """중지 없이 끝난 wave 에서는 감시가 아무도 끝내지 않는다."""
    return v.g is not None or all(c is None or c == 0 for c in v.ln["exitcodes"].values())


def seen_so_far(v):
    """하던 작업의 평가 수는 '적어도 N' 이고 N 은 상한을 넘지 않는다."""
    for r in v.rows:
        if r["state"] == "STARTED_INTERRUPTED":
            m = re.fullmatch(r"≥ ([0-9]+) · 미확인", r["n_eval_observed"])
            if m is None or int(m[1]) > v.one["params"]["maxfev"]:
                return False
    return True


def ended_quietly(v):
    """중지 없이 끝난 wave — 네 작업자가 끝을 알렸고, 마지막 tick 이 끝난 행을 다 세었고, 행이 모두 끝난 unit 은 모두 닫혔다."""
    if v.g is not None:
        return True
    ln, full = v.ln, {u for u, rs in v.units.items() if all(r["state"] == "COMPLETED" for r in rs)}
    return bool(v.good) and v.good[-1][1] == len(v.ended) and v.good[-1] is v.ticks[-1] and set(v.one["closed_units"]) == full and set(ln["worker_end"]) == set(v.of) \
        and ln["worker_deadline"] == {} and all(spare_word(e) for e in ln["structural"]) and all(x["t"] - v.t0 <= v.good[-1][0] for x in ln["worker_end"].values())


def never_started(v):
    ln = v.ln
    return v.stage != "never" or v.rss == v.disk == v.ticks == ln["structural"] == [] and ln["workers"] == ln["worker_end"] == ln["worker_deadline"] == {} \
        and all(r["state"] == "NOT_STARTED" for r in v.rows)


def one_notice_a_round(v):
    """한 바퀴는 통지를 하나 읽거나 1 s 를 다 기다린다. 다 기다린 것처럼 보이는 바퀴도 끝나기 바로 앞에 온 것을 읽었을 수 있으므로, 위쪽은 바퀴마다 하나로 센다. 끝난 작업자를 보면 큐를 비우므로
    (:292–300) 위쪽은 첫 작업자가 마지막 말을 하기 전까지만 본다. 시작이 적히지 않은 작업도 그 통지를 잃었을 뿐 돌아왔다는 통지는 왔을 수 있어 하나씩 센다."""
    unheard = sum(r["state"] == "NOT_STARTED" for r in v.rows)
    return not v.more_rounds_than_notices(unheard) and all(b[1] - a[1] <= 1 for (a, _), (b, _) in zip([([0.0, 0], 0), *v.early()], v.early()))


def nothing_lost(v):
    """작업자가 큐에 넣은 글이 하나도 빠지지 않았을 때에만 성립하는 것 — 빠졌으면 감시는 그 작업자의 시작 · 그 작업의 끝 · 그 작업자의 마지막 말을 모르고, 기록에도 그대로 적힌다."""
    ln, silent = v.ln, 0
    if v.stage == "never":
        return True
    owner = {r["task_id"]: w for w, rs in v.of.items() for r in rs}
    heard = {*ln["worker_end"], *(owner.get(e["task_id"]) for e in ln["structural"])}
    for w, rs in v.of.items():
        states, end, late = [r["state"] for r in rs], ln["worker_end"].get(w), ln["worker_deadline"].get(w)
        n, cut = states.count("COMPLETED"), "STARTED_INTERRUPTED" in states
        if states != ["COMPLETED"] * n + ["STARTED_INTERRUPTED"] * cut + ["NOT_STARTED"] * (len(states) - n - cut) or w not in ln["workers"] and (n or cut or end or late):
            return False
        if late and [r["task_id"] for r in rs[n:n + 1]] != [late["next_task"]] or end and (cut or not late and n < len(rs) and not (v.g is not None and end["t"] - v.t0 >= ln["t_stop"])):
            return False
        silent += ln["exitcodes"].get(w) == 0 and w not in heard
    if ln["owned_alive_after"] == 0 and ln["drain_ok"] is True and silent > sum(e["task_id"] is None and e.get("origin") == "worker" for e in ln["structural"]):
        return False
    return (v.g is not None or len(v.ended) == len(v.rows)) and not v.more_rounds_than_notices(0) and not any(3 * t[2] + 2 * (t[3] + t[4]) + (t[1] > 0) > n for t, n in v.early())


def counted_in_time(v):
    """읽었어야 하는 완료 통지는 그 바퀴의 규칙이 이미 세었다. 통지가 쉴 새 없이 오면 하나쯤 빠진 것은 합에 묻히므로 unit 마다도 본다 — 닫힌 때와, 까닭의 글에 적힌 미완의 수다."""
    ended = [at for at, _ in v.ended if at > -INF]
    if any(t[1] < bisect.bisect_right(ended, by - WIDTH) for t, by in zip(v.good, v.read_by)):
        return False
    for u, rs in v.units.items():
        ends = sorted(r["t_end"] - v.t0 for r in rs if r["state"] == "COMPLETED" and number(r["t_end"]))
        said = v.one["unit_reasons"].get(u)
        whole = next((t[0] for t, by in zip(v.good, v.read_by) if by - WIDTH > ends[-1]), None) if len(ends) == len(rs) else None      # 모두 끝난 것을 보았어야 하는 첫 tick
        if whole is not None and not v.one["closed_at"].get(u, v.good[-1][0] if said else INF) <= whole:
            return False
        left = re.search("미완 ([0-9]+)", said or "")
        if left and int(left[1]) > len(rs) - bisect.bisect_left(ends, v.read_by[len(v.good) - 1] - WIDTH):
            return False
    return True


def always_busy(v):
    """작업자는 띄운 때부터 마지막 말까지 쉬지 않는다 — 앞의 작업이 끝나면 곧 다음 작업을 시작하거나 끝을 알린다. 둘 다 적혀 있지 않으면, 멈출 때까지 그 통지를 읽지 못한 것이다."""
    for w, rs in v.of.items() if v.stage != "never" else ():
        last, free = min((v.ln[k][w]["t"] - v.t0 for k in ("worker_deadline", "worker_end") if w in v.ln[k]), default=None), 0.0
        if w in v.ln["workers"]:
            began = v.ln["workers"][w]["t"] - v.t0
            if v.too_long(free, began):
                return False
            free = began
        for r in (r for r in rs if r["state"] != "NOT_STARTED"):
            began = r["structural_partial"]["t_start"] if "structural_partial" in r else r.get("t_start")
            if free is not None and v.too_long(free, r["t_start_rel"], SOON) or number(began) and v.too_long(r["t_start_rel"], began - v.t0, SOON):
                return False
            free = r["t_end"] - v.t0 if r["state"] == "COMPLETED" and number(r["t_end"]) else None
        late = SOON if w in v.ln["workers"] else WIDTH                 # 시작을 알린 적이 없는 작업자에게는 띄울 때의 5 s 를 준다
        if free is not None and (v.was_read(free + late) if last is None else v.too_long(free, last, SOON)):      # 쉰 시간과 통지가 갇힌 시간 (5 s) 을 따로 센다
            return False
    return True


def stops_when_told(v):
    """구조 오류의 통지를 읽은 바퀴에서, 또는 네 작업자의 마지막 말을 다 읽은 바퀴의 끝에서 멈춘다. 멈춘 때를 적은 바로 뒤에 작업자들에게 알리므로 (:343–345), 그 뒤에 작업을 마친 작업자는 다음 것을
    시작하지 않는다 (:166–167)."""
    for rs in v.of.values() if v.g is not None else ():
        after = next((i for i, r in enumerate(rs) if r["state"] == "COMPLETED" and number(r["t_end"]) and r["t_end"] - v.t0 > v.ln["t_stop"]), len(rs))
        if any(r["state"] != "NOT_STARTED" for r in rs[after + 1:]):
            return False
    gone = {w: min(v.ln[k][w]["t"] - v.t0 for k in ("worker_deadline", "worker_end") if w in v.ln[k]) for w in {*v.ln["worker_deadline"], *v.ln["worker_end"]}}
    return not any(v.was_read(e["t"] - v.t0) for e in v.ln["structural"]) and not (len(gone) == 4 and v.was_read(max(gone.values()), 2))      # 마지막 말을 다 읽은 바퀴는 표본까지 재고 끝난다


def stops_after_the_last_mark(v):
    """마지막 표본이나 tick 에서 멈춘 때까지 감시가 하는 일은 통지를 1 s 까지 기다리는 것뿐이다. 공백을 확인하고 멈췄으면 글에 적힌 그 공백의 끝부터 센다. 말없이 끝난 작업자를 보면 통지가
    0.05 s 동안 오지 않을 때까지 큐를 비운다 (:264–272 · :292–300) — 그 뒤에 멈춘 것이면 멈추기 전에 보낸 마지막 통지부터 센다."""
    last, late = v.marks[-1], re.match("(메모리|디스크) 공백 .* 마지막 유효 표본 뒤 ([0-9.]+) s", v.g or "")
    if late:
        last = max(last, max((x["t_after"] for x in (v.rss if late[1] == "메모리" else v.disk) if x["value"] is not None), default=0.0) + float(late[2]))
    if (v.g or "").startswith(("작업자 ", "구조 오류: ")):
        ln, sent = v.ln, [at for at, _ in v.ended]
        sent += [r["t_start_rel"] for r in v.rows if r["state"] != "NOT_STARTED"]
        sent += [x["t"] - v.t0 for x in (*ln["structural"], *(x for k in ("workers", "worker_end", "worker_deadline") for x in ln[k].values()))]
        last = max(last, max((at for at in sent if at <= ln["t_stop"]), default=0.0))
    return v.stage == "never" or not v.ln["t_stop"] - last > AFTER_LAST


MON, RUN = "reil_c4_monitor.py", "reil_c4a_run.py"
RELATIONS = (                                                          # (이름, 글, 근거가 되는 줄, 함수)
    ("표본의 차례", "한 바퀴마다 메모리 표본 → 규칙 → 디스크 표본의 차례이고, 시각이 거꾸로 가지 않으며 모두 멈춘 시각보다 뒤가 아니다", MON + ":281–343", lambda v: "차례" not in v.wrong),
    ("디스크 표본의 때", "디스크 표본은 첫 바퀴와, 마지막으로 잰 바퀴의 메모리 표본이 끝난 때 (`t_after`) 에서 이 바퀴의 메모리 표본이 끝난 때까지 5 s 가 지난 바퀴에만 있고 (끝자리의 여유 1 µs), 그런 바퀴에는 반드시 있다. 마지막 바퀴만 다르다 — 메모리 표본이나 규칙에서 멈췄으면 없고, 디스크 표본에서 멈췄으면 있고, 공백 확인에서 멈췄으면 규칙을 부르기 앞일 때 없다", MON + ":319–335", lambda v: "디스크" not in v.wrong),
    ("규칙을 부른 수", "규칙은 메모리 표본마다 한 번 부르고 tick 하나를 남긴다. 마지막 바퀴만 다르다 — 메모리 표본에서 멈췄으면 tick 이 없고, 규칙의 구조 사건에서 멈췄으면 있을 수도 없을 수도 있다. 공백 확인에서 멈췄으면 규칙을 부르기 앞 (tick 도 디스크 표본도 없다), 디스크 표본의 뒤 (둘 다 있다), 네 작업자가 끝난 뒤 (tick 이 있다) 의 하나다. 표본이 하나도 없는 것은 시작하지 못했거나 한 바퀴의 처음에 멈춘 wave 뿐이다", MON + ":302–341", calls),
    ("마감과 표본", "표본마다 (스스로 중지의 까닭이 된 것은 빼고) 바로 뒤에 마감을 다시 본다 — 거기서 멈추지 않은 표본은 모두 측정 마감 안에 끝났다", MON + ":290 · :311 · :330", inside_the_deadline),
    ("tick 의 셈", "규칙 안의 예외로 끝난 tick (칸이 모두 비어 있다) 을 뺀 모든 tick 에서, 완료 = 적격 + 뺀 것 + 형식 오류 · 남은 것 = 계획 − 완료 · 모두 0 이상의 정수다", RUN + ":853–871", tick_sums),
    ("비용의 투영", "중앙값과 투영은 적격 표본이 8 이상인 tick 에는 반드시 있고 나머지 tick 에는 없다 · 투영 = 지금 + (남은 것 × maxfev × 중앙값) ÷ 작업자 수 (이 차례로 계산한 실수와 정확히 같다)", RUN + ":59 · :872–876", projection),
    ("멈춘 종류의 차례", "형식 오류의 수가 0 이 아니면 형식 오류, 아니고 투영이 규칙의 마감보다 크면 (같으면 아니다) 비용이라고 적는다. 둘 다 아닌데 unit 의 까닭이 적혀 있으면 마지막 tick 은 unit 이다. 나머지 tick 에는 아무것도 적지 않는다. 까닭이 적힌 tick 과 규칙 안의 예외는 마지막 tick 에만 있다 (tick 을 남기지 못한 마지막 부름이 unit 의 까닭을 적었으면 마지막 tick 은 unit 이 아니다 — 그 실행은 9 `rule_record` 에서 보류다)", RUN + ":864–888 · " + MON + ":315–318", kinds_in_order),
    ("tick 은 줄지 않음", "시각과 완료 · 적격 · 뺀 것 · 형식 오류의 수는 뒤의 tick 에서 줄지 않는다. 끝난 행을 판정하다가 메모리가 모자라 형식 오류로 센 마지막 tick 에서만은, 앞에서 이미 센 완료를 다시 판정했을 수 있어 적격과 뺀 것의 수가 그 tick 의 형식 오류의 수까지는 줄 수 있다 (그 실행은 9 `rule_record` 에서 보류다)", MON + ":257–262 · " + RUN + ":329–333 · :784–792 · :853–863", never_shrinks),
    ("tick 과 행", "규칙이 센 적격 · 뺀 것 · 형식 오류의 수는 그때까지 끝난 행의 수를 등급마다 넘지 않는다. 적격 m 개의 위쪽 중앙값 (오름차순으로 0 부터 세어 ⌊m/2⌋ 째) 은, 그때까지 끝난 적격 행이 k 개면 그 k 개의 비용을 오름차순으로 놓은 ⌊m/2⌋ 째부터 ⌊m/2⌋ + (k − m) 째까지 가운데 하나다 (늦게 온 통지가 k − m 개다). 멀쩡한 행을 판정하다가 메모리가 모자라 형식 오류로 센 마지막 tick 에서는 형식 오류의 수만 그 행의 수를 넘을 수 있다 (그 실행은 9 `rule_record` 에서 보류다)", MON + ":200–201 · " + RUN + ":855–875", not_ahead_of_the_rows),
    ("unit 이 닫힌 때", "unit 은 모두 끝난 것을 처음 본 tick 의 시각에 닫힌다 — 닫힌 시각은 어느 tick 의 시각이고, 그 tick 의 완료 수는 그때까지 닫힌 unit 의 작업 수의 합보다 작지 않다. 그때까지 끝난 행을 다 센 tick 가운데 그 unit 의 마지막 완료 뒤의 첫 것보다 늦게 닫히지 않는다 (그 tick 이 첫 시작에서 900 s 를 넘겼고 그 unit 에 까닭이 적혔으면 닫히지 않는다). 끝난 행 가운데 k 개를 아직 세지 못한 tick 이, 닫히지 않은 unit 의 끝난 행의 시작을 차례로 놓은 (0 부터 세어) k 째에서 900 s 를 넘겼으면 그것이 마지막 tick 이고 그 unit 에 까닭이 적혀 있다. 닫힌 unit 은 시각의 차례로, 같으면 계획의 차례로 적는다. 까닭이 적힌 unit 은 닫히지 않는다. tick 을 남기지 못한 마지막 부름이 닫은 unit 의 때는 어느 tick 의 것도 아니고, 마지막 메모리 표본의 끝과 규칙의 사건 사이다 (그 실행은 9 `rule_record` 에서 보류다)", RUN + ":794–829", closing),
    ("작업자의 번호", "작업자는 0–3 의 넷이다. 종료 코드의 표에는 넷이 다 있다", MON + ":273–274", worker_names),
    ("작업자의 시작", "작업자는 자기 시작을 알린 뒤에 첫 작업을 시작한다. 알린 때는 wave 의 시작과 돌아온 때 사이다", MON + ":165–173", worker_began),
    ("한 번에 한 작업", "한 작업자는 자기 작업을 번호 차례로 하나씩 한다 — 앞의 것이 끝난 (끝이 적혀 있지 않으면 시작한) 뒤에 다음 것을 시작한다. 시작하기 바로 앞마다 측정 마감을 보므로, 마감 때나 그 뒤에 끝난 것의 뒤에는 시작한 것이 없다. 시작과 끝은 모두 wave 의 시작과 돌아온 때 사이다", MON + ":166–186", one_at_a_time),
    ("끝을 알린 작업자", "작업자는 자기 작업이 모두 끝난 (끝이 적혀 있지 않으면 시작한) 뒤에 끝을 알린다. 알린 때는 wave 가 돌아온 때를 넘지 않는다", MON + ":166–187", told_the_end),
    ("마감을 본 작업자", "마감을 본 작업자는 거기 적힌 다음 작업부터 하나도 시작하지 않았다. 마감을 본 시각은 마감보다 앞이 아니고 그 작업자가 시작한 작업이 모두 끝난 (끝이 적혀 있지 않으면 시작한) 뒤이며, 그 작업자가 끝을 알린 때와 wave 가 돌아온 때를 넘지도 않는다", MON + ":169–171 · :187", saw_the_deadline),
    ("마지막 말은 하나", "작업의 구조 오류로 끝난 작업자는 끝도 마감도 알리지 않고, 그런 사건은 한 작업자에 많아야 하나다. 작업자의 구조 사건 (번호가 없는 것까지) 과 끝을 알린 작업자를 더해 넷을 넘지 않는다 (작업자의 번호 없는 메모리 부족 사건만은 마지막 말 뒤에 하나 더 올 수 있어, 그것을 빼면 넷 안이면 된다. 번호 없는 사건은 모두 넷까지다. 넷을 넘긴 줄은 7 `entry_task` 에서 보류다). 규칙이 던진 예외는 감시가 적는 것이라 세지 않는다. 사건의 시각은 wave 의 시작과 돌아온 때 사이이고, 구조 오류로 멈췄으면 첫 사건은 멈춘 때보다 뒤가 아니다", MON + ":182–190 · :224–234", one_last_word),
    ("종료 코드", "종료 코드는 정수이거나 없다. 없는 작업자의 수는 살아 있던 작업자의 수를 넘지 않는다. 시작하지 못한 wave 에서는 넷 다 없고 살아 있는 작업자도 없다", MON + ":353–367", exit_codes),
    ("하던 작업의 평가 수", "하던 작업의 평가 수는 '≥ N · 미확인' 이고 N 은 maxfev 를 넘지 않는다", MON + ":204 · cobyqa/main.py:1426–1427", seen_so_far),
    ("중지 없이 끝난 wave", "네 작업자가 모두 끝을 알렸고 (마감을 본 작업자가 없고, 구조 사건은 마지막 말 뒤에 하나 더 온 작업자의 번호 없는 메모리 부족 사건뿐이다 — 그런 줄은 7 `entry_task` 에서 보류다) 그 알림은 모두 마지막 tick 까지 왔다. 마지막 tick 은 끝난 행을 다 세었고, 행이 모두 끝난 unit 은 모두 닫혔다 (나머지는 닫히지 않았다)", MON + ":336–342", ended_quietly),
    ("시작하지 못한 wave", "표본 · tick · 사건 · 작업자의 기록이 하나도 없고 행은 모두 시작 안 함이다", MON + ":275–281", never_started),
    ("바퀴와 통지", "한 바퀴는 통지를 하나 읽거나 1 s 를 다 기다린다. 그래서 앞 바퀴의 마지막 시각에서 이 바퀴의 메모리 표본을 시작한 때까지 (기다린 길이) 가 1.0 s 가 안 되는 바퀴의 수는 그때까지 보낼 수 있던 통지의 수를 넘지 않는다. 그 수는 이렇게 센다 — 작업자마다 적힌 시작 · 마감 · 끝과 구조 사건을 하나씩, 시작한 작업마다 시작 · 최적화가 돌아옴 (최적화 오류로 끝난 행에는 없다) · 완료를 하나씩. 돌아온 때는 기록에 없으므로 그 작업의 시작에 넣는다. 하던 작업은 시작과 돌아옴의 둘로 세고, 시작이 적히지 않은 작업도 (때를 가리지 않고) 하나씩 센다. 첫 작업자가 마지막 말을 하기 전까지는 규칙이 센 완료가 한 바퀴에 많아야 하나씩 는다", MON + ":162–190 · :281–300 · reil_c4_h.py:873", one_notice_a_round),
    ("돌아오기까지 걸린 시간", "감시는 멈춘 뒤에 작업자들이 끝나기를 기다리고 큐를 비운다. 큐를 끝까지 비웠으면 적어도 0.1 s 동안 아무것도 오지 않은 것이다. 끝내지 못한 작업자가 k 명이면, 멈춘 wave 에서는 넷에게 함께 준 20 s 와 한 명마다 5 s 를, 중지 없이 끝난 wave 에서는 한 명마다 20 s 를 더 기다렸다. 멈춘 때에서 돌아온 때까지는 그 합보다 짧지 않다 (여유 1 µs)", MON + ":264–272 · :344–364", back_no_sooner),
    ("깨진 큐", "큐를 끝까지 비우지 못한 것 (`drain_ok` 가 거짓) 은 통지를 보내다가 죽은 작업자의 깨진 글 때문이다 — 스스로 끝나는 작업자는 큐에 넣은 것을 다 보낸 뒤에 끝난다. 그런 wave 에는 종료 코드가 0 이 아니거나 없는 작업자가 있다", MON + ":264–272 · :360 · :367", broken_queue),
    # 바로 위의 하나와 아래 일곱은 어긋나면 보류다 (`HELD`) — 24 – 29 에는 우리가 고른 것이 들어 있고, 마지막 하나는 통지가 빠지지 않아야 성립한다
    ("완료 통지가 늦은 정도", "통지는 들어온 차례로 읽으므로, 읽은 수에서 '여기까지 보낸 것은 다 읽었다' 고 말할 수 있는 때가 바퀴마다 정해진다 (기다린 길이가 1.0 s 이상 1.2 s 미만이면 다 기다린 바퀴로 보고, 기다리기 시작한 때가 그때다. 다 기다린 바퀴가 아니어도 그때까지 하나씩 읽은 수가 어느 때까지 보낼 수 있던 통지의 수 (21 의 셈에서 시작이 적히지 않은 작업은 뺀 것) 이상이면 그때다 — 관을 채울 만큼 (열여섯) 밀려 있었으면, 이 수로 말하는 것은 그 뒤로 5 s 가 지나야 센다). 규칙은 그때보다 5 s 앞까지 끝난 행을 모두 세었다. unit 마다도 그렇다 — 모두 끝났으면 닫혔거나 900 s 의 까닭이 적혔고, 그 까닭의 '미완' 은 그때까지 끝난 행을 뺀 수를 넘지 않는다", MON + ":281–285 · :314–316 · " + RUN + ":794–825", counted_in_time),
    ("쉬지 않는 작업자", "작업자는 띄운 때에서 5 s 안에 시작을 알리고, 그 뒤로는 마지막 말까지 1 s 넘게 쉬지 않는다 — 시작을 알린 때에서 첫 작업까지, 한 작업의 끝에서 다음 작업의 시작이나 마지막 말까지, 작업의 시작을 알린 때에서 행에 적힌 시작까지가 그렇다 (그렇게 쉰 사이마다, 그 안에서 감시도 아무것도 적지 않은 가장 긴 사이는 뺀다). 앞의 작업이 끝났는데 다음 작업의 시작도 마지막 말도 적혀 있지 않으면, 그 통지를 읽기 전에 멈춘 것이다 — 24 의 '다 읽었다' 고 말할 수 있는 때가 그 끝에서 6 s (쉰 1 s 와 통지가 갇힌 5 s) 를 넘지 않는다. 시작을 알린 적이 없는 작업자는 wave 의 시작에서 (끝난 작업이 있으면 그 마지막 끝에서) 10 s (띄운 5 s 와 갇힌 5 s) 다", MON + ":162–190 · :281–285", always_busy),
    ("멈출 일이 난 뒤", "구조 오류를 읽은 바퀴와, 네 작업자의 마지막 말을 다 읽은 바퀴에서 멈춘다 — 24 의 '다 읽었다' 고 말할 수 있는 때가 그 오류나 마지막 말에서 5 s 를 넘지 않는다 (마지막 말을 읽은 바퀴는 표본까지 재므로 그 앞 바퀴의 때로 본다). 작업자도 멈춘다 — 멈춘 때보다 뒤에 작업을 마친 작업자는 다음 작업을 시작하지 않는다 (멈춘 때를 적은 바로 뒤에 알리므로 그 짧은 사이에 하나를 시작할 수는 있고, 그런 실행은 보류가 된다)", MON + ":166–167 · :281–289 · :336–345", stops_when_told),
    ("마지막 표본 뒤", "시작하지 못한 wave 를 빼고, 마지막 표본이나 tick 에서 (공백을 확인하고 멈췄으면 그 공백의 끝에서) 7 s 안에 멈춘다 — 감시가 멎을 수 있는 5 s 에 기다림 1 s 두 번을 더한 것이다. 말없이 끝난 작업자를 보면 큐가 빌 때까지 통지를 읽으므로, 비정상 종료나 구조 오류로 멈췄으면 멈추기 전에 보낸 마지막 통지에서 7 s 안이어도 된다", MON + ":264–301 · :343", stops_after_the_last_mark),
    ("돌아온 때의 위쪽 끝", "멈춘 때에서 돌아온 때까지는, 끝내지 못한 작업자가 적힌 것보다 한 명 더 있었으면 기다렸을 시간 (22 의 식) 보다 짧다 — 남은 작업자가 없으면 멈춘 wave 에서 25.1 s, 중지 없이 끝난 wave 에서 20.1 s 다 (2026-12-08 에는 가장 긴 것이 0.134 s 였다)", MON + ":344–364", back_in_time),
    ("스스로 끝난 작업자의 코드", "중지 없이 끝난 wave 에서는 감시가 작업자를 끝내지 않으므로 종료 코드가 0 이거나 없다 — 마지막 말을 한 작업자를 밖에서 죽이지 않았고 끝나는 길에 넘어지지도 않았다고 본다", MON + ":182–190 · :357–367", left_by_themselves),
    ("빠진 통지", "작업자가 큐에 넣은 글은 하나도 빠지지 않는다. 그래서 시작한 작업이 있거나 끝이나 마감을 알린 작업자는 자기 시작도 알렸다. 한 작업자의 행은 끝난 것 · 하던 것 (많아야 하나) · 시작 안 한 것의 차례다. 끝을 알린 작업자에게는 하던 작업이 없고, 마감을 보지 않았는데 시작 안 한 작업이 남았으면 그 알림은 멈춘 뒤의 것이다. 마감을 본 작업자의 다음 작업은 끝나지 않은 첫 작업이다. 살아 남은 작업자가 없고 큐를 끝까지 비웠으면 코드가 0 인 작업자의 마지막 말 (끝 알림이나 구조 오류) 이 기록에 있다 (번호 없는 작업자 사건은 누구의 것인지 적히지 않으므로 그 수만큼은 봐준다). 중지 없이 끝난 wave 의 행은 모두 끝났다. 첫 작업자가 마지막 말을 하기 전의 tick 마다, 규칙이 센 완료의 통지 (적격은 셋, 뺀 것과 형식 오류는 둘) 와 작업자의 시작 하나를 더한 수가 그때까지의 바퀴의 수를 넘지 않는다. 21 의 셈에서 시작이 적히지 않은 작업을 빼고도, 기다린 길이가 1.0 s 가 안 되는 바퀴의 수가 그것을 넘지 않는다", MON + ":162–190 · :257–285 · :336–342 · reil_c4_h.py:873", nothing_lost),
)


def broken_relations(ln, one, rows):
    """→ 이 wave 의 기록이 어긴 관계의 이름."""
    v = View(ln, one, rows)
    return [name for name, _, _, holds in RELATIONS if not holds(v)]
