"""AGY 검토 (REIL-COBYQA-OPTS-IMPL-v4) 의 지적 다섯 — CM-IF1 · CM-IF2 · CM-IF3 · CM-IF4 · CM-N1 — 을 저장소에 커밋된 판정 모형 (evidence/reil_opts2_impl_request_v4_20261224) 으로 재현한다.

- 표준 라이브러리만 쓴다. 생산 코드 · 시험 · 옛 판정기 초안은 부르지 않는다 (줄 번호를 확인할 때 글로만 읽는다).
- 2026-12-08 의 실제 기록은 판정하지 않는다 — 칸의 값과 자리, 표본의 시각만 센다. 판정하는 것은 모형이 지은 합성 기록뿐이다.
- 모형의 파일은 고치지 않는다. 글을 바꾼 여러 벌을 메모리에서 만든다 (원래 · 지적마다 고친 것 · 모두 고친 것). 저장소의 자리는 이 파일에서 셋 위의 폴더이고, 환경 변수 REPO 로 바꿀 수 있다.

usage: /usr/bin/python3 -I -B repro_agy_v4.py [재현 | 수정]      (없으면 둘 다 · 한 프로세스 · 기록은 하나씩만 들고 있다)"""
import gc
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import re
import resource
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

REPO = Path(os.environ.get("REPO") or Path(__file__).resolve().parents[3]) / "bms-balancing"      # 글로 읽기만
BMS, T = REPO, REPO / "evidence/reil_opts2_impl_request_v4_20261224"
MODEL = T / "judge_model_v4.py"
TEXT = MODEL.read_text(encoding="utf-8")
Z = "0" * 64
ONLY = ("start_match",)


