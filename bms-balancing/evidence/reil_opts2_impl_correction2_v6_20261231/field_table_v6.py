"""2b 구현 요청서 v6 의 계산 근거 3 — 칸 표. 구현이 아니다 (judge_model_v6.py 의 모형으로 센다).

두 새 항목이 읽는 열다섯 기록의 모든 칸을 하나씩 바꿔 본다 — 값 · 형 · 빠짐. 수는 위와 아래로 (정수 1 · 실수 0.001), 실수는 바로 옆의 두 수로도 바꾼다. 글은 한 자를 더하고, 해시면 다른
해시로 바꾸고, 수가 든 글이면 그 마지막 수만 1 크게도 바꾼다. 행의 칸은 두 파일에서, 부분 기록의 칸은 세 곳에서 함께 바꾼다.
  1. 칸마다 답이 무엇인가 — 거부 (번호와 이름) · 보류 (걸린 확인 전부) · 받음 → FIELD_TABLE_v6.json (요청서 §6-1 의 시험이 판정기 v4 와 견줄 표). 바탕은 모두 받음인 정상 기록이다.
     보류가 되는 정상 기록에만 있는 칸은 그 기록을 바탕으로 따로 적는다 — 바꾸기 전부터 보류라 '받지 않는다' 로 셀 수 없다
  2. 받는 칸마다 까닭이 하나 있는가 (까닭 없는 칸 0 · 쓰이지 않는 까닭 0) — 모두 '이 기록만으로는 맞는 값을 알 수 없는 것' 이다
     wave 마다 되풀이되는 네 기록의 칸은 wave 가 일곱인 표 (`JOINED`) 의 마지막 자리에서도 바꿔 본다 — 답이 같아야 한다
  3. (--checks) 확인을 하나씩 뺀 판정기를 거부 · 보류 경우와 이 표 · 사실 표 (facts_v6.py) 가운데 무엇이 알아채는가. unit · 행 · wave 마다 되풀이해서 부르는 확인은 한 무리의 자리
     (A2 의 unit · 행 3 – 10 · run 64 뒤 · 다섯째 뒤의 wave …) 에서만 뺀 판정기도 하나씩 본다 — 줄인 표의 자리만 맞는 판정기가 시험을 모두 지날 수 있는가
  4. (--shape) 전체 크기 합성 기록의 칸이 2026-12-08 실행의 기록과 같은가 — 다른 것은 2b 가 더하는 칸과 실제에서만 난 오류 · 경고뿐이어야 한다

usage (저장소 뿌리에서): python3 -I -B …/field_table_v6.py [--write | --checks | --shape]"""
import ast
import functools
import gc
import importlib.util
import json
import math
import multiprocessing
import re
import sys
from itertools import islice
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = sys.modules.get("judge_model_v6") or load("judge_model_v6")
TABLE = HERE / "FIELD_TABLE_v6.json"

# ================================================================ 1. 칸 — (파일, 어느 것, 경로) 와 그 자리
FILES = {f: tuple(i for i in J.READS if f in J.READS[i][1]) for f in J.PARTS}
BASES = ("stopped", "no_call_row", "stopped_no_call_partial", "rho_precondition", "last_wave_not_started", "waves_zero", "unit_over_900_s", "slow_unit_in_a_stopped_wave", "partial_with_nan",
         "stopped_in_reevaluation", "stopped_by_an_unclassified_end", "rows_without_a_witness", "workers_saw_the_deadline_too", "invalid_disk_stop", "invalid_rule_error", "invalid_bad_wall_time", "invalid_format_error",
         "invalid_process_left_behind", "invalid_queue_left_unread", "invalid_output_over_the_limit_after_a_wave", "invalid_disk_check_failed_after_a_wave",
         "invalid_input_changed_at_the_end", "invalid_too_large_after_the_end_record", "invalid_child_killed_at_the_limit", "launcher_postcheck_failed",
         "stopped_after_an_early_failure_was_recorded", "rows_without_labels", "stopped_after_the_value_was_recalculated")      # 이 묶음과 아래의 둘이 정상 기록 모두의 칸을 덮는다
HELD_BASES = ("another_text_among_the_warnings", "reevaluation_failed_on_an_edge", "reevaluation_of_a_ratio_failed_on_an_edge", "one_value_not_finite_on_an_edge")      # 바꾸기 전부터 보류인 기록 — 다른 기록에는 없는 칸만 여기서 본다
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


def caught(got):
    """판정 → {항목: (답, ((번호, 이름, 자리), …))} (받지 않은 것만). 거부는 처음 어긋난 확인 하나 · 보류는 보류한 확인 전부다."""
    return {k: (v[5], (v[1:4],) if v[5] == "거부" else v[6]) for k, v in got.items() if v[5] != "받음"}


