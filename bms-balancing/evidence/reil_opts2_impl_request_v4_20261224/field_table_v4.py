"""2b 구현 요청서 v4 의 계산 근거 2 — 칸 표. 구현이 아니다 (judge_model_v4.py 의 모형으로 센다).

두 새 항목이 읽는 열다섯 기록의 모든 칸을 하나씩 바꿔 본다 — 값 · 형 · 빠짐의 셋. 행의 칸은 두 파일에서, 부분 기록의 칸은 세 곳에서 함께 바꾼다.
  1. 칸마다 거부하는가 (번호와 이름) · 받아들이는가 → FIELD_TABLE_v4.json (요청서 §6-1 의 시험이 판정기 v4 와 견줄 표)
  2. 받아들이는 칸마다 까닭이 있는가 (까닭 없는 칸 0 · 쓰이지 않는 까닭 0 · 까닭에 든 현행 항목이 실제로 그 글자를 읽는가)
  3. (--checks) 확인을 하나씩 뺀 판정기를 거부 경우 · 이 표 · 사본 표 (facts_v4.py) 가운데 무엇이 알아채는가
  4. (--shape) 전체 크기 합성 기록의 칸이 2026-12-08 실행의 기록과 같은가 — 다른 것은 2b 가 더하는 칸과 실제에서만 난 오류 · 경고뿐이어야 한다

usage (저장소 뿌리에서): python3 -I -B …/field_table_v4.py [--write | --checks | --shape]"""
import functools
import gc
import importlib.util
import json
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


J = sys.modules.get("judge_model_v4") or load("judge_model_v4")
TABLE = HERE / "FIELD_TABLE_v4.json"
JUDGE_V3 = J.BMS / "docs" / "REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt"

# ================================================================ 1. 칸 — (파일, 어느 것, 경로) 와 그 자리
FILES = {f: tuple(i for i in J.READS if f in J.READS[i][1]) for f in J.PARTS}
BASES = ("stopped", "no_call_row", "last_wave_not_started", "stop_rule_event", "stopped_after_all_rows_finished", "stopped_no_call_partial", "cost_stop",
         "invalid_bad_wall_time", "invalid_input_changed_at_the_end", "rho_precondition", "waves_zero")
KINDS = ("값", "형", "빠짐")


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
CUT = r"STORE_A\|중단 · [^|]+\|phase_a\.<unit>\[\]\."
LINE = r"SUPERVISOR_A\|부른 wave\|\[\]\."
REASONS = []


def reason(name, why, pats, *cites):
    REASONS.append((name, why, pats, cites))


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


reason("오류로 끝난 행의 평가 수", "최적화기가 돌려준 수가 없어 한 곳에만 적힌 수다. 0 인지 아닌지만 쓴다 (관측과 미관측을 가른다)", [r"STORE_A\|완료 · 오류\|phase_a\.<unit>\[\]\.n_eval"])
reason("부분 기록의 평가 수", "감시가 본 하한 이상이면 받는다. 첫 통지가 실패하면 하한이 실제보다 작다", [CUT + r"structural_partial\.n_eval"])
reason("관측하지 못한 까닭의 글자", "비어 있지 않은 글자면 받는다. 관측했는지는 평가 수와 `x_first` 가 정한다", [ROW + r"x_first_note", CUT + r"structural_partial\.x_first_note"])
reason("값이 같은 정수", "값과 점은 수로 견준다 (1.0 과 1 은 같다)", [r"STORE_A\|완료 · (분모가 된 행|ρ)\|phase_a\.<unit>\[\]\.(value|fun)", r"STORE_A\|완료 · ρ\|phase_a\.<unit>\[\]\.components\.J_[VD]"])
reason("실험 값", "최적화기가 돌려준 점과 외삽의 표시다. 시작점 · 옵션 · 인계를 정하지 않는다. 잔차 · 등급 · 닿은 경계는 점에서 다시 계산해 견준다 (6)", [ROW + r"(x\[\]|n_out_[NP]E)"])
reason("최적화기의 보고", "반복 수 · 유한하지 않은 값의 수 · 오류의 설명이다. 오류로 끝났는지는 `termination` 과 비운 칸이 정한다 (6)",
       [ROW + r"(nit|n_nonfinite)", r"STORE_A\|완료 · (평가 0|오류)\|phase_a\.<unit>\[\]\.error(\..+)?"], ("항목", "phase_a.row_integrity", ("integrity_ok", "structural")))