def load(name):
    spec = importlib.util.spec_from_file_location(name, T / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def model(name, *edits):
    """모형의 글을 바꾸어 만든 한 벌."""
    text = TEXT
    for old, new in edits:
        assert text.count(old) == 1, (name, text.count(old), old[:100])
        text = text.replace(old, new)
    mod = sys.modules[name] = type(sys)(name)
    mod.__file__ = str(MODEL)
    exec(compile(text, str(MODEL), "exec"), mod.__dict__)
    return mod


# ================================================================ 고친 것 — (바꿀 글, 바꾼 글)
FIX1 = (                                                                # CM-IF1 — 검토문의 것: 파손 unit 을 실행 순서로 늘어놓는다
    ("def validity_copies(rec, need, units, table):", "def validity_copies(rec, need, units, table, per_wave):"),
    ("validity_copies(rec, need.at(12), units, table)", "validity_copies(rec, need.at(12), units, table, per_wave)"),
    ('[u for u in units if u in ri["units"] and ri["units"][u]["integrity_ok"] is not True]',
     '[u for us in per_wave for u in us if u in ri["units"] and ri["units"][u]["integrity_ok"] is not True]'))
FIX2 = (                                                                # CM-IF2 — 검토문의 것: 끝 기록까지 쓴 뒤의 상태로 유효성 · 인계를 다시 구해 두 사본과 견준다
    ("    fails = [text[:600] for ok, text in (\n", "    told_at = lambda state: [text[:600] for ok, text in (\n"),
    ('''(before["file_set_ok"] is True and before["record_state"] == "COMPLETE", f"기록 — file_set_ok {before['file_set_ok']} · record_state {before['record_state']}")''',
     '''(before["file_set_ok"] is True and state == "COMPLETE", f"기록 — file_set_ok {before['file_set_ok']} · record_state {state}")'''),
    ('    need("valid_pieces", "유효성", eq(val,', '    fails = told_at(before["record_state"])\n    need("valid_pieces", "유효성", eq(val,'),
    ('''    for k in ("validity", "handoff", "store_publish"):
        need("run_a_copy", k, same(a, k, end[k]))
    need("run_a_copy", "ok", a["ok"] is val["valid"])
    need("run_a_copy", "record", eq([rows[k] for k in ("names", "file_set_ok", "state")], [sorted([*before["names"], "END_RECORD.json"]), before["file_set_ok"], before["record_state"]])
''',
     '''    late, over, first = rows["final_snapshot"] > dl["D_rec"], rows["output_bytes_after"] > LIMITS["disk_new"], before["record_state"] == "OUTPUT_LIMIT_EXCEEDED"
    last = told_at("RECORD_INCOMPLETE" if late else "OUTPUT_LIMIT_EXCEEDED" if first or over else "COMPLETE")
    fval = {"valid": last == [], "reasons": last}
    fho = end["handoff"] if fval["valid"] is val["valid"] else {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in s["phase_a"]}}
    for k, v in (("validity", fval), ("handoff", fho), ("store_publish", end["store_publish"])):
        need("run_a_copy", k, same(a, k, v))
    need("run_a_copy", "ok", a["ok"] is fval["valid"])
    need("run_a_copy", "record", eq([rows[k] for k in ("names", "file_set_ok")], [sorted([*before["names"], "END_RECORD.json"]), before["file_set_ok"]])
'''),
    ('"valid": val["valid"], "reasons": val["reasons"], "record_state": rows["state"]}', '"valid": fval["valid"], "reasons": fval["reasons"], "record_state": rows["state"]}'),
    ('child["rc"] == (0 if val["valid"] else 2)', 'child["rc"] == (0 if fval["valid"] else 2)'),
    ('"child_ok": val["valid"], "rc_0"', '"child_ok": fval["valid"], "rc_0"'))
OLD_FIRST = '(gap == now - valid[name] if valid[name] else 0 <= now - gap <= x["t_before"])'
FALSY = (                                                               # CM-IF3 의 초깃값 — 두 벌이 같이 쓴다
    ('{"메모리": 0.0, "디스크": 0.0}', '{"메모리": None, "디스크": None}'),
    ("'첫 표본 지연' if not valid[name] else", "'첫 표본 지연' if valid[name] is None else"),
    ('ln["t_stop"] - valid[late[1]] >', 'ln["t_stop"] - (valid[late[1]] or 0.0) >'))
FIX3 = FALSY + ((OLD_FIRST, '(gap == now - valid[name] if valid[name] is not None else -1e-12 <= now - gap <= x["t_before"] + max(1e-12, 4 * math.ulp(max(abs(now), abs(gap), 1.0))))'),)   # 검토문의 것
FIX3X = FALSY + ((OLD_FIRST, '(gap == now - valid[name] if valid[name] is not None else x["latency"] <= gap <= now)'),)                      # 우리 것 — 허용 오차가 없다
AFTER = '    need("approval_copy", "IDENTITY 의 세 해시", all(same(ident, k, h["approval"][k]) for k in ("ledger_sha256", "request_sha256", "section_sha256")))\n'
FIX4 = ((AFTER, AFTER + '''    need("approval_copy", "HEADER.execution_request", h["execution_request"]["sha256"] == h["approval"]["request_sha256"])
    need("approval_copy", "소스 목록", h["sources"]["sha256"] == rec["PRECHECK"]["sources"]["sha256_arg"] == bind["sources_a"]["sha256"])
    need("approval_copy", "틀 목록", rec["PRECHECK"]["frame"]["sha256_arg"] == bind["sources_a_frame"]["sha256"])
    need("approval_copy", "승인 절", h["approval_section"] == ident["approval_section"] == meta["approval_section"])
'''),)                                                                  # CM-IF4 — 검토문의 안 1
ANCHOR = '    for where, v in input_places(rec, "ARRAYS_MANIFEST.json").items():\n'
FIX4X = ((ANCHOR, '''    need("approval_copy", "승인 블록의 요청서", h["approval"]["approval"]["execution_request"]["sha256"] == h["approval"]["request_sha256"])
    for f, argv in (("HEADER", h["argv"]), ("META", meta["argv"])):
        need("approval_copy", f + ".argv", [argv[argv.index(k) + 1] for k in ("--execution-request-sha256", "--sources-sha256", "--approval-section")]
             == [h["approval"]["request_sha256"], bind["sources_a"]["sha256"], meta["approval_section"]])
''' + ANCHOR),)                                                         # 우리가 더한 것 — 명령줄의 승인 인자 셋과, 실행기가 같아야 한다고 정한 두 칸 (reil_c4a_run.py:708)

J = model("원래")
C = load("cases_v4")                                                    # 현행 항목 가운데 기록만으로 정해지는 스물셋의 식
F = load("facts_v4")                                                    # 두 기록의 다른 칸 · 칸 바꾸기 · 자리의 이름
CAP, D_REC = J.LIMITS["disk_new"], J.deadlines()["D_rec"]


# ================================================================ 도구
def show(got):
    return J.show(got)


def all_fail(m, rec):
    """걸리는 확인 전부 — 처음 걸린 것을 빼면서 되풀이한다 (모형의 skip)."""
    skip, out = set(), []
    while True:
        got = m.judge(rec, skip=frozenset(skip), items=ONLY)["start_match"]
        if got[0] is True:
            return " → ".join(out) or "없음"
        key = ("start_match", *got[1:4])
        if key in skip or len(out) > 40:
            return " → ".join(out + ["(여기서부터는 뺄 수 없음)"])
        out.append(f"{got[1]} {got[2]}" + (f" ({got[3]})" if got[3] else ""))
        skip.add(key)


def leaves(o, path=()):
    if isinstance(o, (dict, list)):
        for k, v in (o.items() if isinstance(o, dict) else enumerate(o)):
            yield from leaves(v, path + (k,))
    else:
        yield path, o


def places(rec, value):
    return [(f, *p) for f in J.PARTS for p, v in leaves(rec[f]) if v == value]


def dotted(path):
    return ".".join(f"[{k}]" if isinstance(k, int) else k for k in path).replace(".[", "[")


def changed(rec, *pairs):
    for path, v in pairs:
        F.put(rec, path, v)
    return rec


def bad_wall(ids):
    return lambda r: r.update(wall=0.5) if r["task_id"] in ids else None


class Watch:
    """scripts/reil_c4_monitor.py:48–72 를 옮겨 적은 것 (생산 모듈을 import 하지 않는다)."""

    def __init__(self, name, gap_limit, t_start):
        self.name, self.gap_limit, self.last_valid, self.has_valid, self.samples = name, float(gap_limit), float(t_start), False, []

    def observe(self, t_before, value, t_after, error=None):
        gap = t_after - self.last_valid
        self.samples.append({"t_before": t_before, "t_after": t_after, "latency": t_after - t_before, "value": value, "error": error, "gap_since_valid": gap})
        if error is not None:
            return f"{self.name} 감시 실패 (표본 예외): {error}"
        if gap > self.gap_limit:
            kind = "첫 표본 지연" if not self.has_valid else "표본 없음" if value is None else "늦은 성공 표본"
            return f"{self.name} {kind} — 마지막 유효 표본 뒤 {gap:.2f} s > {self.gap_limit} s"
        if value is not None:
            self.last_valid, self.has_valid = t_after, True
        return None


def first_sample(t_before, t_after, start=None, value=4096):
    """첫 wave 의 첫 메모리 표본을 그 시각의 것으로 바꾸고 나머지 기록을 그것에 맞춰 지은 실행. start = 감시를 시작한 때 (없으면 t_before 와 같다)."""
    w = Watch("메모리", J.LIMITS["rss_gap"], t_before if start is None else start)
    assert w.observe(t_before, value, t_after) is None

    def edit(ln, k):
        if k == 1:
            ln["samples"]["rss"][0] = w.samples[0]
            ln["t_stop"] = max(ln["t_stop"], t_after + 0.5)
    return J.folder(edit=edit)


def stopped_by(samples, told=None):
    """감시가 이 메모리 표본들을 보고 멈춘 실행 (감시를 시작한 때 0.0). told = 적힌 글을 다르게."""
    def stop(ln, one):
        w = Watch("메모리", J.LIMITS["rss_gap"], 0.0)
        why = [w.observe(*x) for x in samples][-1]
        ln["samples"]["rss"], ln["t_stop"], stop.why = w.samples, max(ln["t_stop"], samples[-1][2] + 0.25), why
        return told or why
    return J.halt(stop, lost=J.CUT), stop.why


HEADS = ("사전 대조", "ROW_INTEGRITY_A", "COUNTS", "STORE_A", "기록", "runner_a", "D_clean")      # reil_c4a_run.py:1529–1544 의 차례


def finish(rec, snap=None, size=None, launcher=True):
    """끝 기록을 다 쓴 뒤에 잰 시각 · 용량이 이 값이었을 때 실행기와 launcher 가 적는 것 — reil_c4_monitor.py:396–408 · reil_c4a_run.py:1914–1932 · :2037–2043 ·
    reil_c4a_launch.py:463 · :1126 · :1134–1138 을 옮겼다. END_RECORD 는 쓰기 전의 판정 그대로다. launcher = 같은 폴더를 나중에 다시 재는 확인 (check4) 도 따라 넘는다."""
    end, a, meta = rec["END_RECORD"], rec["RUN_A"], rec["META"]
    before, r, d_rec = end["records_before_end"], a["record"], end["deadlines"]["D_rec"]
    snap, size, first = r["final_snapshot"] if snap is None else snap, r["output_bytes_after"] if size is None else size, before["record_state"] == "OUTPUT_LIMIT_EXCEEDED"
    late, over = snap > d_rec, size > CAP
    state = "RECORD_INCOMPLETE" if late else "OUTPUT_LIMIT_EXCEEDED" if over or first else before["record_state"]
    problems = r["problems"][:first] + [f"최종 snapshot {snap:.3f} s > 기록 한도 {d_rec} s — 파일 · 해시는 보존하고 미완으로 둔다"] * late
    problems += [f"최종 쓰기 뒤 산출 {size} B > 상한 {CAP} B — 성공으로 종결하지 않는다"] * over
    ok = before["file_set_ok"] is True and state == "COMPLETE"
    reasons = [x for x in end["validity"]["reasons"] if not x.startswith("기록 — ")] + [f"기록 — file_set_ok {before['file_set_ok']} · record_state {state}"] * (not ok)
    reasons.sort(key=lambda x: next(i for i, head in enumerate(HEADS) if x.startswith(head)))
    valid = reasons == []
    if valid is not end["validity"]["valid"]:
        a["handoff"] = {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in rec["STORE_A"]["phase_a"]}}
    a.update(ok=valid, validity={"valid": valid, "reasons": reasons})
    r.update(state=state, final_snapshot=snap, output_bytes_after=size, problems=problems, limit_violations=["size"] * (first or over) + ["time"] * late)
    meta["child_result"] = {"ok": valid, "stop": None, "kind": None, "valid": valid, "reasons": list(reasons), "record_state": state}
    meta["child"]["rc"] = 0 if valid else 2
    terms = meta["stage"]["terms"]
    terms.update(child_ok=valid, rc_0=valid)
    if over and launcher:
        meta["check4"].update(ok=False, bytes=max(meta["check4"]["bytes"], size + 3663))
        terms["check4_ok"] = False
    meta["stage"]["complete"] = meta["handoff_allowed"] = all(terms.values())
    return rec


