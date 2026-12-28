"""agy 의 v5 회신 (원장 §231) 의 지적을 커밋된 우리 모형으로 다시 해 본다. 검토자의 파일은 읽지도 부르지도 않는다. 구현이 아니다.

usage: python3 -I -B repro_agy_v5.py [B1 | B2 | IF1 | IF2 | IF3 | IF4 | N1 | N2 …]      (없으면 모두 · 프로세스 WORKERS 개, 없으면 넷 · 표준 라이브러리만 · 파일을 쓰지 않는다)
[A]CN-B3 과 [A]CN-IF3(1) 은 [C]CN-B4 와 같은 자리라 repro_codex_v5.py 의 B4 에 있다."""
import importlib.util
import inspect
import math
import multiprocessing as mp
import multiprocessing.connection
import multiprocessing.queues
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


D = sys.modules.get("hold_v5") or _load("hold_v5")
H, J, L = D.H, D.J, D.L
WORKERS = int(os.environ.get("WORKERS", 4))


def b1():
    out = ["[A]CN-B1 — 돌아온 행이 stderr 에 적는 글의 크기 (행마다 1,849 B 로 놓은 관계). 그 wave 의 한가운데에서 행과 무관하게 d 바이트가 더 (음수면 덜) 적힌 기록"]
    for title, units, k, pin in (("작은 기록 · ρ 128 행의 wave", J.SMALL, 1, J.PIN_SMALL), ("전체 크기 · 2 번째 wave", J.UNITS, 1, J.PIN), ("전체 크기 · 6 번째 wave", J.UNITS, 5, J.PIN)):
        got = [(d, H.first(J.judge(J.folder(units=units, happens={k: D.less(d)}), pin))) for d in (0, -1, -128, -1849, 1, 1024, 1025, 1849)]
        out.append(f"  {title}: 받아들임 {[d for d, v in got if v == '받아들임']} · 거부 {[d for d, v in got if v != '받아들임']} — {' · '.join(sorted({v for _, v in got if v != '받아들임'}))}")
    for d in (0, -1, -1849):
        out.append(f"  라벨이 실패한 행 하나가 {d:+d} B: {H.first(J.judge(J.folder(tweak=D.one_row(D.label_failed, 'rho|A0|0', 3), happens={1: D.less(d)})))}")
    text = (H.REPO / "bms-balancing/scripts/reil_c4_h.py").read_text(encoding="utf-8").splitlines()
    at = lambda s: next(i for i, v in enumerate(text, 1) if s in v)  # noqa: E731
    return out + [f"  조건부 — 재평가와 라벨은 경고를 모으는 블록 (reil_c4_h.py:{at('with warnings.catch_warnings()')}) 이 끝난 뒤의 _assess (:{at('row.update(_assess(')}) 에서 돌고 재평가가 라벨보다 먼저다. "
                  "그 행도 재평가에서 경고를 적으므로, 아무것도 적지 않는다는 전제는 확인되지 않는다 (2026-12-08 에 그런 행 0)"]


def b2():
    base = next(r for r in H.rows_of(H.NORMAL["complete"]()) if r["unit"] == "J_V|A0|0" and r["run_id"] == 5)
    out = [f"[A]CN-B2 — 평가 한 번의 경고 수 (바탕의 행: 평가 {base['n_eval']} · 경고 {base['warnings_n_total']} · 글 {base['warnings_n_distinct']} 가지)"]

    def more(k):
        def f(r):
            D.other_text(r)
            r["warnings_n_total"] += k
        return f
    for name, change in (("총수 −1 (평가 하나가 15 개)", lambda r: r.update(warnings_n_total=r["warnings_n_total"] - 1)), ("총수 +1", lambda r: r.update(warnings_n_total=r["warnings_n_total"] + 1)),
                         ("흔한 경고 하나가 다른 글로 (총수 그대로)", more(0)), ("다른 글 하나가 더해짐 (총수 +1)", more(1)), ("다른 글이 100 번 더해짐 (총수 +100)", more(100))):
        rec = J.folder(tweak=D.one_row(change))
        q = next(r for r in H.rows_of(rec) if r["task_id"] == base["task_id"])
        out.append(f"  {name}: 평가마다의 수로 될 수 있는 (가장 적은 값, 가장 많은 값) {J.warnings_a_call(q, q['error'])} → {H.first(J.judge(rec))}")
    return out