def outcome(job, judge=None):
    """그 칸을 바꾼 기록의 판정 (`caught` 의 꼴). 기록은 제자리에서 바꾸고 되돌린다.
    judge(기록, items=항목들) — 여기서는 모형 (그 기록을 지은 unit 표로), 요청서 §6-1 의 시험에서는 판정기 v4 의 확인 함수를 넘긴다."""
    base, f, keys, how = job
    judge = judge or functools.partial(J.judge, pin=dict(J.PIN, units=J.TABLE[0]))
    rec = BASE.get((J.TABLE[0], base)) or BASE.setdefault((J.TABLE[0], base), J.NORMAL[base]())
    saved = []
    for o, ks in places(rec, f, keys):
        par = at(o, ks[:-1])
        saved.append((par, ks[-1], par[ks[-1]], list(par.items()) if isinstance(par, dict) else None))
    try:
        for par, k, v, _ in saved:
            new = change(v, how)
            if new is GONE:
                del par[k]
            else:
                par[k] = new
        got = judge(rec, items=FILES[f])
    finally:
        for par, k, v, items in reversed(saved):
            if items is None:
                par[k] = v
            else:
                par.clear()
                par.update(items)
    return caught(got)


def text(got):
    """표에 적는 글자 — '받음', 아니면 걸린 확인마다 '항목 답 번호 이름' (보류는 자리까지). 확인을 하다 예외가 난 것은 번호 없이 '읽지 못함' 이라고만 적는다."""
    return " + ".join(f"{k} {answer} " + ("읽지 못함" if name == "unreadable" else f"{n} {name}" + (f" ({where})" if answer == "보류" and where else ""))
                      for k, (answer, held) in sorted(got.items()) for n, name, where in held) or "받음"


# ================================================================ 3. 받는 칸의 까닭 — (이름, 까닭, 칸의 꼴들, 근거). 꼴은 "파일|어느 것|경로" 전체에 맞춘다
# 까닭의 글에서 '본다 · 견준다' 는 어긋나면 받지 않는다는 뜻이다 — 거부인지 보류인지는 확인마다 정해져 있다 (checks_table_v6.py)
# 근거: (파일, 줄, 글자) = 그 줄에 그 글자가 있다. 여기 든 칸은 모두 '이 기록만으로는 맞는 값을 알 수 없는 것' 이다 — 같은 값이 다른 곳에도 적혀 있으면 견준다 (copies_v6.py 가 기계로 본다)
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


reason("최적화기가 돌려준 값", "실험 자료로 다시 계산해야 맞는지 알 수 있는데 판정기는 자료를 열지 않는다. 점은 상자 안인지, 잔차 · 등급 · 닿은 경계 · 증인과 맞는지를, 수는 형과 범위 (평가 9 ≤ `nfev` ≤ 9 + 2 × `nit`) 를 본다 (6). 같은 자료의 같은 점을 돌려준 두 행은 값과 성분도 같아야 한다 (7). 평가 수는 경고의 수와 견준다 (평가 하나에 나는 경고의 수는 2026-12-08 의 버릇이라 어긋나면 보류다 — 오류로 끝난 행은 마지막 평가 하나의 폭이 있다). 다음 단계가 읽는 목적함수 값과 ρ 의 분모는 "
       "서로 견준다 (6 · 5). ρ 행의 두 성분은 값에서 되짚는다 — 값을 정한 쪽은 정확히 견주고, 다른 쪽은 그보다 크지 않다는 것만 본다 (C4-B 가 마지막 분모로 다시 나눌 때 읽는 값이다). 외삽 라벨을 세다 난 오류는 꼴과, 두 라벨이 `미확인` 인 것만 본다. 오류 없이 `미확인` 인 행도 있어 그 칸이 빠진 것은 모른다 (reil_c5_pilot.py:264)",
       [ROW + r"(x\[\]|nit|n_nonfinite|n_out_[NP]E|cpu|error\.(type|message|traceback(\[\])?))", r"STORE_A\|완료 · 오류\|phase_a\.<unit>\[\]\.n_eval",
        r"STORE_A\|완료 · ρ\|phase_a\.<unit>\[\]\.components\.J_[VD]", ROW + r"label_error(\.(type|message|traceback(\[\])?))?"],
       ("scripts/reil_c5_pilot.py", 264, '"미확인" if seg.size == 0'))
reason("부분 기록의 수와 점", "작업자가 구조 오류와 함께 돌려준 것이다. 세 곳의 사본이 서로 같은지 (7 의 `pair`) 와 형 · 범위, 돌려받은 칸끼리 맞는지를 본다 — 평가 수는 감시가 본 하한이거나 그보다 하나 크고, "
       "시작한 때는 시작 통지 뒤 · 받은 때 앞이다. 끝나지 않은 작업의 값이라 다음 단계는 읽지 않는다. 재평가와 라벨의 칸은 값 · 두 성분과 오류가 났다는 것만 같은 점의 다른 행과 견주고, 나머지는 보지 않는다. 여기서는 세 곳을 함께 바꿨다",
       [CUT + r"(n_eval|n_nonfinite|t_start|warnings\[\]|warnings_n_total|x\[\]|fun|nit|error\.(type|message|traceback\[\]))",
        CUT + r"(components\.J_[VD]|reeval_error\.(kind|message|origin|stage|traceback(\[\])?|type)|residuals\.(box|box_by_coord(\[\])?|g)|active\.(bounds(\[\]\[\])?|g))"])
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
       [r"HEADER\|\|(kind|identity\.note|implementation_basis\.note)", r"END_RECORD\|\|(kind|validity_scope|experiment\.note|stderr_bytes_at_end\.note)", r"META\|\|stage\.rule",
        r"(RULE_A|RESOURCES)\|\|note", r"ROWS_A\|\|order", r"WARNINGS\|\|(scope|reeval_warnings)", r"COUNTS\|\|plan_counts\.phase_a\.(note|identity(\.(units|runs))?)"])