def some_sets(changes, rng, every=False):
    """일부만 바꿔 볼 묶음 — 하나씩 · 하나만 빼고 · 파일마다 (부분집합 전부) · 뽑은 열둘. every = 부분집합 전부."""
    n = len(changes)
    if every:
        return [s for k in range(1, n) for s in itertools.combinations(range(n), k)]
    by_file = {}
    for i, c in enumerate(changes):
        by_file.setdefault(c[0][0], []).append(i)
    out = {(i,) for i in range(n)} | {tuple(j for j in range(n) if j != i) for i in range(n)}
    out |= {tuple(sorted(i for f in s for i in by_file[f])) for k in range(1, len(by_file)) for s in itertools.combinations(by_file, k)}
    out |= {tuple(i for i in range(n) if rng.random() < p) for p in (0.2, 0.5, 0.8) for _ in range(4)}
    return sorted(s for s in out if 0 < len(s) < n)


def partial(m, rec, changes, sets):
    """그 칸들만 다른 값으로 바꾼 기록 가운데 받아들인 묶음."""
    taken = []
    for ids in sets:
        saved = [F.put(rec, changes[i][0], changes[i][2]) for i in ids]
        if m.judge(rec, items=ONLY)["start_match"][0] is True:
            taken.append(ids)
        F.undo(saved)
    return taken


def section(title):
    print(f"\n{'=' * 110}\n{title}")


# ================================================================ 0. 대상과 인용한 줄
CITED = (                                                               # (파일, 줄, 그 줄에 있어야 할 글) — 저장소의 원본을 글로 읽는다
    ("scripts/reil_c4a_run.py", 298, "def _worst"), ("scripts/reil_c4a_run.py", 708, 'er["sha256"] != request_sha256'), ("scripts/reil_c4a_run.py", 930, "w == te - ts"),
    ("scripts/reil_c4a_run.py", 1063, "self._persistent is not None"), ("scripts/reil_c4a_run.py", 1227, "for item, val in items"), ("scripts/reil_c4a_run.py", 1264, "first is None and fails"),
    ("scripts/reil_c4a_run.py", 1275, "self._persistent is None"), ("scripts/reil_c4a_run.py", 1288, '"global_stop": first'), ("scripts/reil_c4a_run.py", 1388, "for u in [u for u in phase_a"),
    ("scripts/reil_c4a_run.py", 1531, "bad = [u for u, v in"), ("scripts/reil_c4a_run.py", 1787, '"argv": list(sys.argv)'), ("scripts/reil_c4a_run.py", 1789, '"sha256": execution_request_sha256'),
    ("scripts/reil_c4a_run.py", 1790, '"approval": approval'), ("scripts/reil_c4a_run.py", 1791, '"sha256": sources_sha256'), ("scripts/reil_c4a_run.py", 1868, '"request_sha256"'),
    ("scripts/reil_c4a_run.py", 1902, "끝 기록 직전 판정"), ("scripts/reil_c4a_run.py", 1915, "fr2 = mon.final_record"), ("scripts/reil_c4a_run.py", 1921, "final_state = _worst(states)"),
    ("scripts/reil_c4a_run.py", 1924, "validity = validity_a("), ("scripts/reil_c4a_run.py", 1925, "ho = handoff_a("), ("scripts/reil_c4a_run.py", 2037, '"ok": res["validity"]["valid"]'),
    ("scripts/reil_c4a_run.py", 2043, "else 2"), ("scripts/reil_c4_monitor.py", 54, "self.has_valid"), ("scripts/reil_c4_monitor.py", 58, "gap = t_after - self.last_valid"),
    ("scripts/reil_c4_monitor.py", 59, "latency"), ("scripts/reil_c4_monitor.py", 249, "rss_w = Watch("), ("scripts/reil_c4_monitor.py", 302, "tb = clock()"),
    ("scripts/reil_c4_monitor.py", 397, "snap = clock() - t0"), ("scripts/reil_c4_monitor.py", 399, "snap > limit_s"), ("scripts/reil_c4_monitor.py", 404, "after > limit_bytes"),
    ("scripts/reil_c4a_launch.py", 463, 'return doc.get("ok") is True'), ("scripts/reil_c4a_launch.py", 796, "--execution-request-sha256"), ("scripts/reil_c4a_launch.py", 879, 'rec["request_sha256"]'),
    ("scripts/reil_c4a_launch.py", 970, "sha256_arg"), ("scripts/reil_c4a_launch.py", 971, "sha256_arg"), ("scripts/reil_c4a_launch.py", 973, '"approval": approval'),
    ("scripts/reil_c4a_launch.py", 1059, '"approval_section": section'), ("scripts/reil_c4a_launch.py", 1079, 'meta["argv"] = argv'), ("scripts/reil_c4a_launch.py", 1126, "check4([ev]"),
    ("scripts/reil_c4a_launch.py", 1134, "child_ok=ok"), ("scripts/reil_c4a_launch.py", 1138, "child_result=detail"),
    ("scripts/reil_c4a_run.py", 1059, "now = self.clock()"), ("scripts/reil_c4a_run.py", 1155, "t0=now"), ("scripts/reil_c4a_run.py", 1330, '"witness"'), ("scripts/reil_c4a_run.py", 1539, "기록 — file_set_ok"),
    ("scripts/reil_c4a_run.py", 1541, "runner_a — "), ("scripts/reil_c4a_run.py", 1544, "D_clean — "), ("scripts/reil_c4a_run.py", 1927, 'return {"validity": validity'), ("scripts/reil_c4a_run.py", 2042, "print(json.dumps(_plain(summary)"),
    ("scripts/reil_c4a_launch.py", 1116, "_child_result("), ("scripts/reil_c4a_launch.py", 1137, "handoff_allowed ="), ("scripts/reil_c4_monitor.py", 279, "p.start()"), ("scripts/reil_c4_monitor.py", 283, "q.get(timeout=tick)"),
    ("scripts/reil_c4_monitor.py", 307, "ta = clock()"), ("scripts/reil_c4_monitor.py", 308, "rss_w.observe(tb - t0"), ("scripts/reil_c4_hb.py", 1154, '"NOT_RUN:RHO_PRECONDITION"'),
    ("tests/test_reil_c4_0a_fix.py", 225, 'clk = {"t": 0.0}'), ("tests/test_reil_c4_0a_fix.py", 228, "+= 0.01"),
    ("scripts/reil_c4_hb.py", 1108, 'store["phase_a"]'), ("scripts/reil_c4_hb.py", 1109, "global_stop"), ("scripts/reil_c4_hb.py", 1120, "stopped=stop"), ("scripts/reil_c4_hb.py", 1143, "앞 파 전역 중지"),
    ("scripts/reil_c4_hb.py", 1151, "if problems:"), ("scripts/reil_c4_hb.py", 1166, 'store["phase_a"][unit]'),
    ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 348, "outer.start_argv"), ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 432, 'm.get("approval_section") == section'),
    ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 550, 'same_arg(b0.get("sources_a")'), ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 555, '"approval", "request_sha256"'),
    ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 581, '"section_sha256"'),
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 394, "`run_a_copy`"), ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 493, "승인 블록의 칸 17"),
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 498, "맞는 값이 하나뿐이다"), ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 531, "산출 용량이 상한 안인가"),
    ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 550, "기록 한도 안에 다 썼는가"), ("docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md", 810, "유효하지 않지만 앞뒤가 맞는 여섯"),
    ("evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py", 236, "def approved"), ("evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py", 431, "앞뒤가 맞아도 두 항목이 받지 않는다"),
    ("evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py", 466, "last_bytes"), ("evidence/reil_opts2_impl_request_v4_20261224/facts_v4.py", 528, "last_time"),
    ("evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.out.txt", 95, "명령줄의 나머지"), ("evidence/reil_opts2_impl_request_v4_20261224/field_table_v4.out.txt", 96, "승인 절의 식별"),
    ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 551, "valid ="), ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 555, "now - gap"),
    ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 766, "broken ="), ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 784, 'before["record_state"]'),
    ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 787, "late, over, first"), ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 1147, "assert returned is None or last"),
    ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 1287, "den[u] ="), ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 1370, "broken ="),
    ("evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py", 1412, "reasons = reasons +"))


