"""COBYQA 옵션 v2 의 구현 (순서의 2b) — 기록 확인 도구. 요청서 v6 §7-2 · §8 (통과 조건) · 정정 기록 §4 · 원장 §239. 표준 라이브러리만 쓴다.

단계 실행기 (run_stage.py) 가 남긴 것을 원문에서 다시 읽어 칸으로 본다: 게이트의 보고서를 다시 판정하고, 출력과 만들어진 파일의 크기와 sha256 을 다시 재고, 단계마다의 통과 조건을 본다. 빈 목록은 통과가 아니다.
usage: /usr/bin/python3.11 -I -B check_records.py <m0 | m2 | m3 | m5 | m6 | m7 | m8 | end | dev | frozen | all> …   (w1 — 두 봉인의 차이표를 m5/ 에 쓴다)
rc: 0 = 문제 0 · 1 = 문제 있음. 마지막 줄은 본 수를 적은 JSON 이다 — 결과 보고서의 수는 거기서만 읽는다.
"""
import importlib.util
import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def beside(name):
    """옆에 있는 도구를 모듈로 읽는다."""
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S, M8 = beside("run_stage"), beside("run_m8")
BASE = "d20393f0d0180c7f1974a5e6a2cb9f97386c991f"                           # 승인을 적은 커밋 (원장 §239) — 여기서부터 바뀐 파일을 본다
SEAL = {"COBYQA_OPTIONS.json": "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff", "MANIFEST.json": "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"}      # §4-2 의 사전 등록
N_NAMES, N_POINTS = 642, 368
T2_CALLS = {64: 4, 56: 2}                                                   # 실제 COBYQA 를 부르는 T2 의 시험 이름마다의 호출 수 (§8 의 7)
SKIPPED = ["tests/test_reil_c4e1_runner.py"]
#: 바꿀 수 있는 자리 (§5 · §6 · §7 · §4-2) — 저장소 뿌리에서
ALLOWED = [re.compile(x) for x in (
    r"bms-balancing/scripts/(reil_c6_profile|reil_c5_pilot|reil_c4_e3a|reil_c4_h|reil_c4_hb|reil_c4a_run|reil_c4a_launch)\.py",
    r"bms-balancing/docs/REIL_C4A_(JUDGE|OUTER)_DRAFT_v4_20261223\.py\.txt",
    r"bms-balancing/tests/test_(reil_c4a_opts2|c4a_callcount|reil_c4a|reil_c4_0b2|reil_c5_pilot|reil_c6_profile)\.py",
    r"bms-balancing/\.gitattributes", r"bms-balancing/evidence/reil_opts2_impl_20261223/.+", r"bms-balancing/reil_c6_opts2_20261223/[^/]+",
    r"bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004\.md", r"bms-balancing/docs/REIL_COBYQA_OPTS_IMPL_RESULT_\d{8}\.md",
    # 정정 기록 2 와 그 근거 (원장 §241 · AM1)
    r"bms-balancing/docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION2_20261231\.md", r"bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231/[^/]+")]


def pairs(items):
    """겹친 이름이 있는 JSON 객체는 받지 않는다."""
    twice = [k for k, c in Counter(k for k, _ in items).items() if c > 1]
    if twice:
        raise ValueError(f"겹친 이름 {twice[:3]}")
    return dict(items)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs)


def number(v):
    return type(v) in (int, float) and math.isfinite(v) and v >= 0


# ---------------------------------------------------------------- 실행 하나에 공통인 것
def same_file(p, told, name):
    """적힌 {path, bytes, sha256} 이 지금의 파일과 같은가."""
    if not isinstance(told, dict) or set(told) != {"path", "bytes", "sha256"}:
        return [f"{name}: 적힌 꼴이 다르다"]
    q = p["ev"] / told["path"]
    if not q.is_file():
        return [f"{name}: 파일이 없다 {told['path']}"]
    raw = q.read_bytes()
    return [] if (len(raw), S.sha(raw)) == (told["bytes"], told["sha256"]) else [f"{name}: 크기나 sha256 이 다르다"]