# ================================================================ 4. 계산
def paths(bases=BASES, skip=()):
    """→ {(파일, 어느 것, 경로): (바탕 기록, {자리: 바꾸는 법들})} — 자리는 그 칸이 처음 나오는 곳과 마지막에 나오는 곳 (하나뿐이면 하나). skip 의 칸은 빼고 본다."""
    seen = {}
    for base in bases:
        rec = J.NORMAL[base]()
        for f in FILES:
            out = {}
            walk(rec[f], (), (), "", out)
            for (lab, p), locs in out.items():
                if not (f == "ROWS_A" and p.startswith("rows[]")) and (f, lab, p) not in seen and (f, lab, p) not in skip:      # 행의 칸은 STORE_A 쪽에서 두 파일을 함께 바꾼다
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


REPEATED = ("SUPERVISOR_A", "RULE_A", "OPERATION", "RESOURCES")          # wave 마다 하나씩 되풀이되는 기록


def late_jobs():
    """→ [(칸, 바꾸는 일)] — 이은 표의 바탕에서 위의 네 기록의 칸마다 마지막 자리를 값과 형으로."""
    return [(key, (base, key[0], q, how)) for key, (base, at_) in J.on_table(J.JOINED, paths).items() if key[0] in REPEATED for q in list(at_)[-1:] for how in KINDS[:2]]


def on_joined(job, judge=None):
    """`outcome` 을 이은 표에서."""
    return J.on_table(J.JOINED, outcome, job, judge)


def as_registered(want, jobs, late):
    """이은 표의 일마다 줄인 표에 적힌 답 — 그 칸의 마지막 자리의 것."""
    last = {(key, job[3]): want[job] for key, job in jobs}
    return {job: last[key, job[3]] for key, job in late}


def kind(v):
    """표의 글자 → 답 (항목 가운데 하나라도 거부면 거부)."""
    return "받음" if v == "받음" else "거부" if any(" 거부 " in x for x in v.split(" + ")) else "보류"


def registered(doc, jobs):
    """표에서 되찾은 기대값 {바꾸는 일: 글자} — 모든 칸. 시험이 판정기 v4 의 결과와 견주는 것이다."""
    rows, nth, out = {**doc["본다"], **doc["일부만 본다"], **doc["보류인 기록에만 있다"]}, {}, {}
    for key, job in jobs:
        row = rows.get("|".join(key))
        if row is None:
            out[job] = "받음"
            continue
        n = nth[key, job[3]] = nth.get((key, job[3]), -1) + 1
        out[job] = row[job[3]] if isinstance(row[job[3]], str) else row[job[3]][n]
    return out


def held_as_it_is(name):
    return caught(J.judge(J.NORMAL[name]()))


