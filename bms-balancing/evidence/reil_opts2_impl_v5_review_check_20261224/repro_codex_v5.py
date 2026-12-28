"""Codex 의 v5 회신 (원장 §231) 의 지적을 커밋된 우리 모형으로 다시 해 본다. 검토자의 파일은 읽지도 부르지도 않는다. 구현이 아니다.

usage: python3 -I -B repro_codex_v5.py [B1 | B2 | B3 | B4 | B5 | B6 | IF1 | IF2 | N1 …]      (없으면 모두 · 프로세스 WORKERS 개, 없으면 넷 · 표준 라이브러리만 · 파일을 쓰지 않는다)"""
import functools
import importlib.util
import multiprocessing as mp
import os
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


D = sys.modules.get("hold_v5") or _load("hold_v5")                     # 반례를 짓는 쪽은 hold_v5.py 와 같은 것을 쓴다
H, J, L = D.H, D.J, D.L
WORKERS = int(os.environ.get("WORKERS", 4))


def b1():
    base = H.NORMAL["slow_unit_in_a_stopped_wave"]()
    n = len(base["RUN_A"]["handoff"]["units"])
    out = [f"[C]CN-B1 — 900.017 s 에 끝난 unit 을 더 일찍 끝났다고 모든 사본에서 고친 기록 (참: {J.end_of_the_unit(base):.6f} s · 인계 {n})"]
    for by in (0.5, 1.0, 1.5, 2.0, 5.0):
        rec = J.ended_sooner(by)
        out.append(f"  {J.end_of_the_unit(rec):.3f} s 로 적음 · 인계 {len(rec['RUN_A']['handoff']['units'])} → {H.first(J.judge(rec))}")
    d = H.cells(base, J.ended_sooner(1.0))
    return out + [f"  899 s 의 기록이 참과 다른 칸 {len(d)} (파일 {len({p[0] for p, _, _ in d})}) — 한 곳만 고치면 거부한다. 요청서 §4-10 의 끝 4 가 같은 보기를 적었다"]


def b2():
    base = H.FULL["full_20261208"]()
    r = next(r for r in H.rows_of(base) if r["task_id"] == 3539)
    out = [f"[C]CN-B2 — 끝자리가 갈리는 좌표의 행에서 value 만 바꿈 (작업 3539 · {r['unit']} · 실행 {r['run_id']} · x[0] {r['x'][0]!r} · 바탕 {H.first(J.judge(base, J.PIN))})"]
    for v, how in ((0.05122353911786843, "Codex 의 값"), (r["value"] * (1 + 9.9e-10), "+9.9e-10 (비)"), (r["value"] * (1 - 9.9e-10), "−9.9e-10"), (r["value"] * (1 + 1.01e-9), "+1.01e-9")):
        out.append(f"  {r['value']!r} → {v!r} ({how}): {H.first(J.judge(H.changed(base, 3539, lambda q, v=v: q.update(value=v)), J.PIN))}")
    real = [q for rs in J.REAL["STORE_A"]["phase_a"].values() for q in rs if q["x"] is not None]
    on = [q for q in real if H.edge(q)]
    return out + [f"  2026-12-08 의 돌아온 행 {len(real):,} 가운데 그 좌표에 놓인 행 {len(on)} ({' · '.join(f'{k} {v}' for k, v in Counter(q['unit'].rsplit('|', 1)[0] for q in on).most_common())}) · "
                  f"그 가운데 두 수가 비트까지 같은 행 {sum(J.eq(q['fun'], q['value']) for q in on)} · 요청서 §4-10 의 끝 4 가 이 폭 (1e-9) 을 적었다"]


