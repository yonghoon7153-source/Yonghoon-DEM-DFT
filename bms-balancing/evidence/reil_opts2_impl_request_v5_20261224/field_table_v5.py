"""2b 구현 요청서 v5 의 계산 근거 3 — 칸 표. 구현이 아니다 (judge_model_v5.py 의 모형으로 센다).

두 새 항목이 읽는 열다섯 기록의 모든 칸을 하나씩 바꿔 본다 — 값 · 형 · 빠짐. 수는 위와 아래로 (정수 1 · 실수 0.001), 실수는 바로 옆의 두 수로도 바꾼다. 글은 한 자를 더하고, 해시면 다른
해시로 바꾸고, 수가 든 글이면 그 마지막 수만 1 크게도 바꾼다. 행의 칸은 두 파일에서, 부분 기록의 칸은 세 곳에서 함께 바꾼다.
  1. 칸마다 거부하는가 (번호와 이름) · 받아들이는가 → FIELD_TABLE_v5.json (요청서 §6-1 의 시험이 판정기 v4 와 견줄 표)
  2. 받아들이는 칸마다 까닭이 하나 있는가 (까닭 없는 칸 0 · 쓰이지 않는 까닭 0) — 모두 '이 기록만으로는 맞는 값을 알 수 없는 것' 이다
  3. (--checks) 확인을 하나씩 뺀 판정기를 거부 경우 · 이 표 · 사실 표 (facts_v5.py) 가운데 무엇이 알아채는가
  4. (--shape) 전체 크기 합성 기록의 칸이 2026-12-08 실행의 기록과 같은가 — 다른 것은 2b 가 더하는 칸과 실제에서만 난 오류 · 경고뿐이어야 한다

usage (저장소 뿌리에서): python3 -I -B …/field_table_v5.py [--write | --checks | --shape]"""
import functools
import gc
import importlib.util
import json
import math
import multiprocessing
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = sys.modules.get("judge_model_v5") or load("judge_model_v5")
TABLE = HERE / "FIELD_TABLE_v5.json"

# ================================================================ 1. 칸 — (파일, 어느 것, 경로) 와 그 자리
FILES = {f: tuple(i for i in J.READS if f in J.READS[i][1]) for f in J.PARTS}
BASES = ("stopped", "no_call_row", "stopped_no_call_partial", "rho_precondition", "last_wave_not_started", "waves_zero", "stopped_after_all_rows_finished", "partial_with_nan",
         "stopped_in_reevaluation", "stopped_by_an_unclassified_end", "rows_without_a_witness", "workers_saw_the_deadline_too", "invalid_disk_stop", "invalid_rule_error", "invalid_bad_wall_time", "invalid_format_error",
         "invalid_process_left_behind", "invalid_queue_left_unread", "invalid_output_over_the_limit_after_a_wave", "invalid_disk_check_failed_after_a_wave",
         "invalid_input_changed_at_the_end", "invalid_too_large_after_the_end_record", "invalid_child_killed_at_the_limit", "launcher_postcheck_failed",
         "stopped_after_an_early_failure_was_recorded")      # 이 묶음이 정상 기록 모두의 칸을 덮는다 (`covered`)
KINDS = ("값", "형", "빠짐")                                         # 칸마다. 수의 '값' 은 위로 (정수 1 · 실수 0.001)
DOWN, NEXT = ("아래로",), ("바로 위", "바로 아래")                       # 수는 아래로 같은 만큼도 · 실수는 바로 다음 수와 바로 앞 수로도 — 한쪽만 막거나 여유를 두고 견주는 칸이 드러난다
INSIDE = ("글 속의 수",)                                               # 수가 든 글은 그 마지막 수만 1 크게도 — 글의 꼴만 보는 칸이 드러난다
HASH = re.compile("[0-9a-f]{40}|[0-9a-f]{64}")                          # 해시의 '다른 값' 은 다른 해시다 (한 자를 더하면 꼴만 보아도 걸린다)


