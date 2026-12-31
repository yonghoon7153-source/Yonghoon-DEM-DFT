"""2b 구현 요청서 v6 의 계산 근거 6 — 옮겨 적은 감시 루프와 비용 규칙 (loop_v6.py) 이 실제 실행과 맞는가. 구현이 아니다.

견주는 것은 커밋된 2026-12-08 실행의 기록이다 (evidence/reil_c4a_20261208/run 의 STORE_A · RULE_A · SUPERVISOR_A). 실행기를 부르지 않는다.
  1. 그 기록은 열두 wave 모두에서 `RELATIONS` 의 관계를 지키는가
  2. 그 기록의 완료 행을 옮긴 규칙에 넣으면 비용 규칙의 tick 과 규칙 기록 전체가 글자까지 같은가. 거의 같은 때에 끝난 행이 어느 차례로 도착했는지는 기록에 없다 — 작업자마다의 차례를
     지키면서 tick 에 적힌 셈 · 중앙값 · unit 이 닫힌 때와 모두 맞는 차례를 찾아 넣는다 (맞지 않으면 되돌아가 다른 차례를 고른다)
  3. 정상 기록 (judge_model_v6.py) 마다 감시 고리가 규칙을 부른 때와 그때까지 들어온 사건을 남겨 둔다 (`HEARD`). 그것만으로 새 규칙을 다시 부르면 그 기록의 규칙 기록과 같은가 —
     구현한 뒤 요청서 §6-1 의 `test_t05_synthetic_records_match_the_runner` 가 이것을 실행기의 `StopRule_A` 에 넣는다
  4. 첫 표본의 때 — 감시가 적는 산술 그대로 (reil_c4_monitor.py:57–75) 만든 첫 표본을, 새 판정기의 `stop_shown` 이 모두 받는가 (요청서 v4 의 식은 끝자리 오차 때문에 일부를 거부했다)
  5. 우리가 고른 수 (감시 고리의 5 s 와 1.2 s · launcher 의 60 s 와 64 MiB) 에 견준 그 실행의 실제 값 — 정상 실행에서 얼마나 떨어져 있는가
  6. 산출의 크기 — 잰 크기들 사이의 늘어남이 그사이에 쓴 파일의 길이와 바이트까지 같은가 · 돌아온 행마다 stderr 파일이 같은 바이트씩 늘었는가. 돌아온 행 하나를 숨기거나 지어내면 크기가 그것을 말하는가 (끝까지 돈 실행에서 · 멈춘 실행처럼 끝의 수를 쓰지 못할 때)
  7. 돌아온 행의 수와 점 · 처음 아홉 점과 돌려준 점 · 여러 행이 함께 적은 같은 사실 (6 `row_type` · `row_result` · 7 `twin_rows`) — 그 실행의 행에서 어긋난 것이 있는가
  8. 못 막는 것 — 반경 1.0 의 결과를 반경 0.1 의 기록에 얼마나 섞으면 받는가 (7 `twin_rows` 는 점이 겹친 행만 세고, 여덟이면 보류다). unit 하나의 결과를
     통째로 다른 자료 행의 unit 의 것으로 적으면 · 처음 아홉 점이 모두 간격 제약을 어기는 시작점의 행을 예산으로 끝났다고 적으면 · 평가 수나 반복 수를 소스가 정하는 끝까지 줄이거나 늘려 적으면 받는가

usage (저장소 뿌리에서): python3 -I -B …/replay_v6.py"""
import bisect
import importlib.util
import json
import marshal
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("loop_v6", HERE / "loop_v6.py")
LOOP = sys.modules["loop_v6"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(LOOP)
RUN = HERE.parents[1] / "evidence" / "reil_c4a_20261208" / "run"
MOST = 200000                                                          # 되돌아가는 수의 상한
INF = LOOP.INF


class Arrivals:
    """완료 행이 도착한 차례 — 작업자마다 끝난 차례는 정해져 있고, 어느 작업자의 것이 먼저인지만 고른다."""

    def __init__(self, line, one, rows):
        self.t0, self.ticks, self.order, self.costs, self.skipped = line["t0"], one["ticks"], [], [], 0
        self.queue = {w: sorted((r for r in rows if r["worker"] == w), key=lambda r: r["task_id"]) for w in range(4)}
        self.at, self.left, self.closing = dict.fromkeys(self.queue, 0), {}, {}
        for r in rows:
            self.left[r["unit"]] = self.left.get(r["unit"], 0) + 1
        for u, t in one["closed_at"].items():
            self.closing.setdefault(t, set()).add(u)
        seen, self.steps = 0, []                                       # (tick 의 번호, 그 tick 에 새로 들어온 행의 수)
        for k, t in enumerate(self.ticks):
            if t[1] > seen:
                self.steps.append((k, t[1] - seen))
                seen = t[1]

    def ready(self, k):
        """k 번째 tick 까지 끝난 행을 들고 있는 작업자 — 먼저 끝난 차례."""
        heads = [(q[self.at[w]]["t_end"], w) for w, q in self.queue.items() if self.at[w] < len(q)]
        return [w for t, w in sorted(heads) if t - self.t0 <= self.ticks[k][0]]

    def take(self, w):
        r = self.queue[w][self.at[w]]
        self.at[w] += 1
        self.order.append(r)
        self.left[r["unit"]] -= 1
        if r["termination"] == "solver_error":
            self.skipped += 1
        else:
            bisect.insort(self.costs, r["wall"] / r["n_eval"])

    def give_back(self, w):
        self.at[w] -= 1
        r = self.order.pop()
        self.left[r["unit"]] += 1
        if r["termination"] == "solver_error":
            self.skipped -= 1
        else:
            self.costs.pop(bisect.bisect_left(self.costs, r["wall"] / r["n_eval"]))

    def fits(self, k, before):
        """그 tick 의 적격 · 뺀 수 · 중앙값과 그때 닫힌 unit 이 모두 맞는가."""
        t, c = self.ticks[k], self.costs[len(self.costs) // 2] if len(self.costs) >= 8 else None
        return (t[2], t[3], t[5]) == (len(self.costs), self.skipped, c) and self.closing.get(t[0], set()) == {u for u, n in self.left.items() if n == 0 < before[u]}

    def find(self):
        """→ 되돌아간 수 (찾지 못하면 None)."""
        frames, back, i = [], 0, 0                                     # (고를 것, 다음 차례, 그 앞의 남은 수, 넣은 작업자들)
        while i < len(self.steps):
            k, n = self.steps[i]
            if len(frames) == i:
                frames.append([self.ready(k) if n == 1 else [None], 0, dict(self.left), None])
            here, found = frames[i], False
            while here[1] < len(here[0]) and not found:
                w, took = here[0][here[1]], []
                here[1] += 1
                for _ in range(n):                                     # 한 tick 에 여럿이 들어온 곳은 끝난 차례대로 넣는다
                    some = [w] if w is not None else self.ready(k)
                    if some:
                        self.take(some[0])
                        took.append(some[0])
                if len(took) == n and self.fits(k, here[2]):
                    here[3], found = took, True
                else:
                    for x in reversed(took):
                        self.give_back(x)
            if found:
                i += 1
                continue
            frames.pop()
            i, back = i - 1, back + 1
            if i < 0 or back > MOST:
                return None
            for x in reversed(frames[i][3]):
                self.give_back(x)
        return back


def replayed(line, one, rows, order):
    """옮긴 규칙에 시작과 완료를 그 차례로 넣고 tick 마다 부른다 → 규칙 기록."""
    rule = LOOP.Rule(line["wave"], {r["task_id"]: r["unit"] for r in rows}, one["params"]["maxfev"], line["remaining"])
    starts, a, j = sorted(rows, key=lambda r: r["t_start_rel"]), 0, 0
    for t in one["ticks"]:
        while j < len(starts) and starts[j]["t_start_rel"] <= t[0]:
            rule.begin(starts[j]["task_id"], starts[j]["t_start_rel"])
            j += 1
        while a < t[1]:
            rule.finish(order[a]["task_id"], order[a])
            a += 1
        rule(t[0])
    return rule.record(one["params"])


def model():
    spec = importlib.util.spec_from_file_location("judge_model_v6", HERE / "judge_model_v6.py")
    J = sys.modules["judge_model_v6"] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(J)
    return J


def normals(J):
    """정상 기록마다 — 부른 wave 의 수와 규칙을 부른 수."""
    waves = calls = 0
    for name, make in J.NORMAL.items():
        rec = make()
        lines = [ln for ln in rec["SUPERVISOR_A"] if ln["supervise_called"]]
        assert len(lines) == len(J.HEARD) == len(rec["RULE_A"]["rules"]), name
        for line, one, heard in zip(lines, rec["RULE_A"]["rules"], J.HEARD):
            rows = sorted((r for u in line["units"] for r in rec["STORE_A"]["phase_a"][u]), key=lambda r: r["task_id"])
            again = LOOP.called_again(heard, line, one, rows)
            for told, mine in ((one, again), (one["unit_reasons"], again["unit_reasons"])):      # 메모리가 모자라 수 대신 형의 이름이 적힌 글 — 나머지가 같으면 적힌 대로 둔다
                mine.update({k: v for k, v in told.items() if LOOP.TYPED in str(v) and type(v) is str and LOOP.tells(v, mine.get(k))})
            assert J.canon(again) == J.canon(one), (name, line["wave"])
            waves, calls = waves + 1, calls + len(heard["calls"])
    print(f"정상 기록 {len(J.NORMAL)} — 부른 wave {waves} · 규칙을 부른 수 {calls:,} · 남겨 둔 부름만으로 다시 부른 규칙 기록이 모두 같음")


def first_samples(J):
    """감시를 시작한 때와 첫 표본에 걸린 시간의 0.1 s 격자. 걸린 시간이 한도를 넘으면 감시는 '첫 표본 지연' 으로 멈춘다."""
    line = next(ln for ln in J.NORMAL["complete"]()["SUPERVISOR_A"] if ln["supervise_called"])
    top = line["limits"]["rss_gap"]

    def shown(*spans):
        rows, start, valid, stop = [], spans[0][0], None, None
        for a, b in spans:
            gap = b - (start if valid is None else valid)
            rows.append({"t_before": a, "t_after": b, "latency": b - a, "value": 1, "error": None, "gap_since_valid": gap})
            if gap > top:
                stop = f"메모리 {'첫 표본 지연' if valid is None else '늦은 성공 표본'} — 마지막 유효 표본 뒤 {gap:.2f} s > {top} s"
                break
            valid = b
        return J.stop_shown({**line, "t_stop": 60.0, "global_stop": stop, "samples": {"rss": rows, "disk": []}})
    grid = [(i / 10, (i + j) / 10) for i in range(21) for j in range(1, 51)]
    got, old = sum(shown(p) for p in grid), sum(b - (b - a) > a for a, b in grid)
    zero = shown((0.0, 0.0), (1.0, 1.1))
    print(f"첫 표본의 0.1 s 격자 (시작 0.0–2.0 · 걸린 시간 0.1–5.0) {len(grid):,} 쌍 — 받음 {got:,} · 요청서 v4 의 식이 거부했을 것 {old} · 첫 표본이 0.0 초에 끝난 줄도 받음 {zero}")
    assert got == len(grid) and zero is True


def widths(J, store, rules, lines):
    """우리가 고른 수가 든 확인마다, 그 확인이 재는 것의 그 실행에서의 값."""
    born, idle, first, last, old, turn, waits, rounds, lag, since, most = [], [], [], [], [], [], [], [], [], [], []
    for line, one in zip(lines, rules["rules"]):
        t0, rows = line["t0"], sorted((r for u in line["units"] for r in store["phase_a"][u]), key=lambda r: r["task_id"])
        for w in range(4):
            mine = [r for r in rows if r["worker"] == w]
            born.append(line["workers"][str(w)]["t"] - t0)
            first.append(mine[0]["t_start_rel"] - born[-1])
            idle += [b["t_start_rel"] - (a["t_end"] - t0) for a, b in zip(mine, mine[1:])]
            last.append(line["worker_end"][str(w)]["t"] - mine[-1]["t_end"])
        ends = sorted(r["t_end"] - t0 for r in rows)
        old += [t[0] - ends[t[1]] for t in one["ticks"] if t[1] < bisect.bisect_right(ends, t[0])]
        begun = [x["t_before"] for x in line["samples"]["rss"]]
        turn += [b - a for a, b in zip(begun, begun[1:])]
        v = LOOP.View(line, one, rows)
        waits += [w for w in v.waited if w >= 1.0]
        rounds.append((len(v.waited), sum(w < 1.0 for w in v.waited), len(v.most)))
        lag.append(sorted(x["t_before"] - t for x, t in zip(v.rss, v.read_by)))
        since.append(line["t_stop"] - v.rss[-1]["t_after"])
        most.append(max(b[1] - a[1] for a, b in zip([[0, 0], *one["ticks"]], one["ticks"])))
    meta, end = J.REAL["META"], J.REAL["RUN_A"]["record"]["final_snapshot"]
    more, spent = meta["child"]["wait_s"] - (end - J.REAL["HEADER"]["t_a0"]), meta["child_wait_s"] - meta["child"]["timeout_s"]
    share = max(x["value"] for line in lines for x in line["samples"]["rss"]) / (5 * 1024 * meta["child_maxrss_kib"])
    gaps, wrote, began = [b["t0"] - a["t_return"] for a, b in zip(lines, lines[1:])], end - lines[-1]["t_return"], J.REAL["END_RECORD"]["deadlines"]["t_rec0"] - lines[-1]["t_return"]
    print(f"폭 {LOOP.WIDTH} s 에 견준 2026-12-08 의 실제 (최대) — wave 의 시작에서 작업자가 시작을 알리기까지 {max(born):.3f} s · 작업 사이에 쉰 시간 {max(idle):.3f} s ({len(idle):,} 곳) · 시작을 알리고 첫 작업까지 {max(first):.3f} s · 마지막 작업에서 끝을 알리기까지 {max(last):.4f} s · "
          f"그때까지 끝났는데 세지 않은 행의 나이 {max(old):.3f} s · 한 바퀴 {max(turn):.3f} s")
    print(f"통지를 1 s 다 기다린 바퀴 {len(waits)} / {sum(n for n, _, _ in rounds):,} — {min(waits):.4f} – {max(waits):.4f} s (빈 큐로 세는 것은 1.0 이상 {LOOP.LONGEST_WAIT} s 미만) · "
          f"나머지 바퀴와 통지의 수 {' · '.join(f'{b:,}/{c:,}' for _, b, c in rounds)} · 한 tick 에 새로 센 완료는 많아야 {max(most)}")
    print(f"'다 읽었다' 고 말할 수 있는 때가 늦은 정도 — 1 번 wave 가운뎃값 {lag[0][len(lag[0]) // 2]:.2f} s · 최대 {lag[0][-1]:.1f} s · 나머지 wave 의 최대 {max(x[-1] for x in lag[1:]):.2f} s · "
          f"마지막 표본에서 멈출 때까지 길어야 {max(since):.2f} s (봐주는 것 {LOOP.AFTER_LAST} s)")
    back = [line["t_return"] - line["t0"] - line["t_stop"] for line in lines]
    print(f"멈춘 때에서 돌아온 때까지 {min(back):.4f} – {max(back):.4f} s ({len(back)} wave 모두 중지 없이 끝났고 남은 작업자가 없다 — 위쪽 끝은 {LOOP.GRACE + LOOP.LAST_DRAIN} s)")
    assert all(line["global_stop"] is None and line["owned_alive_after"] == 0 and line["drain_ok"] for line in lines) and LOOP.LAST_DRAIN <= min(back) and max(back) < LOOP.GRACE / 5
    print(f"launcher 의 폭 {J.LEFT_OVER_S:.0f} s 와 {J.LEFT_OVER_B >> 20} MiB — 실행기가 산 시간보다 더 기다린 것 {more:.3f} s · 마지막 wave 가 돌아온 때에서 마지막 쓰기까지 {wrote:.2f} s (기록을 시작하기까지 {began:.4f} s) · 기록을 시작한 때에서 launcher 가 본 끝까지 {wrote - began + more:.2f} s · 메모리 표본의 최대 ÷ (가장 컸던 프로세스 × 5) = {share:.2f} · 사전 대조까지 쓴 시간 {spent:.3f} s (한도는 300 s) · "
          f"폭을 두지 않은 wave 사이의 틈 {max(gaps):.2f} s")
    each = sorted(r["wall"] / r["n_eval"] for rs in store["phase_a"].values() for r in rs)
    print(f"평가 하나에 걸린 시간 (행마다 걸린 시간 ÷ 평가 수) {each[0]:.4f} – {each[-1]:.4f} s · 가운데 {each[len(each) // 2]:.4f} s · "
          f"마감을 재기 시작한 때에서 첫 wave 까지 {lines[0]['t0'] - J.REAL['END_RECORD']['deadlines']['t_run0']:.2f} s")
    where, dl = {u: line["t0"] for line in lines for u in line["units"]}, J.REAL["END_RECORD"]["deadlines"]
    longest = max(max(r["t_end"] for r in rs) - where[u] - min(r["t_start_rel"] for r in rs) for u, rs in store["phase_a"].items())
    busy, ready = max(r["cpu"] - r["wall"] for rs in store["phase_a"].values() for r in rs), dl["t_run0"] - dl["t_a0"] - J.REAL["HEADER"]["prepare_elapsed_s"]
    print(f"나머지 폭 셋 — 가장 긴 unit {longest:.1f} s (보류는 {J.LIMIT_S - J.NEAR_S:.0f} s 를 넘고부터) · 행의 프로세서 시간에서 걸린 시간을 뺀 것의 최대 {busy:.4f} s (봐주는 것 1 s) · HEADER 의 재료를 만든 때에서 실행을 시작한 때까지 {ready:.4f} s (봐주는 것 1 s)")
    print(f"정리 마감은 launcher 가 잰 끝으로 견준다 (폭 없음) — 마지막 wave 가 돌아온 때에서 그 끝까지 {wrote + more:.2f} s, 그 끝에서 마감까지 {dl['D_clean'] - dl['t_a0'] - meta['child']['wait_s']:.0f} s 가 남았다")
    assert longest < (J.LIMIT_S - J.NEAR_S) / 5 and busy < 1 / 5 and 0 <= ready < 1 / 5
    assert max(*born, *idle, *first, *last, *old) < LOOP.WIDTH / 5 and 0 < more < J.LEFT_OVER_S / 5 and 0 < began < wrote < J.LEFT_OVER_S / 5 and share < 1 and spent < 300 / 5
    assert max(waits) < LOOP.LONGEST_WAIT and max(since) < LOOP.AFTER_LAST / 5


def chain(J, lines):
    """잰 크기들 사이의 늘어남이 그사이에 쓴 파일의 길이와 바이트까지 같은가 — 커밋된 파일 그대로."""
    waves = json.loads((RUN / "OPERATION.json").read_bytes())["waves"]
    long = [len(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_bytes().splitlines(keepends=True)]
    again, end, seen = [w["resources"]["p6"]["new"] for w in waves], J.REAL["RUN_A"]["record"]["output_bytes_after"], J.REAL["META"]["check4"]["bytes"]
    apart = [ln["samples"]["disk"][0]["value"][0] - n - more for ln, n, more in zip(lines[1:], again, long)]
    files = {n: (RUN / n).stat().st_size for n in (*J.RECORDED, "END_RECORD.json")}
    print(f"크기의 사슬 — wave 뒤에 다시 잰 것에 감시 줄의 길이를 더한 것이 다음 wave 의 첫 디스크 표본과 같은 곳 {sum(v == 0 for v in apart)} / {len(apart)} · 마지막으로 다시 잰 것 {again[-1]:,} B 에 줄 하나와 파일 {len(files)} 개의 "
          f"길이를 더한 것이 끝 기록을 쓴 뒤의 {end:,} B 와 같음 {again[-1] + long[-1] + sum(files.values()) == end} · launcher 가 잰 {seen:,} B 는 거기에 실행기의 마지막 출력 줄과 launcher 의 저장소 상태 글 {J.AFTER_BYTES:,} B 를 더한 것 "
          f"{end + J.AFTER_BYTES == seen}")
    assert not any(apart) and again[-1] + long[-1] + sum(files.values()) == end and end + J.AFTER_BYTES == seen


def growths(marks):
    """잰 차례의 크기 (`LOOP.grown` 의 꼴) → 판정기가 보는 늘어남 — 이웃한 둘 사이와, 맨 앞의 것에서 하나씩."""
    return [LOOP.between(a, b) for a, b in zip(marks, marks[1:])] + [LOOP.between(marks[0], b) for b in marks[2:]]


def told_as_failed(rows, some):
    """그 번호의 행들을 최적화가 오류로 끝난 행이라고 적은 것 — 돌아온 행이 아니게 된다."""
    return [dict(r, termination="solver_error") if i in some else r for i, r in enumerate(rows)]


def sizes(J, rec, small=None):
    """산출의 크기와 돌아온 행의 수 — 그 실행의 값과, 행 하나를 숨기거나 지어냈을 때. small = 줄인 표의 온전한 기록 (거기서는 한 줄만 적는다)."""
    waves, told, whole = [], [], []
    for ln, w, o in zip(rec["SUPERVISOR_A"], rec["RULE_A"]["waves"], rec["OPERATION"]["waves"]):
        rows = [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]]
        waves.append((ln, w["stop_rule"], rows, o["resources"]["p6"]["new"]))

    def seen(k, rows):
        ln, one, _, p6 = waves[k]
        inside, all_of = LOOP.grown(LOOP.View(ln, one, rows))
        return growths([*inside, (p6, *all_of, ln["t_return"] - ln["t0"], ln["t_return"] - ln["t0"])]), all_of
    for k, (ln, _, rows, p6) in enumerate(waves):
        a, b = seen(k, rows)
        told, whole = [*told, a], [*whole, b]
    back = [sum(r["termination"] != "solver_error" for r in rows) for _, _, rows, _ in waves]
    grew = [p6 - ln["samples"]["disk"][0]["value"][0] for ln, _, _, p6 in waves]
    end, least, most = rec["END_RECORD"]["stderr_bytes_at_end"]["bytes"], J.CELLS + sum(a for a, _ in whole), J.CELLS + sum(b for _, b in whole)
    ends = [*(x for a in told for x in a), (end, least, most, LOOP.OTHER_WORDS)]
    block = end // (sum(back) + J.CELLS)
    tries = [(r["n_eval"], r["warnings_n_total"]) for _, _, rows, _ in waves for r in rows if r["n_eval"]]
    same = {w // n for n, w in tries}
    if small is None:
        print(f"산출의 크기 — 끝의 stderr {end:,} B = {block:,} × (돌아온 행 {sum(back):,} + 셀 {J.CELLS}) {end == block * (sum(back) + J.CELLS)} · wave 마다 첫 디스크 표본에서 wave 뒤에 다시 잰 것까지 = {block:,} × 그 wave 의 돌아온 행 "
              f"{sum(g == block * n for g, n in zip(grew, back))} / {len(waves)} · 평가 {sum(n for n, _ in tries):,} 번 · 평가마다의 경고 {sorted(same)}")
        print(f"   모두에 맞는 덩어리의 크기 — 끝의 수 없이 {LOOP.block_range([x for a in told for x in a], 1)} · 끝의 수까지 {LOOP.block_range(ends, 1)}")
        paths = [len(p) for p in re.findall(rb"(?m)^(/[^:\n]*):\d+: ", (RUN.parent / "07_phase_a.stderr.log").read_bytes())]
        lines, long = len(paths) // (sum(back) + J.CELLS), max(paths)
        rest = block - lines * long
        print(f"   한 덩어리의 글 — 경로로 시작하는 줄 {lines} (경로 {long} 자) 과 나머지 {rest} B. 판정기가 두는 위쪽 끝 {LOOP.BLOCK_MOST:,} B 는 경로가 {(LOOP.BLOCK_MOST - rest) // lines:,} 자일 때까지다")
        assert min(paths) == long and len(paths) == lines * (sum(back) + J.CELLS)
    words = []
    for what, d in (("숨기면", -1), ("지어내면", 1)):
        caught = {True: 0, False: 0}
        for k, (_, _, rows, _) in enumerate(waves):
            for i in range(0, len(rows), max(1, len(rows) // 16)):
                if rows[i]["termination"] == "solver_error":
                    continue
                if d < 0:                                              # 돌아온 행 하나를 오류로 끝났다고 적는다
                    here = seen(k, told_as_failed(rows, {i}))[0]
                else:                                                  # 돌아온 행이 하나 더 있었다고 적는다 (있던 행 하나를 두 번 센다)
                    here = seen(k, [*rows, rows[i]])[0]
                rest = [x for j, a in enumerate(told) if j != k for x in a]
                caught[False] += LOOP.block_range(rest + here, 1) is None
                caught[True] += LOOP.block_range([*rest, *here, (end, least + d, most + d, LOOP.OTHER_WORDS)], 1) is None
                tried = caught.setdefault("n", 0) + 1
                caught["n"] = tried
        words.append(f"{what} {caught['n']} 자리 가운데 {caught[True]}")
        if small is None:
            print(f"   돌아온 행 하나를 {what} — {caught['n']} 자리 가운데 끝의 수까지 보면 {caught[True]} · 끝의 수 없이 {caught[False]} 을 거부")
            assert caught[True] == caught["n"]
    if small is not None:
        print(f"   줄인 표의 온전한 기록 {small} (가장 큰 wave 의 행 {max(len(rows) for _, _, rows, _ in waves):,} — 전체 크기에서는 5,632) — 모두에 맞는 덩어리의 크기 {LOOP.block_range(ends, 1)} · 돌아온 행 하나를 {' · '.join(words)} 를 크기만으로 거부")
        return
    assert len(same) == 1 and all(w == n * min(same) for n, w in tries)
    assert end == block * (sum(back) + J.CELLS) == LOOP.BLOCK * (sum(back) + J.CELLS) and all(g == block * n for g, n in zip(grew, back))


def sizes_if_stopped(J):
    """그 실행의 첫 wave 를 디스크 표본 바로 뒤에서 멈춘 것으로 보면 — 돌아온 행 몇을 오류로 적어도 크기가 그대로 맞는가 (하던 작업도 마지막 점의 경고를 이미 적었을 수 있다)."""
    rec = J.rebuilt(True)
    ln, one = rec["SUPERVISOR_A"][0], rec["RULE_A"]["waves"][0]["stop_rule"]
    rows, disk, got = [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]], ln["samples"]["disk"], []
    for x in disk[3::12]:
        at = x["t_after"] + 0.01
        cut = {**ln, "samples": {k: [s for s in v if s["t_after"] <= at] for k, v in ln["samples"].items()}, "t_stop": at, "worker_end": {}, "global_stop": "메모리 표본",
               "exitcodes": dict.fromkeys(ln["exitcodes"], -15)}
        rule = {**one, "ticks": [t for t in one["ticks"] if t[0] <= at]}
        then = [r if r["t_end"] - ln["t0"] <= at else {"task_id": r["task_id"], "worker": r["worker"], **({"state": "STARTED_INTERRUPTED", "t_start_rel": r["t_start_rel"]}
                                                                                             if r["t_start_rel"] <= at else {"state": "NOT_STARTED", "t_start_rel": None})} for r in rows]
        back = [i for i, r in enumerate(then) if r["state"] == "COMPLETED" and r["termination"] != "solver_error"]

        def fits(some):
            inside, (least, most) = LOOP.grown(LOOP.View(cut, rule, told_as_failed(then, some)))
            told = growths([*inside, (x["value"][0], least, most, at, at)])
            return LOOP.block_range([*told, (LOOP.BLOCK * (J.CELLS + len(back)), J.CELLS + least, J.CELLS + most, LOOP.OTHER_WORDS)], 1) is not None
        assert fits(set())
        back.sort(key=lambda i: then[i]["t_end"])
        old = [i for i in back if then[i]["t_end"] - ln["t0"] <= at - 2 * LOOP.WIDTH]
        got.append([next((n for n in range(len(order)) if not fits(set(order[:n + 1]))), len(order)) for order in (back, old[::-1])])
    print(f"   첫 wave 를 디스크 표본 {len(got)} 곳에서 멈춘 것으로 보면 — 오류로 적어도 크기가 맞는 행: 먼저 끝난 것부터 {min(a for a, _ in got)} – {max(a for a, _ in got)} · "
          f"멈추기 {2 * LOOP.WIDTH:.0f} s 앞까지 끝난 것 가운데 늦게 끝난 것부터 {min(b for _, b in got)} – {max(b for _, b in got)} (그 뒤에 끝난 것은 보지 않음)")


def rows_and_twins(J, store):
    """그 실행의 행에서 — 돌아온 행마다의 수와 점, 그리고 여러 행이 함께 적은 같은 사실. 시작점은 그 실행의 반경 1.0 으로 다시 구한다."""
    rows = [(u, r) for u, rs in store["phase_a"].items() for r in rs]
    back = [(u, r) for u, r in rows if r["termination"] != "solver_error"]
    evals, turns, over = [r["nfev"] for _, r in back], [r["nit"] for _, r in back], [float(J.over_by(r)) for _, r in back]
    outside = sum(not all(a <= v <= b for v, a, b in zip(r["x"], *J.box_of(r["region"]))) for _, r in back)
    print(f"돌아온 행 {len(back):,} — 평가 수 {min(evals):,} – {max(evals):,} · 반복 수 {min(turns):,} – {max(turns):,} · 평가 수가 {J.POINTS} – {J.POINTS} + 2 × 반복 수의 밖 {sum(not J.POINTS <= e <= J.POINTS + 2 * t for e, t in zip(evals, turns))} · "
          f"반복 {J.ROUNDS} 미만 {sum(t < J.ROUNDS for t in turns)} · 상자 밖의 점 {outside} · 간격 제약을 어긴 만큼의 최대 {max(over):.3g} (봐주는 것 {float(J.KEPT):g} 과 실수의 끝자리 {float(J.HAIR):.2g}) · `fun` 과 `value` 가 다른 행 {sum(not J.eq(r['fun'], r['value']) for _, r in back)} · "
          f"재평가의 오류 {sum(r['reeval_error'] is not None for _, r in back)} · 상태 번호 {' · '.join(f'{k} 이 {n:,}' for k, n in sorted(Counter(r['status'] for _, r in back).items()))}")
    assert all(J.POINTS <= e <= J.POINTS + 2 * t and t >= J.ROUNDS for e, t in zip(evals, turns)) and not outside and max(over) <= J.KEPT + J.HAIR
    unmade = sum(not J.ways_to(v, a, b) for _, r in back for v, a, b in zip(r["x"], *J.box_of(r["region"])))
    unrooted = sum(not J.rooted(v) for _, r in back for v in ((r["components"] or {}).values() if r["objective"] == "rho" else (r["fun"], r["value"])))
    print(f"정정 기록의 확인 — 돌려준 좌표 {4 * len(back):,} 가운데 어느 축척한 좌표에서도 나오지 않는 것 {unmade} · J_V · J_D · J_Vs 의 값 가운데 배정도 실수의 제곱근이 아닌 것 {unrooted} · 값이 하나도 없던 행 {sum(J.never_a_value(r) for _, r in back)}")
    assert not unmade and not unrooted and not any(J.never_a_value(r) for _, r in back)
    task = {r["task_id"]: r for _, r in rows}
    seen = {}

    def need(name, where, ok, extra=None):
        seen[where] = ok
    old, J.RADIUS, boxes = J.RADIUS, 1.0, {region: J.box_of(region) for region in J.BOX_OF}
    J.twin_rows(need, {u: [dict(r, x_base=[u, r["run_id"]]) for r in rs] for u, rs in store["phase_a"].items()}, task, boxes)      # 시작점의 칸이 아직 없는 기록 — 저마다 다르다고 적으면 마지막 자리는 거짓이어야 한다
    fell, went = {}, set()                                              # 오류가 난 (자료 행, 점) → 그것을 만난 (상자, run, 몇째 평가) · 처음 아홉에서 마쳤거나 값과 함께 돌려받은 (자료 행, 점)
    for u, r in rows:
        (_, region, row), n, at = u.split("|"), r["n_eval"], [key for _, key, *_ in J.first_nine(r["x0"], *boxes[r["region"]])]
        inner = r["error"] is not None and J.called_by(r["error"])
        if inner and n <= J.POINTS:
            fell.setdefault((row, at[n - 1]), set()).add((J.BOX_OF[region], r["run_id"], n))
        went.update((row, key) for key in at[:n - inner] + ([] if r["x"] is None else [marshal.dumps(r["x"], 2)]))
    print(f"처음 아홉 평가에서 util 이 오류를 낸 (자료 행, 점) {len(fell)} — 둘 이상의 시작점이 만난 것 {sum(len({v[:2] for v in who}) > 1 for who in fell.values())} · 몇째 평가인지가 서로 다른 것 {sum(len({v[2] for v in who}) > 1 for who in fell.values())} · "
          f"같은 자료 행의 어느 행이든 그 점을 마쳤거나 값과 함께 돌려받은 것 {len(fell.keys() & went)}")
    assert len(fell) > 100 and not fell.keys() & went
    nine = [(r, J.first_nine(r["x0"], *boxes[r["region"]])) for _, r in back]
    inside = [sum(r["region"] == "A2" or not gap for *_, gap in at) for r, at in nine]
    print(f"처음 아홉 점과 돌려준 점 — 시작점이 간격 제약을 지킨 행 {sum(r['region'] == 'A2' or not at[0][-1] for r, at in nine):,} · 시작점은 어겼지만 아홉 가운데 지킨 점이 있는 행 "
          f"{sum(r['region'] != 'A2' and at[0][-1] > 0 and n > 0 for (r, at), n in zip(nine, inside)):,} · 돌려준 점이 관계를 어긴 행 {sum(not J.best_of_nine(r, boxes[r['region']]) for r, _ in nine)} · 값이 유한하지 않은 행 "
          f"{sum(not J.num(r['fun']) for r, _ in nine)} · 유한하지 않은 평가 {sum(r['n_nonfinite'] for r, _ in nine)} · 아홉 점 가운데 하나를 그대로 돌려받은 행 {sum(any(p == r['x'] for p, *_ in at) for r, at in nine)}")
    assert all(J.best_of_nine(r, boxes[r["region"]]) for r, _ in nine)
    group, points, starts, ends, froms = {}, {}, {}, {}, set()
    cache = dict(J.CACHE)
    J.CACHE.clear()
    for u, r in rows:
        kind, region, row = u.split("|")
        group.setdefault((row, J.BOX_OF[region], r["run_id"]), []).append(r)
        begin = json.dumps(J.predict(r["x0"], *J.box_of(region))["x_base"])
        starts.setdefault((u, begin), []).append(json.dumps([r[k] for k in ("x", "fun", "nfev", "nit", "n_eval", "error")]))
        if r["x"] is not None:
            if J.cornered(r):
                froms.add((u, begin))
            ends.setdefault((u, json.dumps(r["x"])), []).append(begin)
            points.setdefault((row, json.dumps(r["x"])), []).append(r)
    J.RADIUS = old
    J.CACHE.clear()
    J.CACHE.update(cache)
    early = sum(any(r["error"] is not None and r["n_eval"] <= J.POINTS for r in rs) for rs in group.values())
    print(f"여러 행이 함께 적은 같은 사실 — 자료 행 · 상자 · run 이 같은 묶음 {len(group):,} 가운데 처음 {J.POINTS} 평가 안에서 오류가 난 묶음 {early:,} · 어긋남 {0 if seen['처음 아홉 평가'] else '있음'} · 한 번도 불리지 않은 행 "
          f"{sum(r['n_eval'] == 0 for _, r in rows)} · 돌려준 점이 비트까지 같은 묶음 {sum(len(v) > 1 for v in points.values()):,} (행 {sum(len(v) for v in points.values() if len(v) > 1):,}) · 거기서 값이나 라벨이 다른 것 "
          f"{0 if seen['같은 점의 값'] else '있음'}")
    same = [v for v in starts.values() if len(v) > 1]
    strangers, corners = sum(len(v) for v in ends.values() if len(set(v)) > 1), sum(J.cornered(r) for _, r in back)
    print(f"반경 1.0 에서 시작점이 같아지는 묶음 {len(same):,} (행 {sum(map(len, same)):,}) — 결과가 다른 묶음 {sum(len(set(v)) > 1 for v in same)}. 그 시작점이 다른데 돌려준 점이 비트까지 같은 행 {strangers} · 꼭짓점에서 끝난 행 {corners} (그 실행의 시작점은 {len(froms)} 가지). "
          f"그 행들의 시작점이 저마다 달랐다고 적으면 7 `twin_rows` 의 마지막 자리 (다른 시작점의 같은 점) 에 걸리지 않는가 {seen['다른 시작점의 같은 점']}")
    lowest = {u: min((r for r in rs if r["witness"] == "valid"), key=lambda r: r["value"]) for u, rs in store["phase_a"].items() if u.startswith(("J_V|A0|", "J_D|A0|"))}
    edge = [f"{u} 의 run {r['run_id']}" for u, r in lowest.items() if J.on_the_edge(r["x"], J.box_of("A0"))]
    print(f"끝자리가 갈리는 네 좌표에 놓인 행 {sum(J.on_the_edge(r['x'], J.box_of(r['region'])) for _, r in back)} — 거기서는 두 번 적힌 값이 다르거나 재평가만 실패했으면 거부가 아니라 보류다. ρ 의 분모를 정하는 unit {len(lowest)} 가운데 가장 작은 값의 행이 거기에 놓인 것 "
          f"{len(edge)} ({' · '.join(edge)})")
    assert seen == {"처음 아홉 평가": True, "처음 아홉 점": True, "넘친 비": True, "불리지 않음": True, "같은 점의 값": True, "오류가 난 점의 값": True, "둘째 평가의 오류가 난 점의 값": True, "다른 시작점의 같은 점": False} and not any(len(set(v)) > 1 for v in same) and not strangers
    kinks = {}                                                          # ρ 는 두 몫 가운데 큰 쪽이라, 최적화가 끝나는 점은 두 몫이 같은 꺾인 자리에 모이기 쉽다
    for u, (d1, d2) in store["rho_denominators"].items():
        some = [r for r in store["phase_a"][u] if r["components"] is not None and r["value"] is not None]
        kinks[u] = [sum(abs(r["components"]["J_V"] / d1 - r["components"]["J_D"] / (d2 * f)) <= 1e-6 * r["value"] for r in some) for f in (1, 1.01)]
    found = sorted(v[0] for v in kinks.values() if v[0])
    print(f"ρ 의 두 성분에 남는 흔적 — unit {len(kinks)} 가운데 {len(found)} 에서, 두 성분을 저마다의 분모로 나눈 두 몫이 상대 1e-6 안에서 같은 행이 128 행 가운데 {found[0]} – {found[-1]} (나머지 unit 은 0). "
          f"분모 하나를 1 % 크게 적은 기록에서는 {sum(v[1] for v in kinks.values())} — 판정기는 이것을 보지 않는다")
    print(f"외삽 라벨의 수는 많아야 {max(r[k] for _, r in back for k in ('n_out_PE', 'n_out_NE') if type(r[k]) is int)} — 실험 점의 수 (위쪽 끝) 는 기록에 없다")
    assert len(found) >= 10 and found[0] >= 5 and not any(v[1] for v in kinks.values())


RESULT = ("x", "fun", "value", "status", "message", "termination", "nfev", "nit", "n_eval", "n_nonfinite", "residuals", "feasibility_class", "active", "witness", "n_out_PE", "n_out_NE")


def mixed(J, store):
    """반경 1.0 의 결과를 그대로 옮겨 적은 행이 섞인 기록 — 세는 것은 점이 겹친 행뿐이라, 서로 다른 점 하나에 한 행씩이면 몇 행이든 받는다 (판정기가 가릴 수 없는 한계 · 1저자 결정 AI1)."""
    real, back = store["phase_a"], {u: [r for r in rs if r["x"] is not None] for u, rs in store["phase_a"].items()}
    apart = {u: len({json.dumps(r["x"]) for r in rs}) for u, rs in back.items() if rs}
    left = {u: sum(J.eq(r["x"], was["x"]) and J.eq(r["fun"], was["fun"]) and r["nfev"] == was["nfev"] for r, was in zip(*(sorted(s[u], key=lambda r: r["run_id"]) for s in (J.rebuilt(True)["STORE_A"]["phase_a"], real)))
                       if was["x"] is not None) for u in apart}
    print(f"다른 반경의 결과를 섞은 기록 — 그 실행의 unit 마다 돌려준 점 가운데 서로 다른 것 {min(apart.values())} – {max(apart.values())} · 되살린 정상 기록 (한 점에 모인 행은 떼어 놓은 것) 에 반경 1.0 의 결과 그대로 남은 행 unit 마다 "
          f"{min(left.values())} – {max(left.values())} · 모두 {sum(left.values()):,}")

    def told(units, more):
        """unit 마다 점이 서로 다른 행 하나씩과, 가장 큰 무리 하나에서 more 행을 더 반경 1.0 의 결과로 적은 기록."""
        some = {}
        for u in units:
            same = {}
            for r in back[u]:
                same.setdefault(json.dumps(r["x"]), []).append(r)
            most = max((v for v in same.values() if not J.cornered(v[0])), key=len)
            some[u] = {r["run_id"]: r for r in [v[0] for v in same.values()] + most[1:1 + more]}

        def put(r):
            if r["run_id"] in some.get(r["unit"], ()):
                was = some[r["unit"]][r["run_id"]]
                r.update({k: J.clone(was[k]) for k in (*RESULT, *J.WARN)})
        rec = J.folder(tweak=put)
        return sum(map(len, some.values())), rec, J.judge(rec)
    u, four = "J_V|A0|1", ("J_V|A0|1", "J_D|A0|1", "J_V|A0|2", "J_D|A0|2")
    for more in (0, J.SAME_ENDS - 2, J.SAME_ENDS - 1):
        n, _, got = told((u,), more)
        print(f"   작은 정상 기록의 {u} 128 행 가운데 {n} 행을 그 결과로 적음 (겹친 점의 행은 많아야 {more + 1}) → {J.show(got)}")
        assert all(v[0] for v in got.values()) == (more < J.SAME_ENDS - 1)
    n, rec, got = told(four, 0)
    dens = rec["STORE_A"]["rho_denominators"]
    low = {u: min(r["value"] for r in back[u] if r["witness"] == "valid") for u in four}
    taken = sum(J.eq(low[f"{o}|A0|{row}"], v) for row in (1, 2) for o, v in zip(("J_V", "J_D"), dens[f"rho|A0|{row}"]))
    print(f"   네 unit ({' · '.join(four)}) 에 점마다 한 행씩 {n} 행 → {J.show(got)} · 그 기록의 ρ 의 분모 넷 가운데 반경 1.0 의 최솟값인 것 {taken}")


def not_seen(J, store):
    """판정기가 보지 못하는 것 셋 더 (요청서 §4-10 의 한계 1 · 3 · 4) — 어긋난 자리가 없어 모두 받는다."""
    own, four, points = J.rebuilt(True)["STORE_A"]["phase_a"], ("J_V|A0|1", "J_D|A0|1", "J_V|A0|2", "J_D|A0|2"), {}
    for u, rs in store["phase_a"].items():
        kind, region, row = u.split("|")
        for r in (r for r in rs if r["x"] is not None):
            points.setdefault((kind, region, json.dumps(r["x"])), set()).add(row)
    print(f"unit 하나의 결과를 통째로 다른 자료 행의 unit 의 것으로 — 2026-12-08 에 목적함수와 상자마다 서로 다른 점 {len(points):,} 가운데 자료 행 둘 이상이 함께 돌려받은 것 {sum(len(v) > 1 for v in points.values())}")

    def told(title, unit, tweak):
        rec = J.folder(tweak=tweak)
        got = J.judge(rec)
        a, b = (sorted(rec["STORE_A"]["phase_a"][u], key=lambda r: r["run_id"]) for u in ("J_V|A0|1", "J_V|A0|2"))
        d = rec["STORE_A"]["rho_denominators"]["rho|A0|1"]
        print(f"   {title} → {J.show(got)} · 인계 {len(rec['RUN_A']['handoff']['units'])} · rho|A0|1 의 분모 {d[0]:.6g} 와 {d[1]:.6g}" + (f" · 두 unit 에서 점과 값이 비트까지 같은 행 {sum(J.eq(x['x'], y['x']) and J.eq(x['fun'], y['fun']) for x, y in zip(a, b))}" if unit else ""))
        assert all(v[0] for v in got.values()), title
        return d

    def moved(src):
        """네 unit 에 2026-12-08 의 결과 (한 점에 모인 행은 떼어 놓은 것) 를 통째로 넣는다 — src = {unit: 그 결과를 낸 unit}."""
        some = {u: {r["run_id"]: r for r in own[src.get(u, u)]} for u in four}

        def put(r):
            was = some.get(r["unit"], {}).get(r["run_id"])
            if was is not None and was["x"] is not None:
                r.update({k: J.clone(was[k]) for k in (*RESULT, *J.WARN)})
        return put
    a, b = told("네 unit 이 저마다 제 것", True, moved({})), told("J_V|A0|1 에 J_V|A0|2 의 것", True, moved({"J_V|A0|1": "J_V|A0|2"}))
    assert not J.eq(a, b)
    rows, seen = J.rows_of(J.NORMAL["complete"]())[0], []
    for region in ("A0", "A1"):
        at = [[gap for *_, gap in J.first_nine(r["x0"], *J.box_of(region))] for r in rows if r["unit"] == J.AT(f"J_V|{region}|0")]
        seen.append(f"{region} 의 {len(at)} 가운데 옮긴 시작점이 지킨 것 {sum(not v[0] for v in at)} · 아홉이 모두 어긴 것 {sum(all(v) for v in at)}")
    print(f"봉인 시작점의 처음 아홉 점과 간격 제약 (반경 {J.RADIUS}) — {' / '.join(seen)}")
    lost, kept = (next(r["run_id"] for r in rows if r["unit"] == J.AT("J_V|A0|1") and J.never_inside(r) == v) for v in (True, False))
    low = lambda r: r.update(value=0.5, fun=0.5)                       # noqa: E731
    a, b = (told(f"아홉이 모두 어긴 run {lost} 이 {title}", False, J.one_row(f, "J_V|A0|1", lost)) for title, f in (("가장 작은 값을 냄", low), ("예산으로 끝나 제약을 어긴 점을 돌려받음", J.over_the_gap)))
    assert not J.eq(a, b)
    print(f"   아홉 가운데 지킨 점이 있는 run {kept} 을 그렇게 적으면 → {J.show(J.judge(J.folder(tweak=J.one_row(J.over_the_gap, 'J_V|A0|1', kept))))}")
    base = {r["run_id"]: [gap for *_, gap in J.first_nine(r["x0"], *J.box_of("A0"))] for r in rows if r["unit"] == J.AT("J_V|A0|1")}
    inside = next(n for n, v in base.items() if n and not v[0])
    for run, f, alone, title in ((next(n for n, v in base.items() if v[0] and not all(v)), lambda r: (J.over_the_gap(r), r.update(n_nonfinite=J.POINTS)), "받음", "시작점만 어긴 run {} 을 그렇게 적고 유한하지 않은 값이 아홉이었다고 적으면"),
                                 (inside, J.no_value, "받음", "지킨 시작점의 run {} 에서 그 점은 NaN 이었고 값은 다른 점에만 있었다고 적으면"),
                                 (inside, J.never(), "보류", "지킨 시작점의 run {} 을 첫 평가부터 끝까지 NaN 이었다고 적으면")):
        whole, short = J.judge(J.folder(tweak=J.one_row(f, "J_V|A0|1", run))), J.judge(J.halt(tweak=J.one_row(f, "J_V|A0|2", run)))
        print(f"   {title.format(run)} — 같은 아홉을 평가한 ρ 의 행이 있을 때 → {J.show(whole)} / 그 ρ 가 돌지 않은 실행에서 → {J.show(short)}")
        assert whole["start_match"][5] == "거부" and short["options_binding"][0] and (short["start_match"][0] if alone == "받음" else short["start_match"][5] == alone and [h[2] for h in short["start_match"][6]] == ["값이 없던 행"])
    for n, turns in ((J.POINTS + 1, J.ROUNDS), (J.POINTS + 1, 4000)):              # 아홉 번뿐이었다고 적으면 돌려준 점이 그 아홉 가운데 하나여야 한다
        told(f"평가 {n} 번 · 반복 {turns:,} 번으로 수렴했다고 적은 행", False, J.one_row(lambda r: r.update(J.heard(n), n_eval=n, nfev=n, nit=turns), "J_V|A0|1", kept))


def main():
    store, rules = (json.loads((RUN / n).read_bytes()) for n in ("STORE_A.json", "RULE_A.json"))
    lines = [json.loads(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    print(f"관계 {len(LOOP.RELATIONS)} · 2026-12-08 실행의 wave {len(lines)}")
    same = total = 0
    for line, one in zip(lines, rules["rules"]):
        rows = sorted((r for u in line["units"] for r in store["phase_a"][u]), key=lambda r: r["task_id"])
        broken = LOOP.broken_relations(line, one, rows)
        arrivals = Arrivals(line, one, rows)
        back = arrivals.find()
        got = replayed(line, one, rows, arrivals.order)
        n = sum(x == y for x, y in zip(got["ticks"], one["ticks"]))
        same, total = same + n, total + len(one["ticks"])
        print(f"   wave {line['wave']}: 행 {len(rows)} · 표본 {len(line['samples']['rss'])} + {len(line['samples']['disk'])} · 어긋난 관계 {broken or 0} · tick {n} / {len(one['ticks'])} 이 글자까지 같음 · "
              f"규칙 기록 전체가 같음 {got == one} · 되돌아간 수 {back}")
        assert not broken and back is not None and got == one, line["wave"]
    print(f"tick {same:,} / {total:,}")
    shut = [sorted(one["closed_at"].values()) for one in rules["rules"]]
    assert all(len(at) == len(line["units"]) for at, line in zip(shut, lines))
    print(f"unit 이 닫힌 때 — 첫 wave 는 unit {len(shut[0])} · 처음 닫힌 것 {shut[0][0]:.1f} s · 마지막 {shut[0][-1]:.1f} s · 나머지 wave {len(shut) - 1} 의 unit 은 {'하나씩' if {len(at) for at in shut[1:]} == {1} else [len(at) for at in shut[1:]]} "
          f"(마지막 {min(at[-1] for at in shut[1:]):.1f} – {max(at[-1] for at in shut[1:]):.1f} s) · 멈춘 wave {sum(bool(line['global_stop']) for line in lines)}")
    J = model()
    normals(J)
    first_samples(J)
    widths(J, store, rules, lines)
    chain(J, lines)
    rows_and_twins(J, store)
    mixed(J, store)
    not_seen(J, store)
    sizes(J, J.rebuilt(True))
    sizes_if_stopped(J)
    sizes(J, J.NORMAL["complete"](), "complete")


if __name__ == "__main__":
    main()