def b3():
    rec, base = D.from_2026_12_08(), H.NORMAL["complete"]()
    out = [f"[C]CN-B3 가 — ρ 의 분모를 정하는 네 unit 에 반경 1.0 의 결과 236 행 (unit 마다 59) 을 섞음 → {H.first(J.judge(rec))}"]
    out += [f"  분모 {u}: {base['STORE_A']['rho_denominators'][u]} → {rec['STORE_A']['rho_denominators'][u]}" for u in ("rho|A0|1", "rho|A0|2")]
    r = next(q for q in H.rows_of(base) if q["task_id"] == 903)
    out.append(f"[C]CN-B3 나 — 값을 정하지 않는 성분 (작업 903 · {r['unit']} · components {r['components']} · 분모 {base['STORE_A']['rho_denominators']['rho|A0|0']} · value {r['value']})")
    for new in (0.9, 0.5, 1.02, 1.03):
        out.append(f"  J_V 1.0 → {new}: {H.first(J.judge(H.changed(base, 903, lambda q, new=new: q['components'].__setitem__('J_V', new))))}")
    return out + [f"  값을 정한 J_D 2.04 → 2.03: {H.first(J.judge(H.changed(base, 903, lambda q: q['components'].__setitem__('J_D', 2.03))))} · 둘 다 요청서 §4-10 의 끝 (가 = 4 · 나 = 2) 에 적은 한계다"]


def b4():
    out = ["[C]CN-B4 가 = [A]CN-B3 — 마지막 wave 를 부르지 못한 실행이 정리 마감 바로 앞에 돌아옴"]
    for by in (2.0, 1.85, 1.83, 1.0, 0.1):
        rec = J.returned_after_an_uncalled_wave(by)
        dl, end = rec["END_RECORD"]["deadlines"], rec["RUN_A"]["record"]["final_snapshot"]
        out.append(f"  마감 {by} s 앞: 기록을 다 쓴 때 − 정리 마감 {end - dl['D_clean']:+.3f} s · launcher 가 기다린 끝 − 정리 마감 {dl['t_a0'] + rec['META']['child']['wait_s'] - dl['D_clean']:+.3f} s · "
                   f"실행 유효 {rec['RUN_A']['validity']['valid']} → {H.first(J.judge(rec))}")
    out.append("[C]CN-B4 나 = [A]CN-IF3(1) — 남은 작업자가 없는 wave 를 거두는 데 우리 위쪽 끝 (중지 없음 20.1 s · 메모리 25.1 s) 보다 오래 걸림")
    for name, mark, extras in (("complete", D.QUIET, (19.95, 20.05, 22.0)), ("memory_stop", D.STOPPED, (24.9, 25.05, 26.0))):
        for extra in extras:
            rec = D.made((mark, f"{mark} + {extra}")).NORMAL[name]()
            ln = rec["SUPERVISOR_A"][-1]
            out.append(f"  {name}: 멈춘 때에서 돌아온 때까지 {ln['t_return'] - ln['t0'] - ln['t_stop']:.4f} s · 남은 작업자 {ln['owned_alive_after']} · 실행 유효 {rec['RUN_A']['validity']['valid']} → {H.first(J.judge(rec))}")
    return out


def b5():
    out = ["[C]CN-B5 — 작업자가 앞의 작업을 끝내고 쉰 뒤 보낸 시작 통지가 갇힌 채 멈춤 (쉬는 시간의 한도 1 s · 통지가 늦는 한도 5 s 는 따로 지킨다)"]
    for gap, late, stop in ((0.0, 5.2, 4.98), (0.3, 4.9, 4.9), (0.3, 4.9, 5.1), (0.9, 4.9, 5.7)):
        rec = D.held(gap, late, stop)
        ln = rec["SUPERVISOR_A"][-1]
        end = max(r["t_end"] for r in H.rows_of(rec) if r["worker"] == 2 and r["state"] == "COMPLETED") - ln["t0"]
        out.append(f"  쉰 시간 {gap} s · 갇힌 시간 {stop - gap:.2f} s 넘게: 마지막 행의 끝에서 멈춘 때까지 {ln['t_stop'] - end:.3f} s → {H.first(J.judge(rec))}")
    return out


