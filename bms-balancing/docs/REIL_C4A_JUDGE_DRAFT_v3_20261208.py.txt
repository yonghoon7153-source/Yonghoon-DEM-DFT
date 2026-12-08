"""REIL C4-A 판정기 초안 v3 (2026-12-08 · 구현 요청서 v4 §3 I5 · §5-2 · §4-2 4 · §3 I3 확인 ⑤) — **구현 c** (요청서 v4 §7 c — b0 골격의 몸통을
채웠다). 고정 뒤 증거 폴더의 `00_judge.py` 로 복사해 쓴다 (E1 의 관행).

    python -I <E>/00_judge.py <E> <identity|fetch|run|phase_a> <§NN>

v2 (`docs/REIL_C4E1_E113_JUDGE_DRAFT_v2_20261104.py.txt` — 바꾸지 않는다) 에 단계 `phase_a` 를 더한다. **E 단계의 판정은 v2 와 같다** (같은 fixture →
같은 dict — 항목 · 관측값 · inputs · 키). phase_a 의 항목 (§5-2 · 아래 `PHASE_A_ITEMS`) 은 phase_a 에만 붙는다. 판정기는 시험 · Git · 네트워크 ·
하위 프로세스 · 신호 0 이고 환경 변수를 읽지 않는다 (v2 그대로 — `os` 를 import 하지 않는다). 쓰기 = `<name>.judge.json` 배타 생성 하나 (v2 그대로).

phase_a 의 판정 (v3 정정 — 요청서 v4 §3 I5): 판정기 = 확인 ⑤ (launcher 반환 뒤 증거 · 출력 폴더의 최종 측정) · 인계 목록은 실행 유효성 true 일
때만 · 승인 §N 원문 불변 확인 (run-a 가 시작 때 남긴 §N 원문 sha 와, 같은 규칙으로 다시 자른 원문의 sha). 필요한 파일 · 키가 없으면 그 항목은
거짓 ("미확인").

c 에서 정한 것 (phase_a 만 · E 단계에는 닿지 않는다):
- 공통 항목 (외곽 · 감시 · 잔류 · launcher meta) 은 v2 의 식을 launcher_a 기준으로 쓴다 — argv = launcher_a 의 CLI (실행 요청서 · 목록 인자 =
  전체 기록 `00_overall.json` 의 값 · 외곽 v3 와 같은 규칙) · launcher sha 기대값 = SOURCES_A_FRAME 의 launcher_a 항목 · meta 의 request = 실행
  요청서 · 단계 판정 여섯 항 (`STAGE_TERMS_A`) · launcher stdout 요약에 `handoff_allowed`. 전체 기록의 종류 · 합 = `K_OVERALL_A` · 36,000 s.
  더한 공통 항목 둘: `overall.phase_a_args` (인자 셋의 꼴) · `phase_a.frame` (FRAME 목록 sha · 항목 = 저장소 바이트 = 증거 폴더의 사본).
- 읽는 run-a 기록 (이름 · 키는 run-a docstring 의 계약): `run/` 파일 집합 = `RUN_FILES_A` (wave 0 이면 SUPERVISOR_A.jsonl 없음 허용) ·
  COUNTS.json = `counts_a` · ROW_INTEGRITY_A.json = `row_integrity_a` · END_RECORD.json 의 store_publish · validity · experiment · waves · handoff ·
  counts_for_validity ·
  SUPERVISOR_A.jsonl (runner_a 호출마다 한 줄 — supervise_called · owned_alive_after · drain_ok · post_checks · units) · WARNINGS.json =
  `warnings_summary_a` · HEADER.json / IDENTITY.json 안의 `section_sha256` (깊이와 무관하게 모은 값이 모두 같아야 한다).
- 읽는 launcher_a 기록: `<name>.precheck.json` (approval · approval_problems) · `<name>.meta.json` (check4 · stage · handoff_allowed).
- 증거 폴더 밖에서 읽는 것: 실행 요청서 · SOURCES_A_FRAME 목록 · FRAME 의 파일 · 원장 — 파일마다 한 번 · inputs 의 키는 절대 경로.
- (fix batch L-B) 전체 기록의 경로 원문과 launcher_a · run-a 가 `Path(인자)` 로 정규화한 경로를 대조할 때 (외곽 argv · meta 의 request · 결속 블록의
  sources_a · sources_a_frame) 양쪽 다 `norm_path` (posixpath.normpath · 파일 시스템 접근 없음) — `//` · 끝의 `/` 로 유효한 실행이 STOP 이 되지 않게.
- 실험 결과는 항목으로 세지 않고 `experimental_result` 에 따로 적는다 (verdict 와 실행 유효성은 실험 결과에 기대지 않는다) · `handoff` =
  `handoff_list(execution_validity, units)` — units 는 run-a 의 인계 목록 안에서 판정기가 따로 본 무결성 · P4 · P5 (phase_a_complete 는 run-a 의 것).
"""
import hashlib
import json
import posixpath
import re
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

BMS = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing")
#: E 단계 (v2 그대로)
LAUNCHER = BMS / "scripts" / "reil_c4e1_launch.py"
LAUNCHER_SHA256 = "2c70712381aec657f81c8e72c85e8c06e654364aefe9e38e5254ecfece9e4ebf"
REQUEST = "docs/REIL_C4E_E1_0B_APPROVAL_REQUEST_20261030.md"
PY = "/usr/bin/python3.11"
#: phase_a — launcher_a · 원장 (§N 원문을 같은 규칙으로 다시 자른다)
LAUNCHER_A = BMS / "scripts" / "reil_c4a_launch.py"
LEDGER = BMS / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
STEPS = {"identity": "03_identity", "fetch": "04_fetch", "run": "05_run", "phase_a": "07_phase_a"}
ALLOW_S = {"identity": 900.0, "fetch": 1800.0, "run": 12600.0, "phase_a": 28_800.0}
#: E (v2) · phase_a = c (외곽 v3 의 조각 6,600 s × 5 = 33,000 ≥ 감시 여유 28,800 + 시작 창 60 · 4 번이면 26,400 로 모자란다)
MAX_CALLS = {"identity": 1, "fetch": 1, "run": 2, "phase_a": 5}
START_WAIT_S = 60.0
SECTION = re.compile(r"^§[0-9]{2,3}$")
#: §5-2 의 phase_a 항목 id (판정 dict 의 items 에 이 id 로)
PHASE_A_ITEMS = ("phase_a.run_files",            # run/ 파일 집합 정확
                 "phase_a.counts",               # COUNTS 정합 (두 항등식)
                 "phase_a.row_integrity",        # ROW_INTEGRITY_A 의 오류 0 (아니면 유효성 false)
                 "phase_a.store_a",              # STORE_A sha 가 END_RECORD 에 있고 게시 성공
                 "phase_a.warnings",             # WARNINGS 의 상한 준수와 "재평가 경고 미집계" 문구
                 "phase_a.supervisor_lines",     # SUPERVISOR_A 줄 수 = runner_a 호출 수
                 "phase_a.cleanup",              # 정리 증거 (모든 wave 의 owned_alive_after 0 · drain_ok true)
                 "phase_a.approval_binding",     # 실행 승인 결속 (§4-2)
                 "phase_a.validity_separate",    # 유효성과 실험 결과를 따로 적음
                 "phase_a.post_checks",          # 사후 검사 P1–P6 기록
                 "phase_a.check4",               # 확인 ④ (launcher meta)
                 "phase_a.check5",               # 확인 ⑤ (판정기 자신의 최종 측정)
                 "phase_a.section_unchanged",    # 승인 §N 원문 불변
                 "phase_a.handoff")              # 인계 목록 = 유효성 true 일 때만