def target():
    section("0. 대상")
    for name in ("judge_model_v4.py", "facts_v4.py", "cases_v4.py", "FACTS_v4.json", "FIELD_TABLE_v4.json"):
        print(f"   {name} {hashlib.sha256((T / name).read_bytes()).hexdigest()[:16]}…")
    texts, wrong = {}, []
    for f, n, part in CITED:
        lines = texts.setdefault(f, (REPO / f).read_text(encoding="utf-8").splitlines())
        if part not in lines[n - 1]:
            wrong.append((f, n, part, lines[n - 1][:120]))
    print(f"   보고에 쓰는 줄 {len(CITED)} 곳을 원본에서 확인 — 어긋남 {len(wrong)}", *wrong, sep="\n      " if wrong else "")
    assert not wrong


# ================================================================ 1. CM-IF1
def if1():
    section("1. CM-IF1 — 서로 다른 wave 의 두 unit (작업 384 = J_V|A0|1 · 896 = rho|A0|0) 의 wall 이 함께 깨진 기록")
    two = {384, 896}
    try:
        J.folder(tweak=bad_wall(two))
    except AssertionError as e:
        at = traceback.extract_tb(e.__traceback__)[-1]
        print(f"   (1) 모형의 짓는 함수 folder(…) 로 짓기: AssertionError judge_model_v4.py:{at.lineno} `{at.line}` — 마지막이 아닌 wave 에서 중지가 나오면 안 된다")
    loose = model("단언 없음", ("        assert returned is None or last\n", "        pass\n"))
    try:
        loose.folder(tweak=bad_wall(two))
    except KeyError as e:
        at = traceback.extract_tb(e.__traceback__)[-1]
        print(f"   (2) 그 단언만 떼고 books(…) 로 짓기: KeyError {e} judge_model_v4.py:{at.lineno} `{at.line}` — 앞 wave 가 멈췄으면 ρ 의 분모를 구하지 않는다")
    fixed = model("고침 1", *FIX1)
    print("   (3) 실행기가 하지 않는 일을 시켜 억지로 만든 기록 — 모형을 바꾼 '거짓 실행기' 셋")
    a = model("거짓 A", ("        assert returned is None or last\n", "        returned = returned if last else None\n")).folder(tweak=bad_wall(two))
    b = model("거짓 B", ("        assert returned is None or last\n", "        returned, post = (returned, post) if last else (None, [])\n")).folder(tweak=bad_wall(two))
    for title, rec in (("A 첫 wave 의 사후 검사 실패를 적고도 중지를 돌려주지 않음", a), ("B 첫 wave 의 사후 검사 실패를 아예 적지 않음", b)):
        print(f"      {title}\n         유효성 글: {rec['END_RECORD']['validity']['reasons'][0]}\n         원래: {show(J.judge(rec, items=ONLY))} — 걸리는 확인 모두: {all_fail(J, rec)}"
              f"\n         고침 1: {show(fixed.judge(rec, items=ONLY))} — 걸리는 확인 모두: {all_fail(fixed, rec)}")
    print("      C 사후 검사 (P4) 는 보지 않고 무결성 기록만 보는 결함 (reil_c4a_run.py:1330–1332 · :1353–1363 · :1410) 이 두 wave 에 하나씩 — 멈추지 않으므로 두 unit 이 함께 깨질 수는 있다")
    errs = '[{"kind": "field", "task_id": r["task_id"], "detail": text} for r in rs for _, _, text in defects(r)]'
    cm = model("거짓 C", (errs, errs + ' + [dict(EXTRA, task_id=r["task_id"]) for r in rs if r["task_id"] in (384, 896)]'))
    kinds = {f"필수 칸 {k} 없음": (lambda r, k=k: r.pop(k), "field", f"COMPLETED 필수 필드 {k} 없음") for k in ("run_id", "unit", "x0", "witness") + J.WARN}
    kinds.update({"run_id 가 계획과 다름": (lambda r: r.update(run_id=77), "run_id_mismatch", "run_id 77 ≠ 계획 0"), "x0 가 계획과 다름": (lambda r: r.update(x0=[0.5] * 4), "x0_mismatch", "x0 가 계획 (봉인 배열) 과 다르다"),
                  "unit 이 계획과 다름": (lambda r: r.update(unit="J_V|A1|0"), "unit_mismatch", "원행 unit 'J_V|A1|0' ≠ 계획")})
    by = {}
    for name, (f, kind, text) in kinds.items():
        cm.EXTRA = {"kind": kind, "detail": text}
        try:
            rec = cm.folder(tweak=lambda r: f(r) and None if r["task_id"] in two else None)
        except KeyError as e:
            by.setdefault(f"모형이 짓지 못함 (KeyError {e})", []).append(name)
            continue
        by.setdefault(f"원래 {show(J.judge(rec, items=ONLY))} · 고침 1 {show(fixed.judge(rec, items=ONLY))}", []).append(name)
    for k, names in by.items():
        print(f"         {k}: {' · '.join(names)}")
    print("   (4) 실행기가 만들 수 있는 여러 unit 의 파손 — 한 wave 안 (그 뒤의 ρ 셋은 미실행)")
    for ids in ({0, 384}, {128, 700}):
        rec = J.folder(J.ALL_RHO, tweak=bad_wall(ids))
        print(f"      작업 {sorted(ids)}: 원래 {show(J.judge(rec, items=ONLY))} · 고침 1 {show(fixed.judge(rec, items=ONLY))} · {rec['END_RECORD']['validity']['reasons'][0]}")