def if1():
    return [f"[A]CN-IF1 — 끝자리가 갈리는 좌표의 행이 다시 계산할 때만 오류: {H.first(J.judge(J.folder(tweak=D.one_row(D.only_the_second_time, 'J_V|A0|1', 3))))} (요청서 §9 의 20 에 적은 한계)"]


def if2():
    out = ["[A]CN-IF2 — 첫 메모리 표본에 값이 없고 이어진 디스크 표본이 오래 걸려 공백으로 멈춤 (지금의 표본 함수는 값을 비우지 않는다 — 짓기만 한 장면이다)"]
    for setup in (0.0008, 0.0038, 0.037876):
        rec = D.silent_watch(setup, 5.02)
        ln = rec["SUPERVISOR_A"][-1]
        x, told = ln["samples"]["rss"][0], re.search("뒤 ([0-9.]+) s", ln["global_stop"])[1]
        began, last = x["t_after"] - x["gap_since_valid"], max(t for s in ln["samples"].values() for y in s for t in (y["t_before"], y["t_after"]))
        out.append(f"  감시 준비 {setup} s: 멈춘 글의 공백 {told} s · 0 에서 센 공백 {last:.4f} · 첫 표본에서 되살린 시작 ({began:.6f}) 에서 센 공백 {last - began:.4f} → {H.first(J.judge(rec))} · 시작을 되살린 판정 {H.decide(rec)[0]}")
    real = [round(ln["samples"][k][0]["t_after"] - ln["samples"][k][0]["gap_since_valid"], 6) for ln in J.REAL_LINES[:2] for k in ("rss", "disk")]
    return out + [f"  2026-12-08 의 감시 준비 시간 — 첫 wave {real[:2]} · 둘째 wave {real[2:]} s (첫 표본의 끝 − 그 표본이 적은 공백)"]


def if3():
    get, wait = inspect.getsource(mp.queues.Queue.get), inspect.getsource(mp.connection.wait)
    here = "deadline = time.monotonic() + timeout" in get and "timeout = deadline - time.monotonic()" in get and "if timeout < 0:" in wait and "timeout = deadline - time.monotonic()" in wait
    return [f"[A]CN-IF3(2) — 통지를 1 s 기다린 바퀴가 1.0 s 보다 짧게 재질 수 있는가 (관계 21 의 w < 1.0): 표준 라이브러리 {sys.version.split()[0]} 의 Queue.get 과 connection.wait 는 단조 시계의 기한이 지난 뒤에만 빈손으로 돌아온다 {here}",
            "  앞의 잰 때는 get 을 부르기 전이고 뒤의 잰 때는 돌아온 뒤라, 빈손인 바퀴의 간격은 1.0 s 보다 짧을 수 없다 (읽는 쪽이 하나뿐이라 자물쇠에서 기다리는 갈래는 없다) → 재현되지 않음",
            "  (2026-12-08 의 해석기는 3.11.18 이다 — 같은 글임은 이 기계의 3.11 소스로 따로 읽었다)"]


def if4():
    n = Counter()
    for make in H.NORMAL.values():
        n.update({"기록": 1, "라벨 오류가 있는 기록": any("label_error" in r for r in H.rows_of(make()))})
    return [f"[A]CN-IF4 — 작은 정상 기록 {n['기록']} 가운데 라벨 오류 (label_error) 가 있는 행을 가진 것 {n['라벨 오류가 있는 기록']}"]