def gate_problems(p, name, gate):
    """게이트의 원문을 다시 판정한다 — 실행기가 적은 답을 믿지 않는다."""
    out, report, rc = [], p["ev"] / f"gates/{name}.json", p["ev"] / f"gates/{name}.rc.txt"
    if not report.is_file() or not rc.is_file():
        return [f"게이트의 원문이 없다 ({name})"]
    verdict, why = S.judge_gate(int(rc.read_text()), False, report.read_bytes(), p["gate_sha"])
    if verdict != "pass":
        out.append(f"게이트가 통과가 아니다 — {verdict} {why}")
    if gate is not None:
        out += [f"게이트의 답이 {gate.get('verdict')}"] if gate.get("verdict") != "pass" or gate.get("rc") != 0 or gate.get("timed_out") is not False else []
        out += [x for k in ("report", "stdout", "stderr") for x in same_file(p, gate.get(k), f"게이트의 {k}")]
        out += [f"게이트가 다른 이름의 것이다 — {(gate.get('report') or {}).get('path')}"] if (gate.get("report") or {}).get("path") != f"gates/{name}.json" else []
    return out


def run_problems(p, name, folder, *, dev=False, later=()):
    """시작 기록 · 끝 기록 · 게이트 · 출력 · 만들어진 파일. later: 실행 뒤에 우리가 그 폴더에 더한 파일의 이름."""
    d, out = p["ev"] / folder, []
    try:
        start, end = read(d / "start.json"), read(d / "end.json")
    except (OSError, ValueError) as exc:
        return [f"기록을 읽지 못함 — {exc}"]
    kind = "OPTS2_DEV_RUN" if dev else "OPTS2_RECORDED_RUN"
    if (start.get("kind"), start.get("run"), end.get("kind"), end.get("run")) != (kind, name, kind + "_END", name):
        out.append(f"다른 실행의 기록이다 — {start.get('kind')} {start.get('run')} · {end.get('run')}")
    if start.get("tool_sha256") != S.sha((HERE / "run_stage.py").read_bytes()):
        out.append("그때의 단계 실행기가 지금의 것과 다르다")
    out += gate_problems(p, name, end.get("gate") or {})
    if end.get("launched") is not True:                                     # 개발 실행에서 게이트가 남은 시간을 다 쓴 것만 정상이다
        return out + ([] if dev and end.get("why_not") and number(end.get("total_s")) else ["명령을 띄우지 않았다"])
    if not dev:
        spec = p["stages"](p)[name]
        if start.get("argv") != spec["argv"]() or start.get("limit_s") != spec["limit_s"] or start.get("cwd") != str(p["cwd"]):
            out.append("고정한 명령이 아니다")
        env = dict(S.base_env(p, tests=spec.get("pytest", False), tmp=p["work"] / f"tmp_{name}", mpl=p["work"] / "mpl"), **spec.get("env", {}))
        if start.get("env") != env:
            out.append("고정한 환경이 아니다")
        if end.get("rc") != spec["expect_rc"] or end.get("ok") is not True or end.get("trouble") != []:
            out.append(f"기대한 끝이 아니다 — 종료 값 {end.get('rc')} · {end.get('trouble')}")
        if start["tree"]["changed"] != []:
            out.append("깨끗한 커밋에서 돌지 않았다")
        want = [*spec.get("makes", ()), *spec.get("out", ())]
        if set(end.get("made", {})) != set(want) or any(not end["made"][k] or end["made"][k] != S.listing(p["cwd"] / k) for k in want):
            out.append("만든 폴더의 목록이 비었거나 지금과 다르다")
    if end.get("timed_out") is not False or end.get("killed_by") != [] or end.get("descendants") != []:
        out.append(f"시간을 넘겼거나 자손이 남았다 — {end.get('timed_out')} · {end.get('descendants')}")
    if start["tree"]["staged"] != [] or end.get("staged_after") != []:
        out.append("인덱스에 올라간 파일이 있다")
    if not all(number(end.get(k)) for k in ("elapsed_s", "total_s")) or end["elapsed_s"] > end["total_s"] or end["elapsed_s"] > start["limit_s"] + 1:
        out.append(f"시간이 맞지 않는다 — {end.get('elapsed_s')} · {end.get('total_s')} (상한 {start.get('limit_s')})")
    times = [start.get("start_utc"), end["gate"].get("start_utc"), end["gate"].get("end_utc"), end.get("launch_utc"), end.get("command_end_utc"), end.get("end_utc")]
    if not all(isinstance(t, str) for t in times) or times != sorted(times):
        out.append(f"차례가 틀리다 — 시작 · 게이트 · 띄움 · 끝 {times}")
    out += [x for k in ("stdout", "stderr") for x in same_file(p, end.get(k), f"표준 {'출력' if k == 'stdout' else '오류'}")]
    now = [x for x in S.listing(d) if x["path"] not in ("start.json", "end.json", *later)]
    if not end.get("files") or end["files"] != now:
        out.append("그 폴더의 파일이 기록과 다르다")
    if not end.get("mpl_after") or (start.get("mpl_before") != end["mpl_after"] and name != "m0"):
        out.append("글꼴 캐시가 비었거나 바뀌었다")
    return out


