"""2b 구현 요청서 v5 의 계산 근거 6 — 옮겨 적은 감시 루프와 비용 규칙 (loop_v5.py) 이 실제 실행과 맞는가. 구현이 아니다.

견주는 것은 커밋된 2026-12-08 실행의 기록이다 (evidence/reil_c4a_20261208/run 의 STORE_A · RULE_A · SUPERVISOR_A). 실행기를 부르지 않는다.
  1. 그 기록은 열두 wave 모두에서 `RELATIONS` 의 관계를 지키는가
  2. 그 기록의 완료 행을 옮긴 규칙에 넣으면 비용 규칙의 tick 과 규칙 기록 전체가 글자까지 같은가. 거의 같은 때에 끝난 행이 어느 차례로 도착했는지는 기록에 없다 — 작업자마다의 차례를
     지키면서 tick 에 적힌 셈 · 중앙값 · unit 이 닫힌 때와 모두 맞는 차례를 찾아 넣는다 (맞지 않으면 되돌아가 다른 차례를 고른다)
  3. 정상 기록 (judge_model_v5.py) 마다 감시 고리가 규칙을 부른 때와 그때까지 들어온 사건을 남겨 둔다 (`HEARD`). 그것만으로 새 규칙을 다시 부르면 그 기록의 규칙 기록과 같은가 —
     구현한 뒤 요청서 §6-1 의 `test_t05_synthetic_records_match_the_runner` 가 이것을 실행기의 `StopRule_A` 에 넣는다
  4. 첫 표본의 때 — 감시가 적는 산술 그대로 (reil_c4_monitor.py:57–75) 만든 첫 표본을, 새 판정기의 `stop_shown` 이 모두 받는가 (요청서 v4 의 식은 끝자리 오차 때문에 일부를 거부했다)
  5. 우리가 고른 수 (감시 고리의 5 s 와 1.2 s · launcher 의 60 s 와 64 MiB) 에 견준 그 실행의 실제 값 — 정상 실행에서 얼마나 떨어져 있는가
  6. 산출의 크기 — 돌아온 행마다 stderr 파일이 같은 바이트씩 늘었는가. 돌아온 행 하나를 숨기거나 지어내면 크기가 그것을 말하는가 (끝까지 돈 실행에서 · 멈춘 실행처럼 끝의 수를 쓰지 못할 때)

usage (저장소 뿌리에서): python3 -I -B …/replay_v5.py"""
import bisect
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("loop_v5", HERE / "loop_v5.py")
LOOP = sys.modules["loop_v5"] = importlib.util.module_from_spec(spec)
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
    spec = importlib.util.spec_from_file_location("judge_model_v5", HERE / "judge_model_v5.py")
    J = sys.modules["judge_model_v5"] = importlib.util.module_from_spec(spec)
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
    gaps, wrote = [b["t0"] - a["t_return"] for a, b in zip(lines, lines[1:])], end - J.REAL["END_RECORD"]["deadlines"]["t_rec0"]
    print(f"폭 {LOOP.WIDTH} s 에 견준 2026-12-08 의 실제 (최대) — wave 의 시작에서 작업자가 시작을 알리기까지 {max(born):.3f} s · 작업 사이에 쉰 시간 {max(idle):.3f} s ({len(idle):,} 곳) · 시작을 알리고 첫 작업까지 {max(first):.3f} s · 마지막 작업에서 끝을 알리기까지 {max(last):.4f} s · "
          f"그때까지 끝났는데 세지 않은 행의 나이 {max(old):.3f} s · 한 바퀴 {max(turn):.3f} s")
    print(f"통지를 1 s 다 기다린 바퀴 {len(waits)} / {sum(n for n, _, _ in rounds):,} — {min(waits):.4f} – {max(waits):.4f} s (빈 큐로 세는 것은 1.0 이상 {LOOP.LONGEST_WAIT} s 미만) · "
          f"나머지 바퀴와 통지의 수 {' · '.join(f'{b:,}/{c:,}' for _, b, c in rounds)} · 한 tick 에 새로 센 완료는 많아야 {max(most)}")
    print(f"'다 읽었다' 고 말할 수 있는 때가 늦은 정도 — 1 번 wave 가운뎃값 {lag[0][len(lag[0]) // 2]:.2f} s · 최대 {lag[0][-1]:.1f} s · 나머지 wave 의 최대 {max(x[-1] for x in lag[1:]):.2f} s · "
          f"마지막 표본에서 멈출 때까지 길어야 {max(since):.2f} s (봐주는 것 {LOOP.AFTER_LAST} s)")
    print(f"launcher 의 폭 {J.LEFT_OVER_S:.0f} s 와 {J.LEFT_OVER_B >> 20} MiB — 실행기가 산 시간보다 더 기다린 것 {more:.3f} s · 마지막 wave 가 돌아온 때에서 마지막 쓰기까지 {wrote:.2f} s · 메모리 표본의 최대 ÷ (가장 컸던 프로세스 × 5) = {share:.2f} · 사전 대조까지 쓴 시간 {spent:.3f} s (한도는 300 s) · "
          f"폭을 두지 않은 wave 사이의 틈 {max(gaps):.2f} s")
    assert max(*born, *idle, *first, *last, *old) < LOOP.WIDTH / 5 and 0 < more < J.LEFT_OVER_S / 5 and 0 < wrote < J.LEFT_OVER_S / 5 and share < 1 and spent < 300 / 5
    assert max(waits) < LOOP.LONGEST_WAIT and max(since) < LOOP.AFTER_LAST / 5