#: v2 그대로
TOTAL_S = 21600
RESERVE_S = 1800
EVIDENCE_NAME = re.compile(r"^reil_c4e1_20[0-9]{6}$")
HEX40 = re.compile(r"[0-9a-f]{40}")
EPOCH_FORMAT = re.compile(rb"[0-9]{10}\n")
DATA_FILES = {"LFP_Data.xlsx": {"bytes": 10_841_377, "sha256": "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1"},
              "util_LFP.py": {"bytes": 33_754, "sha256": "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76"}}
RUN_FILES = ("AGGREGATE.json", "END_RECORD.json", "HEADER.json", "IDENTITY.json", "OPERATION.json", "RESOURCES.json", "ROWS.json",
             "RULE.json")
STAGE_TERMS = ("precheck_ok", "child_ok", "rc_0", "timeout_false", "postcheck_ok")
ABSENT = ("outer_error.json", "outer_start.json.tmp", "outer_end.json.tmp", "outer_rc.txt.tmp", "outer_error.json.tmp", "kill.json",
          "leftover_2.json")
K_START, K_END, K_BEGIN, K_SLICE, K_WATCH, K_OVERALL = ("REIL_E113_OUTER_START", "REIL_E113_OUTER_END", "REIL_E113_WATCH_BEGIN",
                                                        "REIL_E113_WATCH_SLICE", "REIL_E113_WATCH", "REIL_E113_OVERALL")
#: c — phase_a (외곽 v3 · launcher_a · run-a 의 같은 이름 상수의 사본)
EVIDENCE_NAME_A = re.compile(r"^reil_c4a_20[0-9]{6}$")
TOTAL_S_A = 36000
K_OVERALL_A = "REIL_C4A_OVERALL"
HEX64 = re.compile(r"[0-9a-f]{64}")
STAGE_TERMS_A = STAGE_TERMS + ("check4_ok",)
RUN_FILES_A = ("COUNTS.json", "END_RECORD.json", "HEADER.json", "IDENTITY.json", "OPERATION.json", "RESOURCES.json", "ROWS_A.json",
               "ROW_INTEGRITY_A.json", "RULE_A.json", "STORE_A.json", "SUPERVISOR_A.jsonl", "WARNINGS.json")
A_ARGS = (("execution_request", "--execution-request"), ("sources_a", "--sources"), ("sources_a_frame", "--frame-sources"))
FRAME_SCHEMA = "reil-c4a-frame-sources-v1"
FRAME_RELPATHS = ("scripts/reil_c4a_launch.py", "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt",
                  "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt")
FRAME_LAUNCHER = "scripts/reil_c4a_launch.py"
FRAME_COPIES = {"00_outer.py": "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", "00_judge.py": "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt",
                "00_end_writer.py": "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt"}
APPROVAL_KIND = "C4A_EXECUTION"
APPROVAL_DECISION = "APPROVED"
APPROVAL_SCOPE = "C4-A phase_a 실자료 실행 1 회"
APPROVAL_KEYS = ("kind", "decision", "scope", "execution_request", "user_text")
BINDING_KEYS = ("approval_scope", "sources_a", "sources_a_frame", "inputs", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s",
                "paths")
DISK_NEW_A = 2 ** 30                        # LIMITS_A 의 disk_new (새 산출 1 GiB — 확인 ④ · ⑤ 의 상한)
WARN_AGG_MAX_KEYS = 50
WARN_DISTINCT_LABEL = "잘린 키 (≤ 240 B) 기준 고유 수"
WARN_REEVAL_NOTE = "미집계 (stderr)"
POST_CHECKS = ("P1", "P2", "P3", "P4", "P5", "P6")


class Refusal(Exception):
    """의도된 거부 — 아무것도 쓰지 않고 반환 2."""


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf")


def null(d, k) -> bool:
    """키가 있고 값이 null — 키가 없으면 거짓 (C1)."""
    return isinstance(d, dict) and k in d and d[k] is None


def last_json(text: str):
    lines = [x for x in text.splitlines() if x.strip()]
    try:
        doc = json.loads(lines[-1]) if lines else None
    except ValueError:
        return None
    return doc if isinstance(doc, dict) else None


def numbers(ev: Path, name: str, part: str) -> list:
    pat = re.compile(rf"{re.escape(name)}\.watch_([1-9][0-9]*)\.{part}\.json")
    return sorted(int(m.group(1)) for m in (pat.fullmatch(x.name) for x in ev.iterdir()) if m)


# ---------------------------------------------------------------- c — phase_a 의 부품
def is_hex64(v) -> bool:
    return isinstance(v, str) and HEX64.fullmatch(v) is not None


def dget(d, *keys):
    """중첩 dict 를 따라간다 — 중간이 dict 가 아니면 None."""
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def norm_path(v):
    """c (fix batch L-B) — 절대 경로 문자열의 어휘 정규화 (`posixpath.normpath` = POSIX 의 os.path.normpath · 파일 시스템을 보지 않는다 — `//` ·
    끝의 `/` · `.` · `..` 를 글자로만 접는다). 문자열이 아니거나 절대 경로가 아니면 그대로 (phase_a 에서만 쓴다 — E 단계의 비교는 v2 그대로)."""
    return posixpath.normpath(v) if isinstance(v, str) and v.startswith("/") else v