# ---------------------------------------------------------------- 단계마다의 통과 조건
def names_problems(p, facts):
    calls, out = p["ev"] / "m2/calls", []
    b1, want = read(calls / "B1_RECORD_A.json"), (p["ev"] / "m1/EXPECTED_NODEIDS.txt").read_bytes()
    ids = want.decode("utf-8").splitlines()
    if (calls / "NODEIDS_A.txt").read_bytes() != want or len(ids) != p.get("n_names", N_NAMES) or len(set(ids)) != len(ids):
        out.append("수집한 이름이 기대 목록과 순서까지 같지 않다")
    if b1.get("ok") is not True or b1.get("problems") != [] or b1.get("collect_errors") != [] or b1.get("skipped") != p.get("skipped", SKIPPED) or b1["mapping"]["mismatch"] != 0:
        out.append("수집 기록에 문제가 있다")
    if S.sha((calls / "ALLOW_A.json").read_bytes()) != (b1.get("result_table") or {}).get("sha256") or read(calls / "ALLOW_A.json")["nodeids"] != ids:
        out.append("실행용 허용표가 수집 기록과 다르다")
    facts["names"] = len(ids)
    return out


def failures(text):
    """pytest 출력의 FAILURES 묶음 — [(제목, 글)] (떨어진 차례 그대로)."""
    body = re.split(r"(?m)^=+ (?:FAILURES|ERRORS) =+$", text)
    if len(body) < 2:
        return []
    part = re.split(r"(?m)^=+ (?:PASSES|short test summary info|warnings summary|\d+ .+ in .+) =+$", "\n".join(body[1:]))[0]
    cut = re.split(r"(?m)^_+ (.+?) _+$", part)                          # 제목 줄은 80 칸에 맞춘다 — 이름이 길면 한쪽 밑줄이 하나까지 줄어든다
    return list(zip(cut[1::2], cut[2::2]))


def red_problems(calls, expect, text, cwd):
    """이름마다 단계 · 결과 · 예외형 · 난 자리와 줄 · 칸의 이름이 기대 목록과 같은가."""
    out, order = [], [row["id"] for row in expect]
    if not order or calls.get("items") != order or calls["head"].get("stage") != "RED" or calls.get("not_run") != [] or calls.get("stopped") is not None or calls.get("problems") != [] or set(calls["results"]) != set(order):
        out.append("돈 이름이 기대 목록과 같지 않거나 도중에 멈췄다")
    fell = failures(text)
    want_fell = [row for row in expect if row["phase"] in ("setup", "teardown")] + [row for row in expect if row["phase"] == "call"]      # pytest 는 준비와 정리의 오류를 먼저 적는다
    if [t for t, _ in fell] != [("" if row["phase"] == "call" else f"ERROR at {row['phase']} of ") + row["id"].split("::", 1)[1].replace("::", ".") for row in want_fell]:
        out.append(f"출력의 떨어진 시험 {len(fell)} 이 기대 {len(want_fell)} 과 차례까지 같지 않다")
        fell = []
    said = {row["id"]: body for row, (_, body) in zip(want_fell, fell)}
    for row in expect:
        got = calls["results"].get(row["id"], {})
        for phase in ("setup", "call", "teardown"):
            seen = got.get(phase)
            if row["phase"] == "setup" and phase == "call":
                if seen is not None:
                    out.append(f"{row['id']}: 준비에서 떨어져야 하는데 본문이 돌았다")
                continue
            want = (("failed", row["exc_type"], row["where"]) if phase == row["phase"] else ("passed", None, None))
            have = None if seen is None else (seen["outcome"], seen["exc_type"], seen["exc_where"] and seen["exc_where"].removeprefix(f"{cwd}/"))
            if have != want:
                out.append(f"{row['id']} ({phase}): {have} ≠ {want}")
        if row.get("key") is not None and not re.search(rf"(?m)^E +{row['exc_type']}: {re.escape(row['key'])}$", said.get(row["id"], "")):
            out.append(f"{row['id']}: 출력에 {row['exc_type']}: {row['key']} 가 없다")
    return out