def norm(k, parent):
    if re.fullmatch(r"[A-Za-z_]+\|A\d\|\d+", k):
        return "<unit>"
    if re.fullmatch(r"\d+", k):
        return "<번호>"
    if parent in ("passed", "options_received"):
        return "<옵션>"
    if k in J.RECORDED + ("END_RECORD.json",) and parent == "files":
        return k
    return "<파일>" if "/" in k or re.search(r"\.(json|jsonl|txt|py|npy|xlsx)$", k) else k


def label(d, key):
    """같은 경로라도 뜻이 다른 것 — 행은 상태와 종류 · 감시 줄과 규칙 기록은 부른 것인가 · unit 의 판정은 완료인가."""
    if "state" in d and "task_id" in d:
        if d["state"] != "COMPLETED":
            if "structural_partial" in d:
                return "중단 · 부분 기록" if d["structural_partial"].get("n_eval") else "중단 · 부분 기록 (평가 0)"
            return "시작 안 함" if d["state"] == "NOT_STARTED" else "중단 · 돌려받지 못함"
        den = d["unit"].split("|")[:2] in (["J_V", "A0"], ["J_D", "A0"]) and d["run_id"] == 0
        return ("완료 · 평가 0" if d["n_eval"] == 0 else "완료 · 오류" if d["termination"] == "solver_error" else "완료 · ρ" if d["objective"] == "rho" else
                "완료 · 분모가 된 행" if den else "완료 · 그 밖")
    if "supervise_called" in d:
        return "부른 wave" if d["supervise_called"] is True else "부르지 않은 wave"
    if key == "units" and set(d) == {"p4_ok", "p5"}:
        return "미완 unit" if d["p5"] == "INCOMPLETE" else "완료 unit"
    return None


COLUMNS = {"ticks[]": J.REAL["RULE_A"]["rules"][0]["params"]["tick_fields"], "disk[]": ("new", "free")}      # 열마다 뜻이 다른 목록 — 열의 이름으로 따로 본다


