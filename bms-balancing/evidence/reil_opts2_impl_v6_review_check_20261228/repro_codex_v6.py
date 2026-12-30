"""[C] REIL-COBYQA-OPTS-IMPL-v6 의 지적 일곱을 우리 모형으로 다시 확인한다. 회신의 글에서 새로 짠 것이고 (숫자만 옮겼다), 회신의 파일은 읽지 않는다.
쓰는 법: python3 -I -B repro_codex_v6.py [절 …]   절 = b1 · b2 · b3 · if1 · if2 · n1 · n2  (없으면 모두). 고친 판정기는 `fixes_v6.py` 의 고침을 메모리에서만 넣은 것이다 — 구현이 아니다."""
import functools
import gc
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_v6 as X                                                                                                      # noqa: E402
from harness_v6 import F, J, NORMAL, TOOLS, judge_with, rehashed, said                                                    # noqa: E402

space = {"functools": functools, "struct": struct}
exec(X.IMAGE.replace("def returned_ok(r, box):", ""), space)                                                              # 역상을 세는 함수는 고침의 것과 한 글이다
ways_to = space["ways_to"]


def using(*names):
    return judge_with(*{e[0]: e for n in names for e in getattr(X, n)}.values())


def show(label, rec, pin, **judges):
    """지금의 답과, 다르면 고친 판정기의 답."""
    print(f"  {label}\n      지금 {said(J.judge(rec, pin))}" + "".join(f"\n      {k.replace('_', ' ')} {said(j(rec, pin))}" for k, j in judges.items()))


def b1():
    print("CP-B1. 최적화기가 돌려줄 수 없는 좌표")
    print("  최적화기는 축척한 좌표 z 를 [−1, 1] 에 넣고 z × 반폭 + 중심을 상자에 넣어 돌려준다 (cobyqa/problem.py:735–737 · :1146–1148 · :1292–1296 · main.py:1446 · :1471). 상자의 끝 자신을 내는 z 의 수:")
    for name in ("A0", "A1"):
        print("   ", name + (" · A2" if name == "A1" else ""), " · ".join(f"{v} [{a}, {b}] 아래 {ways_to(a, a, b)} 위 {ways_to(b, a, b)}" for v, a, b in zip(J.VARS, *J.box_of(name))))
    a, b = (q[3] for q in J.box_of("A0"))
    print("    A0 d_N 의 이웃한 세 수:", " · ".join(f"{v!r} 에 {ways_to(v, a, b)}" for v in (0.125, 0.12500000000000003, 0.12500000000000006)))
    gone = using("B1")

    def made(x3, value, run):
        def f(r):
            if (r["unit"], r["run_id"]) == ("J_V|A0|0", run):
                J.at_point(r, [*r["x"][:3], x3])
                r.update(fun=value, value=value)
        return J.folder(tweak=f)
    for label, args in (("반례 — 작업 0 의 d_N 을 0.12500000000000003 으로, 값을 0.99 로", (0.12500000000000003, 0.99, 0)), ("대조 — 같은 값 0.99 를 이웃한 수 0.12500000000000006 에", (0.12500000000000006, 0.99, 0)),
                        ("분모가 아닌 행 — 작업 1 · 0.12500000000000003 · 1.0005", (0.12500000000000003, 1.0005, 1))):
        rec = made(*args)
        show(f"{label} · 분모 {rec['STORE_A']['rho_denominators']['rho|A0|0']}", rec, J.PIN_SMALL, 고친_뒤=gone)
    rec = NORMAL["rows_without_a_witness"]()
    odd = [(r["task_id"], [f"{n} {v!r}" for n, v, lo, hi in zip(J.VARS, r["x"], *J.box_of(r["region"])) if not ways_to(v, lo, hi)]) for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r["x"]]
    print("  우리 정상 예시 `rows_without_a_witness` 에서 나올 수 없는 좌표를 가진 행:", [v for v in odd if v[1]])
    show("그 예시", rec, J.PIN_SMALL, 고친_뒤=gone)


P0 = [0.5472500771284103, 0.8359899960458279, -0.18279626034200191, 0.03615325503051281]
P1 = [0.6072500771284103, *P0[1:]]