def green_problems(calls, ids, rc, head_want, folder=None):
    """GREEN 이 전체를 끝까지 돌았는가 (§8 의 6)."""
    out, head = [], calls.get("head", {})
    if rc != 0 or head.get("exitstatus") != 0 or type(rc) is not int:
        out.append(f"종료 값이 0 이 아니다 — {rc} · {head.get('exitstatus')}")
    if head.get("stage") != "GREEN" or head.get("mode") != "run":
        out.append(f"GREEN 이 아니다 — {head.get('stage')}")
    if not ids or calls.get("items") != ids or len(set(ids)) != len(ids):
        out.append("돈 이름이 수집한 이름과 순서까지 같지 않다")
    results = calls.get("results", {})
    if set(results) != set(ids):
        out.append("결과의 이름이 수집한 이름과 같지 않다")
    bad = [n for n in ids if set(results.get(n, {})) != {"setup", "call", "teardown"} or any(v.get("outcome") != "passed" or v.get("exc_type") is not None or v.get("c4a") != [] for v in results[n].values())]
    if bad:
        out.append(f"준비 · 실행 · 정리 셋이 모두 통과가 아닌 이름 {len(bad)} — {bad[:3]}")
    if calls.get("ok") is not True or calls.get("problems") != [] or calls.get("not_run") != [] or calls.get("stopped", "") is not None or calls.get("collect", {}).get("errors") != []:
        out.append(f"끝까지 돌지 않았거나 문제가 적혀 있다 — {calls.get('stopped')} · {calls.get('problems')}")
    wrong = [k for k, v in head_want.items() if head.get(k) != v]
    if wrong:
        out.append(f"이 단계의 기록이 아니다 — {wrong}")
    if folder is not None:
        told = {b["ledger"]: b["ledger_sha256"] for b in calls.get("buckets", {}).values()}
        have = {f"ledger/{q.name}": S.sha(q.read_bytes()) for q in (folder / "ledger").iterdir()} if (folder / "ledger").is_dir() else {}
        if not told or told != have:
            out.append("호출 원장이 기록과 다르다")
    return out


def points_problems(p, calls, facts):
    """T2 의 368 점 — 시험이 따로 본 첫 인자 · x_first · x_base · 참조 계산이 모두 정확히 같은가."""
    out, n, files = [], 0, sorted((p["cwd"] / S.EV / "t2_points").glob("*.json"))
    for q in files:
        doc = read(q)
        for one in doc["points"]:
            four = [one.get(k) for k in ("argument", "x_first", "x_base", "reference")]
            n += 1
            if not all(isinstance(v, list) and len(v) == 4 and all(type(x) is float for x in v) for v in four) or any(v != four[0] for v in four):
                out.append(f"{doc['id']} 의 점 {one.get('k')}: 넷이 같지 않다")
        if calls["buckets"][doc["id"]]["kinds"]["K1"]["reserved"] != len(doc["points"]):
            out.append(f"{doc['id']}: 호출 수와 점의 수가 다르다")
    if n != N_POINTS or Counter(len(read(q)["points"]) for q in files) != Counter(T2_CALLS):
        out.append(f"점 기록의 수 {n} (기대 {N_POINTS})")
    facts["t2_points"] = n
    return out


def seal_problems(p, facts):
    """후보 봉인 — 등록한 바이트 둘과 옛 봉인과 같은 아홉 · 차이표에 설명 안 된 차이 0."""
    old, new, out = p["cwd"] / S.NS, p["cwd"] / S.SEAL_V2, []
    a, b = ({x["path"]: x["sha256"] for x in S.listing(d)} for d in (old, new))
    if len(b) != 11 or any(b.get(k) != v for k, v in SEAL.items()):
        out.append("등록한 바이트가 아니다")
    if sorted(k for k in b if a.get(k) != b[k]) != sorted(SEAL):
        out.append("등록한 둘 밖에서 옛 봉인과 다르다")
    if read(p["ev"] / "m5/W1_DIFF.json") != seal_difference(old, new):
        out.append("차이표가 두 봉인에서 다시 만든 것과 다르다")
    if seal_difference(old, new)["unexplained"] != []:
        out.append("설명 안 된 차이가 있다")
    facts["seal_files"] = len(b)
    return out