def same_arg(a, b) -> bool:
    """두 {"path", "sha256"} 가 같은가 — sha 는 그대로 · path 는 `norm_path` 로 양쪽 모두 (00_overall.json 의 원문 ↔ launcher_a · run-a 가
    `Path(인자)` 로 정규화해 결속 블록과 대조한 경로)."""
    return (isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b) == {"path", "sha256"} and a["sha256"] == b["sha256"]
            and isinstance(a["path"], str) and isinstance(b["path"], str) and norm_path(a["path"]) == norm_path(b["path"]))


def arg_ok(v) -> bool:
    """전체 기록이 주는 launcher_a 인자 하나 = {"path": 절대 경로, "sha256": 소문자 16 진 64} (외곽 v3 와 같은 규칙)."""
    return (isinstance(v, dict) and set(v) == {"path", "sha256"} and isinstance(v.get("path"), str) and Path(v["path"]).is_absolute()
            and is_hex64(v.get("sha256")))


def launch_argv_a(ev: Path, section: str, o: dict) -> list:
    """외곽 v3 가 띄우는 launcher_a 의 고정 argv (같은 규칙)."""
    argv = [PY, "-I", str(LAUNCHER_A), "phase_a", "--evidence", str(ev), "--approval-section", section]
    for key, flag in A_ARGS:
        argv += [flag, o[key]["path"], f"{flag}-sha256", o[key]["sha256"]]
    return argv


def fenced(text: str, tag: str) -> tuple:
    """```<tag> … ``` 블록 → (본문 목록 (닫히지 않으면 None), 줄 머리가 ```<tag> 인 줄 수) — 줄의 앞뒤 공백은 무시 (run-a · launcher_a 와 같은 규칙)."""
    lines = text.split("\n")
    opens = sum(1 for ln in lines if ln.strip().startswith("```" + tag))
    out, i = [], 0
    while i < len(lines):
        if lines[i].strip() == "```" + tag:
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            out.append("\n".join(lines[i + 1:j]) if j < len(lines) else None)
            i = j + 1
        else:
            i += 1
    return out, opens


def unique_pairs(pairs) -> dict:
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"중복 키 {k!r}")
        d[k] = v
    return d


def one_block(data, tag: str):
    """바이트 (UTF-8) 안의 블록이 정확히 하나 (여는 줄도 하나 · 닫힘) · JSON 객체 (중복 키 거부) → (블록 수, 객체 또는 None) — run-a 와 같은 규칙."""
    try:
        text = bytes(data).decode("utf-8")
    except (TypeError, UnicodeDecodeError):
        return 0, None
    blocks, opens = fenced(text, tag)
    if len(blocks) != 1 or opens != 1 or blocks[0] is None:
        return len(blocks), None
    try:
        doc = json.loads(blocks[0], object_pairs_hook=unique_pairs)
    except ValueError:
        return 1, None
    return 1, doc if isinstance(doc, dict) else None


def deep_values(doc, key, depth=6) -> list:
    """JSON 값 안의 모든 깊이 (≤ depth) 에서 그 키의 값들 — run-a 기록 안의 정확한 자리에 기대지 않는다 (판정은 '모두 같음' 으로만)."""
    out = []
    if depth <= 0:
        return out
    if isinstance(doc, dict):
        for k, v in doc.items():
            if k == key:
                out.append(v)
            out += deep_values(v, key, depth - 1)
    elif isinstance(doc, list):
        for v in doc:
            out += deep_values(v, key, depth - 1)
    return out