# ================================================================ 2. CM-IF2
def if2():
    section("2. CM-IF2 — 끝 기록 (END_RECORD.json) 을 쓴 뒤에야 용량이나 시각이 한도를 넘은 실행")
    for title, odd, kw in (("용량 last_bytes", {"last_bytes": CAP + 1}, {"size": CAP + 1}), ("시각 last_time", {"last_time": D_REC + 1.0}, {"snap": D_REC + 1.0})):
        rec, base = J.folder(odd=odd), J.folder()
        diff = F.diff(base, rec)
        print(f"   {title} {odd}: {show(J.judge(rec))}\n      걸리는 확인 모두: {all_fail(J, rec)}")
        print(f"      END_RECORD: valid {rec['END_RECORD']['validity']['valid']} · record_state {rec['END_RECORD']['records_before_end']['record_state']} | RUN_A: ok {rec['RUN_A']['ok']} · state "
              f"{rec['RUN_A']['record']['state']} · 인계 {len(rec['RUN_A']['handoff']['units'])} | META: rc {rec['META']['child']['rc']} · child_ok {rec['META']['stage']['terms']['child_ok']} · 인계 허용 "
              f"{rec['META']['handoff_allowed']}")
        print(f"      complete 와 다른 칸 {len(diff)} · 자리 {len({F.pattern(p) for p, _, _ in diff})} · 파일 {sorted({p[0] for p, _, _ in diff})} · 현행 항목 (기록만으로 정해지는 {len(C.current_items(rec))}) 가운데 거짓: "
              f"{' · '.join(k for k, ok in C.current_items(rec).items() if not ok)}")
        mine = finish(J.folder(), launcher=False, **kw)
        print(f"      실행기 · launcher 의 글을 따로 옮겨 만든 것 (finish) 과 모형의 books() 가 만든 것: {'같음' if not F.diff(mine, rec) else F.diff(mine, rec)[:3]}")
    rec = finish(J.folder(), size=CAP + 1)
    print(f"   용량 — launcher 의 확인 (check4) 까지 함께 넘긴 것 (같은 폴더를 나중에 다시 재므로 실제로는 이쪽): {show(J.judge(rec, items=ONLY))} · check4 {rec['META']['check4']['ok']} · {rec['META']['check4']['bytes']} B")
    print("   실행이 끝날 때 어긋난 다른 것들 — 모형이 지을 수 있고 앞뒤가 맞는 기록")
    for name, title in (("bytes", "끝 기록을 쓰기 전에 이미 용량을 넘음"), ("stray", "run/ 의 모르는 파일"), ("publish", "STORE_A 게시 실패"), ("reread", "끝에서 입력을 다시 읽지 못함"), ("options", "끝에서 옵션을 다시 읽지 못함"),
                        ("supervise", "감시 호출의 예외"), ("line", "감시 줄 쓰기 실패"), ("stage", "단계의 예외")):
        got = J.judge(J.folder(odd={name: CAP + 1 if name == "bytes" else "x.tmp" if name == "stray" else "OSError: 합성"}))
        print(f"      {title}: {show(got)}")
    rec = J.folder(dl=dict(J.deadlines(), t_rec0=27600.0), odd={"last_time": D_REC + 1.0})
    print(f"   모형의 books() 는 다른 까닭이 함께 있으면 '기록' 을 맨 뒤에 붙인다: {[x.split(' — ')[0] for x in rec['RUN_A']['validity']['reasons']]} — 실행기의 차례는 "
          f"{[x.split(' — ')[0] for x in finish(J.folder(dl=dict(J.deadlines(), t_rec0=27600.0)), snap=D_REC + 1.0)['RUN_A']['validity']['reasons']]} (judge_model_v4.py:1412 · reil_c4a_run.py:1538–1544)")


# ================================================================ 3. CM-IF3
def if3():
    section("3. CM-IF3 — 첫 표본의 공백과 반올림 · 0.0 이 거짓으로 읽히는 자리")
    print(f"   (A) 1.0 − 0.3 = {1.0 - 0.3!r} · 1.0 − 0.7 = {1.0 - 0.7!r} > 0.3")
    rec = J.folder()
    rec["SUPERVISOR_A"][0]["samples"]["rss"][0].update(t_before=0.3, t_after=1.0, latency=0.7, gap_since_valid=0.7, value=4096)
    print(f"      검토문의 글자 그대로 (감시 줄의 그 표본만 바꿈): {show(J.judge(rec, items=ONLY))}")
    print(f"      요약까지 맞춘 기록: {show(J.judge(first_sample(0.3, 1.0), items=ONLY))} · 견줄 것 t_before 0.25: {show(J.judge(first_sample(0.25, 1.0), items=ONLY))}")
    for a, b in ((0.1, 1.4), (0.1, 1.4000000000000001), (0.3, 0.9), (0.3, 0.8999999999999999), (0.3, 1.0), (0.3, 1.6), (0.6, 1.9)):
        print(f"      ({a!r}, {b!r}): gap {b - a!r} · now − gap {b - (b - a)!r} → {show(J.judge(first_sample(a, b), items=ONLY))}")
    grid = [(i / 10, (i + j) / 10) for i in range(21) for j in range(1, 51)]
    print(f"      0.1 s 격자 (감시 시작 = t_before 0.0–2.0 · 걸린 시간 0.1–5.0) {len(grid)} 쌍 가운데 거짓으로 거부할 것 {sum(b - (b - a) > a for a, b in grid)}")
    print("   실제 감시 줄 (2026-12-08 · 12 줄) 의 첫 표본 — t_before 에서 감시를 시작한 때 (t_after − gap) 를 뺀 여유")
    for key in ("rss", "disk"):
        xs = [ln["samples"][key][0] for ln in J.REAL_LINES]
        room = [x["t_before"] - (x["t_after"] - x["gap_since_valid"]) for x in xs]
        print(f"      {key}: 최소 {min(room) * 1000:.1f} ms · 최대 {max(room) * 1000:.1f} ms (반올림 오차의 크기 {math.ulp(1.0):.1e} s) · t_after 의 최솟값 {min(x['t_after'] for x in xs) * 1000:.1f} ms")
    print("   시험의 가짜 시계 (tests/test_reil_c4_0a_fix.py:219–236 — 0.0 에서 시작 · 메모리 조회 0.01 s): 감시 시작 0.0 이므로 now − gap = 0 · 첫 t_after = 0.01 — 두 경우 모두 나지 않는다")
    print("   (B) 첫 유효 표본의 t_after 가 0.0 인 뒤 6 s 의 지연")
    wrong = "메모리 첫 표본 지연 — 마지막 유효 표본 뒤 6.00 s > 5.0 s"
    for title, xs, told in (("늦은 성공 표본", [(0.0, 4096, 0.0), (5.5, 4096, 6.0)], None), ("표본 없음", [(0.0, 4096, 0.0), (5.5, None, 6.0)], None),
                            ("견줄 것 — 첫 t_after 0.25", [(0.0, 4096, 0.25), (5.75, 4096, 6.25)], None),
                            ("거꾸로 — 유효 표본이 있었는데 '첫 표본 지연' 이라고 적은 거짓 글", [(0.0, 4096, 0.0), (5.5, 4096, 6.0)], wrong),
                            ("견줄 것 — 같은 거짓 글 · 첫 t_after 0.25", [(0.0, 4096, 0.25), (5.75, 4096, 6.25)], wrong)):
        rec, why = stopped_by(xs, told)
        print(f"      {title}: 감시의 글 '{why}'{'' if told is None else ' · 적은 글 ' + repr(told)} → {show(J.judge(rec, items=ONLY))}")


# ================================================================ 4. CM-IF4
def approvals(rec):
    h = rec["HEADER"]
    return {"실행 요청서의 sha256": h["execution_request"]["sha256"], "소스 목록의 sha256": h["sources"]["sha256"], "틀 목록의 sha256": rec["PRECHECK"]["frame"]["sha256_arg"], "승인 절": h["approval_section"]}