def leaves(v, at=""):
    if isinstance(v, dict) and v:
        return {k2: x for k, w in v.items() for k2, x in leaves(w, f"{at}.{k}" if at else str(k)).items()}
    if isinstance(v, list) and v:
        return {k2: x for k, w in enumerate(v) for k2, x in leaves(w, f"{at}[{k}]").items()}
    return {at: v}


def seal_difference(old, new):
    """두 봉인의 차이표 (W1 (나)) — 있어도 되는 차이는 셋뿐이다: 반경의 계획값 · models.py 한 줄 · MANIFEST 의 옵션 표 항목."""
    files = {n: {"old": S.sha((old / n).read_bytes()) if (old / n).is_file() else None, "new": S.sha((new / n).read_bytes()) if (new / n).is_file() else None}
             for n in sorted({q.name for d in (old, new) for q in d.iterdir()})}
    cells, loose = [], []
    for n, h in files.items():
        if h["old"] == h["new"]:
            continue
        if not n.endswith(".json") or None in h.values():
            loose.append(n)
            continue
        a, b = leaves(read(old / n)), leaves(read(new / n))
        for k in sorted(set(a) | set(b)):
            if a.get(k, "(없음)") != b.get(k, "(없음)"):
                one = {"file": n, "cell": k, "old": a.get(k, "(없음)"), "new": b.get(k, "(없음)")}
                fine = ((n, k, one["old"], one["new"]) == ("COBYQA_OPTIONS.json", "options.initial_tr_radius.planned", "1.0", "0.1")
                        or (n == "COBYQA_OPTIONS.json" and "models.py" in k and one["old"] == "(없음)")
                        or (n, k, one["old"], one["new"]) == ("MANIFEST.json", "COBYQA_OPTIONS.json", files["COBYQA_OPTIONS.json"]["old"], files["COBYQA_OPTIONS.json"]["new"]))
                cells.append(one)
                loose += [] if fine else [f"{n} · {k}"]
    return {"files": files, "cells": cells, "unexplained": loose}


def dev_problems(p, facts):
    """개발 실행 — 다시 센 횟수와 시간 · 실행마다의 원문."""
    dev, out = p["ev"] / "dev", []
    index = [json.loads(x) for x in (dev / "INDEX.jsonl").read_text(encoding="utf-8").splitlines()] if (dev / "INDEX.jsonl").is_file() else []
    n = [f"{k:02d}" for k in range(1, len(index) + 1)]
    if [x["n"] for x in index] != list(range(1, len(index) + 1)) or sorted(q.name for q in dev.glob("*") if q.is_dir()) != n or {q.name.partition(".")[0] for q in (p["ev"] / "gates").glob("dev_*")} != {f"dev_{k}" for k in n}:
        return ["개발 실행의 번호가 색인 · 폴더 · 게이트 원문에서 서로 다르다"]
    used = 0.0
    for k, line in zip(n, index):
        out += [f"dev/{k}: {x}" for x in run_problems(p, f"dev_{k}", f"dev/{k}", dev=True)]
        start, end = read(dev / k / "start.json"), read(dev / k / "end.json") if (dev / k / "end.json").is_file() else {}
        if start.get("argv") != line["argv"]:
            out.append(f"dev/{k}: 색인의 명령과 다르다")
        used += end["total_s"] if number(end.get("total_s")) else S.DEV_ONE_S
    if len(index) > S.DEV_MAX or used > S.DEV_TOTAL_S:
        out.append(f"개발 실행이 {len(index)} 번 · {used:.1f} s 다")
    facts.update(dev_runs=len(index), dev_seconds=round(used, 1))
    return out