def walk(o, path, keys, lab, out):
    if isinstance(o, dict):
        for k, v in o.items():
            p, q = path + (norm(k, path[-1] if path else None),), keys + (k,)
            here = label(v, path[-1]) if isinstance(v, dict) and path and path[-1] == "units" else None
            out.setdefault((lab, ".".join(p)), []).append(q)
            walk(v, p, q, here or lab, out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            q = keys + (i,)
            if isinstance(v, (dict, list)):
                walk(v, path[:-1] + (path[-1] + "[]",) if path else ("[]",), q, (label(v, None) if isinstance(v, dict) else None) or lab, out)
            else:
                names = COLUMNS.get(path[-1] if path and path[-1] != "value" else path[-2] if len(path) > 1 else None)
                out.setdefault((lab, ".".join(path) + ("[]" if names is None else "." + names[i])), []).append(q)


# ================================================================ 2. 바꾸기
GONE = object()


def ways(v, k):
    """그 칸을 바꿔 볼 방법들 — 목록의 원소는 빼지 않는다 (목록의 '값' 이 마지막 원소를 뺀 것이다)."""
    number = type(v) in (int, float) and math.isfinite(v)
    text = type(v) is str and re.search("[0-9]", v) and not HASH.fullmatch(v)
    return tuple(h for h in KINDS if h != "빠짐" or not isinstance(k, int)) + DOWN * number + NEXT * (number and type(v) is float) + INSIDE * bool(text)


def change(v, how):
    if how == "빠짐":
        return GONE
    if how in DOWN:
        return v - (1 if isinstance(v, int) else 0.001)
    if how in NEXT:
        return math.nextafter(v, math.inf if how == "바로 위" else -math.inf)
    if how in INSIDE:
        m = list(re.finditer("[0-9]+", v))[-1]
        return v[:m.start()] + str(int(m[0]) + 1).zfill(len(m[0])) + v[m.end():]
    if how == "값":
        if v is None or isinstance(v, bool):
            return 0 if v is None else not v
        if isinstance(v, str):
            return "0" * len(v) if HASH.fullmatch(v) else v + "x"
        if isinstance(v, (int, float)):
            return 0.0 if v != v else v + (1 if isinstance(v, int) else 0.001)      # NaN 은 더해도 그대로라 0.0 으로
        if isinstance(v, list):
            return v[:-1] if v else [0]
        return dict(list(v.items())[:-1]) if v else {"x": 0}
    if v is None or isinstance(v, bool):                               # 형만 — 숫자는 되도록 값이 같게 (1 → 1.0 · true → 1 · 1.0 → 1)
        return False if v is None else int(v)
    if isinstance(v, (int, float)):
        return float(v) if isinstance(v, int) else int(v) if v == v and v == int(v) else repr(v)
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
# 근거: (파일, 줄, 글자) = 그 줄에 그 글자가 있다. 여기 든 칸은 모두 '이 기록만으로는 맞는 값을 알 수 없는 것' 이다 — 같은 값이 다른 곳에도 적혀 있으면 견준다 (copies_v5.py 가 기계로 본다)
ROW = r"STORE_A\|완료 · [^|]+\|phase_a\.<unit>\[\]\."
CUT = r"STORE_A\|중단 · [^|]+\|phase_a\.<unit>\[\]\.structural_partial\."
LINE = r"SUPERVISOR_A\|부른 wave\|\[\]\."
RUNNER, HELPER, MONITOR, LAUNCHER = ("scripts/reil_c4a_run.py", "scripts/reil_c4_h.py", "scripts/reil_c4_monitor.py", "scripts/reil_c4a_launch.py")
REASONS = []


def reason(name, why, pats, *cites):
    REASONS.append((name, why, pats, cites))


def proven(cites):
    """근거가 실제로 그 자리에 있는가."""
    for path, no, text_ in cites:
        line = (J.BMS / path).read_text(encoding="utf-8").splitlines()[no - 1]
        assert text_ in line, (path, no, text_, line)


reason("최적화기가 돌려준 값", "실험 자료로 다시 계산해야 맞는지 알 수 있는데 판정기는 자료를 열지 않는다. 점은 상자 안인지, 잔차 · 등급 · 닿은 경계 · 증인과 맞는지를, 수는 형과 범위 (평가 9 ≤ `nfev` ≤ 9 + 2 × `nit`) 를 본다 (6). 같은 자료의 같은 점을 돌려준 두 행은 값과 성분도 같아야 한다 (7). 평가 수는 경고의 수와 견준다 (실행 안에서 평가 하나에 나는 경고의 수는 같다 — 오류로 끝난 행은 마지막 평가 하나의 폭이 있다). 다음 단계가 읽는 목적함수 값과 ρ 의 분모는 "
       "서로 견준다 (6 · 5). ρ 행의 두 성분은 값에서 되짚는다 — 값을 정한 쪽은 정확히 견주고, 다른 쪽은 그보다 크지 않다는 것만 본다 (C4-B 가 마지막 분모로 다시 나눌 때 읽는 값이다)",
       [ROW + r"(x\[\]|nit|n_nonfinite|n_out_[NP]E|cpu|error\.(type|message|traceback(\[\])?))", r"STORE_A\|완료 · 오류\|phase_a\.<unit>\[\]\.n_eval",
        r"STORE_A\|완료 · ρ\|phase_a\.<unit>\[\]\.components\.J_[VD]"])
reason("부분 기록의 수와 점", "작업자가 구조 오류와 함께 돌려준 것이다. 세 곳의 사본이 서로 같은지 (7 의 `pair`) 와 형 · 범위, 돌려받은 칸끼리 맞는지를 본다 — 평가 수는 감시가 본 하한이거나 그보다 하나 크고, "
       "시작한 때는 시작 통지 뒤 · 받은 때 앞이다. 끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다. 여기서는 세 곳을 함께 바꿨다",
       [CUT + r"(n_eval|n_nonfinite|t_start|warnings\[\]|warnings_n_total|x\[\]|fun|nit|error\.(type|message|traceback\[\]))"])
reason("감시가 그때 본 값", "표본의 값 · 첫 표본의 공백 · 작업자의 번호와 시작 · 끝 시각 · 작업의 시작 통지와 구조 사건의 시각 · 돌려받지 못한 작업의 평가 수 · 멈춘 시각 · 끝을 알린 뒤의 종료 코드 · 준비에 걸린 시간이다. "
       "멈춘 까닭과 요약에 쓰인 것은 9 가 견주고, 산출의 크기는 돌려준 행의 수와 폭 안에서 견준다 (13). 나머지는 다른 시각과의 앞뒤 (12 · 13) 만 볼 수 있다. "
       "중단 행의 지난 시간은 반올림의 여유 1 µs 안에서 견준다",
       [LINE + r"(exitcodes\.<번호>|samples\.(disk|rss)\[\]\.gap_since_valid|samples\.disk\[\]\.value\.(free|new)|samples\.rss\[\]\.value|t_stop|worker_end\.<번호>\.t|worker_deadline\.<번호>(\.t)?|workers\.<번호>\.(pid|t)|structural\[\]\.t)",
        ROW + "t_start_rel", r"STORE_A\|중단 · [^|]+\|phase_a\.<unit>\[\]\.(t_start_rel|elapsed_s)", r"STORE_A\|중단 · 돌려받지 못함\|phase_a\.<unit>\[\]\.n_eval_observed", r"HEADER\|\|prepare_elapsed_s"])
reason("적기만 하는 옛 값", "배열을 봉인한 때의 C6 세대와, 이 단계가 쓰지 않는 배열의 표시다. 실행기도 견주지 않고 적기만 한다", [r"HEADER\|\|(arrays\.arrays_json_c6_(manifest_sha256|note)|h_arrays)"])
reason("launcher 가 그때 본 값", "시각 · 프로세스 번호 · 메모리와 디스크의 양 · 그 기기의 자리와 이름이다. 판정에 쓰이는 것 (종료 코드 · 시간 초과 · 정리 · 한도 · 사후 대조) 은 12 와 14 가 견주고, 기다린 시간과 "
       "한도 · 쓴 메모리는 실행기의 기록과 폭 안에서만 견준다 (12). 한도에서 끊은 자식의 신호와 남은 프로세스는 적기만 한다 — 그런 실행은 인계가 없다. 자식이 끝난 뒤에 잰 산출은 실행기가 잰 것에 그 뒤에 쓴 두 글의 길이를 더한 것보다 작지 않고 1 KiB 안이다 (13). 원장은 실행기가 따로 다시 읽으므로, 그 사이에 뒤에 글이 붙었으면 파일의 sha256 이 다를 수 있다 (승인 절은 12 가 견준다)",
       [r"META\|\|((start|end)_utc|child_maxrss_kib|disk_free_(start|end)_bytes|env_removed_names(\[\])?|postcheck(\.utc|\.problems\[\])?|check4\.bytes|records\.(head|porcelain)_(start|end)\.err)",
        r"META\|\|child(\.(cleanup_s|pgid|start_utc|timeout_s|wait_s|group|group\.(status|observations|zombies|alive\[\]\[\])|group_first\..+|kill\[\]\.(utc|result)))?", r"PRECHECK\|\|(utc|git|approval\.ledger_sha256|probe\.(path|meta_path)(\[\])?|probe\.sitecustomize|seal_lock\.lock_first_line)",
        r"HEADER\|\|(start_utc|identity\.record\.executable)"])
reason("끝에서 잰 시각과 용량", "끝의 시각은 마지막 wave 가 돌아온 뒤이고, 인계가 있으면 거기서 60 s 안이다. 기록 한도를 넘었으면 `state` · 유효성 · 인계가 그것과 맞아야 한다 (12). stderr 의 크기는 돌려준 행의 수에서 나오는 크기와 폭 안에서 견주고, 산출의 "
       "크기를 넘지 않는다 (13)", [r"RUN_A\|\|record\.final_snapshot", r"END_RECORD\|\|stderr_bytes_at_end(\.(bytes|regular_file))?"])
reason("설명 글", "사람이 읽는 글이다. 어느 단계도 읽지 않는다",
       [r"HEADER\|\|(kind|identity\.(full_c6_check|note)|implementation_basis\.note)", r"END_RECORD\|\|(kind|validity_scope|experiment\.note|stderr_bytes_at_end\.note)", r"META\|\|stage\.rule",
        r"(RULE_A|RESOURCES)\|\|note", r"ROWS_A\|\|order", r"WARNINGS\|\|(scope|reeval_warnings)", r"COUNTS\|\|plan_counts\.phase_a\.(note|identity(\.(units|runs))?)"])


# ================================================================ 4. 계산
def paths():
    """→ {(파일, 어느 것, 경로): (바탕 기록, {자리: 바꾸는 법들})} — 자리는 그 칸이 처음 나오는 곳과 마지막에 나오는 곳 (하나뿐이면 하나)."""
    seen = {}
    for base in BASES:
        rec = J.NORMAL[base]()
        for f in FILES:
            out = {}
            walk(rec[f], (), (), "", out)
            for (lab, p), locs in out.items():
                if not (f == "ROWS_A" and p.startswith("rows[]")) and (f, lab, p) not in seen:      # 행의 칸은 STORE_A 쪽에서 두 파일을 함께 바꾼다
                    seen[f, lab, p] = (base, {q: ways(at(rec[f], q), q[-1]) for q in (locs[0], locs[-1])})
    return seen


def cells_of(name):
    """정상 기록 하나가 가진 칸."""
    rec, out = J.NORMAL[name](), set()
    for f in FILES:
        o = {}
        walk(rec[f], (), (), "", o)
        out |= {(f, lab, p) for lab, p in o if not (f == "ROWS_A" and p.startswith("rows[]"))}
    return out


def all_jobs(seen):
    """→ [(칸, (바탕, 파일, 자리, 바꾸는 법))]."""
    return [(key, (base, key[0], q, how)) for key, (base, at_) in seen.items() for q, hows in at_.items() for how in hows]


def registered(doc, jobs):
    """표에서 되찾은 기대값 {바꾸는 일: 글자} — 모든 칸. 시험이 판정기 v4 의 결과와 견주는 것이다."""
    rows, nth, out = {**doc["본다"], **doc["일부만 본다"]}, {}, {}
    for key, job in jobs:
        row = rows.get("|".join(key))
        if row is None:
            out[job] = "받아들임"
            continue
        n = nth[key, job[3]] = nth.get((key, job[3]), -1) + 1
        out[job] = row[job[3]] if isinstance(row[job[3]], str) else row[job[3]][n]
    return out


def table(write):
    seen = paths()
    jobs = all_jobs(seen)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        res = pool.map(outcome, [j for _, j in jobs], chunksize=16)
        every = set().union(*pool.map(cells_of, J.NORMAL, chunksize=1))
    assert every == set(seen), ("바탕의 묶음이 덮지 못한 칸", sorted(map(str, every - set(seen)))[:20])
    cells = {}
    for (key, job), got in zip(jobs, res):
        cells.setdefault("|".join(key), {}).setdefault(job[3], []).append(text(got))
    # 까닭 — 받아들이는 칸마다 정확히 하나 · 쓰이지 않는 까닭은 없다
    open_, refused = {}, {}
    for key, d in cells.items():
        if not any("받아들임" in c for c in d.values()):
            refused[key] = d
            continue
        hit = [n for n, _, pats, _ in REASONS if any(re.fullmatch(q, key) for q in pats)]
        open_[key] = (hit, d)
    wrong = {k: v for k, v in open_.items() if len(v[0]) != 1}
    unused = [(n, q) for n, _, pats, _ in REASONS for q in pats if not any(re.fullmatch(q, k) for k in open_)]
    assert not wrong and not unused, (wrong, unused)
    for *_, cites in REASONS:
        proven(cites)
    open_ = {k: (v[0][0], v[1]) for k, v in open_.items()}
    never = {k: v for k, v in open_.items() if all(set(c) == {"받아들임"} for c in v[1].values())}
    partly = {k: v for k, v in open_.items() if k not in never}

    def row(key, d):
        """바탕 기록의 이름과 결과 — 그 칸의 처음 자리와 마지막 자리의 결과가 다르면 둘을 차례로 적는다."""
        return {"바탕": seen[tuple(key.split("|", 2))][0], **{h: c[0] if len(set(c)) == 1 else c for h, c in d.items()}}
    doc = {"뜻": "칸마다 바꿨을 때의 결과 (항목 번호 이름) — 값 (수는 위로 정수 1 · 실수 0.001) · 형 · 빠짐 · 아래로 (같은 만큼) · 바로 위 · 바로 아래 (실수의 바로 옆 수) · 글 속의 수 (그 마지막 수만 1 크게). 둘이면 바탕 기록에서 그 칸의 처음 자리와 마지막 자리. "
                 "'읽지 못함' 은 번호를 보지 않는다",
           "본다": {k: row(k, d) for k, d in refused.items()}, "일부만 본다": {k: {"까닭": n, **row(k, d)} for k, (n, d) in partly.items()},
           "보지 않는다": {n: {k: seen[tuple(k.split("|", 2))][0] for k, v in never.items() if v[0] == n} for n, *_ in REASONS if any(v[0] == n for v in never.values())},
           "까닭": {n: why for n, why, *_ in REASONS}}
    data = json.dumps(doc, ensure_ascii=False, indent=0, sort_keys=False) + "\n"
    if write:
        TABLE.write_text(data, encoding="utf-8")
    want = registered(json.loads(data), jobs)
    assert all(want[j] == text(g) for (_, j), g in zip(jobs, res))
    n_ref = sum(v != "받아들임" for v in want.values())
    print(f"0. 바탕 {len(BASES)} — 정상 기록 {len(J.NORMAL)} 의 칸 {len(every)} 을 모두 덮는다")
    print(f"1. 칸 {len(cells)} (파일별 " + " · ".join(f"{f} {sum(k.startswith(f + '|') for k in cells)}" for f in FILES) + f") · 바꾼 기록 {len(jobs)} = 거부 {n_ref} + 받아들임 {len(jobs) - n_ref}")
    print(f"   모두 거부 {len(refused)} · 일부만 거부 {len(partly)} · 보지 않음 {len(never)} — 까닭 {len(REASONS)} 가지 · 까닭 없는 칸 0")
    print(f"   표는 FIELD_TABLE_v5.json · sha256 {J.sha(data.encode())}" + ("" if write else f" · 저장된 표와 같음 {TABLE.read_text(encoding='utf-8') == data}"))
    print("2. 일부만 보는 칸")
    for k, (n, d) in partly.items():
        print(f"   {k}: " + " · ".join(f"{h} {' / '.join(dict.fromkeys(c))}" for h, c in d.items()) + f" — {n}")
    print("3. 받아들이는 칸의 까닭 — (보지 않는 칸 + 일부만 보는 칸)")
    for n, why, _, cites in REASONS:
        print(f"   {n} ({sum(v[0] == n for v in never.values())} + {sum(v[0] == n for v in partly.values())}): {why}."
              + (f" [{' · '.join(f'{path}:{no}' for path, no, _ in cites)}]" if cites else ""))


# ================================================================ 5. 확인을 하나씩 뺀 판정기 (--checks)
OVERLAP = {                                                            # 하나를 빼도 다른 확인이 같은 것을 막아 알아챌 수 없는 확인
    ("options_binding", 1, "options_file"): "봉인 MANIFEST 의 바이트가 등록 값이면 그 안의 항목도 등록 값이다 — 둘 가운데 하나만 있어도 같은 파일을 막는다",
    ("start_match", 1, "npy_files"): "세 곳에 적힌 같은 sha256 이다 — 세 파일의 바이트가 모두 등록 값이므로 하나만 견주어도 같다",
    ("start_match", 7, "partial_eval_count"): "앞의 partial_eval_bound 가 정수가 아니거나 음수인 평가 수를 먼저 막는다 — 완료 행과 같은 함수를 쓰므로 남는다",
    ("start_match", 12, "arrays_copy"): "승인 절의 사본끼리는 앞의 approval_copy 가 견준다 — 여섯 사본 가운데 하나만 등록 값과 견주어도 나머지가 따라온다",
    ("start_match", 14, "file_copy", "IDENTITY.start"): "처음 보는 표의 값은 뒤의 표들이 이 표와 견주고, 입력마다의 판정은 앞의 identity_copy 가 먼저 본다",
}


def why_overlaps(k):
    """그 확인의 까닭 — 확인의 이름 전체에 붙인 것이거나, 그 자리 하나에만 붙인 것."""
    return next((o for o in (k, k[:3]) if o in OVERLAP), None)


def placed(job):
    """칸 표의 한 기록이 거부되는 자리 → {항목: (번호, 이름, 자리)}."""
    return outcome(job)


def by_normal(name):
    """정상 기록 하나가 부르는 확인들."""
    used = set()
    J.judge(J.NORMAL[name](), used=used)
    return used


def by_case(i):
    """거부 경우 하나 → (부르는 확인들, 그것 하나를 빼면 판정이 적힌 것과 달라지는 확인들). 걸리지 않은 확인은 빼도 판정이 같다."""
    case, used = CASES[i], set()
    rec, pin = J.build(case)
    held = {(k, *v[1:4]) for k, v in J.judge(rec, pin, used=used).items() if v[0] is False}
    return used, {key for key in held if not J.holds(case[1], J.judge(rec, pin, frozenset([key])))}


def by_table(arg):
    """칸 표의 기록 — 그 확인에 걸리던 기록의 판정 (번호 · 이름) 이 표에 적힌 것과 달라진다."""
    key, jobs = arg
    judge = functools.partial(J.judge, skip=frozenset([key]))
    return any(text(outcome(job, judge)) != ALLOWED[job] for job in jobs)


def by_fact(arg):
    """사실 표의 사실 하나 — 한 칸만 바꾼 기록에서 그것 하나를 빼면 판정의 번호 · 이름이 달라지는 확인들 (아직 남은 것만 본다)."""
    fact, left = arg
    out = set()
    for _ in F.prepare([fact]):
        for job in F.one_changes(fact):
            for item, where in F.refused(job).items():
                key = (item, *where)
                if key in left - out and F.refused(job, frozenset([key])).get(item, (None, None))[:2] != where[:2]:
                    out.add(key)
    return out


def held_at(jobs, got):
    """{확인: 거기에 걸린 기록들}."""
    out = {}
    for job, g in zip(jobs, got):
        for item, where in g.items():
            out.setdefault((item, *where), []).append(job)
    return out


def checks():
    """확인을 하나씩 뺀다 — 거부 경우 · 칸 표 · 사실 표의 차례로, 앞에서 알아채지 못한 것만 다음으로 넘긴다."""
    global F
    F = load("facts_v5")
    ALLOWED.update(registered(json.loads(TABLE.read_text(encoding="utf-8")), all_jobs(paths())))
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:   # 기록은 작업자마다 하나씩 짓고 내려놓는다 (모두 들고 있으면 15 GiB 를 넘는다)
        tests = pool.map(by_case, range(len(CASES)), chunksize=2)
        keys = sorted(set().union(*pool.map(by_normal, J.NORMAL, chunksize=1), *(used for used, _ in tests)))
        noticed = set().union(*(hit for _, hit in tests))
        case, left = [k for k in keys if k in noticed], [k for k in keys if k not in noticed]
        seen = []
        for first in (True, False):                                    # 값만 바꾼 기록부터 — 거기서 알아챈 확인은 나머지를 보지 않는다 (답은 같다)
            names = {f"{k[0]} {k[1]} {k[2]}" for k in left}
            jobs = [j for j, t in ALLOWED.items() if (j[3] == "값") is first and names & set(t.split(" + "))]
            at = held_at(jobs, pool.map(placed, jobs, chunksize=16))
            hit = [k for k, ok in zip(left, pool.map(by_table, [(k, at.get(k, [])) for k in left], chunksize=1)) if ok]
            seen, left = seen + hit, [k for k in left if k not in hit]
        noticed = set().union(*pool.map(by_fact, [(fact, frozenset(left)) for fact in F.facts_of()], chunksize=1))
        more = [k for k in left if k in noticed]
    left = [k for k in left if k not in more]
    print(f"확인을 하나씩 뺀 판정기 {len(keys)} — 거부 경우 {len(tests)} 가 알아챔 {len(case)} · 칸 표가 더 알아챔 {len(seen)} · 사실 표가 더 알아챔 {len(more)} · "
          f"알아채지 못함 {len(left)}")
    for k in left:
        print(f"   {J.label(k)} — {OVERLAP.get(why_overlaps(k), '까닭 없음')}")
    assert {why_overlaps(k) for k in left} == set(OVERLAP), "알아채지 못한 확인의 목록이 적어 둔 것과 다르다"


# ================================================================ 6. 합성 기록의 꼴이 실제 기록과 같은가
def kinds(doc):
    """→ {(어느 것, 경로): 형들} — 한 종류에 칸이 많으면 200 군데쯤 본다."""
    out = {}
    walk(doc, (), (), "", out)
    return {k: {type(at(doc, q) if q else doc).__name__ for q in qs[::max(1, len(qs) // 200)]} for k, qs in out.items()}


def shape():
    real = dict(J.REAL, ROWS_A=J.load("ROWS_A.json"), SUPERVISOR_A=J.REAL_LINES)
    made = J.folder(units=J.UNITS, tweak=lambda r: J.solver_error(r, 12) if r["unit"] == "J_V|A1|0" else None)   # 실제 기록처럼 오류로 끝난 행이 있는 것
    added, only_real, total = [], [], 0
    for f in J.PARTS:
        x, y = kinds(real[f]), kinds(made[f])
        total += len(y)
        added += [(f, k[1]) for k in y if k not in x]
        only_real += [(f, k[1]) for k in x if k not in y]
        for k in set(x) & set(y):
            assert x[k] <= y[k] or y[k] <= x[k], (f, k, x[k], y[k])
    names = {f: sorted({p for g, p in added if g == f}) for f, _ in added}
    print(f"전체 크기 합성 기록의 칸 {total} · 2026-12-08 기록의 칸과 견줌 — 합성에만 있는 칸 {len(added)} (2b 가 더하는 칸) · 실제에만 있는 칸 {len(only_real)} (합성 기록에 없는 경고의 글)")
    for f, ps in names.items():
        print(f"   2b 가 더함 · {f} {len(ps)}: " + " · ".join(ps))
    left = sorted({f"{f}: {p}" for f, p in only_real})
    print("   실제에만: " + (" · ".join(left) or "없음"))
    assert all(f == "WARNINGS" and p.startswith("keys.RuntimeWarning") for f, p in only_real), left
    assert all(re.search(r"(^|\.)(options|options_error|start|start_\w+|x_base|x_first|x_first_note|options_received|options_generation|opts_path)([.\[]|$)", p) for _, p in added), names


ALLOWED = {}
CASES = J.FOLDER_REFUSE + J.DIRECT_REFUSE + J.MORE_REFUSE + J.V5_REFUSE

if __name__ == "__main__":
    gc.disable()
    shape() if "--shape" in sys.argv else checks() if "--checks" in sys.argv else table("--write" in sys.argv)