def judge(ev: Path, step: str, section: str) -> dict:
    """그 단계의 판정 dict. E 단계 = v2 의 `judge` 와 같은 dict. phase_a = v2 와 같은 공통 항목 (외곽 · 감시 · 잔류 · launcher meta — launcher_a
    기준) + `PHASE_A_ITEMS` + "execution_validity" (실험 결과 항목을 뺀 모든 항목의 AND) · "experimental_result" (따로) · "handoff" (`handoff_list`
    — 유효성 false 면 [])."""
    name = STEPS[step]
    is_a = step == "phase_a"
    items, inputs, cache = [], {}, {}

    def item(iid, ok, observed=None):
        items.append({"id": iid, "ok": bool(ok), "observed": observed})

    def read(rel):
        """파일마다 한 번 — 같은 버퍼를 다시 쓴다 (증거 폴더 밖의 파일은 절대 경로로 · inputs 의 키도 그 문자열)."""
        if rel in cache:
            return cache[rel]
        p, b = ev / rel, None
        try:
            if not p.is_symlink() and p.is_file():
                b = p.read_bytes()
        except OSError:
            b = None
        cache[rel] = b
        inputs[rel] = None if b is None else {"sha256": sha256(b), "bytes": len(b)}
        return b

    def jload(rel):
        b = read(rel)
        if b is None:
            return None
        try:
            doc = json.loads(b)
        except ValueError:
            return None
        return doc if isinstance(doc, dict) else None

    def sha_of(rel):
        b = read(rel)
        return None if b is None else sha256(b)

    def absent(rel):
        q = ev / rel
        return not q.exists() and not q.is_symlink()

    # 전체 기한
    ov = jload("00_overall.json")
    o = ov or {}
    ov_kind, ov_total = (K_OVERALL_A, TOTAL_S_A) if is_a else (K_OVERALL, TOTAL_S)
    ov_ok = (ov is not None and o.get("kind") == ov_kind and o.get("section") == section and is_int(o.get("T_a"))
             and is_int(o.get("T_end")) and o["T_end"] == o["T_a"] + ov_total and is_int(o.get("R")) and o["R"] == RESERVE_S)
    item("overall.values", ov_ok, {k: o.get(k) for k in ("kind", "section", "T_a", "T_end", "R")})
    args_ok, frame = is_a and all(arg_ok(o.get(k)) for k, _ in A_ARGS), {}
    if is_a:
        item("overall.phase_a_args", args_ok, {k: o.get(k) for k, _ in A_ARGS})
        # FRAME — 목록 바이트 sha = 전체 기록의 값 · schema · 경로 집합 · 항목 = 저장소 바이트 = 증거 폴더의 사본
        fr_ok, fr_obs = False, None
        if args_ok:
            fb = read(o["sources_a_frame"]["path"])
            fdoc = None
            if fb is not None and sha256(fb) == o["sources_a_frame"]["sha256"]:
                try:
                    fdoc = json.loads(fb)
                except ValueError:
                    fdoc = None
            files = fdoc.get("files") if isinstance(fdoc, dict) and fdoc.get("schema") == FRAME_SCHEMA else None
            if (isinstance(files, dict) and sorted(files) == sorted(FRAME_RELPATHS)
                    and all(isinstance(files[r], dict) and is_hex64(files[r].get("sha256")) for r in FRAME_RELPATHS)):
                frame = {r: files[r]["sha256"] for r in FRAME_RELPATHS}
                actual = {r: sha_of(str(BMS / r)) for r in FRAME_RELPATHS}
                copies = {c: sha_of(c) for c in FRAME_COPIES}
                fr_ok = all(actual[r] == frame[r] for r in FRAME_RELPATHS) and all(copies[c] == frame[r] for c, r in FRAME_COPIES.items())
                fr_obs = {"frame": frame, "actual": actual, "copies": copies}
            else:
                fr_obs = {"frame_list_sha256": None if fb is None else sha256(fb), "schema_or_paths": "다르다 · 읽지 못함"}
        item("phase_a.frame", fr_ok, fr_obs)
    # 기산점
    lb = read(f"{name}.launch_epoch.txt")
    le = int(lb) if lb is not None and EPOCH_FORMAT.fullmatch(lb) else None
    item("launch.epoch", le is not None and ov_ok and o["T_a"] <= le, [None if lb is None else lb[:20].decode("ascii", "replace"), o.get("T_a")])
    # 시작 기록 (묘비면 거짓)
    start = jload(f"{name}.outer_start.json")
    s = start or {}
    start_sha = sha_of(f"{name}.outer_start.json")
    if is_a:
        want_argv = launch_argv_a(ev, section, o) if args_ok else None
        want_launcher, launcher_path, terms = frame.get(FRAME_LAUNCHER), str(LAUNCHER_A), STAGE_TERMS_A
        want_request = o["execution_request"]["path"] if args_ok else None
        want_summary = {"step": step, "launched": True, "complete": True, "rc": 0, "timed_out": False, "errors": 0, "handoff_allowed": True}
    else:
        want_argv = [PY, "-I", str(LAUNCHER), step, "--evidence", str(ev), "--approval-section", section]
        want_launcher, launcher_path, terms, want_request = LAUNCHER_SHA256, str(LAUNCHER), STAGE_TERMS, REQUEST
        want_summary = {"step": step, "launched": True, "complete": True, "rc": 0, "timed_out": False, "errors": 0}
    item("outer.start_kind_step", s.get("kind") == K_START and s.get("step") == step and s.get("name") == name and s.get("section") == section,
         [s.get("kind"), s.get("step"), s.get("name"), s.get("section")])
    if is_a:  # L-B — 경로 원소는 양쪽 다 norm_path (원소 수 · 순서 · 그 밖의 원소는 그대로 비교)
        argv_ok = (want_argv is not None and isinstance(s.get("argv"), list)
                   and [norm_path(x) for x in s["argv"]] == [norm_path(x) for x in want_argv])
    else:
        argv_ok = want_argv is not None and s.get("argv") == want_argv
    item("outer.start_argv", argv_ok, s.get("argv"))
    item("outer.start_launcher", want_launcher is not None and (s.get("launcher") or {}).get("sha256") == want_launcher,
         (s.get("launcher") or {}).get("sha256"))
    item("outer.start_session_leader", is_int(s.get("pid")) and s.get("pid") == s.get("sid") == s.get("pgid"),
         [s.get("pid"), s.get("sid"), s.get("pgid")])
    item("outer.start_allow", s.get("allow_s") == ALLOW_S[step], s.get("allow_s"))
    ep, dl = s.get("epoch"), s.get("deadline_epoch")
    item("outer.start_deadline", is_num(ep) and is_num(dl) and dl == ep + ALLOW_S[step], [ep, dl])
    item("outer.start_window", is_num(ep) and le is not None and is_int(s.get("launch_epoch")) and s["launch_epoch"] == le
         and 0.0 <= ep - le <= START_WAIT_S, [s.get("launch_epoch"), le, None if not (is_num(ep) and le is not None) else ep - le])
    ov_sha = sha_of("00_overall.json")
    item("outer.start_budget", is_num(dl) and ov_ok and dl <= o["T_end"] - o["R"] and s.get("T_end") == o.get("T_end")
         and s.get("R") == o.get("R") and ov_sha is not None and s.get("overall_sha256") == ov_sha,
         [dl, o.get("T_end"), o.get("R"), s.get("overall_sha256"), ov_sha])
    # 끝 기록 · 반환
    rc = read(f"{name}.outer_rc.txt")
    item("outer.rc", rc == b"0\n", None if rc is None else rc[:20].hex())
    end = jload(f"{name}.outer_end.json")
    e = end or {}
    t_exit, t_snap = e.get("launcher_exit_epoch"), e.get("end_snapshot_epoch")
    item("outer.end", end is not None and e.get("kind") == K_END and e.get("step") == step and e.get("name") == name
         and start_sha is not None and e.get("start_sha256") == start_sha and is_int(e.get("rc")) and e["rc"] == 0
         and is_num(ep) and is_num(t_exit) and is_num(t_snap) and ep <= t_exit <= t_snap,
         {k: e.get(k) for k in ("kind", "rc", "start_sha256", "launcher_exit_epoch", "end_snapshot_epoch")})
    for k in ABSENT:
        item(f"outer.absent.{k}", absent(f"{name}.{k}"))
    for k in ("outer_stderr.txt", "wrapper_output.txt"):
        b = read(f"{name}.{k}")
        item(f"outer.empty.{k}", b == b"", None if b is None else len(b))
    so = read(f"{name}.outer_stdout.txt")
    summary = last_json(so.decode("utf-8", "replace")) if so is not None else None
    item("outer.stdout_summary", summary == want_summary, summary)
    # 감시 사슬 — begin_1 … begin_n · slice_1 … slice_(n−1) · watch.json (published)
    begins, slices = numbers(ev, name, "begin"), numbers(ev, name, "slice")
    n = len(begins)
    item("watch.calls", 1 <= n <= MAX_CALLS[step] and begins == list(range(1, n + 1)) and slices == list(range(1, n)),
         {"begins": begins, "slices": slices, "max": MAX_CALLS[step]})
    prev, chain_ok, chain_obs = None, n >= 1, []
    for k in begins:
        bd = jload(f"{name}.watch_{k}.begin.json")
        okk = (bd is not None and bd.get("kind") == K_BEGIN and bd.get("step") == step and bd.get("k") == k and "prev_sha256" in bd
               and bd["prev_sha256"] == prev and is_num(bd.get("epoch")))
        if k == 1:
            okk = okk and null(bd, "prev_sha256") and le is not None and bd["epoch"] >= le
        if k < n:
            sd = jload(f"{name}.watch_{k}.slice.json") or {}
            okk = (okk and sd.get("kind") == K_SLICE and sd.get("k") == k and sd.get("state") == "continue"
                   and sd.get("begin_sha256") == sha_of(f"{name}.watch_{k}.begin.json") and start_sha is not None
                   and sd.get("start_sha256") == start_sha)
            prev = sha_of(f"{name}.watch_{k}.slice.json")
        chain_ok = chain_ok and bool(okk)
        chain_obs.append({"k": k, "ok": bool(okk)})
    item("watch.chain", chain_ok, chain_obs)
    wd = jload(f"{name}.watch.json")
    w = wd or {}
    t_obs, w_dl = w.get("observed_epoch"), w.get("deadline_epoch")
    last_begin = sha_of(f"{name}.watch_{n}.begin.json") if n >= 1 else None
    end_sha = sha_of(f"{name}.outer_end.json")
    item("watch.published", wd is not None and w.get("kind") == K_WATCH and w.get("step") == step and w.get("state") == "published"
         and w.get("k") == n and last_begin is not None and w.get("begin_sha256") == last_begin and start_sha is not None
         and w.get("start_sha256") == start_sha and end_sha is not None and w.get("end_sha256") == end_sha and is_int(w.get("rc"))
         and w["rc"] == 0 and is_num(t_obs) and is_num(w_dl) and is_num(dl) and w_dl == dl and is_num(t_snap) and t_snap <= t_obs <= dl,
         {k: w.get(k) for k in ("kind", "state", "k", "rc", "observed_epoch", "deadline_epoch")})
    tmps = sorted(x.name for x in ev.glob(f"{name}.watch*.tmp"))
    item("watch.no_tmp", tmps == [], tmps)
    # 잔류 관측
    left = jload(f"{name}.leftover_1.json")
    lf = left or {}
    item("leftover.1", left is not None and lf.get("alive_count") == 0 and lf.get("errors") == [] and is_int(lf.get("sid"))
         and lf["sid"] > 1 and lf["sid"] == s.get("sid") and null(lf, "sid_error"),
         [lf.get("alive_count"), len(lf.get("errors") or []), lf.get("sid"), lf.get("sid_error", "(키 없음)")])
    item("leftover.not_frozen", absent(f"frozen_{name}.json") and absent(f"frozen_{name}"))
    # launcher meta (F1 — v6 의 실제 필드 · phase_a 는 launcher_a 의 필드)
    m = jload(f"{name}.meta.json")
    item("meta.present", m is not None)
    m = m or {}
    child = m.get("child") if isinstance(m.get("child"), dict) else {}
    group = child.get("group") if isinstance(child.get("group"), dict) else {}
    stage = m.get("stage") if isinstance(m.get("stage"), dict) else {}
    post = m.get("postcheck") if isinstance(m.get("postcheck"), dict) else {}
    records = m.get("records") if isinstance(m.get("records"), dict) else {}
    # phase_a: 전체 기록의 원문 경로 ↔ launcher_a meta 의 `str(Path(인자))` — 양쪽 다 norm_path (L-B) · E: v2 의 식 그대로
    req_ok = (norm_path(m.get("request")) == norm_path(want_request)) if is_a else (m.get("request") == want_request)
    item("meta.identity", m.get("step") == step and m.get("name") == name and want_request is not None and req_ok
         and m.get("approval_section") == section, [m.get("step"), m.get("name"), m.get("request"), m.get("approval_section")])
    item("meta.launcher", want_launcher is not None and (m.get("launcher") or {}).get("sha256") == want_launcher
         and (m.get("launcher") or {}).get("path") == launcher_path, m.get("launcher"))
    item("meta.stage", stage.get("complete") is True and all((stage.get("terms") or {}).get(t) is True for t in terms), stage)
    item("meta.precheck_ok", m.get("precheck_ok") is True, m.get("precheck_ok"))
    item("meta.postcheck", post.get("ok") is True and post.get("problems") == [], post.get("problems"))
    item("meta.errors", m.get("errors") == [] and null(m, "first_error"), [m.get("errors"), m.get("first_error", "(키 없음)")])
    item("meta.child_started", child.get("started") is True and m.get("launched") is True, [child.get("started"), m.get("launched")])
    item("meta.child_rc", child.get("rc") == 0 and child.get("timed_out") is False, [child.get("rc"), child.get("timed_out")])
    item("meta.child_group_empty", group.get("status") == "empty", group.get("status"))
    item("meta.child_deadline", child.get("deadline_hit") is False, child.get("deadline_hit"))
    item("meta.child_errors", child.get("errors") == [], child.get("errors"))
    heads = [(records.get(k) or {}).get("out") for k in ("head_start", "head_end")]
    item("meta.head_unchanged", all(isinstance(h, str) and HEX40.fullmatch(h) for h in heads) and heads[0] == heads[1], heads)
    cr = m.get("child_result") if isinstance(m.get("child_result"), dict) else {}
    out = {"verdict": None, "step": step, "name": name}
    if step == "identity":
        item("identity.child_ok", cr.get("ok") is True, cr)
        item("identity.helper_output", read("03_identity.json") is not None)
    if step == "fetch":
        data = post.get("data") if isinstance(post.get("data"), dict) else {}
        item("fetch.data", all((data.get(k) or {}).get("ok") is True and (data.get(k) or {}).get("sha256") == v["sha256"]
                               and (data.get(k) or {}).get("bytes") == v["bytes"] for k, v in DATA_FILES.items()),
             {k: {kk: (data.get(k) or {}).get(kk) for kk in ("ok", "sha256", "bytes")} for k in DATA_FILES})
        item("fetch.child_ok", cr.get("ok") is True, cr)
    if step == "run":
        cs = read(f"{name}.stdout.log")
        doc = last_json(cs.decode("utf-8", "replace")) if cs is not None else None
        fin = (doc or {}).get("final") if isinstance((doc or {}).get("final"), dict) else {}
        result = {"ok": (doc or {}).get("ok"), "final.complete": fin.get("complete"), "final.E3a": fin.get("E3a"),
                  "final.c4a_gate": fin.get("c4a_gate"), "final.record_state": fin.get("record_state")}
        item("run.child_ok", cr.get("ok") is True and cr.get("final_complete") is True and cr.get("E3a") == "COMPLETE", cr)
        item("run.experimental_result", doc is not None and doc.get("ok") is True and fin.get("complete") is True
             and fin.get("E3a") == "COMPLETE" and fin.get("c4a_gate") is True, result)
        rd = ev / "run"
        got = sorted(str(x.relative_to(rd)) for x in rd.rglob("*") if x.is_file() or x.is_symlink()) \
            if rd.is_dir() and not rd.is_symlink() else None
        item("run.output_files", got == sorted(RUN_FILES), got)
        out["experimental_result"] = result
    units = {}
    if is_a:
        rd = ev / "run"
        er = jload("run/END_RECORD.json") or {}
        waves = er.get("waves")
        wave0 = is_int(waves) and waves == 0
        # SUPERVISOR_A.jsonl — runner_a 호출마다 한 줄 (JSON 객체 · 줄 = \n) · wave 0 이면 파일이 없을 수 있다
        sb = read("run/SUPERVISOR_A.jsonl")
        lines = None
        if sb is not None:
            try:
                lines = [json.loads(x) for x in sb.decode("utf-8").split("\n") if x.strip()]
            except ValueError:
                lines = None
            if lines is not None and not all(isinstance(x, dict) for x in lines):
                lines = None
        elif wave0:
            lines = []
        # 1. run/ 파일 집합
        got = sorted(str(x.relative_to(rd)) for x in rd.rglob("*") if x.is_file() or x.is_symlink()) \
            if rd.is_dir() and not rd.is_symlink() else None
        want_files = sorted(RUN_FILES_A) if sb is not None or not wave0 else sorted(set(RUN_FILES_A) - {"SUPERVISOR_A.jsonl"})
        item("phase_a.run_files", got is not None and got == want_files, got)
        # 2. COUNTS — 두 항등식 · 미계상 0 (COUNTS.json 의 plan_counts 와 END_RECORD 의 counts_for_validity — store 에 없는 계획 unit 포함)
        c = jload("run/COUNTS.json") or {}
        ids, pa, cv = c.get("identities"), dget(c, "plan_counts", "phase_a"), er.get("counts_for_validity")
        item("phase_a.counts", isinstance(ids, dict) and set(ids) == {"units", "runs"} and ids["units"] is True and ids["runs"] is True
             and dget(pa, "unaccounted_units") == [] and is_int(dget(pa, "unaccounted_runs")) and pa["unaccounted_runs"] == 0
             and is_int(dget(pa, "row_count_mismatch")) and pa["row_count_mismatch"] == 0
             and dget(cv, "unaccounted_units") == [] and is_int(dget(cv, "unaccounted_runs")) and cv["unaccounted_runs"] == 0
             and is_int(dget(cv, "row_count_mismatch")) and cv["row_count_mismatch"] == 0 and dget(cv, "plan_units_missing_from_store") == [],
             {"identities": ids, "unaccounted_units": dget(pa, "unaccounted_units"), "unaccounted_runs": dget(pa, "unaccounted_runs"),
              "row_count_mismatch": dget(pa, "row_count_mismatch"), "counts_for_validity": cv})
        # 3. ROW_INTEGRITY_A — 모든 run unit 의 integrity_ok · 구조 오류 0
        ri = jload("run/ROW_INTEGRITY_A.json") or {}
        ri_units = ri.get("units")
        bad_units = sorted(u for u, v in ri_units.items() if not (isinstance(v, dict) and v.get("integrity_ok") is True
                                                                   and v.get("structural") == [])) if isinstance(ri_units, dict) else None
        item("phase_a.row_integrity", ri.get("ok") is True and bad_units == [], {"ok": ri.get("ok"), "bad_units": bad_units})
        # 4. STORE_A — END_RECORD 의 게시 성공 · sha = 그 파일의 바이트
        sp = er.get("store_publish")
        store_sha = sha_of("run/STORE_A.json")
        item("phase_a.store_a", isinstance(sp, dict) and sp.get("ok") is True and is_hex64(sp.get("sha256")) and store_sha == sp.get("sha256"),
             {"store_publish": sp, "STORE_A.json": store_sha})
        # 5. WARNINGS — 집계 키 ≤ 50 · overflow 수 · '잘린 키 기준' 표지 · "재평가 경고 미집계"
        wa = jload("run/WARNINGS.json") or {}
        wk = wa.get("keys")
        item("phase_a.warnings", isinstance(wk, dict) and len(wk) <= WARN_AGG_MAX_KEYS and is_int(wa.get("keys_overflow"))
             and wa["keys_overflow"] >= 0 and dget(wa, "distinct_truncated_keys", "label") == WARN_DISTINCT_LABEL
             and wa.get("reeval_warnings") == WARN_REEVAL_NOTE,
             {"keys": len(wk) if isinstance(wk, dict) else None, "keys_overflow": wa.get("keys_overflow"),
              "reeval_warnings": wa.get("reeval_warnings")})
        # 6. SUPERVISOR_A 줄 수 = runner_a 호출 수 (END_RECORD 의 waves)
        item("phase_a.supervisor_lines", lines is not None and is_int(waves) and len(lines) == waves,
             {"lines": None if lines is None else len(lines), "waves": waves})
        # 7. 정리 증거 — supervise 를 부른 모든 줄의 owned_alive_after 0 · drain_ok true
        called = [x for x in lines or [] if x.get("supervise_called") is True]
        item("phase_a.cleanup", lines is not None and all(isinstance(x.get("supervise_called"), bool) for x in lines)
             and all(is_int(x.get("owned_alive_after")) and x["owned_alive_after"] == 0 and x.get("drain_ok") is True for x in called),
             [{"wave": x.get("wave"), "owned_alive_after": x.get("owned_alive_after"), "drain_ok": x.get("drain_ok")} for x in called])
        # 8. 실행 승인 결속 (§4-2) — launcher_a 의 기록 + 판정기의 재대조 (요청서 sha · 결속 블록 하나 · 원장 §N 의 승인 블록 하나)
        pc = jload(f"{name}.precheck.json") or {}
        ap_ok, ap_obs = False, {"precheck_ok": pc.get("ok"), "approval_problems": pc.get("approval_problems")}
        if args_ok:
            req = o["execution_request"]
            rb, lb2 = read(req["path"]), read(str(LEDGER))
            n_bnd, b0 = one_block(rb, "c4a-binding") if rb is not None else (0, None)
            text = section_text(lb2, section) if lb2 is not None else None
            n_apv, a0 = one_block(text, "c4a-approval") if text is not None else (0, None)
            er0 = a0.get("execution_request") if isinstance(a0, dict) else None
            rel = er0.get("path") if isinstance(er0, dict) else None
            same = False
            if isinstance(rel, str) and rel and not PurePosixPath(rel).is_absolute() and ".." not in PurePosixPath(rel).parts:
                try:
                    same = (BMS / rel).resolve() == Path(req["path"]).resolve()
                except (OSError, ValueError, RuntimeError):
                    same = False
            ap_ok = (rb is not None and sha256(rb) == req["sha256"]
                     and isinstance(b0, dict) and set(b0) == set(BINDING_KEYS) and b0.get("approval_scope") == APPROVAL_SCOPE
                     and same_arg(b0.get("sources_a"), o["sources_a"]) and same_arg(b0.get("sources_a_frame"), o["sources_a_frame"])
                     and isinstance(a0, dict) and set(a0) == set(APPROVAL_KEYS) and a0.get("kind") == APPROVAL_KIND
                     and a0.get("decision") == APPROVAL_DECISION and a0.get("scope") == APPROVAL_SCOPE
                     and isinstance(er0, dict) and set(er0) == {"path", "sha256"} and er0.get("sha256") == req["sha256"] and same
                     and isinstance(a0.get("user_text"), str) and a0["user_text"].strip() != ""
                     and pc.get("ok") is True and pc.get("approval_problems") == [] and dget(pc, "approval", "request_sha256") == req["sha256"])
            ap_obs.update(binding_blocks=n_bnd, approval_blocks=n_apv, request_sha256=None if rb is None else sha256(rb),
                          points_to_request=same)
        item("phase_a.approval_binding", ap_ok, ap_obs)
        # 9. 유효성과 실험 결과를 따로 적음 (END_RECORD 의 validity {valid, reasons} · experiment)
        val = er.get("validity")
        item("phase_a.validity_separate", isinstance(val, dict) and isinstance(val.get("valid"), bool) and isinstance(val.get("reasons"), list)
             and "experiment" in er, {"validity": val, "experiment_present": "experiment" in er})

        # 10. 사후 검사 P1–P6 기록 — supervise 를 부른 줄마다 post_checks 목록 (항목의 check ∈ P1–P6)
        def pc_ok(x):
            v = x.get("post_checks")
            if v is None and x.get("supervise_called") is False:
                return True
            return isinstance(v, list) and all(isinstance(q, dict) and q.get("check") in POST_CHECKS for q in v)
        item("phase_a.post_checks", lines is not None and all(pc_ok(x) for x in lines),
             None if lines is None else [len(x["post_checks"]) if isinstance(x.get("post_checks"), list) else None for x in lines])
        # 11. 확인 ④ (launcher meta) — 상한 = 1 GiB · 합 ≤ 상한
        mc4 = m.get("check4") if isinstance(m.get("check4"), dict) else {}
        item("phase_a.check4", mc4.get("ok") is True and is_int(mc4.get("bytes")) and mc4.get("limit") == DISK_NEW_A and mc4["bytes"] <= DISK_NEW_A,
             {k: mc4.get(k) for k in ("ok", "bytes", "limit")})
        # 12. 확인 ⑤ — 판정기 자신의 최종 측정 (launcher 반환 뒤 · meta 포함 · 증거 폴더와 출력 폴더 — 겹친 루트는 한 번)
        fm = final_measure([ev, rd], DISK_NEW_A)
        item("phase_a.check5", fm["ok"] is True, fm)
        out["check5"] = fm
        # 13. 승인 §N 원문 불변 — run-a 의 시작 기록 (HEADER · IDENTITY 의 section_sha256) = launcher_a 의 기록 = 지금 다시 자른 원문의 sha
        rec_run = [v for rel in ("run/HEADER.json", "run/IDENTITY.json") for v in deep_values(jload(rel), "section_sha256")]
        rec_l = dget(pc, "approval", "section_sha256")
        su = {"ok": False, "sha256": None}
        if rec_run and all(v == rec_run[0] for v in rec_run) and is_hex64(rec_run[0]) and rec_l == rec_run[0]:
            su = section_unchanged(LEDGER, section, rec_run[0])
        item("phase_a.section_unchanged", su["ok"] is True, {"run_a": rec_run, "launcher_a": rec_l, "now": su["sha256"]})
        # 14. 인계 — run-a 의 END_RECORD.handoff (유효성 false 면 빈 목록) 를 판정기가 따로 본 unit 판정 (무결성 · P4 · P5) 과 대조 · launcher_a 의
        #     handoff_allowed
        ho = er.get("handoff")
        ho_units, ho_excl = dget(ho, "units"), dget(ho, "excluded")
        p4_bad = {q.get("unit") for x in lines or [] for q in (x["post_checks"] if isinstance(x.get("post_checks"), list) else [])
                  if isinstance(q, dict) and q.get("check") == "P4" and isinstance(q.get("unit"), str)}
        p5 = {}
        for x in lines or []:
            us = x.get("units")
            if isinstance(us, dict):
                for u, v in us.items():
                    p5[u] = v.get("p5") if isinstance(v, dict) else v
        cand = list(ho_units) if isinstance(ho_units, list) and all(isinstance(u, str) for u in ho_units) else []
        units = {u: {"integrity_ok": dget(ri_units, u, "integrity_ok") is True, "phase_a_complete": True, "p4_ok": u not in p4_bad,
                     "p5": p5.get(u)} for u in cand}
        mine = handoff_list(True, units)
        valid_a = dget(er, "validity", "valid")
        item("phase_a.handoff", isinstance(ho_units, list) and cand == ho_units and isinstance(ho_excl, dict) and not set(cand) & set(ho_excl)
             and (valid_a is True or cand == []) and sorted(mine) == sorted(cand) and m.get("handoff_allowed") is True,
             {"run_a": ho_units, "judge_rechecked": mine, "run_a_valid": valid_a, "launcher_handoff_allowed": m.get("handoff_allowed")})
        cs = read(f"{name}.stdout.log")
        doc = last_json(cs.decode("utf-8", "replace")) if cs is not None else None
        out["experimental_result"] = {"run_a_ok": (doc or {}).get("ok"), "experiment": er.get("experiment"), "run_a_handoff": ho_units,
                                      "handoff_excluded": ho_excl, "unit_p5": p5}
    validity = [i for i in items if not i["id"].startswith("run.experimental")]
    out["execution_validity"] = all(i["ok"] for i in validity)
    out["items"], out["inputs"] = items, inputs
    if is_a:
        out["handoff"] = handoff_list(out["execution_validity"], units)
    return out