def if4():
    section("4. CM-IF4 — 승인에 쓰인 값의 사본")
    print("   한 칸만 바꾼 기록 (complete 바탕 · 파일의 sha256 사본은 모형에서 이미 맞춘 것으로 본다). 세 값은 0×64 로, 승인 절은 §99 로")
    real = dict(J.REAL, SUPERVISOR_A=J.REAL_LINES)
    missing = []
    for name, value in approvals(J.folder()).items():
        rec = J.folder()
        where, there = places(rec, value), places(dict(real, ROWS_A={}), approvals(real)[name])
        assert [p for p in where] == there
        out = {}
        for p in where:
            saved = F.put(rec, p, "§99" if name == "승인 절" else Z)
            got = J.judge(rec)
            assert got["options_binding"][0] is True
            out.setdefault("받아들임" if got["start_match"][0] else f"거부 {got['start_match'][1]} {got['start_match'][2]}", []).append(dotted(p))
            missing += [p] * got["start_match"][0]
            F.undo([saved])
        print(f"   {name} — 기록 열다섯에서 {len(where)} 곳 (2026-12-08 의 실제 기록에서도 같은 자리)")
        for k, v in out.items():
            print(f"      {k} {len(v)}: {' · '.join(v)}")
    rec = changed(J.folder(), *((p, "§99" if p[-1] == "approval_section" or p[-1] in (23, 28) else Z) for p in missing))
    print(f"   받아들인 {len(missing)} 곳을 한꺼번에 모두 바꾼 기록: {show(J.judge(rec))} · 현행 항목 (기록만으로 정해지는 {len(C.current_items(rec))}) 가운데 거짓: {[k for k, ok in C.current_items(rec).items() if not ok]}")
    base = J.folder()
    diff = F.diff(base, rec)
    assert sorted(map(str, (p for p, _, _ in diff))) == sorted(map(str, missing))
    kept = {"시작점과 결과의 행 (STORE_A · ROWS_A · RULE_A · SUPERVISOR_A)": all(base[f] == rec[f] for f in ("STORE_A", "ROWS_A", "RULE_A", "SUPERVISOR_A")),
            "옵션 (START 의 묶음 · 봉인의 sha256 이 적힌 모든 칸)": not any({"meta", "seal", "options"} & set(map(str, p)) or x in (J.PIN["seal"], J.PIN["options"]) for p, x, _ in diff),
            "인계 (RUN_A.handoff · END_RECORD.handoff · META.handoff_allowed)": base["RUN_A"]["handoff"] == rec["RUN_A"]["handoff"] and base["END_RECORD"]["handoff"] == rec["END_RECORD"]["handoff"]
            and base["META"]["handoff_allowed"] is rec["META"]["handoff_allowed"] is True}
    print(f"      complete 와 다른 칸은 그 {len(diff)} 곳뿐 — 그대로인가: {kept}")
    for title, paths in (("승인 블록 안의 execution_request.sha256 두 곳만 (request_sha256 세 곳은 그대로)", [(f, "approval", "approval", "execution_request", "sha256") for f in ("HEADER", "PRECHECK")]),
                         ("request_sha256 세 곳만 (승인 블록 안의 두 곳은 그대로)", [("HEADER", "approval", "request_sha256"), ("PRECHECK", "approval", "request_sha256"), ("IDENTITY", "request_sha256")])):
        print(f"   {title}: {show(J.judge(changed(J.folder(), *((p, Z) for p in paths))))} — 실행기는 두 값이 다르면 시작하지 않는다 (reil_c4a_run.py:708)")
    rec, out = J.folder(), {}
    for f in ("HEADER", "META"):
        for i, flag in enumerate(rec[f]["argv"]):
            if str(flag).startswith("--"):
                saved = F.put(rec, (f, "argv", i + 1), "다른 값")
                got = J.judge(rec)
                out.setdefault("받아들임" if all(x[0] is True for x in got.values()) else "거부 " + show(got), []).append(f"{f} {flag}")
                F.undo([saved])
    print("   명령줄의 인자를 하나씩 다른 값으로")
    for k, names in out.items():
        print(f"      {k} {len(names)}: {' · '.join(names)}")
    print("   현행 판정기 v3 의 글에서 이 기록들을 읽는 줄")
    text = (REPO / "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt").read_text(encoding="utf-8").splitlines()
    for label, pat in (("run/HEADER.json · run/IDENTITY.json", r'"run/(HEADER|IDENTITY)\.json"'), ("precheck 의 approval · sources · frame", r'dget\(pc, |pc\.get\("(sources|frame|consumed)'), ("meta 의 argv", r'\bm\.get\("argv"\)|dget\(m, "argv"'),
                       ("meta 의 approval_section", r'm\.get\("approval_section"\) ==')):
        hits = [(i, s.strip()[:120]) for i, s in enumerate(text, 1) if re.search(pat, s)]
        print(f"      {label}: {len(hits)} 줄 {hits}")
    launcher = json.loads((BMS / "evidence/reil_c4a_20261208/07_phase_a.outer_start.json").read_text(encoding="utf-8"))["argv"]
    flags = [x for x in J.REAL["META"]["argv"] if x.startswith("--")]
    print(f"   outer.start_argv 가 보는 것은 바깥 실행기가 적은 launcher 의 명령줄이다. 자식의 인자 {len(flags)} 가운데 거기 있는 것 {[x for x in flags if x in launcher]} · 없는 것 {[x for x in flags if x not in launcher]}")
    tab = json.loads((T / "FIELD_TABLE_v4.json").read_text(encoding="utf-8"))
    for k in ("승인 절의 식별", "명령줄의 나머지"):
        print(f"   FIELD_TABLE '{k}' ({len(tab['보지 않는다'][k])} 칸): {tab['까닭'][k]}")
    n = Counter(i["id"].split(".")[0] for i in json.loads((BMS / "evidence/reil_c4a_20261208/07_phase_a.judge.json").read_text(encoding="utf-8"))["items"])
    names = list(C.current_items(J.folder()))
    print(f"   v3 의 항목은 {sum(n.values())} ({dict(n)}) 이고 23 은 그 가운데 기록만으로 정해지는 것이다. 검토문이 든 다섯 가운데 그 23 에 있는 것: "
          f"{[x for x in ('phase_a.approval_binding', 'phase_a.frame', 'phase_a.section_unchanged', 'meta.identity', 'outer.start_argv') if x in names]}")


