"""2b 구현 요청서 v6 의 정정 기록 2 (원장 §241 AM1) — 정정 기록의 근거 폴더에서 이 폴더로 가는 바꾸기 모두. 구현이 아니다. 표준 라이브러리만 쓴다.

앞 폴더의 파일에 아래 바꾸기를 넣은 것이 이 폴더의 파일과 바이트까지 같은지 본다. 하나라도 다르면 0 이 아닌 값으로 끝난다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231/edits2_v6.py [--write]"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "reil_opts2_impl_correction_v6_20261230"
NAME, NEW = "finished_notice_lost_in_the_queue", "invalid_finished_notice_lost_in_the_queue"
SAME = ("loop_v6.py", "field_table_v6.py", "copies_v6.py", "facts_v6.py", "replay_v6.py", "filter_v6.py", "random_runs_v6.py", "cases_v6.py",
        "checks_table_v6.py")      # 바이트까지 그대로 옮긴 도구

# (파일, 까닭, 옛 글, 새 글, 그 글이 나오는 수)
EDITS = [
    ("judge_model_v6.py", "판정 규칙 — 끝내지 못한 행에 사유가 없으면 무결성 오류다 (실행기 :1415–1417)",
     '''    """완료 행 하나의 구조적 오류의 글 (reil_c4a_run.py:1327) — 계획과 다른 신원은 5 가 먼저 거부하므로 여기서는 나오지 않는다."""
    term, n, w, a, b = (r.get(k) for k in ("termination", "n_eval", "wall", "t_start", "t_end"))
''',
     '''    """행 하나의 구조적 오류의 글 (완료 행은 reil_c4a_run.py:1327) — 계획과 다른 신원은 5 가 먼저 거부하므로 여기서는 나오지 않는다. 끝내지 못한 행은 사유가 없을 때만 오류다 (:1415–1417) —
    완료 통지를 큐가 잃고 wave 가 중지 없이 끝나면 그렇게 남는다 (reil_c4_monitor.py:203–205)."""
    if r["state"] != "COMPLETED":
        why = r.get("interrupt_reason")
        return [] if type(why) is str and why else [f"{r['state']} 의 interrupt_reason {why!r}"]
    term, n, w, a, b = (r.get(k) for k in ("termination", "n_eval", "wall", "t_start", "t_end"))
''', 1),
    ("judge_model_v6.py", "판정 규칙 — 오류가 있는 작업에 그런 행을 넣는다",
     '''    bad = {u: {r["task_id"] for r in pa[u] if r["state"] == "COMPLETED" and not row_ok(r, t0[u])[1]} for u in order}
''',
     '''    bad = {u: {r["task_id"] for r in pa[u] if (not row_ok(r, t0[u])[1] if r["state"] == "COMPLETED" else broken_told(r))} for u in order}
''', 1),
    ("judge_model_v6.py", "판정 규칙 — 정당한 미완에서 그런 행을 뺀다",
     '''            "legit_incomplete": [r["task_id"] for r in pa[u] if r["state"] != "COMPLETED"]} for u in order}))''',
     '''            "legit_incomplete": [r["task_id"] for r in pa[u] if r["state"] != "COMPLETED" and r["task_id"] not in bad[u]]} for u in order}))''', 1),
    ("judge_model_v6.py", "기록을 짓는 쪽 — 무결성 기록의 글",
     '''    if r["state"] != "COMPLETED":
        return [], []
    p4, broken, wall, span''',
     '''    if r["state"] != "COMPLETED":
        return [], broken_told(r)
    p4, broken, wall, span''', 1),
    ("judge_model_v6.py", "기록을 짓는 쪽 — 정당한 미완",
     '''"structural": errs, "legit_incomplete": [r["task_id"] for r in rs if r["state"] != "COMPLETED"]}''',
     '''"structural": errs, "legit_incomplete": [r["task_id"] for r in rs if r["state"] != "COMPLETED" and not defects(r)[1]]}''', 1),
    ("judge_model_v6.py", "기록이 보이는 것 — 무효이고 까닭은 행 무결성이다",
     f'''    "{NAME}": lambda v: not v.text and not v.why and v.n ==''',
     f'''    "{NAME}": lambda v: not v.text and v.why == "ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit ['rho|A0|2'] (전체 1)" and v.n ==''', 1),
    ("judge_model_v6.py", "이름 — 정상 기록 하나 · 등록한 답 · 보이는 것 · 그것을 바탕으로 쓰는 경우 다섯", f'"{NAME}"', f'"{NEW}"', 8),
]


def main(argv):
    bad, made = 0, {}
    for name, why, a, b, n in EDITS:
        text = made.setdefault(name, (OLD / name).read_text(encoding="utf-8"))
        assert text.count(a) == n, (name, why, text.count(a))
        made[name] = text.replace(a, b)
        print(f"{name}: {why} ({n} 곳)")
    for name in SAME:
        made[name] = (OLD / name).read_text(encoding="utf-8")
    for name, text in made.items():
        p, data = HERE / name, text.encode("utf-8")
        if argv == ["--write"]:
            p.write_bytes(data)
        same = p.is_file() and p.read_bytes() == data
        bad += not same
        print(f"  {name}: {'앞 폴더와 같은 바이트' if name in SAME else '바꾸기를 넣은 것과 같다'} {same} · {len(data)} B · sha256 {hashlib.sha256(data).hexdigest()}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
