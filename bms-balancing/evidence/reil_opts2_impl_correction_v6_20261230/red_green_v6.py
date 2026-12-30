"""2b 구현 요청서 v6 의 정정 — 규칙을 하나 넣을 때마다 등록한 기록을 모두 다시 판정한 것 (원장 §237). 구현이 아니다.

요청서 v6 의 판정 모형에 바꾸기 (`edits_v6.py`) 를 차례로 넣는다. 첫 단계는 새 기록과 기대 답만 넣고 규칙은 그대로 둔 것이다 — 규칙이 없으면 떨어져야 하는 기록이 정말 떨어지는지 본다. 그다음부터 규칙을 하나씩 넣는다.
단계마다 정상 기록과 받지 않아야 하는 경우를 모두 판정하고, 기대와 다른 것의 수와 앞 단계에서 달라진 이름을 적는다. 규칙을 넣어서 기대에서 벗어난 것이 하나라도 있으면 멈춘다. 끝에서는 전체 크기의 정상 기록과, unit 을 더 이은 표에서도 본다.

usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/red_green_v6.py [첫 단계만이면 red]"""
import gc
import multiprocessing
import os
import sys
import types
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import edits_v6 as E                                                   # noqa: E402

WORKERS = int(os.environ.get("REIL_WORKERS", "4"))
RULES = (("partial_cases", "새 기록과 기대 답만 — 규칙은 요청서 v6 그대로"), ("image", "R1 나올 수 없는 좌표"), ("closer", "R2 뒤에 평가한 점 (7 '처음 아홉 점' · 6 '돌려준 점')"), ("late", "R2 뒤에 평가한 점 (아홉이 모두 NaN 이던 목록)"), ("wide", "R3 넘친 비"),
         ("uncounted", "R4 세지 않은 용량 표본"), ("lost_row", "R5 재평가가 실패한 행의 나머지 확인"), ("road", "R6 값이 없던 행"), ("root", "R7 제곱근의 크기"), ("gap", "R8 간격 제약의 폭"), ("failed", "R9 오류가 난 점의 값"),
         ("told", "R10 멈춘 작업의 부분 기록이 그 점에 대해 말하는 것"), ("entry", "R11 목록에 처음 든 값의 식"))
J = None


def model(upto=None):
    """그 단계까지 넣은 모형."""
    m = sys.modules["judge_model_v6"] = types.ModuleType("judge_model_v6")
    m.__file__ = str(HERE / "judge_model_v6.py")
    exec(compile(E.made("judge_model_v6.py", upto), m.__file__, "exec"), m.__dict__)
    return m


def one(job):
    """기록 하나 → (이름, 기대대로인가, 답의 글). 정상 기록은 그 이름이 말하는 일이 정말 있는지와 유효 여부까지 본다."""
    kind, k = job
    if kind == "정상":
        rec = (J.FULL if k in J.FULL else J.NORMAL)[k]()
        got, name = J.judge(rec, J.WHOLE[k]), k
        fine = J.holds(J.wanted_of(k), got) and J.SHOWS[k](J.seen_in(rec)) is True and rec["RUN_A"]["validity"]["valid"] is (k != "waves_zero" and not k.startswith("invalid_"))
    elif kind == "경우":
        name, want = J.EVERY[k][:2]
        got = J.judge(*J.build(J.EVERY[k]))
        fine = J.holds(want, got)
    else:
        name, want = (k, J.wanted_of(k)) if type(k) is str else J.EVERY[k][:2]
        rec, pin = (J.on_table(J.JOINED, J.NORMAL[k]), J.PIN_JOINED) if type(k) is str else J.build(J.EVERY[k], J.JOINED)
        got = J.judge(rec, pin)
        fine = J.holds(J.ON_JOINED.get(name, want), got)
    return name, fine, J.show(got)


def judged(jobs):
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        return pool.map(one, jobs, chunksize=1)


def word(text):
    return "거부" if "거부" in text else "보류" if "보류" in text else "받음"


def main():
    global J
    before = {}
    for step, title in RULES[:1] if sys.argv[1:] == ["red"] else RULES:
        J = model(step)
        normal, cases = judged([("정상", k) for k in J.NORMAL]), judged([("경우", i) for i in range(len(J.EVERY))])
        now = {name: (fine, said) for name, fine, said in normal + cases}
        off = [name for name, (fine, _) in now.items() if not fine]
        print(f"== {title} — " + " · ".join(f"{kind} {len(some)}: 기대대로 {sum(o[1] for o in some)} · 아닌 것 {sum(not o[1] for o in some)}" for kind, some in (("정상", normal), ("경우", cases))), flush=True)
        if not before:
            print("  지금 규칙의 답 — " + " · ".join(f"{a} {n}" for a, n in Counter(word(now[name][1]) for name in off).most_common()))
            for name in off:
                print(f"   {name}: {now[name][1]}")
        else:
            fixed, broken, other = ([n for n in now if test(before[n], now[n])] for test in (lambda a, b: b[0] and not a[0], lambda a, b: a[0] and not b[0], lambda a, b: not a[0] and not b[0] and a[1] != b[1]))
            print(f"  기대대로가 된 것 {len(fixed)}: {' · '.join(fixed)}")
            if other:
                print(f"  아직 기대와 다르지만 답이나 걸린 확인이 달라진 것 {len(other)}: {' · '.join(other)}")
            print(f"  기대에서 벗어난 것 {len(broken)}")
            assert not broken, broken
        before = now
    if len(sys.argv) > 1:
        return
    J = model()
    assert E.made("judge_model_v6.py").encode("utf-8") == (HERE / "judge_model_v6.py").read_bytes()
    far = J.PARTIAL_REFUSE + J.WIDE_REFUSE
    full, joined = judged([("정상", k) for k in J.FULL]), judged([("이은 표", k) for k in [*J.NORMAL, *(i for i, c in enumerate(J.EVERY) if c not in far)]])
    print(f"== 끝 (이 폴더의 모형) — 전체 크기의 정상 {len(full)}: 기대대로 {sum(o[1] for o in full)} · 이은 표에서 다시 {len(joined)}: 기대대로 {sum(o[1] for o in joined)}")
    assert all(fine for fine, _ in before.values()) and all(o[1] for o in full + joined)


if __name__ == "__main__":
    gc.disable()
    main()