reason("행이 쓴 CPU 시간", "900 s 판정은 벽시계로 한다", [ROW + r"cpu"])
reason("경고의 세부", "집계에 들어가는 칸은 11 이 다시 센다. 여기 남은 것은 집계에 들어가지 않는다", [ROW + r"warnings_.*"], ("항목", "phase_a.warnings", ("keys", "keys_overflow")))
reason("부분 기록의 세부", "세 곳의 사본이 서로 같은지만 본다 (7 의 `pair`). 여기서는 세 곳을 함께 바꿨다", [CUT + r"structural_partial\.(t_start|n_nonfinite|warnings.*)"])
reason("중단 행의 관측", "감시가 멈춘 때에 본 평가 수의 하한이다. 부분 기록이 있으면 그 평가 수와 견준다 (7)", [r"STORE_A\|중단 · 돌려받지 못함\|phase_a\.<unit>\[\]\.n_eval_observed"])
reason("감시의 관측", "작업자의 번호 · 시작과 끝의 시각 · 정상 종료의 코드 · 사건을 받은 시각 · 첫 표본의 공백 · 멈춘 시각이다. 중지의 까닭이거나 중단 행이 있으면 그 칸을 본다 (9)",
       [LINE + r"(deadline_rel|exitcodes(\..+)?|samples\.(disk|rss)\[\]\.gap_since_valid|t_stop|worker_deadline|worker_end(\..+)?|workers(\..+)?|structural\[\]\.t)"],
       ("항목", "phase_a.cleanup", ("owned_alive_after", "drain_ok")))
reason("설명 글과 자리", "글 · 경로 · 시각의 글자 · 이름이다",
       [r"HEADER\|\|(cwd|evidence|out|work|kind|ledger|start_utc|prepare_elapsed_s|record_files(\[\])?|blas_env(\..+)?|implementation_basis(\..+)?|identity\.(full_c6_check|note|seal_path))",
        r"END_RECORD\|\|(kind|validity_scope|experiment\.note|stderr_bytes_at_end(\..+)?)", r"RULE_A\|\|note", r"RESOURCES\|\|note", r"ROWS_A\|\|order", r"WARNINGS\|\|(max_keys|scope|reeval_warnings)",
        r"COUNTS\|\|plan_counts\.phase_a\.(note|identity(\..+)?)", r"META\|\|stage\.rule"])
reason("다른 단계의 셈", "Phase B 의 칸이다. 이 단계에서는 비어 있다", [r"COUNTS\|\|plan_counts(\.(phase_b|unresolved(\..+)?|not_run_b_units))?"],
       ("항목", "phase_a.counts", ("unaccounted_units", "unaccounted_runs", "row_count_mismatch")))
reason("명령줄의 나머지", "봉인의 sha256 은 옵션 항목 4 가 본다. 나머지 인자는 현행 항목이 바깥 실행기의 기록에서 본다", [r"(HEADER|META)\|\|argv(\[\])?"], ("항목", "outer.start_argv", ("argv",)))
reason("승인 절의 식별", "원본 (원장의 승인 블록 · 요청서의 결속 블록 · 소스 목록) 을 현행 항목이 직접 본다",
       [r"HEADER\|\|(approval_section|execution_request(\..+)?|sources(\..+)?)", r"IDENTITY\|\|approval_section", r"META\|\|(approval_section|request)"],
       ("항목", "phase_a.approval_binding", ("sources_a", "execution_request", "scope")), ("항목", "phase_a.frame", ("files", "sha256")), ("항목", "phase_a.section_unchanged", ("section_sha256",)))
reason("배열 폴더의 자리", "배열 파일의 sha256 은 시작 · 끝 · 기대값을 모두 견준다 (12)", [r"HEADER\|\|(arrays\.(arrays_dir|arrays_json_.+)|h_arrays)"])
reason("자료와 환경의 식별", "실험 자료 · 패키지 · 파이썬의 기록이다. 시작점 · 옵션과 무관하다. launcher 가 실행 전후에 견주고 그 결과를 12 와 현행 항목이 본다",
       [r"HEADER\|\|(consumed(\..+)?|p0_binding\.(NE|PE|equal|references|rows\[\])(.+)?|p0_binding\.rows|util_file|xlsx|identity\.record(\..+)?)",
        r"PRECHECK\|\|(data|extra_executed|frame|modules|probe|sources)(\..+)?", r"PRECHECK\|\|(git|step|utc|approval_problems|seal_lock\.(lock_.+|manifest_lock_entry))",
        r"META\|\|(postcheck(\..+)?|env_removed_names(\[\])?|env_set(\..+)?|pycache_prefix|launcher(\..+)?)"],
       ("항목", "meta.postcheck", ("ok", "problems")), ("항목", "phase_a.frame", ("files", "sha256")), ("항목", "meta.launcher", ("launcher", "sha256")))
