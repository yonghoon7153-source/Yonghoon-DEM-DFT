"""2b 구현 요청서 v6 의 계산 근거 10 — 이 판의 기록 전부를 v5 의 규칙으로도 판정해 견준 것. 구현이 아니다.

이 판의 모형이 지은 정상 기록과 받지 않아야 하는 기록을, v5 의 모형 (요청서 v5 의 근거 폴더에 커밋된 그대로) 의 판정 함수에 그대로 넣는다. v5 의 답은 둘 (받아들임 · 거부), 이 판의 답은 셋
(받음 · 보류 · 거부) 이다. 정상 기록에서 v5 가 거부한 것은 v5 의 규칙이 정상을 거부하던 것이고, 받지 않아야 하는 기록에서 v5 가 받아들인 것은 v5 의 규칙에 있던 구멍이다.

usage (저장소 뿌리에서): python3 -I -B …/against_v5.py"""
import gc
import importlib.util
import multiprocessing
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, folder=HERE):
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V5 = load("judge_model_v5", HERE.parent / "reil_opts2_impl_request_v5_20261224")
J = load("judge_model_v6")
# 구현 기준의 이름만 이 판의 것으로 바꿔 견준다 — 그대로 두면 v5 의 규칙은 HEADER 의 `implementation_basis.opts_path` 하나로 이 판의 기록을 모두 거부해, 규칙의 차이가 가려진다
V5.BASIS["opts_path"] = J.BASIS["opts_path"]
# 이 판에만 있는 확인 가운데 v5 가 어떤 이름으로도 보지 않던 것 (번호 · 이름 · 자리) — 나머지는 v5 의 확인 하나를 거부와 보류로 나눈 것이다 (요청서 §9 의 17). 새로 보는 것이 있던 이름 안에 든 것은 여기 없다
NEW = {(4, "identity", "전체 대조"), (4, "unit_verdict", "900 s 바로 아래"), (6, "row_result", "돌려준 점"), (6, "row_type", "오류의 이름"), (7, "entry_form", "오류의 이름"), (7, "partial_type", "오류의 이름"), (7, "twin_rows", "처음 아홉 점"),
       (9, "rule_record", "멈춘 wave 의 unit"), (14, "file_copy", "찾은 도구")}
RECORDS = [*J.NORMAL, *range(len(J.EVERY))]                             # 정상 기록의 이름 · 받지 않아야 하는 경우의 번호


def one(what):
    """→ (이 판의 답, v5 의 답, 이 판의 까닭, v5 의 까닭, 정상 기록이면 이 판과 v5 가 한 확인의 모음)"""
    rec, pin = (J.NORMAL[what](), J.PIN_SMALL) if type(what) is str else J.build(J.EVERY[what])
    used = (set(), set()) if type(what) is str else (None, None)
    now, was = J.judge(rec, pin, used=used[0]), V5.judge(rec, pin, used=used[1])
    return J.answers([now]), "받아들임" if all(v[0] for v in was.values()) else "거부", J.show(now), V5.show(was), used


def main():
    assert V5.PIN.keys() == J.PIN.keys() and all(V5.eq(V5.PIN[k], J.PIN[k]) and V5.eq(V5.PIN_SMALL[k], J.PIN_SMALL[k]) for k in J.PIN)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        got = pool.map(one, RECORDS, chunksize=2)
    answer = [next(k for k in ("거부", "보류", "받음") if f"{k} 1" in g[0]) for g in got]
    n = len(J.NORMAL)
    assert "거부" not in answer[:n] and "받음" not in answer[n:]
    for title, some in ((f"정상 기록 {n}", range(n)), (f"받지 않아야 하는 기록 {len(J.EVERY)}", range(n, len(RECORDS)))):
        by = Counter((got[i][1], answer[i]) for i in some)
        print(f"== {title} — " + " · ".join(f"v5 {was} → 지금 {now} {k}" for (was, now), k in sorted(by.items())))
        odd = "거부" if some.start == 0 else "받아들임"
        for i in (i for i in some if got[i][1] == odd or some.start == 0 and answer[i] == "보류"):
            name = RECORDS[i] if some.start == 0 else J.EVERY[RECORDS[i]][0]
            print(f"   {name}: v5 {got[i][3] if got[i][1] == '거부' else '받아들임'} → {got[i][2]}")
    # v5 의 거부 경우가 지금은 보류인 것 — 답만 바뀌고 여전히 받지 않는다
    old = {c[0] for c in V5.FOLDER_REFUSE + V5.DIRECT_REFUSE + V5.MORE_REFUSE + V5.V5_REFUSE}
    names = [c[0] for c in J.EVERY]
    moved = [i for i in range(n, len(RECORDS)) if names[RECORDS[i]] in old and answer[i] == "보류"]
    print(f"== v5 의 거부 경우 {len(old)} (모두 이 판에도 같은 이름으로 있다 {old <= set(names)}) — 지금도 거부 {len(old) - len(moved)} · 보류로 바뀐 것 {len(moved)}")
    for i in moved:
        print(f"   {names[RECORDS[i]]}: {got[i][2]}")
    assert old <= set(names)
    # 정상 기록 전부가 지나는 확인 (항목 · 번호 · 이름 · 자리) 을 두 판에서 견준다
    ours, theirs = (set().union(*(g[4][k] for g in got[:n])) for k in (0, 1))
    print(f"== 확인의 목록 — v5 {len(theirs)} · 이 판 {len(ours)} · v5 에만 있는 것 {len(theirs - ours)} · 이 판에만 있는 것 {len(ours - theirs)}")
    new = {v for v in ours - theirs if v[1:] in NEW}
    assert len(new) == len(NEW), sorted(NEW - {v[1:] for v in new})
    print(f"== 이 판에만 있는 이름 {len(ours - theirs)} = 새로 보는 것 {len(new)} + 있던 것을 답에 따라 나눈 것 {len(ours - theirs) - len(new)}")
    for title, some in (("v5 에만", theirs - ours), ("이 판에만 (새로 보는 것)", new), ("이 판에만 (나눈 것)", ours - theirs - new)):
        for v in sorted(some, key=str):
            print(f"   {title}: " + " ".join(str(x) for x in v if x != ""))


if __name__ == "__main__":
    gc.disable()
    main()