def table(write):
    seen = paths()
    alone = paths(HELD_BASES, seen)
    jobs, late = all_jobs(seen), all_jobs(alone)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        assert not any(pool.map(held_as_it_is, BASES, chunksize=1)), "바탕은 모두 받음이어야 한다"
        plain = dict(zip(HELD_BASES, map(text, pool.map(held_as_it_is, HELD_BASES, chunksize=1))))
        assert all(kind(v) == "보류" for v in plain.values()), "여기 적은 바탕은 모두 보류여야 한다"
        res = pool.map(outcome, [j for _, j in jobs], chunksize=16)
        res_late = pool.map(outcome, [j for _, j in late], chunksize=4)
        every = set().union(*pool.map(cells_of, J.NORMAL, chunksize=1))
    assert every == {*seen, *alone}, ("바탕의 묶음이 덮지 못한 칸", sorted(map(str, every - {*seen, *alone}))[:20])
    cells = {}
    for (key, job), got in zip(jobs, res):
        cells.setdefault("|".join(key), {}).setdefault(job[3], []).append(text(got))
    # 까닭 — 받는 칸마다 정확히 하나 · 쓰이지 않는 까닭은 없다
    open_, refused = {}, {}
    for key, d in cells.items():
        if not any("받음" in c for c in d.values()):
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
    never = {k: v for k, v in open_.items() if all(set(c) == {"받음"} for c in v[1].values())}
    partly = {k: v for k, v in open_.items() if k not in never}

    cells_late = {}
    for (key, job), got in zip(late, res_late):
        cells_late.setdefault("|".join(key), {}).setdefault(job[3], []).append(text(got))

    def row(key, d, src=seen):
        """바탕 기록의 이름과 결과 — 그 칸의 처음 자리와 마지막 자리의 결과가 다르면 둘을 차례로 적는다."""
        return {"바탕": src[tuple(key.split("|", 2))][0], **{h: c[0] if len(set(c)) == 1 else c for h, c in d.items()}}
    doc = {"뜻": "칸마다 바꿨을 때의 결과 ('받음' · 아니면 '항목 답 번호 이름' — 거부는 처음 어긋난 확인 하나, 보류는 걸린 확인 전부를 자리까지) — 값 (수는 위로 정수 1 · 실수 0.001) · 형 · 빠짐 · 아래로 (같은 만큼) · 바로 위 · 바로 아래 (실수의 바로 옆 수) · "
                 "글 속의 수 (그 마지막 수만 1 크게). 둘이면 바탕 기록에서 그 칸의 처음 자리와 마지막 자리. '읽지 못함' 은 확인을 하다 예외가 난 것이고 번호를 보지 않는다",
           "본다": {k: row(k, d) for k, d in refused.items()}, "일부만 본다": {k: {"까닭": n, **row(k, d)} for k, (n, d) in partly.items()},
           "보지 않는다": {n: {k: seen[tuple(k.split("|", 2))][0] for k, v in never.items() if v[0] == n} for n, *_ in REASONS if any(v[0] == n for v in never.values())},
           "까닭": {n: why for n, why, *_ in REASONS},
           "보류인 바탕의 답": plain, "보류인 기록에만 있다": {k: row(k, d, alone) for k, d in cells_late.items()}}
    data = json.dumps(doc, ensure_ascii=False, indent=0, sort_keys=False) + "\n"
    if write:
        TABLE.write_text(data, encoding="utf-8")
    want = registered(json.loads(data), jobs)
    assert all(want[j] == text(g) for (_, j), g in zip(jobs, res))
    want_late = registered(json.loads(data), late)
    assert all(want_late[j] == text(g) for (_, j), g in zip(late, res_late))
    far = late_jobs()
    want_far = as_registered(want, jobs, far)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        other = [(j, want_far[j], text(g)) for (_, j), g in zip(far, pool.map(on_joined, [j for _, j in far], chunksize=16)) if text(g) != want_far[j]]
    assert not other, other[:5]
    n_ref, n_held, n_ok = (sum(kind(v) == k for v in want.values()) for k in ("거부", "보류", "받음"))
    print(f"0. 바탕 {len(BASES)} (모두 받음) 이 덮는 칸 {len(seen)} · 보류가 되는 정상 기록 {len(HELD_BASES)} 에만 있는 칸 {len(alone)} — 둘을 합치면 정상 기록 {len(J.NORMAL)} 의 칸 {len(every)} 모두다")
    print(f"1. 칸 {len(cells)} (파일별 " + " · ".join(f"{f} {sum(k.startswith(f + '|') for k in cells)}" for f in FILES) + f") · 바꾼 기록 {len(jobs)} = 거부 {n_ref} + 보류 {n_held} + 받음 {n_ok}")
    held = {k for k, d in cells.items() if any(kind(x) == "보류" for c in d.values() for x in c)}
    read = sum("읽지 못함" in v for v in want.values())
    print(f"   어떻게 바꿔도 받지 않음 {len(refused)} · 일부만 받지 않음 {len(partly)} · 보지 않음 {len(never)} — 까닭 {len(REASONS)} 가지 · 까닭 없는 칸 0 · 보류가 나오는 칸 {len(held)} · 확인을 하다 예외가 난 기록 {read} (보류)")
    for name, n in Counter(x.split(" 보류 ", 1)[1] for v in want.values() if kind(v) == "보류" for x in v.split(" + ") if " 보류 " in x).most_common():
        print(f"   보류 · {name} {n}")
    same = sum(v == plain[j[0]] for j, v in want_late.items())
    n = Counter(kind(v) for v in want_late.values())
    print(f"   보류가 되는 정상 기록에만 있는 칸 {len(alone)} — 바꾼 기록 {len(late)} = 거부 {n['거부']} + 보류 {n['보류']} (그 가운데 바탕의 답 그대로 {same}) + 받음 {n['받음']}")
    for k, d in cells_late.items():
        print(f"      {k}: " + " · ".join(f"{h} {' / '.join(dict.fromkeys(c))}" for h, c in d.items()))
    print(f"   이은 표 (wave {len(J.plan(J.JOINED, {}, J.MAT['npy']))}) 의 바탕에서 {' · '.join(REPEATED)} 의 칸 {len({k for k, _ in far})} 마다 마지막 자리를 값과 형으로 바꾼 기록 {len(far)} — 답이 모두 위와 같다")
    print(f"   표는 FIELD_TABLE_v6.json · sha256 {J.sha(data.encode())}" + ("" if write else f" · 저장된 표와 같음 {TABLE.read_text(encoding='utf-8') == data}"))
    print("2. 일부만 보는 칸")
    for k, (n, d) in partly.items():
        print(f"   {k}: " + " · ".join(f"{h} {' / '.join(dict.fromkeys(c))}" for h, c in d.items()) + f" — {n}")
    print("3. 받는 칸의 까닭 — (보지 않는 칸 + 일부만 보는 칸)")
    for n, why, _, cites in REASONS:
        print(f"   {n} ({sum(v[0] == n for v in never.values())} + {sum(v[0] == n for v in partly.values())}): {why}."
              + (f" [{' · '.join(f'{path}:{no}' for path, no, _ in cites)}]" if cites else ""))


