"""고침을 메모리에서만 넣은 모형 전체를, 등록해 둔 기대값과 견준다 — 정상 기록이 이름대로의 일을 하고 기대한 답을 받는가 · 거부와 보류의 경우가 적힌 번호와 이름에서 걸리는가.
쓰는 법: python3 -I -B fixed_model_v6.py <묶음> <normals|cases|full>   (작업자 넷)
  묶음: coordinates_only 짓는 쪽의 좌표만 고침 · b1_only [C] CP-B1 의 확인만 넣고 좌표는 그대로 · b1_b2 [C] CP-B1 · CP-B2 (와 같은 까닭의 NaN 자리) 와 좌표 · agy [A] CP-IF1 의 한 자리와 CP-IF2 · all 모두"""
import gc
import multiprocessing as mp
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixes_v6 as X                                       # noqa: E402
from harness_v6 import model_with, said                    # noqa: E402

WHICH, WHAT = sys.argv[1:3]
SETS = {"coordinates_only": [X.B1[0]] + X.MADE, "b1_only": X.B1, "b1_b2": X.B1 + X.B2 + X.NAN + X.MADE, "agy": X.ONE_PLACE + X.LOST_ROW,
        "all": X.B1 + X.B2 + X.NAN + X.IF1 + X.ONE_PLACE + X.LOST_ROW + X.MADE}
EDITS = SETS[WHICH]
M = model_with(*{e[0]: e for e in EDITS}.values())
KEYS = {"normals": sorted(M.NORMAL), "cases": list(range(len(M.EVERY))), "full": sorted(M.FULL)}[WHAT]


def one(k):
    try:
        if WHAT == "cases":
            case = M.EVERY[k]
            rec, pin = M.build(case)
            got = M.judge(rec, pin)
            return case[0], M.holds(case[1], got), f"기대 {case[1]}", said(got)
        rec = (M.FULL if WHAT == "full" else M.NORMAL)[k]()
        got = M.judge(rec, M.WHOLE[k])
        ok = M.holds(M.wanted_of(k), got) and rec["RUN_A"]["validity"]["valid"] is (k != "waves_zero" and not k.startswith("invalid_"))
        return k, ok and M.SHOWS[k](M.seen_in(rec)) is True, f"기대 {M.wanted_of(k) or '받음'} · 이름이 말하는 일 {M.SHOWS[k](M.seen_in(rec))}", said(got)
    except Exception as e:                                 # noqa: BLE001 — 짓지 못한 것도 이름과 함께 적는다
        name = M.EVERY[k][0] if WHAT == "cases" else k
        return name, False, "짓거나 보다가 멈춤", f"{type(e).__name__}: {e}"[:260]


if __name__ == "__main__":
    t = time.time()
    gc.disable()
    with mp.get_context("fork").Pool(4) as pool:
        got = list(pool.imap(one, KEYS, chunksize=2))
    bad = [g for g in got if not g[1]]
    print(f"{WHICH} · {WHAT} {len(got)} · 기대대로 {len(got) - len(bad)} · 아닌 것 {len(bad)} · {time.time() - t:.0f} s")
    for n, _, want, out in bad:
        print(f"  {n}\n      {want[:300]}\n      나온 답: {out[:300]}")
