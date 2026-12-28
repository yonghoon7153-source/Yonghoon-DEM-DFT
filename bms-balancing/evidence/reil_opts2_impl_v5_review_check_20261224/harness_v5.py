"""요청서 v5 의 두 창 회신 (원장 §231) 을 다시 확인하는 틀. 구현이 아니다.

- 불러 쓰는 것은 요청서 v5 의 근거로 커밋한 우리 모형 (evidence/reil_opts2_impl_request_v5_20261224) 뿐이다. 고친 판정과 고친 짓는 쪽은 그 글을 메모리에서만 바꾼 것이라 커밋된 모형은 그대로다.
- 실행기 · 감시 모듈 · launcher · 시험 · 재구축한 환경 · 검토자의 파일은 부르지 않는다. 파일을 쓰지 않는다.
- 저장소의 자리는 이 파일에서 셋 위다 (`REPO` 환경 변수로 바꿀 수 있다)."""
import importlib.util
import os
import re
import sys
import types
from pathlib import Path

REPO = Path(os.environ.get("REPO") or Path(__file__).resolve().parents[3])
TOOLS = REPO / "bms-balancing/evidence/reil_opts2_impl_request_v5_20261224"
SRC, LOOP_SRC = ((TOOLS / f"{n}.py").read_text(encoding="utf-8") for n in ("judge_model_v5", "loop_v5"))
GEN_MARK = "# ================================================================ 4. "      # 모형의 1–3 절이 판정이고 4 절부터가 기록을 짓는 쪽이다


def load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = load("judge_model_v5")
F = load("facts_v5")
L, NORMAL, FULL = J.LOOP, J.NORMAL, J.FULL
CASES = [*J.FOLDER_REFUSE, *J.DIRECT_REFUSE, *J.MORE_REFUSE, *J.V5_REFUSE]


def edited(text, edits):
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old[:100])
        text = text.replace(old, new)
    return text


def made(name, path, text):
    mod = types.ModuleType(name)
    mod.__file__ = str(TOOLS / path)
    exec(compile(text, name, "exec"), mod.__dict__)
    return mod


def judge_with(*edits, loop=()):
    """판정 쪽의 글만 고친 판정 함수 (loop = 관계의 글)."""
    mod = made("judge_only", "judge_model_v5.py", edited(SRC.split(GEN_MARK)[0], edits))
    mod.LOOP = made("loop_only", "loop_v5.py", edited(LOOP_SRC, loop)) if loop else L
    return mod.judge


def maker(*loop_edits):
    """기록을 짓는 쪽의 글만 고친 모형 — 판정은 부르는 쪽이 커밋된 모형으로 한다. 짓는 쪽의 스스로 보기는 끈다 (실행기가 낼 수 있는데 모형이 정상으로 보지 않는 기록을 지으려는 것이다)."""
    mod = made("made_judge", "judge_model_v5.py", SRC)
    mod.LOOP, mod.audit = made("made_loop", "loop_v5.py", edited(LOOP_SRC, loop_edits)), lambda rec: []
    return mod


def ok(got):
    return all(v[0] for v in got.values())


def first(got):
    return " · ".join(f"{k} {v[1]} {v[2]}" + (f" ({v[3]})" if v[3] else "") for k, v in got.items() if not v[0]) or "받아들임"


def rehashed(rec, base):
    """바뀐 파일의 대체 해시와 그 사본 · 끝 기록의 해시까지 새로 맞춘다 (실제 파일로 만들 때와 같은 차례 · 크기는 그대로 둔다 — 같은 길이의 값으로 바꾼 것으로 본다)."""
    names = [n for n in J.RECORDED if not J.eq(rec[n[:-5]], base[n[:-5]])]
    for n in names:
        v = J.HASHES[n] + "′"
        rec["mat"]["rec_sha"][n] = rec["END_RECORD"]["records_before_end"]["files"][n] = rec["RUN_A"]["record"]["files"][n] = v
        if n == "STORE_A.json":
            for f in ("END_RECORD", "RUN_A"):
                rec[f]["store_publish"].update(sha256=v)
    if not J.eq(rec["END_RECORD"], base["END_RECORD"]):
        rec["mat"]["rec_sha"]["END_RECORD.json"] = rec["RUN_A"]["record"]["files"]["END_RECORD.json"] = J.HASHES["END_RECORD.json"] + "′"
    return rec


def changed(base, tid, fn):
    """작업 하나의 행을 두 파일에서 함께 바꾸고 해시까지 맞춘 기록."""
    rec = J.clone(base)
    J.on_row(rec, tid, fn)
    return rehashed(rec, base)


def cells(base, rec):
    return F.diff({k: v for k, v in base.items() if k != "mat"}, {k: v for k, v in rec.items() if k != "mat"})