def frozen_problems(p, facts):
    """바꿀 수 있는 자리 밖은 승인 때의 바이트 그대로이고, 시험은 M1 때의 바이트 그대로인가."""
    names = subprocess.run(["git", "-C", str(p["repo"]), "diff", "--name-only", "--no-renames", p.get("base", BASE)], capture_output=True, text=True, check=True).stdout.splitlines()
    names += [x[3:] for x in S.tree_state(p)["changed"] if x.startswith("??")]
    out = [f"고치면 안 되는 자리가 바뀌었다 — {x}" for x in names if not any(r.fullmatch(x) for r in ALLOWED)]
    if (p["ev"] / "m1/M1.json").is_file():
        out += [f"M1 에서 고정한 바이트와 다르다 — {x}" for x in S.pinned_problems(p)]
    facts["changed_files"] = len(names)
    return out


def last_line(p, name):
    return (p["ev"] / name / "stdout.log").read_text(encoding="utf-8").rstrip("\n").rpartition("\n")[2]


def stage_problems(p, name, facts):
    if name == "dev":
        return dev_problems(p, facts)
    if name == "frozen":
        return frozen_problems(p, facts)
    if name == "end":
        out = gate_problems(p, "end", None)
        done = read(p["ev"] / "m8/end.json")["end_utc"]
        return out + ([] if read(p["ev"] / "gates/end.json")["started_utc"] >= done else ["끝 게이트가 GREEN 보다 앞이다"])
    out = run_problems(p, name, name, later=("W1_DIFF.json",) if name == "m5" else ())
    end = read(p["ev"] / name / "end.json")
    if name == "m2":
        out += names_problems(p, facts)
    elif name == "m3":
        expect = read(p["ev"] / "m1/RED_EXPECT.json")
        out += red_problems(read(p["ev"] / "m3/calls/CALLS_RED_A.json"), expect, (p["ev"] / "m3/stdout.log").read_text(encoding="utf-8"), str(p["cwd"]))
        facts.update(red_names=len(expect), red_failed=sum(1 for row in expect if row["exc_type"]))
    elif name == "m5":
        out += seal_problems(p, facts)
    elif name in ("m6", "m7"):
        out += [] if last_line(p, name) == "check OK" else [f"{name}: check OK 가 아니다 — {last_line(p, name)!r}"]
    elif name == "m8":
        calls, argv = read(p["ev"] / "m8/calls/CALLS_GREEN_A.json"), p["stages"](p)["m8"]["argv"]()
        ids = (p["ev"] / "m1/EXPECTED_NODEIDS.txt").read_text(encoding="utf-8").splitlines()
        out += green_problems(calls, ids, end.get("rc"), {"argv": argv[argv.index("pytest") + 1:], "calls_dir": str(p["cwd"] / f"{S.EV}/m8/calls"), "cwd": str(p["cwd"]), "python": p["python"]}, p["ev"] / "m8/calls")
        out += [f"건너뛴 것이 다르다 — {calls['collect']['skips']}"] if calls["collect"]["skips"] != p.get("skipped", SKIPPED) else []
        out += points_problems(p, calls, facts)
        facts.update(green_names=len(ids), minimize_calls=sum(b["kinds"]["K1"]["reserved"] for b in calls["buckets"].values()))
    facts[f"{name}_elapsed_s"] = end.get("elapsed_s")
    return out


def plan():
    """단계 실행기의 계획 — M8 의 시간 상한만 1저자가 다시 정한 값이다 (AO1 · 원장 §246)."""
    return M8.approved(S.production_plan())


def main(argv, p=None):
    p, facts, bad = plan() if p is None else p, {}, 0
    if argv == ["w1"]:                                                      # 차이표를 만든다 (M5 의 뒤 한 번) — 판정은 seal_problems 가 다시 만들어 견준다
        S.put(p["ev"] / "m5/W1_DIFF.json", seal_difference(p["cwd"] / S.NS, p["cwd"] / S.SEAL_V2))
        return 0
    names = ["m0", "m2", "m3", "m5", "m6", "m7", "m8", "end", "dev", "frozen"] if argv == ["all"] else argv
    if not names:
        print(__doc__, file=sys.stderr)
        return 2
    for name in names:
        try:
            found = stage_problems(p, name, facts)
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            found = [f"읽지 못함 — {type(exc).__name__}: {exc}"]
        bad += len(found)
        print(f"{name}: 문제 {len(found)}" + "".join(f"\n  - {x}" for x in found[:40]))
    print(json.dumps(dict(facts, problems=bad), ensure_ascii=False, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