def n1():
    """2026-12-08 (반경 1.0) 에 한 점으로 모인 행 — 예측한 시작점 (x_base) 이 같은 행들인가."""
    def base(x0, box):                                                 # 요청서 §4-3 의 식을 반경 1.0 으로
        out = []
        for v, a, b in zip(x0, *box):
            f, s = 0.5 * (b - a), 0.5 * (b + a)
            out.append(a if f == 0 else min(max(J.shift_one((min(max(v, a), b) - s) / f, 1.0) * f + s, a), b))
        return tuple(out)
    pa = J.REAL["STORE_A"]["phase_a"]
    where = {t: ln["task_run_x0"][str(t)][1] for ln in J.REAL_LINES for t in range(ln["task_ids"][0], ln["task_ids"][1] + 1)}
    alike = clusters = lone = 0
    most = Counter()
    for u, rs in pa.items():
        back = [(tuple(r["x"]), base(where[r["task_id"]], J.box_of(r["region"]))) for r in rs if r["x"] is not None]
        groups = {}
        for x, b in back:
            groups.setdefault(x, []).append(b)
        for bs in groups.values():
            if len(bs) > 1:
                clusters, alike, lone = clusters + 1, alike + len(bs), lone + (len(set(bs)) > 1)
        ends = {b: x for x, b in back}                                 # 시작점마다 끝점 하나
        for tol in (1e-12, 1e-9, 1e-7):
            most[tol] = max(most[tol], max(sum(max(abs(p - q) for p, q in zip(x, y)) <= tol for y in ends.values()) for x in ends.values()))
    return [f"[A]CN-N1 — 2026-12-08 에 비트까지 같은 점으로 모인 묶음 {clusters} (행 {alike:,}): 예측한 시작점이 서로 다른 행이 섞인 묶음 {lone}",
            "  시작점이 다른 끝점끼리 (시작점마다 하나) 이 거리 안에 모인 가장 큰 수 — " + " · ".join(f"{tol:g}: {n}" for tol, n in most.items()) + " (자기 자신 포함 · 회신은 1e-12: 0 · 1e-9: 4 · 1e-7: 7 — 1e-7 은 세는 방식에 따라 다르다 · 우리 규칙은 비트까지 같은 여덟부터 본다)"]


def n2():
    base = H.NORMAL["complete"]()
    seen = {}
    for r in H.rows_of(base):
        if r["x"] is not None:
            seen.setdefault((r["row"], tuple(r["x"])), []).append(r["task_id"])
    alone, twin = [v[0] for v in seen.values() if len(v) == 1], next(v[0] for v in seen.values() if len(v) > 1)
    out = ["[A]CN-N2 — 라벨 오류 없이 n_out_PE 만 '미확인' 으로"]
    for tid, what in ((alone[0], "같은 점을 돌려준 다른 행이 없음"), (twin, "있음")):
        out.append(f"  작업 {tid} ({what}): {H.first(J.judge(H.changed(base, tid, lambda q: q.update(n_out_PE='미확인'))))}")
    lines = (HERE.parents[1] / "scripts" / "reil_c5_pilot.py").read_text(encoding="utf-8").split("\n")
    at = [k for k, line in enumerate(lines, 1) if 'res[name] = "미확인" if seg.size == 0 else' in line]
    return out + [f"  라벨 함수에는 오류 없이 '미확인' 을 적는 길이 있다 (scripts/reil_c5_pilot.py:{at[0]} — 세어 볼 구간이 빔). 그래서 '미확인' 과 라벨 오류는 같은 말이 아니다 — 그 관계를 더하면 그런 행을 거부하게 되므로 더하지 않는다"]


SECTIONS = {"B1": b1, "B2": b2, "IF1": if1, "IF2": if2, "IF3": if3, "IF4": if4, "N1": n1, "N2": n2}


def part(name):
    return "\n".join(SECTIONS[name]())


if __name__ == "__main__":
    began, names = time.time(), sys.argv[1:] or list(SECTIONS)
    with mp.get_context("fork").Pool(WORKERS) as pool:
        print("\n".join(pool.map(part, names, chunksize=1)))
    print(f"({time.time() - began:.0f} s)", file=sys.stderr)
