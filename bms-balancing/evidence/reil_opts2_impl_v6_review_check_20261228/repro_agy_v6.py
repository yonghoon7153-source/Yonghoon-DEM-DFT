"""[A] REIL-COBYQA-OPTS-IMPL-v6 의 지적 셋을 우리 모형으로 다시 확인한다. 회신의 글에서 새로 짠 것이고, 회신의 파일은 읽지 않는다.
쓰는 법: python3 -I -B repro_agy_v6.py [절 …]   절 = 1 CP-IF1 · 2 CP-IF2 · 3 CP-N1  (없으면 모두). 고침을 넣었을 때 등록한 기록의 답이 달라지는지는 fixed_model_v6.py 가 본다."""
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness_v6 as H                                      # noqa: E402
from fixes_v6 import LOST_ROW, ONE_PLACE                       # noqa: E402  우리가 해 본 고침 (구현이 아니다 — 첫 단계에서 시험부터 쓴다)

J, NORMAL, said, forged = H.J, H.NORMAL, H.said, H.forged
fixed = H.judge_with(*ONE_PLACE, *LOST_ROW)


def both(text, rec):
    print(f"  {text}\n      지금    {said(J.judge(rec))}\n      고친 뒤 {said(fixed(rec))}")


def if1():
    print("1. CP-IF1 — 회신이 든 다섯 기록 가운데 넷 (셋째는 짓지 않고 판정기의 줄로 읽었다). 앞의 셋은 실제로 생길 수 없으므로 (memory_v6.py) 거부가 맞고, 마지막만 고칠 자리다")
    a, b = "last_wave_not_started", "row_misjudged_for_lack_of_memory"
    left = NORMAL[a]()["SUPERVISOR_A"][-1]["remaining"]
    both(f"(1) 남은 시간을 {left!r} 로 적음", forged(a, J.reword(f"남은 측정 시간 {left:.3f} s", f"남은 측정 시간 {left!r} s")))
    old = NORMAL[b]()
    tid = int(re.search(r"task (\d+): ", next(ln["global_stop"] for ln in old["SUPERVISOR_A"] if ln.get("global_stop")))[1])
    row = next(r for rs in old["STORE_A"]["phase_a"].values() for r in rs if r["task_id"] == tid)
    both("(2) 멀쩡한 c 를 수가 아니라고 적음", forged(b, J.reword("판정 함수 예외 MemoryError: ", f"적격인데 c 가 유한한 수가 아니다 ({row['wall'] / row['n_eval']!r})")))
    both("(4) '하한에서 뺀 wall 1' 로 적음", forged("unit_first_seen_whole_after_900_s", J.reword("하한에서 뺀 wall 0", "하한에서 뺀 wall 1")))
    late = "late_first_disk_sample_after_a_whole_wave"

    def over(free=None, new=None):
        def f(rec):
            k = next(i for i, ln in enumerate(rec["SUPERVISOR_A"]) if str(ln["global_stop"]).startswith("디스크 첫 표본 지연"))
            ln = rec["SUPERVISOR_A"][k]
            v = ln["samples"]["disk"][-1]["value"]
            v = ln["samples"]["disk"][-1]["value"] = [v[0] if new is None else new, v[1] if free is None else free]
            for res in (rec["OPERATION"]["waves"][k]["resources"], next(w["resources"] for w in rec["RESOURCES"]["waves"] if w["wave"] == ln["wave"])):
                res.update(disk_new_max=v[0], disk_free_min=v[1])
        return f
    lim = next(ln["limits"] for ln in NORMAL[late]()["SUPERVISOR_A"])
    both("바탕 그대로 — 디스크 표본이 15 s 를 넘겨 늦어 멈춘 정상 기록", NORMAL[late]())
    both("(5) 그 표본의 빈 자리가 한도보다 1 B 작은데 사후 검사에 적히지 않음", forged(late, over(free=lim["disk_free"] - 1)))
    both("(5) 그 표본의 새 산출이 한도보다 1 B 큰데 사후 검사에 적히지 않음", forged(late, over(new=lim["disk_new"] + 1)))


def failed_row(rec):
    return next(r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r.get("reeval_error"))


def on_it(**cells):
    def f(rec):
        J.on_row(rec, failed_row(rec)["task_id"], lambda r: [r.__setitem__(k, v(r) if callable(v) else v) for k, v in cells.items()])
    return f


FORGED = [("회신의 보기 — x[1] 상자 밖 · fun 음수 · nfev · status · n_out_PE 를 함께", dict(x=lambda r: [r["x"][0], 999.0, *r["x"][2:]], fun=-1.0, nfev=99999, status=999, n_out_PE=123)),
          ("x[1] 만 상자 밖", dict(x=lambda r: [r["x"][0], 999.0, *r["x"][2:]])), ("fun 만 음수", dict(fun=-1.0)), ("nfev 만 하나 많음", dict(nfev=lambda r: r["nfev"] + 1)),
          ("status 만 999", dict(status=999)), ("n_out_PE 만 123", dict(n_out_PE=123)), ("등급만 바꿈", dict(feasibility_class="infeasible")),
          ("라벨 오류를 더함", dict(label_error=lambda r: dict(r["reeval_error"], stage="label")))]


def if2():
    print("2. CP-IF2 — 끝자리 좌표에서 재평가만 실패한 행의 나머지 칸")
    for base in ("reevaluation_failed_on_an_edge", "reevaluation_of_a_ratio_failed_on_an_edge"):
        print(f" {base}")
        both("바탕 그대로", NORMAL[base]())
        for text, cells in FORGED:
            both(text, forged(base, on_it(**cells)))


def n1():
    print("3. CP-N1 — tests/test_c4a_callcount.py 의 열 줄에 `-B` 를 더한 바이트 (글로만 읽었다)")
    src = (H.REPO / "bms-balancing/tests/test_c4a_callcount.py").read_text(encoding="utf-8")
    lines, want = src.split("\n"), "60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da"
    for place in ("뒤", "앞"):
        out = list(lines)
        for n in (38, 44, 179, 197, 256, 275, 541, 599, 643, 729):
            q = "'-I'" if "'-I'" in out[n - 1] else '"-I"'
            assert out[n - 1].count(q) == 1
            out[n - 1] = out[n - 1].replace(q, f"{q}, {q.replace('I', 'B')}" if place == "뒤" else f"{q.replace('I', 'B')}, {q}")
        b = "\n".join(out).encode()
        print(f"  `-I` {place}에 넣음: {len(b):,} B {hashlib.sha256(b).hexdigest()} — 요청서 §6-2 의 값과 같음 {hashlib.sha256(b).hexdigest() == want}")


if __name__ == "__main__":
    for k in sys.argv[1:] or "123":
        {"1": if1, "2": if2, "3": n1}[k]()
        print()