def handoff_list(valid, units) -> list:
    """C4-B 인계 목록 (§5-1 · §5-2) — valid (실행 유효성 — 판정기의 것) 이 True 일 때만, units {unit: {"integrity_ok", "phase_a_complete",
    "p4_ok", "p5"}} 중 integrity_ok · phase_a_complete · p4_ok 가 True 이고 p5 == "WITHIN_900" 인 unit 의 정렬 목록. valid 가 False 면 []."""
    if valid is not True or not isinstance(units, dict):
        return []
    return sorted(u for u, r in units.items() if isinstance(r, dict) and r.get("integrity_ok") is True and r.get("phase_a_complete") is True
                  and r.get("p4_ok") is True and r.get("p5") == "WITHIN_900")


def final_measure(roots, limit_bytes) -> dict:
    """확인 ⑤ — launcher 반환 뒤 (meta 포함) 루트들의 파일 바이트 합 (겹친 루트는 한 번 · 같은 파일은 한 번) → {"ok": 합 ≤ limit_bytes, "bytes",
    "limit"}. 넘으면 판정 false · 인계 거부. c: 감시 `output_bytes` 와 같은 규칙 (resolve · 위 루트 안의 루트는 뺀다) · 재지 못한 파일 · 폴더가 있으면
    ok false (합은 그때까지의 값)."""
    real, measured = [], True
    for r in roots:
        p = Path(r)
        try:
            if p.exists():
                real.append(p.resolve())
        except OSError:
            measured = False
    keep = [p for p in real if not any(q != p and q in p.parents for q in real)]
    total, seen = 0, set()
    for root in sorted(set(keep)):
        try:
            files = [root] if root.is_file() else list(root.rglob("*"))
        except OSError:
            measured = False
            continue
        for f in files:
            try:
                if f.is_file() and f not in seen:
                    seen.add(f)
                    total += f.stat().st_size
            except OSError:
                measured = False
    within = isinstance(limit_bytes, (int, float)) and not isinstance(limit_bytes, bool) and total <= limit_bytes
    return {"ok": measured and within, "bytes": total, "limit": limit_bytes}