def rows_of(rec):
    return [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs]


def edge(r):
    """돌려준 점이, 축척을 되돌린 아래 끝이 상자의 끝과 마지막 자리에서 다른 네 좌표에 놓였는가 (요청서 §4-7 의 6)."""
    return r["x"] is not None and any(v == 0.5 * (b + a) - 0.5 * (b - a) != a for v, a, b in zip(r["x"], *J.box_of(r["region"])))


# ================================================================ 셋째 결과 '보류' 를 넣은 판정 (원장 §231 의 AI1 · AI2 를 미리 재 본 것 — 채택은 1저자가 정한다)
# 1. 한 확인에 정확한 부분과 우리가 고른 폭이 함께 든 것을 둘로 나눈다. 나누기만 하면 받는 것과 거부하는 것이 그대로다.
SPLIT = (
    ('    need("launcher_copy", "기다린 시간", type(wait) is type(top) is float and sum(TIMES[k] for k in ("prep", "measure", "clean", "record")) <= top <= TIMES["child_wait"]\n'
     '         and (wait >= top - 0.001 if child["timed_out"] is True else wait >= life - 0.001 and (stuck or wait <= life + LEFT_OVER_S)))',
     '    need("launcher_copy", "기다린 시간", type(wait) is type(top) is float and top <= TIMES["child_wait"]\n'
     '         and (wait >= top - 0.001 if child["timed_out"] is True else wait >= life - 0.001))\n'
     '    need("launcher_copy", "기다린 시간의 위쪽", child["timed_out"] is True or stuck or wait <= life + LEFT_OVER_S)\n'
     '    need("launcher_copy", "기다리는 한도의 아래쪽", sum(TIMES[k] for k in ("prep", "measure", "clean", "record")) <= top)'),
    ('    need("output_size", "줄지 않음", all(v[0] >= 0 for v in told) and ends[-2][0] >= err["bytes"])',
     '    need("output_size", "stderr 보다 작지 않음", ends[-2][0] >= err["bytes"])\n    need("output_size", "줄지 않음", all(v[0] >= 0 for v in told))'),
    ('    need("launcher_copy", "메모리", type(meta["child_maxrss_kib"]) is int and (stuck or most <= 5 * 1024 * meta["child_maxrss_kib"] + LEFT_OVER_B))',
     '    need("launcher_copy", "메모리의 형", type(meta["child_maxrss_kib"]) is int)\n    need("launcher_copy", "메모리", stuck or most <= 5 * 1024 * meta["child_maxrss_kib"] + LEFT_OVER_B)'),
    ('    need("deadline_copy", "준비의 끝", 0 <= dl["t_run0"] - dl["t_a0"] - h["prepare_elapsed_s"] <= LOOP.SOON)',
     '    need("deadline_copy", "준비의 끝", 0 <= dl["t_run0"] - dl["t_a0"] - h["prepare_elapsed_s"])\n    need("deadline_copy", "준비의 끝의 위쪽", dl["t_run0"] - dl["t_a0"] - h["prepare_elapsed_s"] <= LOOP.SOON)'),
    ('    if num(r["t_start"]) and num(r["t_end"]) and r["cpu"] > r["t_end"] - r["t_start"] + LOOP.SOON:\n        return False\n', ''),
    ('    need("row_type", "수와 점", numbers_ok(r, e, boxes[x["region"]]))',
     '    need("row_type", "수와 점", numbers_ok(r, e, boxes[x["region"]]))\n'
     '    need("row_type", "프로세서 시간", not (num(r["t_start"]) and num(r["t_end"]) and r["cpu"] > r["t_end"] - r["t_start"] + LOOP.SOON))'),
    ('    need(tag + "no_call_error", "", not called_by(r["stop_error" if partial else "error"]))',
     '    fault = r["stop_error" if partial else "error"]\n    before = partial and fault["type"] == "MemoryError"      # 목적함수에 들어와 평가를 세기 바로 앞에서 메모리가 모자랄 수 있다 (reil_c4_h.py:824–825)\n'
     '    need(tag + "no_call_error", "", not called_by(dict(fault, traceback=[]) if before else fault))\n'
     '    need(tag + "no_call_error", "세기 앞의 메모리 오류", not before or not called_by(fault))'),
)
# 2. 새 자리 — 끝자리가 갈리는 네 좌표에서 두 수가 다름 (폭 1e-9 를 없앤다) · 거기서 재평가만 오류 · 900 s 바로 아래에서 끝난 unit
NEAR = 10.0
ADDED = (
    ('or edge and num(r["fun"]) and num(r["value"]) and abs(r["fun"] - r["value"]) <= SAME_POINT * r["value"]', 'or edge and num(r["fun"]) and num(r["value"])'),
    ('    need("row_result", "두 번 적힌 수", e or same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))',
     '    need("row_result", "두 번 적힌 수", e or same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))\n    need("row_result", "끝자리 좌표의 두 수", e or eq(r["fun"], r["value"]))'),
    ('    need("row_result", "재평가의 오류", same(r, "reeval_error", None))',
     '    lost = not e and r.get("reeval_error") is not None and fault_ok(r["reeval_error"], "reeval") and r["value"] is r["components"] is None and any(v == 0.5 * (b + a) - 0.5 * (b - a) != a for v, a, b in zip(r["x"], *boxes[x["region"]]))\n'
     '    need("row_result", "재평가의 오류", lost or same(r, "reeval_error", None))\n    need("row_result", "끝자리 좌표의 재평가 오류", not lost)\n    if lost:\n        return o'),
    ('            need("unit_verdict", "행의 시각", u in unfinished or v["p5"] in (p5_told(pa[u], ln["t0"])[0], "UNDETERMINED"))',
     '            need("unit_verdict", "행의 시각", u in unfinished or v["p5"] in (p5_told(pa[u], ln["t0"])[0], "UNDETERMINED"))\n'
     f'            need("unit_verdict", "900 s 바로 아래", v["p5"] != "WITHIN_900" or max(r["t_end"] for r in pa[u]) - ln["t0"] - min(r["t_start_rel"] for r in pa[u]) <= LIMIT_S - {NEAR})'),
)
# 3. 식을 고치는 셋 — 정리 마감 (기록을 쓴 시간과 끝내는 시간을 더한다) · 감시를 준비한 시간 (첫 표본에서 되살린다) · 쉬지 않는 작업자 (쉰 시간과 갇힌 시간을 따로 센다)
EXACT = (
    ('dl["t_a0"] + wait <= dl["D_clean"])', 'dl["t_a0"] + wait <= dl["D_clean"] + (rows["final_snapshot"] - dl["t_rec0"]) + 1.5)'),
    ('        told, since = float(late[2]), valid[late[1]] or 0.0\n',
     '        began = {n: next((x["t_after"] - x["gap_since_valid"] for x, name in order if name == n), 0.0) for n in valid}\n'
     '        since = {n: began[n] if t is None else t for n, t in valid.items()}\n        told, since, memory = float(late[2]), since[late[1]], since["메모리"]\n'),
    ('since + told - (valid["메모리"] or 0.0) <= top["메모리"] + half', 'since + told - memory <= top["메모리"] + half'),
)
LOOSE = (("v.was_read(free) if last is None", "v.was_read(free + SOON) if last is None"),)
JUDGE3 = judge_with(*SPLIT, *ADDED, *EXACT, loop=LOOSE)
CHOSEN = tuple(("loop_relation", n) for n in L.WITH_A_WIDTH) + (       # 어긋나면 '거부' 가 아니라 '보류' 인 확인 — 코드가 보장하지 않고 우리가 고르거나 지난 실행에서 본 것
    ("output_size", "돌아온 행의 수"), ("output_size", "끝 기록을 쓰기 전"), ("output_size", "줄지 않음"), ("row_type", "경고와 평가 수"), ("partial_type", "경고와 평가 수"), ("row_type", "프로세서 시간"),
    ("twin_rows", "다른 시작점의 같은 점"), ("launcher_copy", "기다린 시간의 위쪽"), ("launcher_copy", "기다리는 한도의 아래쪽"), ("launcher_copy", "메모리"), ("launcher_copy", "정리 마감"), ("partial_no_call_error", "세기 앞의 메모리 오류"), ("deadline_copy", "마지막 반환 뒤"),
    ("deadline_copy", "준비의 끝의 위쪽"), ("loop_relation", "깨진 큐"))
NEW = (("row_result", "끝자리 좌표의 두 수"), ("row_result", "끝자리 좌표의 재평가 오류"), ("unit_verdict", "900 s 바로 아래"))


class Names(frozenset):
    """확인을 (이름, 자리) 로 고르는 묶음 — 항목과 번호는 보지 않는다."""

    def __contains__(self, key):
        return frozenset.__contains__(self, tuple(key[2:]))


HOLD = Names((*CHOSEN, *NEW))


def decide(rec, pin=J.PIN_SMALL):
    """→ ('거부' | '보류' | '받음', 까닭). 보류의 확인을 빼고도 거짓이면 거부이고, 넣어야 거짓이면 보류다 (자동 인계 0 · 1저자가 본다)."""
    got = JUDGE3(rec, pin, HOLD)
    if not ok(got):
        return "거부", first(got)
    got = JUDGE3(rec, pin)
    return ("받음", "") if ok(got) else ("보류", first(got))