def b2():
    print("CP-B2. 뒤에 평가한 점이라도 간격 제약을 정하는 두 좌표의 z 가 하나뿐이면, 아홉 가운데 같은 좌표의 점과 똑같이 어긴다 (problem.py:819–879 의 목록은 값이 더 작거나 덜 어긴 점만 받는다)")
    lo, hi = J.box_of("A1")
    nine = J.first_nine(P0, lo, hi)
    print("  전체 크기 표 · 자료 행 0 · 넓은 상자 seed 0 · run 59: 처음 두 점이 P0 · P1", nine[0][0] == P0 and nine[1][0] == P1, "· 어긴 만큼이 같음", nine[0][4] == nine[1][4], nine[0][4], "· 아홉 모두 어김", all(g for *_, g in nine),
          "· d_P 와 d_N 을 내는 z 의 수", [ways_to(v, a, b) for v, a, b in zip(P0[2:], lo[2:], hi[2:])])
    closed = using("B2")

    def pair(a1, a2):
        def f(r):
            for unit, new in (("J_V|A1|0", a1), ("J_V|A2|0", a2)):
                if (r["unit"], r["run_id"]) == (unit, 59) and new:
                    if unit == "J_V|A1|0":
                        J.out_of_budget(r)
                    J.at_the_same_point(r, new[0])
                    r.update(fun=new[1], value=new[1])
                    r["witness"] = J.witness_of(r)
        return J.folder(units=J.UNITS, tweak=f)
    for label, args in (("반례 — A1 은 P1 을 3.5 로, A2 는 P0 를 0.5 로", ((P1, 3.5), (P0, 0.5))), ("대조 — A1 도 P0 를 0.5 로", ((P0, 0.5), (P0, 0.5))), ("A2 한 행만 P0 를 0.5 로", (None, (P0, 0.5)))):
        rec = pair(*args)
        low = min(r["value"] for r in rec["STORE_A"]["phase_a"]["J_V|A2|0"] if r.get("witness") == "valid")
        show(f"{label} · A2 의 최소 {low} · 분모 {rec['STORE_A']['rho_denominators']['rho|A0|0']}", rec, J.PIN, 고친_뒤=closed)
    # 줄인 표의 짝 — 같은 시작점의 J_V 행은 둘째 점을 3.5 로, ρ 행은 첫 점을 성분 [3.0, 2.5] 로
    box = J.box_of("A0")

    def sole(p):
        return all(ways_to(v, a, b) == 1 for v, a, b in zip(p[2:], box[0][2:], box[1][2:]))
    base = J.folder()
    runs = [r["run_id"] for r in base["STORE_A"]["phase_a"]["J_V|A0|0"] if all(g for *_, g in J.first_nine(r["x0"], *box)) and sole(J.first_nine(r["x0"], *box)[0][0])]
    for run in runs[:1]:
        def f(r, run=run):
            if r["run_id"] == run and r["unit"] == "J_V|A0|0":
                J.came_back(1, 3.5, 0)(r)
            if r["run_id"] == run and r["unit"] == "rho|A0|0":
                J.came_back(0, 3.0, 0, 2.5)(r)
        rec = J.folder(tweak=f)
        show(f"줄인 표의 짝 — run {run} (그런 시작점 {runs}): J_V 는 둘째 점 3.5 · ρ 는 첫 점 [3.0, 2.5]", rec, J.PIN_SMALL, 고친_뒤=closed)

    def lost(r):                                                   # 우리가 더 찾은 같은 까닭의 자리 — 아홉이 모두 NaN 이던 행
        if (r["unit"], r["run_id"]) == ("J_V|A0|0", 68):
            p = J.first_nine(r["x0"], *box)[8][0]
            J.out_of_budget(r)
            J.at_point(r, [next(v for v in (p[0] + 1e-3 * j for j in range(1, 9)) if ways_to(v, box[0][0], box[1][0])), *p[1:]])
            r.update(fun=float("nan"), value=float("nan"), n_nonfinite=J.MAXFEV, witness="invalid:NONFINITE")
        if (r["unit"], r["run_id"]) == ("rho|A0|0", 68):
            r["n_nonfinite"] = J.POINTS
    show("[우리] 같은 까닭의 다른 자리 — 아홉이 모두 NaN 이던 행이 뒤에 평가한 점을 돌려받았는데, 가장 덜 어긴 점과 두 좌표가 같다 (run 68 · 값으로 쓰이지 않는 행)", J.folder(tweak=lost), J.PIN_SMALL, 고친_뒤=using("NAN"))


def b3():
    print("CP-B3. 시험이 위 둘을 가려내는가 — 등록한 기록 모두에 돌린 것은 fixed_model_v6.py 의 출력에 있다. 여기서는 규칙의 근거 하나 (filter_v6.py 의 against_one) 가 무엇을 빠뜨리는지만 센다")
    box, seen = J.box_of("A0"), {}
    for x0 in J.MAT["npy"][J.npy_name("A0", 0)]:
        nine = J.first_nine(x0, *box)
        for k, (p, *_, g) in enumerate(nine):
            r = {"region": "A0", "fun": 1.0, "x": p, "nfev": J.MAXFEV, "n_nonfinite": 0, "n_eval": J.MAXFEV}
            key = "어긴 점" if g else "지킨 점"
            seen.setdefault(key, set()).add(len(J.asked(0, r, nine)))
            seen.setdefault(key + " (아홉에서 끝난 행)", set()).add(len(J.asked(0, dict(r, nfev=J.POINTS, n_eval=J.POINTS), nine)))
    print("  돌려준 점이 아홉 안에 있을 때 `asked` 가 내는 길의 수:", seen, "— `against_one` 은 아홉에서 끝난 행만 만들어 첫 길만 본다 (filter_v6.py:317–328). '같은 점을 뒤에서 다시 얻은' 길은 보지 않는다")