def section_text(ledger_bytes, section):
    """§N 원문 — 제목 줄 (`## §N ` 로 시작하는 줄 · 정확히 하나) 부터 다음 `## §` 로 시작하는 줄 전까지 (없으면 끝까지) 의 바이트 · 제목 줄이 없거나
    둘 이상이면 None (run-a · launcher_a 와 같은 규칙 — 요청서 v4 §4-2 2 · 4). 줄 = `\\n` 로 끝나는 바이트."""
    if not isinstance(ledger_bytes, (bytes, bytearray)) or not isinstance(section, str) or not section:
        return None
    data, head, nxt = bytes(ledger_bytes), f"## {section} ".encode("utf-8"), "## §".encode("utf-8")
    lines, pos = [], 0
    while pos < len(data):
        k = data.find(b"\n", pos)
        stop = len(data) if k < 0 else k + 1
        lines.append(data[pos:stop])
        pos = stop
    at = [i for i, ln in enumerate(lines) if ln.startswith(head)]
    if len(at) != 1:
        return None
    i = at[0]
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(nxt)), len(lines))
    return b"".join(lines[i:j])


def section_unchanged(ledger, section, sha256) -> dict:
    """승인 §N 원문 불변 — 원장 파일을 다시 읽어 `section_text` 로 자른 바이트의 sha256 = 시작 때 기록한 값 → {"ok", "sha256" (지금 값 또는 None)}.
    원장은 덧붙임 — 뒤에 새 § 를 붙여도 §N 원문은 같다. §N 이 없거나 다르면 ok False."""
    p, b = Path(ledger), None
    try:
        if not p.is_symlink() and p.is_file():
            b = p.read_bytes()
    except OSError:
        b = None
    text = section_text(b, section) if b is not None else None
    now = None if text is None else hashlib.sha256(text).hexdigest()
    return {"ok": now is not None and is_hex64(sha256) and now == sha256, "sha256": now}


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    me = Path(__file__)
    try:
        if len(a) != 3 or a[1] not in STEPS or not SECTION.match(a[2]):
            raise Refusal(f"인자 — <E> <{'|'.join(STEPS)}> <§NN>: {a}")
        ev = Path(a[0])
        pat = EVIDENCE_NAME_A if a[1] == "phase_a" else EVIDENCE_NAME
        if ev.parent != BMS / "evidence" or not pat.match(ev.name) or ev.is_symlink() or not ev.is_dir():
            raise Refusal(f"증거 폴더 규칙 밖: {ev}")
        if me.is_symlink() or me.resolve() != (ev / "00_judge.py").resolve():
            raise Refusal(f"이 파일이 그 증거 폴더의 00_judge.py 가 아니다: {me}")
        outp = ev / f"{STEPS[a[1]]}.judge.json"
        if outp.exists() or outp.is_symlink():
            raise Refusal(f"이미 있다: {outp}")
    except Refusal as e:
        sys.stderr.write(f"거부: {e}\n")
        return 2
    try:
        res = judge(ev, a[1], a[2])
    except Exception as e:  # noqa: BLE001 — 판정 중 예외도 기록한다
        res = {"step": a[1], "name": STEPS[a[1]], "items": [{"id": "judge.exception", "ok": False,
                                                              "observed": f"{e.__class__.__name__}: {e}"[:500]}], "inputs": {}}
    failed = [i["id"] for i in res["items"] if not i["ok"]]
    res["verdict"] = "MATCH" if not failed else "STOP"
    res.update(kind="REIL_E113_JUDGE", utc=utc(), section=a[2], failed=failed,
               judge={"path": str(me.resolve()), "sha256": sha256(me.read_bytes()), "bytes": me.stat().st_size})
    with open(outp, "x", encoding="utf-8") as f:
        f.write(json.dumps(res, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"written": str(outp), "verdict": res["verdict"], "checks": len(res["items"]), "failed": failed}, ensure_ascii=False))
    return 0 if res["verdict"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