# ================================================================ 5. CM-N1
def n1():
    section("5. CM-N1 — 끝난 까닭 5 · 6 의 글의 출처")
    for f in ("evidence/reil_c4_0b1_20261013/05_dryrun/SYNTHETIC_SAMPLE.json", "evidence/reil_c5_impl_20261006/05_dryrun_out/ROWS.json"):
        rows, stack = [], [json.loads((REPO / f).read_text(encoding="utf-8"))]
        while stack:
            o = stack.pop()
            if isinstance(o, dict):
                rows += [o] * ("status" in o and isinstance(o.get("message"), str))
                stack += o.values()
            elif isinstance(o, list):
                stack += o
        by = Counter((r["status"], r["message"] == J.ENDED.get(r["status"], ("", None))[1], r.get("termination"), r.get("nfev")) for r in rows if r["status"] == 5)
        print(f"   {f}: 상태가 적힌 행 {dict(Counter(r['status'] for r in rows))} · 5 의 (글이 모형과 같음, 끝난 까닭, nfev) {[(k[1:], v) for k, v in by.items()]}")
    # 글을 찾는다 — reviews/ 는 열지 않기로 한 자료 파일의 사본이 있어 빼고, 이름으로도 한 번 더 거른다
    texts, hits = {5: "maximum number of function evaluations has been exceeded", 6: "maximum number of iterations has been exceeded"}, {5: [], 6: []}
    for d in ("docs", "evidence", "scripts", "tests"):
        for p in sorted((REPO / d).rglob("*")):
            if p.is_file() and "util_LFP" not in p.name and "LFP_Data" not in p.name and p.stat().st_size < 60_000_000:
                raw = p.read_bytes()
                for k, t in texts.items():
                    if t.encode() in raw:
                        hits[k].append(str(p.relative_to(REPO)))
    for k, v in hits.items():
        print(f"   ENDED[{k}] 의 글이 있는 파일 (docs · evidence · scripts · tests): {v}")
    sealed = json.loads((REPO / "reil_c6_rebuild_20261124/COBYQA_OPTIONS.json").read_text(encoding="utf-8"))["implementation_files_sha256"]
    for d in ("/usr/local/lib/python3.13/dist-packages/scipy/_external/cobyqa",):
        d = Path(d)
        if not (d / "main.py").exists():
            print(f"   (저장소 밖) {d} 가 없다 — 원문 확인을 건너뜀")
            continue
        same = {n: hashlib.sha256((d / n).read_bytes()).hexdigest() == sealed[f"scipy/_lib/cobyqa/{n}"] for n in ("main.py", "settings.py", "problem.py", "framework.py")}
        main, settings = ((d / n).read_text(encoding="utf-8").splitlines() for n in ("main.py", "settings.py"))
        table = re.sub(r'"\s+"', "", "\n".join(main[1450:1468]))
        said = {name: re.search(rf'ExitStatus\.{name}: "([^"]+)"', table)[1] for name in ("RADIUS_SUCCESS", "MAX_EVAL_WARNING", "MAX_ITER_WARNING")}
        codes = {m[1]: int(m[2]) for s in settings[12:24] for m in [re.match(r"\s+(\w+) = (-?\d+)$", s)] if m}
        print(f"   (저장소 밖 · 글로 읽기만) 이 컴퓨터에 깔린 cobyqa 의 네 파일이 봉인에 적힌 sha256 과 같은가: {same}")
        print(f"      main.py:1451–1468 · settings.py:13–21 의 글과 번호가 모형의 ENDED 와 같은가: {all(J.ENDED[codes[k]][1] == v for k, v in said.items())} {[(codes[k], v) for k, v in said.items()]}")
        at = lambda i, *words: all(w in main[i - 1] for w in words)     # noqa: E731
        facts = {"1426–1427 평가 수가 상한에 닿으면 5 로 끝나는 예외를 낸다": at(1426, "n_eval", ">=", "MAX_EVAL") and at(1427, "raise", "MaxEvalError"),
                 "589–590 반복 수가 상한에 닿으면 6 으로 끝낸다": at(589, "n_iter", ">=", "MAX_ITER") and at(590, "MAX_ITER_WARNING"),
                 "1474–1475 nfev 와 nit 은 그 두 수다": at(1474, "nfev", "n_eval") and at(1475, "nit", "n_iter"),
                 "557–564 처음 보간점을 다 재기 전에 평가 수가 차면 5 가 아니라 6 을 반복 수 0 으로 돌려준다": at(557, "MaxEvalError") and at(563, "MAX_ITER_WARNING") and main[563].strip() == "0,"}
        print(f"      main.py 의 줄로 확인 (원문은 옮기지 않는다): {facts}")
        print("      → maxfev 2000 · 보간점 9 에서는 5 이면 nfev = 2000, 6 이면 nit = 4000 이 늘 성립한다 (마지막 줄의 예외는 maxfev 가 보간점 수보다 작을 때만)")