# ================================================================ 5. 확인을 하나씩 뺀 판정기 (--checks)
OVERLAP = {                                                            # 하나를 빼도 다른 확인이 같은 것을 막아 알아챌 수 없는 확인
    ("options_binding", 1, "options_file"): "봉인 MANIFEST 의 바이트가 등록 값이면 그 안의 항목도 등록 값이다 — 둘 가운데 하나만 있어도 같은 파일을 막는다",
    ("start_match", 1, "npy_files"): "세 곳에 적힌 같은 sha256 이다 — 세 파일의 바이트가 모두 등록 값이므로 하나만 견주어도 같다",
    ("start_match", 12, "arrays_copy"): "승인 절의 사본끼리는 앞의 approval_copy 가 견준다 — 여섯 사본 가운데 하나만 등록 값과 견주어도 나머지가 따라온다",
    ("start_match", 14, "file_copy", "IDENTITY.start"): "처음 보는 표의 값은 뒤의 표들이 이 표와 견주고, 입력마다의 판정은 앞의 identity_copy 가 먼저 본다",
}


def why_overlaps(k):
    """그 확인의 까닭 — 확인의 이름 전체에 붙인 것이거나, 그 자리 하나에만 붙인 것."""
    return next((o for o in (k, k[:3]) if o in OVERLAP), None)


CLASSES = ("줄인 표의 unit", "A2", "행 3 – 10", "run 64 앞", "run 64 뒤", "앞의 네 wave", "다섯째 뒤의 wave", "멈춘 wave", "중지 없이 끝난 wave")      # 되풀이해서 부르는 확인의 자리를 나눈 무리 — 서로 겹친다
SEEN_FIRST = {                                                         # 한 무리에서만 빼면 알아챌 수 없는 확인 → (그런 무리, 까닭)
    ("start_match", 6, "row_result", "목적함수의 조각"): (("다섯째 뒤의 wave",), "그 wave 는 모두 ρ 이고, ρ 의 두 성분은 2 의 rho_value 가 먼저 본다"),
    **{("start_match", *k): (("멈춘 wave",), "앞의 stop ('감시의 중지와 같음') 이 맞으면 멈춘 wave 에는 늘 돌려준 중지가 있다") for k in ((2, "stop", "까닭이 있음"), (4, "missing_stop", "구조 사건"), (4, "missing_stop", "끝나지 않은 작업"))},
    ("start_match", 2, "stop", "감시의 중지와 같음"): (("중지 없이 끝난 wave",), "감시가 까닭을 적은 wave 만 보는 확인이다 — 중지 없이 끝난 wave 의 돌려준 까닭은 옆의 두 확인이 본다"),
    **{("start_match", 13, "loop_relation", k): (("멈춘 wave",), "중지 없이 끝난 wave 만 보는 확인이다") for k in ("중지 없이 끝난 wave", "스스로 끝난 작업자의 코드")},
    **{("start_match", *k): (("중지 없이 끝난 wave",), "멈춘 wave 만 보는 확인이다") for k in ((9, "rule_record", "까닭의 글"), (9, "rule_record", "멈춘 wave 의 unit"), (13, "loop_relation", "시작하지 못한 wave"),
                                                                                                        (9, "stop_text", "다 읽지 못한 큐"), (9, "rule_record", "판정 함수의 메모리 오류"))},
    ("start_match", 7, "entry_task", "규칙의 사건은 맨 앞에 하나"): (("중지 없이 끝난 wave",), "규칙의 사건은 늘 그 wave 를 멈춘다 — 그런 wave 에 적혀 있으면 앞의 두 확인 (4 의 구조 사건 · 번호 없는 항목의 꼴) 이나 9 의 stop_text 가 거부한다"),
    ("start_match", 9, "rule_record", "tick 이 없는 부름"): (("중지 없이 끝난 wave",), "규칙의 사건이 적힌 wave 만 보는 확인이고, 규칙의 사건은 늘 그 wave 를 멈춘다 (위와 같다)"),
    ("start_match", 9, "post_items", "세지 않은 용량 표본"): (("중지 없이 끝난 wave",), "한도를 넘은 디스크 표본이 있는 wave 는 늘 멈춘다 — 중지 없이 끝난 wave 에 그런 표본이 적혀 있으면 바로 뒤의 stop_text ('감시') 가 거부한다"),
    ("start_match", 9, "stop_text", "수 대신 적힌 이름"): (("중지 없이 끝난 wave",), "규칙이 까닭을 지은 wave 만 보는 확인이다 — 중지 없이 끝난 wave 에 그런 글이 있으면 뒤의 unit_reasons 나 사후 검사의 글이 거부한다"),
}