# ---------------------------------------------------------------- [C]CN-B6 와 우리의 넓힘 — 줄인 표에 없는 unit 에서만 확인을 건너뛰는 틀린 판정기
ROW = 'r["unit"].split("|")[1] == "A2"'
OUT = '(r["unit"].split("|")[1] == "A2" or int(r["unit"].split("|")[2]) >= 3)'
GOT = '            need("row_options", "", same(r, "options_received", OPT))'
TWICE = 'need("row_result", "두 번 적힌 수", e or same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))'
POINT = '        need(tag + "first_call", "값", v == r["x_base"])'
SEEN = 'need("row_witness", "증인", r.get("witness") == ("invalid:SOLVER_ERROR" if e else witness_of(r)))'
WRONG = {
    "[C] 받은 옵션을 A2 에서 안 봄": (GOT, GOT.replace('"", ', f'"", {ROW} or ')),
    "[우리] 받은 옵션을 행 3–10 과 A2 에서 안 봄": (GOT, GOT.replace('"", ', f'"", {OUT} or ')),
    "[우리] 두 번 적힌 수를 행 3–10 과 A2 에서 안 봄": (TWICE, TWICE.replace('"두 번 적힌 수", ', f'"두 번 적힌 수", {OUT} or ')),
    "[우리] 첫 호출의 점을 행 3–10 과 A2 에서 안 봄": (POINT, POINT.replace('"값", ', f'"값", {OUT.replace("r[", "x[")} or ')),
    "[우리] 증인을 행 3–10 과 A2 에서 안 봄": (SEEN, SEEN.replace('"증인", ', f'"증인", {OUT} or ')),
}
JUDGES = {k: H.judge_with(v) for k, v in WRONG.items()}


def tried(job):
    kind, key = job
    if kind == "거부":
        rec, pin = J.build(H.CASES[key])
        return kind, [J.holds(H.CASES[key][1], j(rec, pin)) for j in JUDGES.values()]
    rec, pin = (H.NORMAL[key](), J.PIN_SMALL) if kind == "정상" else (H.FULL[key](), J.PIN)
    return kind, [H.ok(j(rec, pin)) for j in JUDGES.values()]


def b6():
    jobs = [*(("전체", n) for n in H.FULL), *(("정상", n) for n in H.NORMAL), *(("거부", i) for i in range(len(H.CASES)))]
    with mp.get_context("fork").Pool(WORKERS) as pool:
        got = pool.map(tried, jobs, chunksize=4)
    out = ["[C]CN-B6 — 등록한 시험이 놓치는 틀린 판정기 (줄인 표는 행 0–2 · A0 · A1 의 unit 만 든다 · 전체 크기의 기록은 모두 받아들이는 것이다)"]
    for k, name in enumerate(JUDGES):
        n = {kind: [v[k] for q, v in got if q == kind] for kind in ("정상", "거부", "전체")}
        out.append(f"  {name}: 정상 {sum(n['정상'])}/{len(n['정상'])} 받음 · 거부 {sum(n['거부'])}/{len(n['거부'])} 기대대로 · 전체 크기 {sum(n['전체'])}/{len(n['전체'])} 받음")
    base = H.FULL["full_complete"]()
    rec = H.changed(base, 256, lambda q: q["options_received"].update(initial_tr_radius="1.0"))
    q = next(r for r in H.rows_of(rec) if r["task_id"] == 256)
    out.append(f"  작업 256 ({q['unit']} · 실행 {q['run_id']}) 의 받은 옵션만 1.0: 커밋된 모형 {H.first(J.judge(rec, J.PIN))} · 첫째 틀린 판정기 {H.first(JUDGES['[C] 받은 옵션을 A2 에서 안 봄'](rec, J.PIN))}")
    names, inside, done, plain = set(), [], J.row_done, J.PLAIN

    class Seen(J.Need):
        def __call__(self, name, where, ok):
            if inside:
                names.add((name, where))
            return super().__call__(name, where, ok)

    def watched(*a):
        inside.append(1)
        try:
            return done(*a)
        finally:
            inside.pop()
    need, J.Need, J.row_done, J.PLAIN = J.Need, Seen, watched, True
    try:
        fine = H.ok(J.judge(base, J.PIN))
    finally:
        J.Need, J.row_done, J.PLAIN = need, done, plain
    return out + [f"  행마다 보는 확인 {len(names)} 가지 (전체 크기의 기록을 받아들임 {fine}) 가운데, 줄인 표에 없는 unit 의 거부 경우가 전체 크기로 등록된 것 0 — 전체 크기 다섯은 모두 받아들이는 기록이다"]


