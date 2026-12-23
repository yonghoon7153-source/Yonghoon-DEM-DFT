"""2b 구현 요청서 v3 의 계산 근거 2 — 칸 표 (AF4). 구현이 아니다.

두 새 항목이 읽는 기록 여섯 (STORE_A · ROWS_A · SUPERVISOR_A · HEADER · END_RECORD · RULE_A) 의 **모든 칸** 을 하나씩 셋으로 바꿔 (값 · 형 · 빠짐) 어느 확인이 거부하는지 적는다.
거부하지 않는 칸에는 까닭이 있어야 한다 — 까닭이 없는 칸이 하나라도 있으면 이 계산은 실패한다. 그다음 확인을 하나씩 뺀 판정기를 이 표와 judge_model_v3.py 의 경우들이 알아채는지 센다.

바꾸는 법: 행의 칸은 STORE_A 와 ROWS_A 에서, 부분 기록의 칸은 감시 줄까지 세 곳에서 함께 바꾼다. 그 밖은 그 칸만 바꾼다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v3_20261223/field_table_v3.py [--write]
--write 는 표를 FIELD_TABLE_v3.json 으로 적는다. 없으면 커밋된 표와 같은지 본다."""
import functools
import gc
import importlib.util
import json
import multiprocessing
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("judge_model_v3", HERE / "judge_model_v3.py")
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
TABLE = HERE / "FIELD_TABLE_v3.json"
JUDGE_V3 = J.BMS / "docs" / "REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt"

# ================================================================ 1. 칸 — (파일, 어느 것, 경로) 와 그 자리
FILES = {"STORE_A": ("start_match", "options_binding"), "ROWS_A": ("start_match",), "SUPERVISOR_A": ("start_match",), "HEADER": ("options_binding",),
         "END_RECORD": ("start_match", "options_binding"), "RULE_A": ("options_binding",)}
BASES = ("stopped", "no_call_row", "last_wave_not_started", "stop_rule_event", "stopped_after_all_rows_finished", "stopped_no_call_partial")
LOOKED_FILES = {"STORE_A.json", "ROWS_A.json", "HEADER.json", "RULE_A.json"}
KINDS = ("값", "형", "빠짐")


def norm(k, parent):
    if re.fullmatch(r"[A-Za-z_]+\|A\d\|\d+", k):
        return "<unit>"
    if re.fullmatch(r"\d+", k):
        return "<번호>"
    if parent in ("passed", "options_received"):
        return "<옵션>"
    if k in LOOKED_FILES and parent == "files":
        return k
    return "<파일>" if "/" in k or re.search(r"\.(json|jsonl|txt|py|npy|xlsx)$", k) else k


def label(d, key, rec):
    """같은 경로라도 뜻이 다른 것 — 행은 상태와 종류 · 감시 줄과 규칙 기록은 부른 것인가 · unit 의 판정은 완료인가."""
    if "state" in d:
        if d["state"] != "COMPLETED":
            if "structural_partial" in d:
                return "중단 · 부분 기록" if d["structural_partial"].get("n_eval") else "중단 · 부분 기록 (평가 0)"
            return "시작 안 함" if d["state"] == "NOT_STARTED" else "중단 · 돌려받지 못함"
        den = d["unit"].split("|")[:2] in (["J_V", "A0"], ["J_D", "A0"]) and d["run_id"] == 0
        return "완료 · 평가 0" if d["n_eval"] == 0 else "완료 · ρ" if d["objective"] == "rho" else "완료 · 분모가 된 행" if den else "완료 · 그 밖"
    if "supervise_called" in d:
        return "부른 wave" if d["supervise_called"] is True else "부르지 않은 wave"
    if key == "units" and set(d) == {"p4_ok", "p5"}:
        return "미완 unit" if d["p5"] == "INCOMPLETE" else "완료 unit"
    return None