def if1():
    print("CP-IF1. 두 성분이 유한한데 ρ 가 유한하지 않다고 적은 기록 — 지금은 분모가 1e-154 보다 작을 때만 받는다")
    print("  제곱근의 입력이 배정도 실수면 성분은", f"{(1.7976931348623157e308) ** 0.5:.4g}", "을 넘지 않는다. 더 넓은 형이면 10^320 의 제곱근 10^160 은 배정도로 유한하고, 분모 10^-150 으로 나누면 10^310 이라 넘친다. "
          "reil_c4_h.py:468–471 은 제곱근을 구한 뒤에 float 로 바꾸므로 입력의 형은 util 을 열지 않고는 알 수 없다")
    soft = using("IF1")
    seven = {"one_ratio_not_finite_among_nine_evaluations", "ratio_after_the_nine_and_none_at_the_start", "values_lost_in_a_partial_alone", "values_lost_in_a_returned_partial",
             "values_lost_in_a_partial_before_its_fourth_point", "one_value_too_many_lost_in_a_partial", "values_lost_in_an_early_partial_alone"}
    print("  등록한 경우 826 가운데 이 전제로만 거부되던 것 일곱 (fixed_model_v6.py 가 826 을 모두 돌려 찾은 것):")
    for c in (c for c in J.EVERY if c[0] in seven):
        rec, pin = J.build(c)
        print(f"    {c[0]}: 지금 {said(J.judge(rec, pin))} → 고친 뒤 {said(soft(rec, pin))}")


def if2():
    print("CP-IF2. 부분 기록의 평가 수의 위쪽 (`partial_eval_count` — 0 – 2,000) 은 다른 확인이 대신 거부하지 않는다: 감시가 본 하한 2,000 에 부분 기록 2,001 이면 `partial_eval_bound` (차이 0 – 1) 를 지난다")
    without = judge_with(('need(tag + "eval_count", "", type(n) is int and 0 <= n <= MAXFEV)', 'need(tag + "eval_count", "", partial or type(n) is int and 0 <= n <= MAXFEV)'))
    for where in ("줄인 표 · rho|A0|1 run 5 · 셋째 wave", "이은 표 · rho|A0|9 run 69 · 여섯째 wave"):
        joined = where.startswith("이은")
        base, tid = J.on_table(J.JOINED, J.partial_elsewhere, "rho|A0|9", 2000) if joined else (J.halt(partials={J.PT: 2000}), J.PT)
        tid = J.on_table(J.JOINED, J.ID, tid) if joined else tid
        for n in (2000, 2001, 2002):
            rec = J.clone(base)
            for part in [next(r for r in rs if r["task_id"] == tid)["structural_partial"] for rs in J.rows_of(rec)] + [next(e for ln in rec["SUPERVISOR_A"] for e in ln.get("structural") or [] if e["task_id"] == tid)["partial"]]:
                part["n_eval"] = n
            rehashed(rec, base)
            show(f"{where} · 작업 {tid} · 부분 기록 {n}", rec, J.PIN_JOINED if joined else J.PIN_SMALL, 그_확인을_빼면=without)


def n1():
    print("CP-N1. 한 항목 안에서 먼저 보류한 뒤 거부될 때 앞의 보류가 남는가 — 모형은 남긴다. 시험에 그 단언이 없다")
    for label, both in (("프로세서 시간만 (작업 1)", False), ("프로세서 시간 + 활성 경계", True)):
        def f(r, both=both):
            if r["task_id"] == 1:
                r["cpu"] = r["t_end"] - r["t_start"] + 2.0
                r["active"] = dict(r["active"], g=True) if both else r["active"]
        ok, no, name, where, _, word, held = J.judge(J.folder(tweak=f), J.PIN_SMALL)["start_match"]
        print(f"  {label}: {word} · {no} {name} ({where}) · 남은 보류 {held}")


def n2():
    print("CP-N2. 긴 표의 요약 줄 (커밋한 출력에서 그대로)")
    print("  " + next(ln.strip() for ln in (TOOLS / "judge_model_v6.out.txt").read_text(encoding="utf-8").splitlines() if ln.strip().startswith("이은 표 — ")))
    print("  답은 모두 같고, 걸린 확인의 목록은 한 건에서 하나가 더 있다 — '답과 걸린 확인이 모두 … 같다' 는 앞 문장이 틀렸다 (바로 뒤 문장과 요청서 1288줄은 맞다)")


if __name__ == "__main__":
    gc.disable()
    for name in sys.argv[1:] or ["b1", "b2", "b3", "if1", "if2", "n1", "n2"]:
        globals()[name]()
