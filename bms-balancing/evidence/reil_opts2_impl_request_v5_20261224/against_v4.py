"""2b 구현 요청서 v5 의 계산 근거 10 — 이 판에서 더한 거부 경우를 v4 의 모형에 넣어 본 것. 구현이 아니다.

v4 의 모형 (요청서 v4 의 근거 폴더에 커밋된 그대로) 이 지은 정상 기록에 같은 바꿈을 하고 v4 의 규칙으로 판정한다. 같은 이름의 바탕이 v4 에 없거나, 그 기록에 바꿀 칸이
없으면 넣을 수 없다. '받아들임' 은 v4 의 규칙에 있던 구멍이다. '거부' 는 v4 도 이미 막던 것이고, 이 판에서는 등록한 이름으로 걸리는지를 따로 본다.

usage (저장소 뿌리에서): python3 -I -B …/against_v4.py"""
import importlib.util
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, folder=HERE):
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V4 = load("judge_model_v4", HERE.parent / "reil_opts2_impl_request_v4_20261224")
J = load("judge_model_v5")
OURS = "called_row_told_as_not_called"                                 # 이 이름부터 끝까지와 아래 다섯이 두 창이 적지 않은 것 — 정상 기록을 실행기의 코드와 한 줄씩 견주다가, 초안을 일부러 깨 보다가,
OURS_TOO = ("memory_gap_shorter_than_the_samples_say", "memory_gap_told_as_the_deadline", "one_more_round_after_the_sample_over_the_limit", "disk_sample_of_the_memory_gap_lost",
            "tick_before_the_memory_gap_lost")                         # 한 사실의 자리를 기계로 되묻다가 (facts_v5.py --pieces) 찾았다


def one(case):
    """→ (갈래, 걸린 곳이나 넣을 수 없는 까닭)"""
    name, _, base, fn = case
    if base not in V4.NORMAL:
        return "넣을 수 없음", f"바탕 {base} 가 v4 에 없다"
    rec = V4.NORMAL[base]()
    before = pickle.dumps(rec, -1)
    assert all(v[0] for v in V4.judge(rec).values()), base
    try:
        fn(rec)
    except (KeyError, IndexError, AssertionError, StopIteration, TypeError, AttributeError, ValueError) as e:
        return "넣을 수 없음", f"바탕 {base} 에 그 자리가 없다 ({e.__class__.__name__})"
    pin, was = rec.pop("pin", V4.PIN_SMALL), pickle.loads(before)
    rec["mat"] = {k: rec["mat"].get(k, v) for k, v in was["mat"].items()}  # 재료의 칸은 v4 의 것이다 — 이 판의 도우미가 다시 지으면 파일의 크기를 다른 이름으로 담는다
    if all(V4.eq(rec[k], v) for k, v in was.items()):
        return "넣을 수 없음", f"바탕 {base} 가 바뀌지 않는다"
    got = V4.judge(rec, pin)
    assert not any(name == "unreadable" for _, _, name, *_ in got.values()), (name, got)
    return ("받아들임", "") if all(v[0] for v in got.values()) else ("거부", V4.show(got))


if __name__ == "__main__":
    names = [c[0] for c in J.V5_REFUSE]
    ours = {*names[names.index(OURS):], *OURS_TOO}
    assert ours <= set(names) and len(ours) == len(names) - names.index(OURS) + len(OURS_TOO)
    for title, some in (("두 창의 반례와 그 이웃 · 목록과 관계가 찾은 것", [c for c in J.V5_REFUSE if c[0] not in ours]), ("두 창이 적지 않은 것 · 이 판을 쓰면서 우리가 찾은 것", [c for c in J.V5_REFUSE if c[0] in ours])):
        got = [(c[0], c[2], *one(c)) for c in some]
        print(f"== {title} {len(got)} — v4 의 규칙이 받아들임 {sum(g[2] == '받아들임' for g in got)} · 거부 {sum(g[2] == '거부' for g in got)} · 넣을 수 없음 {sum(g[2] == '넣을 수 없음' for g in got)}")
        for name, base, kind, why in got:
            print(f"   {kind:<4} {name} (바탕 {base})" + (f" — {why}" if why else ""))