def walk(o, path, keys, lab, out, parent=None):
    if isinstance(o, dict):
        for k, v in o.items():
            p, q = path + (norm(k, path[-1] if path else None),), keys + (k,)
            here = label(v, path[-1] if path else None, None) if isinstance(v, dict) and path and path[-1] == "units" else None
            out.setdefault((lab, ".".join(p)), []).append(q)
            walk(v, p, q, here or lab, out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            q = keys + (i,)
            if isinstance(v, (dict, list)):
                walk(v, path[:-1] + (path[-1] + "[]",) if path else ("[]",), q, (label(v, None, None) if isinstance(v, dict) else None) or lab, out)
            else:
                out.setdefault((lab, ".".join(path) + "[]"), []).append(q)


# ================================================================ 2. 바꾸기 셋
GONE = object()


def change(v, how):
    if how == "빠짐":
        return GONE
    if how == "값":
        if v is None or isinstance(v, bool):
            return 0 if v is None else not v
        if isinstance(v, (int, float, str)):
            return v + ("x" if isinstance(v, str) else 1 if isinstance(v, int) else 0.001)
        if isinstance(v, list):
            return v[:-1] if v else [0]
        return dict(list(v.items())[:-1]) if v else {"x": 0}
    if v is None or isinstance(v, bool):                               # 형만 — 숫자는 되도록 값이 같게 (1 → 1.0 · true → 1 · 1.0 → 1)
        return False if v is None else int(v)
    if isinstance(v, (int, float)):
        return float(v) if isinstance(v, int) else int(v) if v == int(v) else repr(v)
    return [v] if isinstance(v, str) else {str(i): x for i, x in enumerate(v)} if isinstance(v, list) else [list(x) for x in v.items()]


def at(o, keys):
    for k in keys:
        o = o[k]
    return o


def places(rec, f, keys):
    """함께 바꿀 자리 — 행은 두 파일 · 부분 기록은 세 곳."""
    out = [(rec[f], keys)]
    if f == "STORE_A" and keys[0] == "phase_a" and len(keys) > 3:
        tid = at(rec[f], keys[:3])["task_id"]
        i = next(i for i, r in enumerate(rec["ROWS_A"]["rows"]) if r["task_id"] == tid)
        out.append((rec["ROWS_A"], ("rows", i) + keys[3:]))
        if keys[3] == "structural_partial" and len(keys) > 4:
            out += [(rec["SUPERVISOR_A"], (n, "structural", m, "partial") + keys[4:]) for n, ln in enumerate(rec["SUPERVISOR_A"])
                    for m, e in enumerate(ln.get("structural") or []) if e.get("task_id") == tid]
    return out


BASE = {}


def outcome(job, judge=J.judge):
    """그 칸을 바꾼 기록의 판정 — {항목: (번호, 이름, 자리)} (거짓인 것만). 기록은 제자리에서 바꾸고 되돌린다.
    judge(기록, items=항목들) — 여기서는 모형, 요청서 §6-1 의 시험에서는 판정기 v4 의 확인 함수를 넘긴다."""
    base, f, keys, how = job
    if base not in BASE:
        BASE[base] = J.NORMAL[base]()
    saved = []
    for o, ks in places(BASE[base], f, keys):
        par = at(o, ks[:-1])
        saved.append((par, ks[-1], par[ks[-1]], list(par.items()) if isinstance(par, dict) else None))
    try:
        for par, k, v, _ in saved:
            new = change(v, how)
            if new is GONE:
                del par[k]
            else:
                par[k] = new
        got = judge(BASE[base], items=FILES[f])
    finally:
        for par, k, v, items in reversed(saved):
            if items is None:
                par[k] = v
            else:
                par.clear()
                par.update(items)
    return {k: v[1:4] for k, v in got.items() if not v[0]}


def text(got):
    """표에 적는 글자 — 받아들임 · '항목 번호 이름' · 읽지 못한 것은 번호를 적지 않는다."""
    return " + ".join(f"{k} " + (f"{v[0]} {v[1]}" if v[1] != "unreadable" else "읽지 못함") for k, v in sorted(got.items())) or "받아들임"


# ================================================================ 3. 받아들이는 칸의 까닭 — (이름, 까닭, 칸의 꼴들, 근거). 꼴은 "파일|어느 것|경로" 전체에 맞춘다
# 근거: ("항목", 이름, 읽는 글자들) = 지금 판정기 v3 의 그 항목이 실제로 그 글자를 읽는다 · ("줄", 파일, 줄, 글자) = 그 줄에 그 글자가 있다
ROW = r"STORE_A\|완료 · [^|]+\|phase_a\.<unit>\[\]\."
CUT = r"STORE_A\|(중단 · [^|]+|시작 안 함)\|phase_a\.<unit>\[\]\."
REASONS = [
    ("평가 수의 크기", "0 인지 아닌지만 쓴다 (관측과 미관측을 가른다). 형과 있음은 본다. 센 수가 맞는지는 판정기가 알 수 없다", [ROW + r"n_eval"], []),
    ("부분 기록의 평가 수", "감시가 본 하한 이상이면 받는다. 첫 통지가 실패하면 하한이 실제보다 작다", [CUT + r"structural_partial\.n_eval"], []),
    ("까닭의 글자", "비어 있지 않은 글자면 받는다. 분류나 이름은 따로 본다",
     [ROW + r"x_first_note", CUT + r"structural_partial\.x_first_note", r"STORE_A\|\|not_run\.<unit>(\.reason)?", r"END_RECORD\|\|handoff\.excluded\.<unit>(\[\])?"], []),
    ("분모가 되지 않은 값", "ρ 의 분모를 바꾸지 않는 `value` · `witness` 는 보이지 않는다 (최소가 아닌 행 · ρ 가 돌지 않은 행 번호). 목적함수를 다시 계산하지 않는다",
     [r"STORE_A\|완료 · 분모가 된 행\|phase_a\.<unit>\[\]\.(value|witness)", r"STORE_A\|완료 · 그 밖\|phase_a\.<unit>\[\]\.(value|witness)",
      r"STORE_A\|완료 · 평가 0\|phase_a\.<unit>\[\]\.(value|witness)"], []),
    ("ρ 의 값", "값이 같은 정수 (1.0 과 1) 는 같게 본다. 증인의 판정은 잔차에서 나오므로 다시 계산하지 않으면 알 수 없다",
     [r"STORE_A\|완료 · ρ\|phase_a\.<unit>\[\]\.(value|witness|components\.J_[VD])"], []),
    ("실험 값", "목적함수 · 잔차 · 해는 다시 계산해야 맞는지 안다. 판정기는 계산하지 않는다 (C4-B 가 행에서 다시 만든다)",
     [ROW + r"(active(\..+)?|components|feasibility_class|fun|residuals(\..+)?|x(\[\])?|n_out_[NP]E|reeval_error)"],
     [("줄", "scripts/reil_c4_hb.py", 1189, "summ = h.phase_a_summary(store[\"phase_a\"][name])")]),
    ("최적화기의 보고", "끝난 까닭과 오류의 설명이다. 평가 수 0 인 행의 `termination` 만 6 이 본다. 나머지는 run-a 의 행 무결성이 보고 그 결과를 현행 항목이 본다",
     [ROW + r"(message|nfev|nit|status|error(\..+)?|termination|n_nonfinite)"], [("항목", "phase_a.row_integrity", ("integrity_ok", "structural"))]),
    ("행의 시각과 자원", "시작점 · 옵션과 무관하다", [ROW + r"(cpu|wall|t_start|t_end|t_start_rel)"], []),
    ("경고", "집계 (WARNINGS.json) 를 현행 항목이 본다", [ROW + r"warnings.*"], [("항목", "phase_a.warnings", ("keys", "keys_overflow"))]),
    ("부분 기록의 나머지", "세 곳의 사본이 서로 같은지만 본다 (7 의 `pair`). 여기서는 세 곳을 함께 바꿨다",
     [CUT + r"structural_partial\.(t_start|n_nonfinite|warnings.*|stop_error.*)"], []),
    ("중단 행의 설명", "볼 시작점이 없는 행이다. 부분 기록이 있으면 평가 수의 하한만 쓴다", [CUT + r"(t_start_rel|elapsed_s|interrupt_reason|n_eval_observed)"], []),
    ("실행 순서의 기록", "사건의 목록이다. 셈은 현행 항목이 COUNTS.json 에서 본다", [r"STORE_A\|\|(events(\[\].*)?|seq)"],
     [("항목", "phase_a.counts", ("unaccounted_units", "unaccounted_runs", "row_count_mismatch"))]),
    ("요약", "C4-B 는 이 칸을 쓰지 않고 행에서 다시 만들어 덮어쓴다", [r"STORE_A\|\|summaries(\..*)?"],
     [("줄", "scripts/reil_c4_hb.py", 1190, "store[\"summaries\"][name] = summ")]),
    ("행 무결성의 사본", "원본 (ROW_INTEGRITY_A.json) 을 현행 항목이 본다", [r"STORE_A\|\|row_integrity(\..*)?"],
     [("항목", "phase_a.row_integrity", ("integrity_ok", "structural"))]),
    ("행 목록의 설명", "행의 내용 전체를 5 가 STORE_A 와 견준다", [r"ROWS_A\|\|(n_rows|order)"], []),
    ("정리", "현행 항목이 본다", [r"SUPERVISOR_A\|부른 wave\|\[\]\.(owned_alive_after|drain_ok)"], [("항목", "phase_a.cleanup", ("owned_alive_after", "drain_ok"))]),
    ("사후 검사", "종류와 P4 는 현행 항목이 본다. 목록이 비었는지는 2 가 본다 — 감시가 이미 중지를 적은 wave 에서는 그것이 까닭이라 목록을 보지 않는다",
     [r"SUPERVISOR_A\|부른 wave\|\[\]\.post_checks(\[\].*)?", r"SUPERVISOR_A\|부르지 않은 wave\|\[\]\.post_checks"],
     [("항목", "phase_a.post_checks", ("post_checks", "check")), ("항목", "phase_a.handoff", ("post_checks", "check", "unit"))]),
    ("미완 unit 의 P4", "완료하지 않은 unit 은 어차피 인계되지 않는다", [r"SUPERVISOR_A\|미완 unit\|\[\]\.units\.<unit>\.p4_ok"], []),
    ("감시의 시각 · 표본 · 한도", "시작점 · 옵션과 무관하다",
     [r"SUPERVISOR_A\|부른 wave\|\[\]\.(deadline_rel|exitcodes|limits|remaining|samples|t0|t0_utc|t_return|t_stop|worker_deadline|worker_end|workers)([.\[].*)?",
      r"SUPERVISOR_A\|부르지 않은 wave\|\[\]\.(t0|t0_utc|remaining)"], []),
    ("구조 중지의 설명", "번호와 부분 기록만 본다 (7)", [r"SUPERVISOR_A\|부른 wave\|\[\]\.structural\[\]\.(kind|origin|stage|type|message|traceback(\[\])?|t)"], []),
    ("셈", "현행 항목이 본다", [r"END_RECORD\|\|counts_for_validity(\..*)?"],
     [("항목", "phase_a.counts", ("counts_for_validity", "unaccounted_units", "unaccounted_runs", "row_count_mismatch", "plan_units_missing_from_store"))]),
    ("게시", "현행 항목이 STORE_A 의 바이트와 견준다", [r"END_RECORD\|\|store_publish(\..*)?"], [("항목", "phase_a.store_a", ("store_publish", "sha256", "ok"))]),
    ("유효성의 설명", "`valid` 는 8 이 쓴다. 있음과 형은 현행 항목이 본다", [r"END_RECORD\|\|validity(\.reasons|_scope)"], [("항목", "phase_a.validity_separate", ("valid", "reasons"))]),
    ("유효성의 조각", "run-a 가 `validity.valid` 를 정할 때 모은 값이다. 판정기는 모은 값을 8 에서 쓰고, 원근거는 현행 항목이 파일에서 다시 본다",
     [r"END_RECORD\|\|(deadlines|pre|row_integrity_ok|runner\.(ok|problems|line_errors|supervise_errors)|records_before_end\.(expected|file_set_ok|names|record_state))([.\[].*)?",
      r"END_RECORD\|\|records_before_end"],
     [("항목", "phase_a.run_files", ("run_files",)), ("항목", "phase_a.row_integrity", ("integrity_ok",)), ("항목", "phase_a.supervisor_lines", ("waves",))]),
    ("다른 파일의 해시", "새 두 항목이 읽는 네 파일만 견준다. 나머지는 현행 항목이 내용을 읽는다", [r"END_RECORD\|\|records_before_end\.files(\.<파일>)?"], []),
    ("실험 결과의 요약", "행과 감시 줄에서 다시 볼 수 있는 값이다. 있음만 현행 항목이 본다", [r"END_RECORD\|\|experiment([.\[].*)?"],
     [("항목", "phase_a.validity_separate", ("experiment",))]),
    ("끝 기록의 설명", "글자와 크기다", [r"END_RECORD\|\|(kind|stderr_bytes_at_end(\..*)?)"], []),
    ("비용 규칙의 기록", "`maxfev` 와 수만 본다 (3). P4 와 P5 의 판정은 감시 줄에서 본다",
     [r"RULE_A\|[^|]*\|(note|post_checks(\[\].*)?|units(\..*)?|rules\[\]\..*|waves\[\]\.(wave|reason|stop_rule(\..*)?|p4_failures|p5_units(\..*)?))"], []),
    ("부르지 않은 wave 의 표지", "true 가 아니면 부르지 않은 것으로 읽는다. 감시 줄의 표지는 4 가 형까지 본다", [r"RULE_A\|부르지 않은 wave\|waves\[\]\.supervise_called"], []),
    ("승인과 결속의 사본", "원본 (원장의 승인 블록 · 요청서의 결속 블록 · 소스 목록) 을 현행 항목이 직접 본다",
     [r"HEADER\|\|(approval|approval_section|execution_request|consumed_binding|sources|ledger|limits_a|times_s|tick_s|disk_every_s|n_workers)([.\[].*)?"],
     [("항목", "phase_a.approval_binding", ("sources_a", "execution_request", "scope")), ("항목", "phase_a.frame", ("files", "sha256")),
      ("항목", "phase_a.section_unchanged", ("section_sha256",))]),
    ("실행기가 읽은 입력의 기록", "봉인과 배열은 판정기가 고정 바이트에서 직접 읽고 (1), 행의 `x0` 를 그것과 견준다 (5)",
     [r"HEADER\|\|(arrays|h_arrays|inputs_start|identity\.(record|seal_path))([.\[].*)?"], []),
    ("자료 쪽 식별", "시작점 · 옵션과 무관하다. 자료의 바이트는 launcher 가 본다", [r"HEADER\|\|(consumed|gates|p0_binding|xlsx|util_file)([.\[].*)?"], []),
    ("실행의 자리와 설명", "경로 · 시각 · 글자 · 이름의 사본이다 (unit 이름은 STORE_A 에서 본다)",
     [r"HEADER\|\|(argv|cwd|evidence|out|work|kind|start_utc|t_a0|deadlines|prepare_elapsed_s|record_files|blas_env|implementation_basis|units|identity\.(full_c6_check|note))([.\[].*)?"], []),
]


def proven(cites):
    """근거가 실제로 그 자리에 있는가."""
    judge = JUDGE_V3.read_text(encoding="utf-8")
    for c in cites:
        if c[0] == "항목":
            at_ = judge.index(f'item("{c[1]}"')
            end = judge.find("item(", at_ + 5)
            block = judge[judge.rindex("item(", 0, at_):end if end > 0 else at_ + 600]       # 앞 항목의 호출부터 다음 항목의 호출 앞까지
            missing = [w for w in c[2] if f'"{w}"' not in block and not re.search(rf"\b{w}\b", block)]
            assert not missing, (c, missing)
        else:
            line = (J.BMS / c[1]).read_text(encoding="utf-8").splitlines()[c[2] - 1]
            assert c[3] in line, (c, line)


# ================================================================ 4. 계산
def paths():
    """→ {(파일, 어느 것, 경로): (바탕 기록, 자리들)}."""
    seen = {}
    for base in BASES:
        rec = J.NORMAL[base]()
        for f in FILES:
            out = {}
            walk(rec[f], (), (), "", out)
            for (lab, p), locs in out.items():
                if not (f == "ROWS_A" and p.startswith("rows[]")):        # 행의 칸은 STORE_A 쪽에서 두 파일을 함께 바꾼다
                    seen.setdefault((f, lab, p), (base, locs))
    return seen


def all_jobs(seen):
    """→ [(칸, (바탕, 파일, 자리, 바꾸는 법))] — 칸마다 처음 자리와 마지막 자리 (하나뿐이면 하나)."""
    return [(key, (base, key[0], q, how)) for key, (base, locs) in seen.items() for q in dict.fromkeys((locs[0], locs[-1])) for how in KINDS
            if not (how == "빠짐" and isinstance(q[-1], int))]             # 목록의 원소는 빼지 않는다 — 목록의 '값' 이 마지막 원소를 뺀 것이다


def registered(doc, jobs):
    """표에서 되찾은 기대값 {바꾸는 일: 글자} — 거부하는 칸과 일부만 보는 칸. 시험이 판정기 v4 의 결과와 견주는 것이다."""
    rows, nth, out = {**doc["본다"], **doc["일부만 본다"]}, {}, {}
    for key, job in jobs:
        row = rows.get("|".join(key))
        if row is not None:
            n = nth[key, job[3]] = nth.get((key, job[3]), -1) + 1
            out[job] = row[job[3]] if isinstance(row[job[3]], str) else row[job[3]][n]
    return out


def noticed(key):
    """이 확인 하나를 뺀 판정기를 거부 경우나 칸 표가 알아채는가 → "경우" · "칸 표" · None."""
    skip = frozenset([key])
    for want, rec, pin, got in J.JOB["tests"]:
        if any(v[0] is False and (k, v[1], v[2], v[3]) == key for k, v in got.items()) and not J.holds(want, J.judge(rec, pin, skip)):
            return "경우"
    for job, got in JOBS:
        if got.get(key[0]) == key[1:] and text(outcome(job, functools.partial(J.judge, skip=skip))) != ALLOWED[job]:
            return "칸 표"
    return None


JOBS, ALLOWED = [], {}
OVERLAP = {                                                            # 하나를 빼도 다른 확인이 같은 것을 보는 것 — 경우를 더해도 갈라지지 않는다
    ("options_binding", 1, "options_file"): "봉인 MANIFEST 의 바이트가 고정되어 있어 (seal_manifest) 그 항목과 적어 둔 값은 같은 값이다",
    ("start_match", 1, "npy_files"): "세 목록이 모두 고정된 바이트에 묶여 있어 (seal_manifest · arrays_manifest · box_file) 같은 값이다"}


def main():
    gc.disable()
    seen = paths()
    jobs = all_jobs(seen)
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(4) as pool:
        res = pool.map(outcome, [j for _, j in jobs], chunksize=16)
    table = {}
    for (key, job), got in zip(jobs, res):
        table.setdefault("|".join(key), {}).setdefault(job[3], []).append(text(got))
    # 까닭 — 받아들이는 칸마다 하나 이상 · 쓰이지 않는 까닭은 없다
    open_, used, refused = {}, set(), {}
    for key, d in table.items():
        if not any("받아들임" in c for c in d.values()):
            refused[key] = d
            continue
        hit = [n for n, _, pats, _ in REASONS if any(re.fullmatch(q, key) for q in pats)]
        assert len(hit) == 1, (key, hit)
        used.add(hit[0])
        open_[key] = (hit[0], d)
    assert used == {n for n, *_ in REASONS}, {n for n, *_ in REASONS} - used
    for _, _, _, cites in REASONS:
        proven(cites)
    never = {k: v for k, v in open_.items() if all(set(c) == {"받아들임"} for c in v[1].values())}
    partly = {k: v for k, v in open_.items() if k not in never}
    def row(key, d):
        """바탕 기록의 이름과 결과 — 그 칸의 처음 자리와 마지막 자리의 결과가 다르면 둘을 차례로 적는다."""
        return {"바탕": seen[tuple(key.split("|", 2))][0], **{h: c[0] if len(set(c)) == 1 else c for h, c in d.items()}}

    doc = {"뜻": "칸마다 '값 · 형 · 빠짐' 을 바꿨을 때의 결과 (항목 번호 이름). 둘이면 바탕 기록에서 그 칸의 처음 자리와 마지막 자리. '읽지 못함' 은 번호를 보지 않는다",
           "본다": {k: row(k, d) for k, d in refused.items()}, "일부만 본다": {k: {"까닭": n, **row(k, d)} for k, (n, d) in partly.items()},
           "보지 않는다": {n: sorted(k for k, v in never.items() if v[0] == n) for n, *_ in REASONS if any(v[0] == n for v in never.values())},
           "까닭": {n: why for n, why, *_ in REASONS}}
    data = json.dumps(doc, ensure_ascii=False, indent=0, sort_keys=False) + "\n"
    write = "--write" in sys.argv
    if write:
        TABLE.write_text(data, encoding="utf-8")
    n_ref = sum(text(g) != "받아들임" for g in res)
    want = registered(json.loads(data), jobs)
    assert all(want.get(j, "받아들임") == text(g) for (_, j), g in zip(jobs, res))
    print(f"1. 칸 {len(table)} (파일별 " + " · ".join(f"{f} {sum(k.startswith(f + '|') for k in table)}" for f in FILES) + f") · 바꾼 기록 {len(jobs)} · 거부 {n_ref}")
    print(f"   셋 다 거부 {len(refused)} · 일부만 거부 {len(partly)} · 보지 않음 {len(never)} (까닭 {len(REASONS)} 가지 · 까닭 없는 칸 0)")
    print(f"   표는 FIELD_TABLE_v3.json · sha256 {J.sha(data.encode())}" + ("" if write else f" · 커밋된 표와 같음 {TABLE.read_text(encoding='utf-8') == data}"))
    print(f"   시험이 판정기 v4 와 견주는 것 {len(want)} (거부 {sum(v != '받아들임' for v in want.values())} · 받아들임 {sum(v == '받아들임' for v in want.values())}) — "
          + " · ".join(f"{f} {sum(j[1] == f for j in want)}" for f in FILES))
    print("2. 일부만 보는 칸")
    for k, (n, d) in partly.items():
        print(f"   {k}: " + " · ".join(f"{h} {' / '.join(dict.fromkeys(c))}" for h, c in d.items()) + f" — {n}")
    print("3. 보지 않는 칸 — 까닭마다")
    for n, why, _, cites in REASONS:
        ks = doc["보지 않는다"].get(n, [])
        print(f"   {n} ({len(ks)}): {why}." + (f" [{' · '.join(c[1] if c[0] == '항목' else f'{c[1]}:{c[2]}' for c in cites)}]" if cites else ""))
    # 확인을 하나씩 뺀 판정기
    checks = set()
    for make in J.NORMAL.values():
        J.judge(make(), used=checks)
    tests = [(c[1], *J.build(c)) for c in J.FOLDER_REFUSE + J.DIRECT_REFUSE]
    J.JOB["tests"] = [(w, rec, pin, J.judge(rec, pin, used=checks)) for w, rec, pin in tests]
    JOBS.extend((j, g) for (_, j), g in zip(jobs, res) if g)
    ALLOWED.update({j: text(g) for (_, j), g in zip(jobs, res)})
    checks = sorted(checks)
    with ctx.Pool(4) as pool:
        how = pool.map(noticed, checks, chunksize=2)
    left = [k for k, h in zip(checks, how) if h is None]
    print(f"4. 확인을 하나씩 뺀 판정기 {len(checks)} — 거부 경우가 알아챔 {how.count('경우')} · 칸 표가 더 알아챔 {how.count('칸 표')} · 알아채지 못함 {len(left)}")
    for k in left:
        print(f"   {J.label(k)} — {OVERLAP[k[:3]]}")
    assert {k[:3] for k in left} == set(OVERLAP)


if __name__ == "__main__":
    main()