def if1():
    base = H.NORMAL["complete"]()
    paths = base["PRECHECK"]["probe"]["meta_path"]
    finders = sorted({v["finder"] for v in base["PRECHECK"]["probe"]["specs"].values()})
    out = [f"[C]CN-IF1 — 다른 칸과 견줄 수 있는데 보지 않는 두 칸 (probe.meta_path {len(paths)} 가지 · specs 의 finder {finders})"]
    for name, new in (("비움", []), ("PathFinder 를 PathFinderx 로", [v.replace("PathFinder", "PathFinderx") for v in paths])):
        rec = J.clone(base)
        rec["PRECHECK"]["probe"]["meta_path"] = new
        out.append(f"  meta_path 를 {name}: {H.first(J.judge(rec))}")
    base = H.NORMAL["workers_saw_the_deadline_too"]()
    for dt in (0.0, 1.0, 100.0):
        rec = J.clone(base)
        ln = rec["SUPERVISOR_A"][-1]
        ln["worker_deadline"][next(iter(ln["worker_deadline"]))]["t"] = ln["t_return"] + dt
        out.append(f"  작업자가 마감을 본 때를 wave 가 돌아온 때 + {dt} s 로: {H.first(J.judge(rec))}")
    return out


def if2():
    out = ["[C]CN-IF2 — 지난 실행에서 본 버릇으로 세운 규칙 (실행기가 정하지 않는다): 시작점이 다른 행이 한 점에서 비트까지 같게 끝나는 수"]
    return out + [f"  한 unit 안에서 {' + '.join(map(str, s))} = {sum(s)} 행: {H.first(J.judge(D.pairs(s)))}" for s in ((2, 2, 2), (2, 2, 3), (2, 2, 2, 2), (7,), (8,))]


def n1():
    recs = {name: make() for name, make in H.NORMAL.items()}
    bad = [n for n, r in recs.items() if r["RUN_A"]["validity"]["valid"] is not True]
    both = Counter(tuple(sorted(k for k in want)) for want in (c[1] for c in H.CASES))
    return [f"[C]CN-N1 — 작은 정상 기록 {len(recs)}: 실행 요약이 유효 {len(recs) - len(bad)} · 무효 {len(bad)} (이름이 invalid_ 로 시작 {sum(n.startswith('invalid_') for n in bad)} · 그 밖 {[n for n in bad if not n.startswith('invalid_')]})",
            f"  끝 기록과 실행 요약의 유효가 다른 기록 {[n for n, r in recs.items() if r['RUN_A']['validity']['valid'] != r['END_RECORD']['validity']['valid']]}",
            f"  거부 경우 {len(H.CASES)} 이 짚는 항목: " + " · ".join(f"{' + '.join(k)} {v}" for k, v in both.most_common())]


SECTIONS = {"B1": b1, "B2": b2, "B3": b3, "B4": b4, "B5": b5, "B6": b6, "IF1": if1, "IF2": if2, "N1": n1}


def part(name):
    return "\n".join(SECTIONS[name]())


if __name__ == "__main__":
    began, names = time.time(), sys.argv[1:] or list(SECTIONS)
    with mp.get_context("fork").Pool(WORKERS) as pool:
        got = dict(zip([n for n in names if n != "B6"], pool.map(part, [n for n in names if n != "B6"], chunksize=1)))
    if "B6" in names:                                                  # 프로세스를 스스로 나눈다
        got["B6"] = part("B6")
    print("\n".join(got[n] for n in names))
    print(f"({time.time() - began:.0f} s)", file=sys.stderr)