reason("launcher 의 관측", "자식 프로세스의 시각 · 정리 · 용량 · 저장소의 상태다. 이 가운데 인계를 막는 것은 현행 항목이 하나씩 본다",
       [r"META\|\|(check4(\..+)?|child(\..+)?|records(\..+)?|child_maxrss_kib|child_wait_s|cleanup_deadline_s|cwd|disk_free_(start|end)_bytes|(start|end)_utc|first_error|group_grace_s|kill_wait_s|launched|name|step)"],
       ("항목", "meta.child_started", ("started", "launched")), ("항목", "meta.child_group_empty", ("status",)), ("항목", "meta.child_deadline", ("deadline_hit",)),
       ("항목", "meta.child_errors", ("errors",)), ("항목", "meta.errors", ("errors", "first_error")), ("항목", "phase_a.check4", ("ok", "bytes", "limit")))
reason("한도 안의 시각과 용량", "마지막 쓰기의 시각과 산출 용량이 한도 안이면 받는다. 넘으면 `state` 와 맞지 않는다 (12)", [r"RUN_A\|\|record\.(final_snapshot|output_bytes_after)"])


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
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = pool.map(outcome, [j for _, j in jobs], chunksize=16)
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
    doc = {"뜻": "칸마다 '값 · 형 · 빠짐' 을 바꿨을 때의 결과 (항목 번호 이름). 둘이면 바탕 기록에서 그 칸의 처음 자리와 마지막 자리. '읽지 못함' 은 번호를 보지 않는다",
           "본다": {k: row(k, d) for k, d in refused.items()}, "일부만 본다": {k: {"까닭": n, **row(k, d)} for k, (n, d) in partly.items()},
           "보지 않는다": {n: {k: seen[tuple(k.split("|", 2))][0] for k, v in never.items() if v[0] == n} for n, *_ in REASONS if any(v[0] == n for v in never.values())},
           "까닭": {n: why for n, why, *_ in REASONS}}
    data = json.dumps(doc, ensure_ascii=False, indent=0, sort_keys=False) + "\n"
    if write:
        TABLE.write_text(data, encoding="utf-8")
    want = registered(json.loads(data), jobs)
    assert all(want[j] == text(g) for (_, j), g in zip(jobs, res))
    n_ref = sum(v != "받아들임" for v in want.values())
    print(f"1. 칸 {len(cells)} (파일별 " + " · ".join(f"{f} {sum(k.startswith(f + '|') for k in cells)}" for f in FILES) + f") · 바꾼 기록 {len(jobs)} = 거부 {n_ref} + 받아들임 {len(jobs) - n_ref}")
    print(f"   셋 다 거부 {len(refused)} · 일부만 거부 {len(partly)} · 보지 않음 {len(never)} — 까닭 {len(REASONS)} 가지 · 까닭 없는 칸 0")
    print(f"   표는 FIELD_TABLE_v4.json · sha256 {J.sha(data.encode())}" + ("" if write else f" · 저장된 표와 같음 {TABLE.read_text(encoding='utf-8') == data}"))
    print("2. 일부만 보는 칸")
    for k, (n, d) in partly.items():
        print(f"   {k}: " + " · ".join(f"{h} {' / '.join(dict.fromkeys(c))}" for h, c in d.items()) + f" — {n}")
    print("3. 받아들이는 칸의 까닭 — (보지 않는 칸 + 일부만 보는 칸)")
    for n, why, _, cites in REASONS:
        print(f"   {n} ({sum(v[0] == n for v in never.values())} + {sum(v[0] == n for v in partly.values())}): {why}."
              + (f" [{' · '.join(c[1] if c[0] == '항목' else f'{c[1]}:{c[2]}' for c in cites)}]" if cites else ""))