def around(source):
    """확인을 부르는 줄 → 그 줄을 둘러싼 반복의 변수와 함수의 인자의 이름."""
    out = {}

    def go(node, names):
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            names = tuple(a.arg for a in node.args.args)
        elif isinstance(node, ast.For):
            names += tuple(n.id for n in ast.walk(node.target) if isinstance(n, ast.Name))
        elif isinstance(node, ast.Call) and getattr(node.func, "id", None) == "need":
            out.update(dict.fromkeys(range(node.lineno, node.end_lineno + 1), names))
        for child in ast.iter_child_nodes(node):
            go(child, names)
    go(ast.parse(source), ())
    return out


AROUND, WAVE_OF, ENDED, NTH = around(Path(J.__file__).read_text(encoding="utf-8")), {}, {}, {}      # ENDED = {부른 wave 의 번호: 중지 없이 끝났는가} · NTH = {감시 줄: 몇째 줄인가} — 줄에 적힌 번호는 바뀌었을 수 있다


def seat(call):
    """그 확인을 어느 unit · run · wave 를 두고 불렀는가 → 무리들. 되풀이 밖에서 부른 것 (기록 전체를 한 번에 견주는 확인) 은 없음."""
    v, names = call.f_locals, AROUND.get(call.f_lineno, ())
    d = v["task"].get(v.get("tid")) if "task" in v and ("e" in names or "tid" in names) else next((v[n] for n in ("x", "r") if n in names and isinstance(v[n], dict)), {})
    d = d or {}
    d = d.get("structural_partial", d) if "unit" not in d else d
    unit, run, wave = d.get("unit") or (v["u"] if "u" in names else None), d.get("run_id"), NTH.get(id(v["ln"]), v["ln"].get("wave")) if "ln" in names else None
    out = []
    if isinstance(unit, str) and unit.count("|") == 2:
        _, region, row = unit.split("|")
        out.append("A2" if region == "A2" else "행 3 – 10" if int(row) > 2 else "줄인 표의 unit")
        wave = wave or (1 if unit[:4] in ("J_V|", "J_D|") else WAVE_OF.get(unit))      # ρ 가 아닌 unit 은 모두 첫 wave 다
    if type(run) is int:
        out.append("run 64 앞" if run < 64 else "run 64 뒤")
    if type(wave) is int:
        out.append("앞의 네 wave" if wave < 5 else "다섯째 뒤의 wave")
        if wave in ENDED:
            out.append("중지 없이 끝난 wave" if ENDED[wave] else "멈춘 wave")
    return tuple(out)


class Watched(J.Need):
    """판정기의 확인을 지켜본다 — 부른 자리 (asked) 와 어긋난 자리 (failed) 를 적고, miss = (확인, 무리) 면 그 무리의 자리에서 어긋난 그 확인을 보지 않는다 (무리가 없으면 어디서나)."""
    asked, failed, miss = None, [], (None, None)

    def once(self, what, content, look):
        return super().once(what, content, look) if (what, content, self.skip) in J.PASSED and Watched.asked is None else look()

    def __call__(self, name, where, ok):
        key = (self.item, self.n, name, where)
        if Watched.asked is not None:
            Watched.asked |= {(key, c) for c in (None, *seat(sys._getframe(1)))}
        if not ok:
            here = (None, *seat(sys._getframe(1)))
            Watched.failed += [(key, c) for c in here]
            if Watched.miss[0] == key and Watched.miss[1] in here:
                return
        super().__call__(name, where, ok)


def watched(rec, pin, miss=(None, None), ask=False, **kw):
    """지켜보며 판정한다 → 결과. 부른 자리와 어긋난 자리는 `Watched` 에 남는다."""
    NTH.clear()
    try:
        NTH.update({id(ln): k + 1 for k, ln in enumerate(rec["SUPERVISOR_A"])})
        ran = [u for u in rec["HEADER"]["units"] if u not in rec["STORE_A"]["not_run"]]
        WAVE_OF.clear()
        WAVE_OF.update({u: i + 2 for i, u in enumerate(u for u in ran if u.startswith("rho|"))})
        ENDED.clear()
        ENDED.update({k + 1: ln["global_stop"] is None for k, ln in enumerate(rec["SUPERVISOR_A"]) if ln["supervise_called"] is True})
    except Exception:                                                  # 바꾼 기록이라 계획을 읽을 수 없다 — 바탕의 것을 그대로 쓴다
        pass
    Watched.asked, Watched.failed, Watched.miss, J.Need = set() if ask else None, [], miss, Watched
    try:
        return J.judge(rec, pin, **kw)
    finally:
        J.Need = Watched.__base__


def asks(job):
    """정상 기록 하나가 부르는 (확인, 무리) 들 — 전체 크기 · 이은 표 · 줄인 표에서. unit 표는 이름으로 받는다 — 표 자체를 넘기면 나뉜 프로세스에는 사본이 간다."""
    which, name = job
    table_ = {"이은 표": J.JOINED, "줄인 표": J.SMALL}.get(which)
    J.PLAIN = True                                                     # 지난 행을 건너뛰지 않고 모두 부른다
    try:
        watched(J.FULL[name]() if table_ is None else J.on_table(table_, J.NORMAL[name]), dict(J.PIN, units=table_) if table_ else J.PIN, ask=True)
    finally:
        J.PLAIN = False
    return Watched.asked


