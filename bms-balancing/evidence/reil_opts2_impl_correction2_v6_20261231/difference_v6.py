"""2b 구현 요청서 v6 의 정정 기록 2 (원장 §241 AM1) — 이 폴더의 모형과 정정 기록의 모형을 등록한 기록 모두에서 견준 것. 구현이 아니다.

정상 기록 · 받지 않아야 하는 경우 · 전체 크기의 정상 기록을 두 모형으로 저마다 지어, 내용이 다른 것과 답이 다른 것을 모두 적는다. 새로 지은 기록을 앞의 판정 함수에도 넣고, 앞의 모형이 지은 것을
지금의 판정 함수에도 넣는다 (규칙이 없으면 떨어지는가 · 옛 기록을 더는 받지 않는가).
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231/difference_v6.py"""
import gc
import importlib.util
import marshal
import multiprocessing
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEFORE = HERE.parent / "reil_opts2_impl_correction_v6_20261230"
NAME, NEW = "finished_notice_lost_in_the_queue", "invalid_finished_notice_lost_in_the_queue"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


assert (HERE / "loop_v6.py").read_bytes() == (BEFORE / "loop_v6.py").read_bytes()      # 감시 고리의 모사는 그대로다
WAS = load("judge_model_before", BEFORE / "judge_model_v6.py")
J = load("judge_model_v6", HERE / "judge_model_v6.py")
RECORDS = [*J.NORMAL, *J.FULL, *range(len(J.EVERY))]


def cells(a, b, at=""):
    """두 값에서 다른 칸의 자리."""
    if type(a) is dict and type(b) is dict:
        return [v for k in sorted({*a, *b}) for v in (cells(a[k], b[k], f"{at}.{k}") if k in a and k in b else [f"{at}.{k}"])]
    if type(a) is list and type(b) is list and len(a) == len(b):
        return [v for i, (x, y) in enumerate(zip(a, b)) for v in cells(x, y, f"{at}[{i}]")]
    return [] if marshal.dumps(a, 2) == marshal.dumps(b, 2) else [at]


def both(what):
    """→ (이름, 앞의 모형이 지은 기록, 지금 모형이 지은 기록, 고정값)"""
    if type(what) is str:
        old = NAME if what == NEW else what
        return what, (WAS.FULL if what in J.FULL else WAS.NORMAL)[old](), (J.FULL if what in J.FULL else J.NORMAL)[what](), J.WHOLE[what]
    (a, _), (b, pin) = WAS.build(WAS.EVERY[what]), J.build(J.EVERY[what])
    return J.EVERY[what][0], a, b, pin


def one(what):
    name, a, b, pin = both(what)
    return name, cells(a, b), [J.show(f(rec, pin)) for f, rec in ((WAS.judge, a), (J.judge, b), (WAS.judge, b), (J.judge, a))]


def main():
    assert all(WAS.eq(WAS.PIN[k], J.PIN[k]) for k in J.PIN) and [(c[0], c[1]) for c in WAS.EVERY] == [(c[0], c[1]) for c in J.EVERY]
    assert [NEW if n == NAME else n for n in WAS.NORMAL] == [*J.NORMAL] and {NEW if n == NAME else n: v for n, v in WAS.WAITS.items()} == J.WAITS
    assert {k: str(v) for k, v in WAS.HOLD.items()} == {k: str(v) for k, v in J.HOLD.items()}
    print(f"이름과 등록한 답: 정상 {len(J.NORMAL)} · 경우 {len(J.EVERY)} — 이름 하나가 바뀐 것 말고는 차례까지 같다. 보류인 확인 {len(J.HOLD)} 의 글도 같다")
    valid = [n for n in J.NORMAL if not (n == "waves_zero" or n.startswith("invalid_"))]
    print(f"유효한 실행 {len(valid)} · 유효하지 않지만 앞뒤가 맞는 것 {len(J.NORMAL) - len(valid)}")
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        got = pool.map(one, RECORDS, chunksize=2)
    changed = [g for g in got if g[1]]
    print(f"두 모형으로 지은 기록 {len(got)} — 내용이 다른 것 {len(changed)} · 답이나 걸린 확인이 다른 것 {sum(g[2][0] != g[2][1] for g in got)}")
    for name, where, (was, now, crossed, back) in changed:
        print(f" {name}")
        print(f"   다른 칸 {len(where)}: " + " · ".join(f"{k} {v}" for k, v in Counter(w.split('.')[1].split('[')[0] for w in where).items()))
        print(f"   앞의 모형이 지은 것 — 앞의 판정 {was}")
        print(f"                         지금 판정 {back}")
        print(f"   지금 모형이 지은 것 — 앞의 판정 {crossed}")
        print(f"                         지금 판정 {now}")
    rest = [g for g in got if not g[1]]
    assert all(len(set(g[2])) == 1 for g in rest)
    print(f"나머지 {len(rest)} 은 바이트까지 같은 기록이고, 두 판정의 답과 걸린 확인도 같다")


if __name__ == "__main__":
    gc.disable()
    main()