# ================================================================ 5. 확인을 하나씩 뺀 판정기 (--checks)
OVERLAP = {                                                            # 하나를 빼도 다른 확인이 같은 것을 막아 알아챌 수 없는 확인
    ("options_binding", 1, "options_file"): "봉인 MANIFEST 의 바이트가 등록 값이면 그 안의 항목도 등록 값이다 — 둘 가운데 하나만 있어도 같은 파일을 막는다",
    ("start_match", 1, "npy_files"): "세 곳에 적힌 같은 sha256 이다 — 세 파일의 바이트가 모두 등록 값이므로 하나만 견주어도 같다",
    ("start_match", 7, "partial_eval_count"): "앞의 partial_eval_bound 가 정수가 아니거나 음수인 평가 수를 먼저 막는다 — 완료 행과 같은 함수를 쓰므로 남는다",
    ("start_match", 12, "arrays_copy"): "승인 절의 사본끼리는 앞의 approval_copy 가 견준다 — 여섯 사본 가운데 하나만 등록 값과 견주어도 나머지가 따라온다",
}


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
    """사본 표의 사실 하나 — 한 칸만 바꾼 기록에서 그것 하나를 빼면 판정의 번호 · 이름이 달라지는 확인들 (아직 남은 것만 본다)."""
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
    """확인을 하나씩 뺀다 — 거부 경우 · 칸 표 · 사본 표의 차례로, 앞에서 알아채지 못한 것만 다음으로 넘긴다."""
    global F
    F = load("facts_v4")
    ALLOWED.update(registered(json.loads(TABLE.read_text(encoding="utf-8")), all_jobs(paths())))
    with multiprocessing.get_context("fork").Pool(4) as pool:           # 기록은 작업자마다 하나씩 짓고 내려놓는다 (모두 들고 있으면 15 GiB 를 넘는다)
        tests = pool.map(by_case, range(len(CASES)), chunksize=2)
        keys = sorted(set().union(*pool.map(by_normal, J.NORMAL, chunksize=1), *(used for used, _ in tests)))
        noticed = set().union(*(hit for _, hit in tests))
        case, left = [k for k in keys if k in noticed], [k for k in keys if k not in noticed]
        seen = []
        for hows in (KINDS[:1], KINDS[1:]):                            # 값만 바꾼 기록부터 — 거기서 알아챈 확인은 나머지를 보지 않는다 (답은 같다)
            names = {f"{k[0]} {k[1]} {k[2]}" for k in left}
            jobs = [j for j, t in ALLOWED.items() if j[3] in hows and names & set(t.split(" + "))]
            at = held_at(jobs, pool.map(placed, jobs, chunksize=16))
            hit = [k for k, ok in zip(left, pool.map(by_table, [(k, at.get(k, [])) for k in left], chunksize=1)) if ok]
            seen, left = seen + hit, [k for k in left if k not in hit]
        noticed = set().union(*pool.map(by_fact, [(fact, frozenset(left)) for fact in F.facts_of()], chunksize=1))
        more = [k for k in left if k in noticed]
    left = [k for k in left if k not in more]
    print(f"확인을 하나씩 뺀 판정기 {len(keys)} — 거부 경우 {len(tests)} 가 알아챔 {len(case)} · 칸 표가 더 알아챔 {len(seen)} · 사본 표가 더 알아챔 {len(more)} · "
          f"알아채지 못함 {len(left)}")
    for k in left:
        print(f"   {J.label(k)} — {OVERLAP.get(k[:3], '까닭 없음')}")
    assert {k[:3] for k in left} == set(OVERLAP), "알아채지 못한 확인의 목록이 적어 둔 것과 다르다"


# ================================================================ 6. 합성 기록의 꼴이 실제 기록과 같은가
def kinds(doc):
    """→ {(어느 것, 경로): 형들} — 한 종류에 칸이 많으면 200 군데쯤 본다."""
    out = {}
    walk(doc, (), (), "", out)
    return {k: {type(at(doc, q) if q else doc).__name__ for q in qs[::max(1, len(qs) // 200)]} for k, qs in out.items()}


def shape():
    real = dict(J.REAL, ROWS_A=J.load("ROWS_A.json"), SUPERVISOR_A=J.REAL_LINES)
    made = J.folder(units=J.UNITS, tweak=lambda r: J.solver_error(r, 6) if r["unit"] == "J_V|A1|0" else None)   # 실제 기록처럼 오류로 끝난 행이 있는 것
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
    print("   실제에만: " + " · ".join(left))
    assert all(f == "WARNINGS" and p.startswith("keys.RuntimeWarning") for f, p in only_real), left
    assert all(re.search(r"(^|\.)(options|options_error|start|start_\w+|x_base|x_first|x_first_note|options_received|options_generation|opts_path)([.\[]|$)", p) for _, p in added), names


ALLOWED = {}
CASES = J.FOLDER_REFUSE + J.DIRECT_REFUSE + J.MORE_REFUSE

if __name__ == "__main__":
    gc.disable()
    shape() if "--shape" in sys.argv else checks() if "--checks" in sys.argv else table("--write" in sys.argv)