def told_as_failed(rows, some):
    """그 번호의 행들을 최적화가 오류로 끝난 행이라고 적은 것 — 돌아온 행이 아니게 된다."""
    return [dict(r, termination="solver_error") if i in some else r for i, r in enumerate(rows)]


def sizes(J):
    """산출의 크기와 돌아온 행의 수 — 그 실행의 값과, 행 하나를 숨기거나 지어냈을 때."""
    rec, waves, told, whole = J.rebuilt(True), [], [], []
    for ln, w, o in zip(rec["SUPERVISOR_A"], rec["RULE_A"]["waves"], rec["OPERATION"]["waves"]):
        rows = [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]]
        waves.append((ln, w["stop_rule"], rows, o["resources"]["p6"]["new"]))

    def seen(k, rows):
        ln, one, _, p6 = waves[k]
        inside, first, rest, all_of = LOOP.grown(LOOP.View(ln, one, rows))
        return [*inside, (p6 - first, *rest)], all_of
    for k, (ln, _, rows, p6) in enumerate(waves):
        a, b = seen(k, rows)
        told, whole = [*told, a], [*whole, b]
    back = [sum(r["termination"] != "solver_error" for r in rows) for _, _, rows, _ in waves]
    grew = [p6 - ln["samples"]["disk"][0]["value"][0] for ln, _, _, p6 in waves]
    end, least, most = rec["END_RECORD"]["stderr_bytes_at_end"]["bytes"], J.CELLS + sum(a for a, _ in whole), J.CELLS + sum(b for _, b in whole)
    block = end // (sum(back) + J.CELLS)
    tries = [(r["n_eval"], r["warnings_n_total"]) for _, _, rows, _ in waves for r in rows if r["n_eval"]]
    same = {w // n for n, w in tries}
    print(f"산출의 크기 — 끝의 stderr {end:,} B = {block:,} × (돌아온 행 {sum(back):,} + 셀 {J.CELLS}) {end == block * (sum(back) + J.CELLS)} · wave 마다 첫 디스크 표본에서 wave 뒤에 다시 잰 것까지 = {block:,} × 그 wave 의 돌아온 행 "
          f"{sum(g == block * n for g, n in zip(grew, back))} / {len(waves)} · 평가 {sum(n for n, _ in tries):,} 번 · 평가마다의 경고 {sorted(same)}")
    print(f"   모두에 맞는 덩어리의 크기 — 끝의 수 없이 {LOOP.block_range([x for a in told for x in a], 1)} · 끝의 수까지 {LOOP.block_range([*(x for a in told for x in a), (end, least, most, LOOP.OTHER_WORDS)], 1)}")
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
        print(f"   돌아온 행 하나를 {what} — {caught['n']} 자리 가운데 끝의 수까지 보면 {caught[True]} · 끝의 수 없이 {caught[False]} 을 거부")
        assert caught[True] == caught["n"]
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
            inside, first, rest, (least, most) = LOOP.grown(LOOP.View(cut, rule, told_as_failed(then, some)))
            return LOOP.block_range([*inside, (x["value"][0] - first, *rest), (LOOP.BLOCK * (J.CELLS + len(back)), J.CELLS + least, J.CELLS + most, LOOP.OTHER_WORDS)], 1) is not None
        assert fits(set())
        back.sort(key=lambda i: then[i]["t_end"])
        old = [i for i in back if then[i]["t_end"] - ln["t0"] <= at - 2 * LOOP.WIDTH]
        got.append([next((n for n in range(len(order)) if not fits(set(order[:n + 1]))), len(order)) for order in (back, old[::-1])])
    print(f"   첫 wave 를 디스크 표본 {len(got)} 곳에서 멈춘 것으로 보면 — 오류로 적어도 크기가 맞는 행: 먼저 끝난 것부터 {min(a for a, _ in got)} – {max(a for a, _ in got)} · "
          f"멈추기 {2 * LOOP.WIDTH:.0f} s 앞까지 끝난 것 가운데 늦게 끝난 것부터 {min(b for _, b in got)} – {max(b for _, b in got)} (그 뒤에 끝난 것은 보지 않음)")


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
    J = model()
    normals(J)
    first_samples(J)
    widths(J, store, rules, lines)
    sizes(J)
    sizes_if_stopped(J)


if __name__ == "__main__":
    main()