def tests():
    """등록한 시험의 기록 — (unit 표, 경우의 번호나 보류가 되는 정상 기록의 이름)."""
    far = J.PARTIAL_REFUSE + J.WIDE_REFUSE
    return [("줄인 표", i) for i in (*range(len(J.EVERY)), *J.WAITS)] + [("이은 표", i) for i in (*(i for i, c in enumerate(J.EVERY) if c not in far), *J.WAITS)]


def made(test):
    """→ (기대, 기록, 고정값)."""
    which, i = test
    table_ = J.JOINED if which == "이은 표" else J.SMALL
    if i in J.WAITS:
        return J.wanted_of(i), J.on_table(table_, J.NORMAL[i]), dict(J.PIN, units=table_)
    name, want = J.EVERY[i][:2]
    return (J.ON_JOINED.get(name, want) if which == "이은 표" else want, *J.build(J.EVERY[i], table_))


def fails(test):
    """시험의 기록 하나에서 어긋난 (확인, 무리) 들."""
    want, rec, pin = made(test)
    assert J.holds(want, watched(rec, pin)), test
    return set(Watched.failed)


def told_by_test(arg):
    """시험의 기록 하나로, 그것을 뺀 판정기의 답이 적힌 것과 달라지는 (확인, 무리) 들."""
    test, pairs = arg
    want, rec, pin = made(test)
    return {p for p in pairs if not J.holds(want, watched(rec, pin, p))}


def by_cell(job, miss=(None, None)):
    """칸 표의 일 하나를 지켜보며 — (이은 표인가, 일)."""
    far, job = job
    run = on_joined if far else outcome
    pin = J.PIN_JOINED if far else J.PIN_SMALL
    return text(run(job, lambda r, items: watched(r, pin, miss, items=items)))


def fails_in_cell(job):
    by_cell(job)
    return set(Watched.failed)


def told_by_cell(arg):
    job, pairs = arg
    return {p for p in pairs if by_cell(job, p) != ALLOWED[job]}


def told_by_fact(arg):
    """사실 표의 사실 하나 — 한 칸만 바꾼 기록에서 그것 하나를 빼면 판정의 글자가 달라지는 확인들 (아직 남은 것만 본다)."""
    fact, left = arg
    out = set()
    for _ in F.prepare([fact]):
        for job in F.one_changes(fact):
            got = F.refused(job)
            out |= {key for key in keys_of(got) if key in left - out and text(F.refused(job, frozenset([key]))) != text(got)}
    return out


def keys_of(got):
    return [(k, *at_) for k, (_, held) in got.items() for at_ in held]


def settle(pool, told, pairs, jobs, failed, most=16):
    """짝마다 그것이 어긋난 기록을 차례로 (많아야 most 개) 대 본다 → 알아챈 짝. 같은 기록을 쓰는 짝은 모아서 한 번만 짓는다."""
    at_, found = {}, set()
    for job, some in sorted(zip(jobs, failed), key=lambda v: len(v[1])):      # 어긋난 확인이 적은 기록부터 — 다른 확인도 함께 걸린 기록은 그 하나를 빼도 답이 그대로다
        for p in some & pairs:
            at_.setdefault(p, []).append(job)
    left = {p: islice(js, most) for p, js in at_.items()}
    while left:
        turn = {}
        for p in [*left]:
            job = next(left[p], None)
            if job is None:
                del left[p]
            else:
                turn.setdefault(job, []).append(p)
        for got in pool.map(told, turn.items(), chunksize=1):
            found |= got
        left = {p: js for p, js in left.items() if p not in found}
    return found