# ================================================================ 6. 고쳐 보기
def fixes():
    rng = random.Random(20261224)
    v = {"고침 1": model("고침 1", *FIX1), "고침 2": model("고침 2", *FIX2), "고침 3 (검토문)": model("고침 3", *FIX3), "고침 3′ (허용 오차 없음)": model("고침 3x", *FIX3X), "고침 4 (안 1)": model("고침 4", *FIX4),
         "고침 4′ (안 1 + 명령줄 + 한 사실)": model("고침 4x", *FIX4, *FIX4X), "모두 (1 · 2 · 3′ · 4′)": model("모두", *FIX1, *FIX2, *FIX3X, *FIX4, *FIX4X)}
    allv = v["모두 (1 · 2 · 3′ · 4′)"]
    section("6-1. 고치면 반례의 판정이 바뀌는가")

    def flips(title, rec, names):
        print(f"   {title}: 원래 {show(J.judge(rec, items=ONLY))}")
        for n in names:
            print(f"      {n}: {show(v[n].judge(rec, items=ONLY))}")
    two, three, four = ("고침 2", "모두 (1 · 2 · 3′ · 4′)"), ("고침 3 (검토문)", "고침 3′ (허용 오차 없음)"), ("고침 4 (안 1)", "고침 4′ (안 1 + 명령줄 + 한 사실)")
    flips("CM-IF2 last_bytes", J.folder(odd={"last_bytes": CAP + 1}), two)
    flips("CM-IF2 last_time", J.folder(odd={"last_time": D_REC + 1.0}), two)
    flips("CM-IF3 A (0.3, 1.0)", first_sample(0.3, 1.0), three)
    flips("CM-IF3 B 늦은 성공 표본", stopped_by([(0.0, 4096, 0.0), (5.5, 4096, 6.0)])[0], three)
    flips("CM-IF3 B 표본 없음", stopped_by([(0.0, 4096, 0.0), (5.5, None, 6.0)])[0], three)
    flips("CM-IF3 거꾸로 (거짓 글)", stopped_by([(0.0, 4096, 0.0), (5.5, 4096, 6.0)], "메모리 첫 표본 지연 — 마지막 유효 표본 뒤 6.00 s > 5.0 s")[0], three)
    for title, path, value in (("HEADER.execution_request.sha256", ("HEADER", "execution_request", "sha256"), Z), ("HEADER.sources.sha256", ("HEADER", "sources", "sha256"), Z),
                               ("PRECHECK.sources.sha256_arg", ("PRECHECK", "sources", "sha256_arg"), Z), ("PRECHECK.frame.sha256_arg", ("PRECHECK", "frame", "sha256_arg"), Z),
                               ("HEADER.approval_section", ("HEADER", "approval_section"), "§99"), ("IDENTITY.approval_section", ("IDENTITY", "approval_section"), "§99"),
                               ("HEADER.argv[21]", ("HEADER", "argv", 21), Z), ("META.argv[26]", ("META", "argv", 26), Z)):
        flips(f"CM-IF4 {title}", changed(J.folder(), (path, value)), four)
    flips("승인 블록 안의 두 곳만", changed(J.folder(), *(((f, "approval", "approval", "execution_request", "sha256"), Z) for f in ("HEADER", "PRECHECK"))), four)

    section("6-2. CM-IF3 의 식 — 감시의 계산 (gap = now − 시작, 시작 ≤ t_before) 을 무작위 20 만 쌍에 대 봄 (실행 시각 0–27,300 s)")
    bad = Counter()
    for _ in range(200_000):
        before = rng.choice((rng.random(), rng.random() * 100, rng.random() * 27300, round(rng.random() * 100, 1)))
        start, now = before * rng.choice((0.0, 1.0, rng.random())), before + rng.choice((rng.random(), rng.random() * 5, round(rng.random() * 5, 1)))
        gap, lat = now - start, now - before
        bad["원래"] += not 0 <= now - gap <= before
        bad["검토문의 허용 오차"] += not -1e-12 <= now - gap <= before + max(1e-12, 4 * math.ulp(max(abs(now), abs(gap), 1.0)))
        bad["latency ≤ gap ≤ now"] += not lat <= gap <= now
    print(f"   맞는 표본을 거부한 수: { {k: bad[k] for k in ('원래', '검토문의 허용 오차', 'latency ≤ gap ≤ now')} }")

    section("6-3. CM-IF2 — 정상 39 와 끝나기 전에 용량을 넘긴 것 · 모르는 파일이 있는 것에 '끝 기록 뒤의 초과' 셋 (시각 · 용량 · 둘 다) 을 실행기의 글대로 덧붙인 기록")
    count, odd_ones = Counter(), []
    bases = {**J.NORMAL, "bytes": lambda: J.folder(odd={"bytes": CAP + 1}), "stray": lambda: J.folder(odd={"stray": "x.tmp"})}
    for name, make in bases.items():
        for how, late, over in (("시각", 1, 0), ("용량", 0, 1), ("둘 다", 1, 1)):
            rec = make()
            rec = finish(rec, snap=rec["END_RECORD"]["deadlines"]["D_rec"] + 101.0 if late else None, size=CAP + 4097 if over else None)
            got, fixed = J.judge(rec, items=ONLY)["start_match"], allv.judge(rec, items=ONLY)["start_match"]
            count[how, "원래 거부"] += got[0] is not True
            count[how, "고친 것이 받아들임"] += fixed[0] is True
            count[how, "수"] += 1
            if fixed[0] is not True or got[0] is True:
                odd_ones.append((name, how, "원래", got[:4], "고침", fixed[:4]))
    for how in ("시각", "용량", "둘 다"):
        print(f"   {how}: {count[how, '수']} 가운데 원래 거부 {count[how, '원래 거부']} · 고친 것이 받아들임 {count[how, '고친 것이 받아들임']}")
    print("   원래도 받아들인 것 · 고친 것이 받아들이지 않은 것:", *odd_ones, sep="\n      ")
    for title, odd in (("last_bytes", {"last_bytes": CAP + 1}), ("last_time", {"last_time": D_REC + 1.0})):
        a, b = J.folder(), J.folder(odd=odd)
        diff = F.diff(a, b)
        sets = some_sets(diff, rng)
        back = [(p, y, x) for p, x, y in diff]
        print(f"   {title} 를 '갈리는 사실' 로 옮겨 봄 — 칸 {len(diff)}: 일부만 바꾼 기록 {2 * len(sets)} (양쪽에서) 가운데 고친 것이 받아들인 것 {len(partial(v['고침 2'], a, diff, sets)) + len(partial(v['고침 2'], b, back, sets))} · "
              f"양 끝: {show(v['고침 2'].judge(a, items=ONLY))} · {show(v['고침 2'].judge(b, items=ONLY))}")

    section("6-4. CM-IF4 — 네 값을 각각 한 사실로 보고 적힌 자리의 일부만 / 모두 바꾼 기록")
    for name, value in approvals(J.folder()).items():
        rec = J.folder()
        diff = [(p, value, "§99" if name == "승인 절" else Z) for p in places(rec, value)]
        sets = some_sets(diff, rng, every=len(diff) <= 5)
        line = []
        for title, m in (("원래", J), ("안 1", v["고침 4 (안 1)"]), ("안 1 + 더한 것", v["고침 4′ (안 1 + 명령줄 + 한 사실)"])):
            saved = [F.put(rec, p, new) for p, _, new in diff]
            whole = m.judge(rec, items=ONLY)["start_match"][0]
            F.undo(saved)
            line.append(f"{title} {len(partial(m, rec, diff, sets))} (모두 함께: {'받아들임' if whole else '거부'})")
        print(f"   {name} — 자리 {len(diff)} · 일부만 바꾼 묶음 {len(sets)} 가운데 받아들인 것: {' · '.join(line)}")

    print("   요청서 §4-10 (가) 의 지금 짝 — 그 사실의 자리로 적어 둔 곳만 모두 바꾼 기록 (facts_v4.py 의 approved). 거부로 바뀌면 그 짝은 자리를 늘려 다시 지어야 한다")
    for tail in (("execution_request", "sha256"), ("request_sha256",), ("sources_a", "sha256"), ("sources_a_frame", "sha256")):
        rec = J.folder()
        ps = [(f, *p) for f in ("HEADER", "PRECHECK", "IDENTITY") for p, _ in leaves(rec[f]) if F.approved(*tail)((f, *p))]
        changed(rec, *((p, Z) for p in ps))
        print(f"      {'.'.join(tail)} (자리 {len(ps)}): " + " · ".join(f"{n} {'받아들임' if m.judge(rec, items=ONLY)['start_match'][0] else '거부'}"
                                                                    for n, m in (("원래", J), ("안 1", v["고침 4 (안 1)"]), ("안 1 + 더한 것", v["고침 4′ (안 1 + 명령줄 + 한 사실)"]))))

    section("6-5. 원래의 사례 — 정상 39 · 전체 크기 셋 · 거부 146 · 읽지 못하는 파일 75")
    names, held, same, moved, orders = list(v), Counter(), Counter(), [], 0

    def compare(case, rec, pin, want):
        base = J.judge(rec, pin)
        assert J.holds(want, base)
        for n in names:
            got = v[n].judge(rec, pin, items=tuple(base) if v[n] is allv else ONLY)
            held[n] += J.holds(want, got)
            alike = all(got[k][:4] == base[k][:4] for k in got)
            same[n] += alike
            if not alike:
                moved.append(f"{case} [{n}]: 원래 {show({k: base[k] for k in got})} → {show(got)}")
    total = 0
    for cases, pin in ((J.NORMAL, J.PIN_SMALL), (J.FULL, J.PIN)):
        for name, make in cases.items():
            rec = make()
            compare(name, rec, pin, {})
            total += 1
            for ln in rec["SUPERVISOR_A"]:
                us = list(dict.fromkeys(ln["task_unit"][k] for k in sorted(ln["task_unit"], key=int)))
                assert us == [u for u in rec["STORE_A"]["planned_units"] if u in us], name
                orders += 1
            del rec
    print(f"   정상 {len(J.NORMAL)} + 전체 크기 {len(J.FULL)} = {total} — 받아들인 수: { {n: held[n] for n in names} }")
    print(f"   (CM-IF1) 이 기록들의 감시 줄 {orders} 에서 한 wave 안의 실행 순서는 늘 표 순서와 같다")
    held.clear(), same.clear()
    cases = (*J.FOLDER_REFUSE, *J.DIRECT_REFUSE, *J.MORE_REFUSE)
    for case in cases:
        compare(case[0], *J.build(case), case[1])
    print(f"   거부 {len(cases)} — 등록한 기대 (그 항목만 거짓 · 번호 · 이름) 를 지킨 수: { {n: held[n] for n in names} }")
    print(f"   거부 {len(cases)} — 걸리는 자리의 이름까지 같은 수: { {n: same[n] for n in names} }", *moved, sep="\n      ")
    whole, n, kept = J.folder(), 0, 0
    for name in J.PARTS:
        for value in (None, {}, [], "글", 0):
            rec = {k: x for k, x in whole.items() if k != name} if value is None else dict(whole, **{name: value})
            got, base, n = allv.judge(rec), J.judge(rec), n + 1
            kept += all(got[k][0] is base[k][0] is (name not in J.READS[k][1]) and (value is not None or got[k][:4] == base[k][:4]) for k in got)
    print(f"   읽지 못하거나 꼴이 다른 파일 {n} — 모두 고친 것이 원래처럼 그 파일을 읽는 항목만 거짓으로 하고 예외로 끝나지 않은 수 {kept}")


def main():
    gc.disable()                                                        # 기록에 순환 참조가 없다 — 하나씩 만들고 버린다
    sys.stdout.reconfigure(line_buffering=True)
    t0, which = time.time(), sys.argv[1:] or ["재현", "수정"]
    print(__doc__.splitlines()[0], f"\npython {sys.version.split()[0]} · {' '.join(which)}")
    target()
    for part, fs in (("재현", (if1, if2, if3, if4, n1)), ("수정", (fixes,))):
        for f in fs if part in which else ():
            f()
            gc.collect()
    print(f"\n끝 — {time.time() - t0:.0f} s · 최대 메모리 {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB", file=sys.stderr)


if __name__ == "__main__":
    main()