def checks():
    """확인을 어디서나 뺀 판정기와 한 무리의 자리에서만 뺀 판정기 — 거부 · 보류 경우 · 칸 표 · 사실 표 (어디서나 뺀 것만) 의 차례로, 앞에서 알아채지 못한 것만 다음으로 넘긴다."""
    global F
    F = load("facts_v6")
    jobs, far = all_jobs(paths()), late_jobs()
    small = registered(json.loads(TABLE.read_text(encoding="utf-8")), jobs)
    ALLOWED.update({(False, j): v for j, v in small.items()})
    ALLOWED.update({(True, j): v for j, v in as_registered(small, jobs, far).items()})
    for rec, pin in ((J.FULL["full_complete"](), J.PIN), (J.NORMAL["complete"](), J.PIN_SMALL), (J.on_table(J.JOINED, J.NORMAL["complete"]), J.PIN_JOINED)):
        J.judge(rec, pin)                                              # 지난 행을 기억해 둔다 — 나뉜 프로세스가 이어받는다
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:   # 기록은 작업자마다 하나씩 짓고 내려놓는다 (모두 들고 있으면 15 GiB 를 넘는다)
        every, registered_tests = set().union(*pool.map(asks, [("전체 크기", name) for name in J.FULL] + [(which, name) for which in ("이은 표", "줄인 표") for name in J.NORMAL], chunksize=1)), tests()
        failed = pool.map(fails, registered_tests, chunksize=2)
        every |= set().union(*failed)                                  # 거부 · 보류 경우에만 부르는 자리도 본다
        case = settle(pool, told_by_test, every, registered_tests, failed)
        left = every - case
        names = {f"{k[0]} {word} {k[1]} {k[2]}" for k, _ in left for word in ("거부", "보류")}
        some = sorted((j for j, v in ALLOWED.items() if any(x.split(" (")[0] in names for x in v.split(" + "))), key=lambda j: j[1][3] != "값")      # 값만 바꾼 기록부터
        cell = settle(pool, told_by_cell, left, some, pool.map(fails_in_cell, some, chunksize=16))
        left -= cell
        rest = frozenset(k for k, c in left if c is None)
        fact = {(k, None) for k in set().union(*pool.map(told_by_fact, [(f, rest) for f in F.facts_of()], chunksize=1))}
        left -= fact
    for anywhere, title in ((True, "확인을 하나씩 어디서나 뺀 판정기"), (False, "한 무리의 자리에서만 뺀 판정기")):
        n = [sum((c is None) is anywhere for _, c in some) for some in (every, case, cell, fact, left)]
        print(f"{title} {n[0]} — 거부 · 보류 경우 {len(registered_tests)} 이 알아챔 {n[1]} · 칸 표가 더 알아챔 {n[2]}" + f" · 사실 표가 더 알아챔 {n[3]}" * anywhere + f" · 알아채지 못함 {n[4]}")
        if not anywhere:
            print(f"   되풀이해서 부르는 확인 {len({k for k, c in every if c})} · 무리마다: " + " · ".join(f"{c} {sum(x == c for _, x in every)}" for c in CLASSES))
        for k, c in sorted((p for p in left if (p[1] is None) is anywhere), key=str):
            print(f"   {J.label(k)}" + (f" — {c}" if c else "") + f" — {(SEEN_FIRST[k][1] if c in SEEN_FIRST.get(k, ((),))[0] else None) if c else OVERLAP.get(why_overlaps(k), '까닭 없음')}")
    assert {why_overlaps(k) for k, c in left if c is None} == set(OVERLAP), "알아채지 못한 확인의 목록이 적어 둔 것과 다르다"
    assert {k for k, c in left if c} == set(SEEN_FIRST) and all(c in SEEN_FIRST[k][0] for k, c in left if c), "한 무리에서만 빼면 알아채지 못하는 것의 목록이 적어 둔 것과 다르다"


# ================================================================ 6. 합성 기록의 꼴이 실제 기록과 같은가 · 모르는 칸이 하나 더 있으면
MORE = "모르는 칸"


def tables(o, path=(), keys=()):
    """기록 안의 표 (이름이 있는 칸의 묶음) 마다 (경로, 자리)."""
    if isinstance(o, dict):
        yield ".".join(path) or "맨 위", keys
        for k, v in o.items():
            yield from tables(v, path + (norm(k, path[-1] if path else None),), keys + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from tables(v, path[:-1] + (path[-1] + "[]",) if path else ("[]",), keys + (i,))


def with_one_more(job):
    """그 표에 모르는 칸을 하나 더한 기록이 받음인가 — 행이면 사본에도 함께 더한다."""
    base, f, keys = job
    rec = BASE.get((J.TABLE[0], base)) or BASE.setdefault((J.TABLE[0], base), J.NORMAL[base]())
    put = [at(o, q[:-1]) for o, q in places(rec, f, keys + (MORE,))]
    for d in put:
        assert MORE not in d
        d[MORE] = 0
    try:
        return not caught(J.judge(rec, J.PIN_SMALL))
    finally:
        for d in put:
            del d[MORE]


def one_more():
    """모르는 칸을 더해도 받는 표 — 칸의 이름까지 맞춰 보는 표가 어디까지인지 (요청서 §4-10 의 한계)."""
    first = {}
    for base in ("complete", "stopped"):
        for f, doc in J.NORMAL[base]().items():
            for p, keys in tables(doc) if f in J.PARTS else ():
                if not (f == "ROWS_A" and p.startswith("rows[]")):
                    first.setdefault((f, p), (base, f, keys))
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        got = dict(zip(first, pool.map(with_one_more, first.values(), chunksize=8)))
    free = [k for k, ok in got.items() if ok]
    by = {}
    for f, p in free:
        by.setdefault(f, []).append(p)
    print(f"기록 안의 표 {len(got)} — 모르는 칸이 하나 더 있어도 받는 표 {len(free)}: " + " / ".join(f"{f} {' · '.join(ps)}" for f, ps in by.items()))
    assert [p for _, p in free if p.startswith("phase_a.<unit>[]")] == ["phase_a.<unit>[].structural_partial"]      # 행에서는 부분 기록에만 더할 수 있다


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

if __name__ == "__main__":
    gc.disable()
    (shape(), one_more()) if "--shape" in sys.argv else checks() if "--checks" in sys.argv else table("--write" in sys.argv)
