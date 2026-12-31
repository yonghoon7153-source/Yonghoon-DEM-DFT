"""REIL C4-A 단계 실행기 launcher_a — 단계 하나 `phase_a` · 고정 argv · 독립 사전 대조 · 실행 승인 결속 · 유한 정리 · 확인 ④ · 단계 판정
(stdlib 만 · 실행 모듈을 import 하지 않는다) — **구현 c** (요청서 v4 §3 I5 · §7 c — b0 골격의 몸통을 채웠다).

    /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4a_launch.py phase_a --evidence <증거 폴더> --approval-section §N
                        --execution-request <실행 요청서> --execution-request-sha256 <sha256>
                        --sources <SOURCES_A.json> --sources-sha256 <sha256> --frame-sources <SOURCES_A_FRAME.json> --frame-sources-sha256 <sha256>

근거: 구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` §3 I5 · §4-1 · §4-2 · §8 · 환경 결속 정정 기록
`docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (봉인 venv = `SP/reil_env18/venv`) · 옵션 v2 구현 요청서 v6
`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` §4-8 (C6 봉인 = 후보 `reil_c6_opts2_20261223` · 원장 §239).
E1 단계 실행기 v6 (`scripts/reil_c4e1_launch.py` — 바꾸지 않는다) 의 형식을 따른다: 준비 (의도된 거부는 어떤 파일 · 폴더도 만들기 전 SystemExit) →
사전 대조 (실패하면 자식 0) → 시작 기록 → 자식 (새 세션 · `-I -B -X pycache_prefix=<새 빈 폴더>`) → 정리 (공통 절대 기한) → 끝 기록 → 사후 대조 →
확인 ④ → 단계 판정 → meta. **v6 와 다른 것:** 단계 하나 `phase_a` (작업 폴더 `SP/c4a` · 자료 `SP/c4e1/data` 읽기만 — U3) · 승인 문자열과 meta 의
`request` 는 실행 요청서 (`execution_request` — §4-2) 다 (이 구현 요청서가 아니다) · 실행 승인 결속 (원장 §N 의 `c4a-approval` 블록 · 요청서의
`c4a-binding` 블록 = 실제 소비값) 과 `SOURCES_A_FRAME` 대조가 없으면 자식을 띄우지 않는다 · 자식 stderr 는 증거 폴더 파일로 · 자식 대기 기한 =
launcher_a 시작 + `CHILD_WAIT_S` (산술 · 미채택) · 자식 종료 뒤 확인 ④ (같은 루트 — stdout / stderr 파일 포함 — 재측정 · 새 산출 > disk_new 면 단계
판정 false · 인계 거부) · Git · 탐침의 하위 프로세스는 주입 가능한 `run` (기본 `subprocess.run`) 으로만 부른다.

구현 c: 몸통은 v6 의 부품 (목록 · 파일 대조 · 봉인 lock · 개별 모듈 가림 · 탐침 · 자식 env · Git 기록 · /proc 정리 · meta) 을 같은 규칙으로 옮기고
(이름 앞 `_` · 하위 프로세스 · 신호 · /proc 은 launch_a 가 받은 `popen` · `run` · `killpg` · `proc` · `read` 만 쓴다 — 부품에 기본인자 별칭 없음)
phase_a 의 것 (입력 · 실행 승인 결속 · FRAME · 확인 ④ · 여섯 항 판정) 을 더했다. 상수는 v6 · 요청서 v4 · 정정 기록 · 저장소 바이트에서 온 값이다
(`SOURCES_A_RELPATHS` · `FRAME_RELPATHS` 는 b0 그대로 — run-a 의 같은 이름 상수와 같아야 한다 · 목록 sha 는 단계 d 의 `seal-sources-a` 뒤 결과 검토를
거쳐 실행 요청서에 적힌다). `measure_inputs` 의 이름 규칙 · `approval_problems` 의 블록 규칙은 run-a 와 같아야 한다 (실행 요청서의 결속 블록 하나를
둘이 따로 대조한다).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.machinery
import json
import os
import re
import resource
import shutil
import signal
import stat
import subprocess
import sys
import time
import zipfile
from pathlib import Path, PurePath, PurePosixPath

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BMS = REPO / "bms-balancing"
SP = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")
WORK = SP / "c4a"                                                     # §3 I5 — 작업 폴더
DATA = SP / "c4e1" / "data"                                           # §3 I5 · U3 — E1-2 의 고정 자료 (읽기만)
VENV = SP / "reil_env18" / "venv"                                     # 정정 기록 2 — C4-ENV 새 세대
PY = VENV / "bin" / "python"
SEAL = BMS / "reil_c6_opts2_20261223"                                 # 옵션 v2 의 후보 봉인 (요청서 v6 §4-2 · 사전 등록한 바이트)
SEAL_MANIFEST_SHA256 = "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"
C6_LOCK = "REIL_C6.lock.txt"
C6_LOCK_SHA256 = "d550457a0bfb782e278200b957f39e6ef9daac8fd48680e2e1888b4caff7de59"   # 새 봉인 MANIFEST 의 lock 항목 (저장소 바이트)
#: S1 (v6) — 신뢰 목록 밖에서 경로로 실행되는 저장소 파일 (REPO 기준 · 새 봉인 lock 머리줄의 env_profile sha 와 같은 바이트)
ENV_PROFILE = "degradation-degeneracy/tools/env_profile.py"
EXTRA_EXECUTED = {"bms-balancing/scripts/reil_c6_profile.py": {"bytes": 17_193,
                                                              "sha256": "4385e66e8f5adb84b342bfa1a2774230d8f0927101000d3b518b5f3e712e562a"},
                  ENV_PROFILE: {"bytes": 22_333, "sha256": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563"}}
DATA_FILES = {"LFP_Data.xlsx": {"bytes": 10_841_377, "sha256": "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1"},
              "util_LFP.py": {"bytes": 33_754, "sha256": "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76"}}
P0_RESULT = BMS / "evidence" / "reil_p0_20261006" / "P0_RESULT.json"
ARRAYS = BMS / "reil_c4_arrays_20261013"
E3A_RUN = BMS / "evidence" / "reil_c4e1_20261106" / "run"
LEDGER = BMS / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
IMPL_REQUEST = "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"           # implementation_basis — argv · meta 의 request 로 쓰지 않는다
IMPL_REQUEST_OPTS = "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"      # 옵션 v2 의 구현 기준 — 이것도 실행 요청으로 받지 않는다

STEP = "phase_a"
STEP_NAME = "07_phase_a"                                              # 증거 폴더의 기록 이름 머리 (`<STEP_NAME>.meta.json` 등) · pycache 폴더 이름
RUN_SCRIPT = "scripts/reil_c4a_run.py"
#: §4-1 — run-a 의 SOURCES_A (run 모듈과 같은 집합 — c 에서 import 그래프를 읽어 확인: run-a → h · hb · monitor · h → e3a · monitor · c5 ·
#: hb → h · e3a → monitor · c5 · c5 → p0 · c6_profile 를 경로로 (c6_profile 은 EXTRA_EXECUTED) — b0 값 그대로) · launcher_a 의 SOURCES_A_FRAME
#: (bms-balancing 기준 — wrapper 는 파일이 없다 (E1 의 선례 = 띄우는 셸 줄) · 넷 그대로)
SOURCES_A_RELPATHS = ("scripts/reil_c4a_run.py", "scripts/reil_c4_h.py", "scripts/reil_c4_hb.py", "scripts/reil_c4_monitor.py",
                      "scripts/reil_c5_pilot.py", "scripts/reil_p0.py", "scripts/reil_c4_e3a.py")
SOURCES_A_SCHEMA = "reil-c4a-sources-v1"
FRAME_RELPATHS = ("scripts/reil_c4a_launch.py", "docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt",
                  "docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt", "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt")
FRAME_SCHEMA = "reil-c4a-frame-sources-v1"
#: 패키지 import (`from scripts import …` — run-a 와 그 의존) 로 적재되는 것 — 탐침의 적재 선택 대조 (v6 N1)
LEAVES = ("reil_c4_h", "reil_c4_hb", "reil_c4_monitor", "reil_c5_pilot", "reil_c4_e3a")
PATHFINDER = "_frozen_importlib_external.PathFinder"
SOURCE_LOADER = "_frozen_importlib_external.SourceFileLoader"
NAMESPACE_LOADERS = (None, "_frozen_importlib_external.NamespaceLoader", "_frozen_importlib_external._NamespaceLoader")
#: 탐침 (`-c`) — v6 와 같은 코드 (앞에 `BMS = …` · `LEAVES = …` 두 줄을 붙여 쓴다 · json · sys 만 · finder 에 find_spec 만 묻는다)
PROBE = '''import json, sys
m = sys.modules.get("sitecustomize")
def name(o):
    t = o if isinstance(o, type) else type(o)
    return t.__module__ + "." + t.__qualname__
out = {"path": list(sys.path), "executable": sys.executable, "prefix": sys.prefix, "version": sys.version,
       "isolated": sys.flags.isolated, "ignore_environment": sys.flags.ignore_environment, "no_user_site": sys.flags.no_user_site,
       "safe_path": sys.flags.safe_path, "dont_write_bytecode": sys.flags.dont_write_bytecode, "pycache_prefix": sys.pycache_prefix,
       "sitecustomize": getattr(m, "__file__", None), "meta_path": [name(f) for f in sys.meta_path]}
sys.path.insert(0, BMS)
def find(fullname, path):
    for f in sys.meta_path:
        fs = getattr(f, "find_spec", None)
        s = fs(fullname, path) if fs is not None else None
        if s is not None:
            return name(f), s
    return None, None
def desc(f, s):
    if s is None:
        return {"finder": f, "found": False}
    loc = s.submodule_search_locations
    return {"finder": f, "found": True, "origin": s.origin, "loader": None if s.loader is None else name(s.loader),
            "locations": None if loc is None else [str(x) for x in loc]}
specs = {"scripts": desc(*find("scripts", None))}
locs = specs["scripts"].get("locations") or []
for leaf in LEAVES:
    specs["scripts." + leaf] = desc(*find("scripts." + leaf, list(locs)))
out["specs"] = specs
print(json.dumps(out))
'''

#: §4-2 — 실행 승인 기록 · 결속 블록 (run-a 의 같은 이름 상수와 같아야 한다)
APPROVAL_KIND = "C4A_EXECUTION"
APPROVAL_DECISION = "APPROVED"
APPROVAL_SCOPE = "C4-A phase_a 실자료 실행 1 회"
APPROVAL_KEYS = ("kind", "decision", "scope", "execution_request", "user_text")
BINDING_KEYS = ("approval_scope", "sources_a", "sources_a_frame", "inputs", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s",
                "paths")
#: 결속 블록의 소비값 — run-a (`scripts/reil_c4a_run.py`) 의 같은 이름 상수와 같은 값 (launcher_a 는 run 모듈을 import 하지 않으므로 사본 ·
#: 둘이 같은지는 대상 시험 T14 가 본다). LIMITS_A 의 rss_gap 5 s · disk_gap 15 s (감시의 표본 간격 상한) 는 c 에서 E 의 선례
#: (`reil_c4e_run.py` 78–79) 그대로 정했다 — run-a 의 사본과 같은 값.
N_WORKERS = 4
TICK_S = 1.0
DISK_EVERY_S = 5.0
CHILD_WAIT_S = 28_500.0                                               # §8 — 산술 28,800 − 300 (미채택 · U2 와 함께)
TIMES_S = {"prep": 900.0, "measure": 25_800.0, "clean": 600.0, "record": 900.0, "unit": 900.0, "remaining_min": 60.0,
           "child_wait": CHILD_WAIT_S}
LIMITS_A = {"grace": 20.0, "rss": 4 * 2 ** 30, "rss_gap": 5.0, "disk_new": 2 ** 30, "disk_free": 5 * 2 ** 30, "disk_gap": 15.0}

#: v6 의 시간 · 정리 상수 (launcher 운영 정리 정책 §87 그대로)
PROBE_TIMEOUT_S = 60.0
GIT_TIMEOUT_S = 60.0
KILL_WAIT_S = 10.0
GROUP_GRACE_S = 5.0
CLEANUP_S = 20.0
POLL_S = 0.1
PROC = Path("/proc")
SECTION = re.compile(r"^§[0-9]{2,3}$")
SECRET = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I)
GIT_KEEP = ("GIT_SSL_CAINFO",)
DROP = ("SSH_ASKPASS",)
ENV_SET_KEYS = ("MPLBACKEND", "MPLCONFIGDIR", "TMPDIR", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "GIT_TERMINAL_PROMPT")

#: c — 증거 폴더 이름 (v6 의 꼴 · 외곽 · 판정기 · 끝 기록 작성기 v3 와 같다) · 기록 이름 여섯 (v6 그대로)
EVIDENCE_NAME = re.compile(r"^reil_c4a_20[0-9]{6}$")
RECORD_FILES = ("precheck.json", "meta.json", "stdout.log", "stderr.log", "porcelain_start.txt", "porcelain_end.txt")
#: c — 입력 이름 규칙 (`measure_inputs` · 결속 블록 `inputs` 의 키 · run-a 의 `INPUT_NAMES` + `E3A_<파일 이름>` 과 같다)
INPUT_DATA = ("LFP_Data.xlsx", "util_LFP.py")
INPUT_P0 = "P0_RESULT.json"
INPUT_C6 = "C6_MANIFEST.json"
INPUT_ARRAYS = "ARRAYS_MANIFEST.json"
INPUT_E3A = "E3A_"


# ---------------------------------------------------------------- 공통 부품 (v6 그대로 · 이름 앞 `_`)
def _utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _is_sha256(v) -> bool:
    return isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n"


def _write_new(path, text: str) -> None:
    with open(path, "x", encoding="utf-8") as f:
        f.write(text)


def _entry_exists(path) -> bool:
    """항목 자체가 있는가 — lstat 이라 끊어진 심볼릭 링크도 "있음" (v6 V3-02). 없음만 false · 그 밖 lstat 오류는 그대로 올린다."""
    try:
        os.lstat(path)
    except FileNotFoundError:
        return False
    return True


def _read_regular(path) -> tuple:
    """일반 파일만 읽는다 → (바이트, None) · 아니면 (None, 사유). 절대 경로 · resolve 가 자기 자신 · 읽기 오류도 사유로 (v6 그대로)."""
    p = Path(path)
    if not p.is_absolute():
        return None, "절대 경로가 아니다"
    try:
        st = os.lstat(p)
    except OSError as e:
        return None, f"없음 ({e.__class__.__name__})"
    if not stat.S_ISREG(st.st_mode):
        return None, "일반 파일이 아니다 (심볼릭 링크 · 디렉터리 등)"
    try:
        if p.resolve() != p:
            return None, f"resolve 경로가 다르다: {p.resolve()}"
        return p.read_bytes(), None
    except OSError as e:
        return None, f"읽기 실패 ({e.__class__.__name__}: {e})"


def _load_list(path, want_sha256, *, relpaths, schema, label) -> tuple:
    """소스 목록 (v6 `load_sources` 와 같은 순서) → ({경로: {sha256, bytes}}, 문제). 목록 바이트 sha256 = 인자 → JSON · schema · files → 경로 집합
    = 정확히 relpaths → 항목 형식."""
    b, why = _read_regular(path)
    if b is None:
        return None, [f"{label} 목록 {path}: {why}"]
    got = _sha256(b)
    if not _is_sha256(want_sha256) or got != want_sha256:
        return None, [f"{label} 목록 sha256 {got} ≠ 인자 {want_sha256}"]
    try:
        doc = json.loads(b)
    except ValueError as e:
        return None, [f"{label} 목록이 JSON 이 아니다: {e}"]
    files = doc.get("files") if isinstance(doc, dict) else None
    if not isinstance(files, dict) or doc.get("schema") != schema:
        return None, [f"{label} 목록 형식이 다르다 (schema {schema} · files)"]
    missing, extra = [r for r in relpaths if r not in files], sorted(set(files) - set(relpaths))
    if missing or extra:
        return None, [f"{label} 목록 경로 집합이 다르다 — 누락 {missing} · 목록 밖 {extra}"]
    out = {}
    for rel in relpaths:
        e = files[rel]
        s, n = (e.get("sha256"), e.get("bytes")) if isinstance(e, dict) else (None, None)
        if not _is_sha256(s) or not _is_int(n) or n < 0:
            return None, [f"{label} 목록 항목 {rel} 형식 (sha256 소문자 16 진 64 · bytes 정수 ≥ 0): {e!r}"]
        out[rel] = {"sha256": s, "bytes": n}
    return out, []


def _check_files(base, expected: dict, *, label) -> tuple:
    """base/<이름> 의 실제 바이트 (일반 파일 · resolve 일치) 를 기대 sha256 · bytes 와 대조 → (행, 문제) — v6 `check_files`."""
    rows, probs = {}, []
    for rel, want in expected.items():
        p = Path(base) / rel
        b, why = _read_regular(p)
        row = {"path": str(p), "expected": dict(want)}
        if b is None:
            row.update(ok=False, why=why)
            probs.append(f"{label} {rel}: {why}")
        else:
            row.update(sha256=_sha256(b), bytes=len(b))
            row["ok"] = row["sha256"] == want.get("sha256") and row["bytes"] == want.get("bytes")
            if not row["ok"]:
                probs.append(f"{label} {rel}: sha256 {row['sha256']} · {row['bytes']} B ≠ 기대 {want}")
        rows[rel] = row
    return rows, probs


def _seal_lock_problems(seal, manifest_sha256, lock_sha256, env_profile_sha256) -> tuple:
    """S1 (v6) — 봉인 MANIFEST (고정 sha) → 그 안의 lock 항목 (고정 sha) → lock 바이트 → 머리줄에 env_profile sha256."""
    rec = {}
    b, why = _read_regular(Path(seal) / "MANIFEST.json")
    if b is None:
        return rec, [f"봉인 MANIFEST: {why}"]
    rec["manifest_sha256"] = _sha256(b)
    if rec["manifest_sha256"] != manifest_sha256:
        return rec, [f"봉인 MANIFEST sha256 {rec['manifest_sha256']} ≠ 고정값 {manifest_sha256}"]
    try:
        doc = json.loads(b)
    except ValueError as e:
        return rec, [f"봉인 MANIFEST 가 JSON 이 아니다: {e}"]
    rec["manifest_lock_entry"] = doc.get(C6_LOCK) if isinstance(doc, dict) else None
    if rec["manifest_lock_entry"] != lock_sha256:
        return rec, [f"MANIFEST 의 {C6_LOCK} 항목 {rec['manifest_lock_entry']!r} ≠ 고정값 {lock_sha256}"]
    b2, why = _read_regular(Path(seal) / C6_LOCK)
    if b2 is None:
        return rec, [f"봉인 lock: {why}"]
    rec["lock_sha256"] = _sha256(b2)
    if rec["lock_sha256"] != lock_sha256:
        return rec, [f"봉인 lock sha256 {rec['lock_sha256']} ≠ 고정값 {lock_sha256}"]
    rec["lock_first_line"] = b2.split(b"\n", 1)[0].decode("utf-8", "replace")
    if not _is_sha256(env_profile_sha256) or f"sha256 {env_profile_sha256}" not in rec["lock_first_line"]:
        return rec, [f"봉인 lock 머리줄에 env_profile sha256 {env_profile_sha256} 이 없다"]
    return rec, []


def _leaf_shadow_problems(bms, leaves=LEAVES) -> list:
    """N1 (v6) — 승인 `<이름>.py` 보다 먼저 잡히는 같은 이름 패키지 (`<이름>/__init__*`) · 같은 이름 확장 모듈."""
    d, probs = Path(bms) / "scripts", []
    for leaf in leaves:
        probs += [f"{d / leaf / ('__init__' + s)} 가 있다 — 승인 {leaf}.py 보다 먼저 잡히는 패키지" for s in importlib.machinery.all_suffixes()
                  if (d / leaf / f"__init__{s}").exists()]
        probs += [f"{d / (leaf + s)} 가 있다 — 승인 {leaf}.py 보다 먼저 잡히는 확장 모듈" for s in importlib.machinery.EXTENSION_SUFFIXES
                  if (d / f"{leaf}{s}").exists()]
    return probs


def _shadow_problems(entries, bms) -> list:
    """`scripts` 최상위 이름이 우리 `bms-balancing/scripts/` 로만 가는가 (v6 — 네임스페이스 · 자식 sys.path 의 가림 0)."""
    suffixes = tuple(importlib.machinery.all_suffixes())
    names = [f"scripts/__init__{s}" for s in suffixes] + [f"scripts{s}" for s in suffixes]
    probs = [f"{Path(bms) / n} 가 있다 — 우리 `scripts` 는 `__init__` · 같은 이름 모듈 없는 네임스페이스여야 한다" for n in names
             if (Path(bms) / n).exists()]
    if not isinstance(entries, list):
        return probs + [f"탐침 sys.path 가 목록이 아니다: {entries!r}"]
    for e in entries:
        if not isinstance(e, str) or not e:
            probs.append(f"sys.path 항목 {e!r} (빈 항목 = 현재 폴더)")
            continue
        p = Path(e)
        if p.is_dir():
            probs += [f"{p / n} — `scripts` 를 가린다" for n in names if (p / n).exists()]
        elif p.is_file() and zipfile.is_zipfile(p):
            with zipfile.ZipFile(p) as z:
                inside = set(z.namelist())
            probs += [f"{p}!{n} — zip 안의 `scripts` 가 가린다" for n in names if n in inside]
    return probs


def _spec_problems(specs, bms, leaves=LEAVES) -> list:
    """N1 (v6) — `scripts` = PathFinder 의 네임스페이스 (첫 위치 = 우리 scripts) · LEAVES = PathFinder · SourceFileLoader · 승인 `.py`."""
    probs, want_loc = [], str(Path(bms) / "scripts")
    top = specs.get("scripts") if isinstance(specs, dict) else None
    if (not isinstance(top, dict) or top.get("finder") != PATHFINDER or top.get("loader") not in NAMESPACE_LOADERS
            or top.get("origin") not in (None, "namespace") or not top.get("locations") or top["locations"][0] != want_loc):
        probs.append(f"scripts 가 {want_loc} 를 첫 위치로 하는 PathFinder 네임스페이스가 아니다: {top}")
    for leaf in leaves:
        s = specs.get(f"scripts.{leaf}") if isinstance(specs, dict) else None
        want = str(Path(bms) / "scripts" / f"{leaf}.py")
        if (not isinstance(s, dict) or s.get("finder") != PATHFINDER or s.get("loader") != SOURCE_LOADER or s.get("origin") != want
                or s.get("locations") is not None):
            probs.append(f"scripts.{leaf} 의 적재 선택이 승인 소스가 아니다 (기대 {want} · SourceFileLoader · PathFinder): {s}")
    return probs


def _interp(py, prefix) -> list:
    """자식 · 탐침 공통의 해석기 · 플래그 (고정)."""
    return [str(py), "-I", "-B", "-X", f"pycache_prefix={prefix}"]


def _flag_problems(probe_doc: dict, prefix, py) -> list:
    want = {"executable": str(py), "isolated": 1, "ignore_environment": 1, "no_user_site": 1, "safe_path": True,
            "dont_write_bytecode": 1, "pycache_prefix": str(prefix)}
    return [f"탐침 {k}: {probe_doc.get(k)!r} ≠ {v!r}" for k, v in want.items() if probe_doc.get(k) != v]


def _text(v) -> str:
    """하위 프로세스 출력 (str · bytes · None) → str (UTF-8 · 대체 문자)."""
    if isinstance(v, str):
        return v
    return bytes(v or b"").decode("utf-8", "replace")


def _probe(py, prefix, *, env, cwd, bms, run, timeout=PROBE_TIMEOUT_S) -> tuple:
    """자식과 같은 해석기 · 플래그 · env · cwd 로 플래그 · sys.path · 적재 선택만 읽는다 (주입한 `run` 으로만) → (문서, None) · (None, 사유)."""
    code = f"BMS = {json.dumps(str(bms))}\nLEAVES = {json.dumps(list(LEAVES))}\n{PROBE}"
    try:
        r = run(_interp(py, prefix) + ["-c", code], cwd=str(cwd), env=env, capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"탐침 실패 ({e.__class__.__name__})"
    if r.returncode != 0:
        return None, f"탐침 rc {r.returncode}: {_text(r.stderr)[-300:]}"
    try:
        doc = json.loads(r.stdout)
    except (TypeError, ValueError) as e:
        return None, f"탐침 출력이 JSON 이 아니다: {e}"
    return (doc, None) if isinstance(doc, dict) else (None, "탐침 출력이 객체가 아니다")


def _child_env(base: dict, work) -> tuple:
    """자식 env → (env, 뺀 이름) — v6 N4: 비밀 형태 · `GIT_SSL_CAINFO` 밖의 `GIT_*` · `SSH_ASKPASS` 를 뺀다 (이름만 기록)."""
    removed = sorted(k for k in base if SECRET.search(k) or k in DROP or (k.startswith("GIT_") and k not in GIT_KEEP))
    env = {k: v for k, v in base.items() if k not in removed}
    env.update({"MPLBACKEND": "Agg", "MPLCONFIGDIR": str(Path(work) / "mpl"), "TMPDIR": str(Path(work) / "tmp"), "OMP_NUM_THREADS": "1",
                "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "GIT_TERMINAL_PROMPT": "0"})
    return env, removed


def _git_run(run, args, *, env, cwd=None, timeout=GIT_TIMEOUT_S) -> dict:
    """git 하나 (주입한 `run`) → {argv, rc, out, err[, error]} — 실패를 빈 정상 출력으로 바꾸지 않는다 · 출력은 UTF-8 (v6 S5 · S6)."""
    argv = ["git", *[str(a) for a in args]]
    try:
        r = run(argv, cwd=None if cwd is None else str(cwd), env=env, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"argv": argv, "rc": None, "out": "", "err": "", "error": f"{e.__class__.__name__}: {e}"}
    return {"argv": argv, "rc": r.returncode, "out": _text(r.stdout), "err": _text(r.stderr)[-500:]}


def _git_out(run, repo, *args, env) -> dict:
    """기록용 git (HEAD · porcelain) — 정제 env 를 반드시 받는다 (v6 V2-02)."""
    return _git_run(run, ["-C", repo, *args], env=env)


def _record_problems(records: dict, heads=("head_start", "head_end"), porcelains=("porcelain_start", "porcelain_end")) -> list:
    """N3 (v6) — Git 기록이 성공했고 단계 중 HEAD 가 그대로인가 (시작 기록만 볼 때는 시작 키만 준다 — S4)."""
    probs, seen = [], {}
    for k in heads:
        r = records.get(k) or {}
        h = (r.get("out") or "").strip()
        if r.get("rc") != 0 or not re.fullmatch(r"[0-9a-f]{40}", h):
            probs.append(f"Git 기록 {k} 실패 (rc {r.get('rc')} {r.get('error', '')})")
        else:
            seen[k] = h
    for k in porcelains:
        r = records.get(k) or {}
        if r.get("rc") != 0:
            probs.append(f"Git 기록 {k} 실패 (rc {r.get('rc')} {r.get('error', '')})")
    if len(seen) == 2 and seen.get("head_start") != seen.get("head_end"):
        probs.append(f"단계 중 HEAD 가 바뀌었다: {seen.get('head_start')} → {seen.get('head_end')}")
    return probs


def _identity_link(path, modules, *, relpaths=SOURCES_A_RELPATHS) -> list:
    """v6 `identity_link` (576–598) — run-a 의 IDENTITY.json 시작 · 끝 표 (`input_binding_a` 의 표 · 키 = 입력 이름 · SOURCES_A 경로 · 행 {path, sha256,
    bytes, expected, ok}) 의 모듈 행 = 사전 대조의 경로 · 목록 (실제 적재 경로 ↔ 대조 경로). 표 밖의 키 (끝 식별 변화 · sha 키 등) 는 보지 않는다.
    파일이 없음 · 읽지 못함 · 표 · 행 없음 · 다름 → 문제 (예외를 올리지 않는다)."""
    try:
        if not isinstance(modules, dict) or set(modules) != set(relpaths):
            return [f"사전 대조 모듈 집합이 SOURCES_A 와 다르다: {sorted(modules) if isinstance(modules, dict) else modules!r}"[:300]]
        b, why = _read_regular(path)
        if b is None:
            return [f"run-a IDENTITY.json {path}: {why}"]
        try:
            rec = json.loads(b)
        except ValueError as e:
            return [f"run-a IDENTITY.json 이 JSON 이 아니다 ({e.__class__.__name__})"]
        probs = []
        for side in ("start", "end"):
            table = rec.get(side) if isinstance(rec, dict) else None
            if not isinstance(table, dict):
                probs.append(f"IDENTITY.json {side} 표가 없다")
                continue
            for rel in relpaths:
                row, r = modules[rel], table.get(rel)
                want = row.get("expected") if isinstance(row, dict) else None
                if not isinstance(r, dict):
                    probs.append(f"IDENTITY.json {side} · {rel}: 행이 없다")
                elif not isinstance(row, dict) or r.get("path") != row.get("path"):
                    probs.append(f"IDENTITY.json {side} · {rel}: 적재 경로 {r.get('path')} ≠ 대조 경로 {row.get('path') if isinstance(row, dict) else row}")
                elif not isinstance(want, dict) or r.get("sha256") != want.get("sha256") or r.get("bytes") != want.get("bytes"):
                    probs.append(f"IDENTITY.json {side} · {rel}: sha256 · bytes 가 목록과 다르다")
        return probs
    except Exception as e:  # noqa: BLE001 — 대조 안의 예외도 문제로 남긴다 (사후 대조는 예외를 올리지 않는다)
        return [f"IDENTITY.json 대조 예외 {e.__class__.__name__}: {e}"[:300]]


def _child_result(stdout_text: str) -> tuple:
    """run-a stdout 의 마지막 비어 있지 않은 줄 (JSON 객체) → (ok, 요약). ok = 그 줄의 `ok` 가 True (run-a 의 `ok` = 최종 실행 유효성 — 거부면
    {"ok": false, "stop", "kind"})."""
    lines = [x for x in stdout_text.splitlines() if x.strip()]
    try:
        doc = json.loads(lines[-1]) if lines else None
    except ValueError:
        doc = None
    if not isinstance(doc, dict):
        return False, {"why": "stdout 마지막 줄이 JSON 객체가 아니다"}
    val = doc.get("validity") if isinstance(doc.get("validity"), dict) else {}
    rec = doc.get("record") if isinstance(doc.get("record"), dict) else {}
    return doc.get("ok") is True, {"ok": doc.get("ok"), "stop": doc.get("stop"), "kind": doc.get("kind"), "valid": val.get("valid"),
                                   "reasons": val.get("reasons"), "record_state": rec.get("state")}


def _lines(data: bytes) -> list:
    """줄 (끝의 \\n 포함) 목록 — 이어 붙이면 원래 바이트."""
    out, pos = [], 0
    while pos < len(data):
        k = data.find(b"\n", pos)
        end = len(data) if k < 0 else k + 1
        out.append(data[pos:end])
        pos = end
    return out


#: 아래 넷 (`_read_plain` · `_fenced` · `_one_block` · `_canon`) 과 `_approval_doc_problems` · `_binding_doc_problems` 는 run-a 의
#: `check_approval_a` (`_read_bytes` · `_fenced` · `_one_block` · `_canon`) 와 같은 규칙이다 — 거부 대신 문제 목록을 돌려준다.
def _read_plain(path) -> tuple:
    """바이트 그대로 읽기 (run-a 의 `_read_bytes` 와 같은 규칙) → (바이트, None) · (None, 사유)."""
    try:
        return Path(path).read_bytes(), None
    except (OSError, TypeError, ValueError) as e:
        return None, f"{e.__class__.__name__}: {e}"[:300]


def _fenced(text: str, tag: str) -> tuple:
    """```<tag> … ``` 블록 → (본문 목록 (닫히지 않으면 None), 줄 머리가 ```<tag> 인 줄 수) — 줄의 앞뒤 공백은 무시한다 (run-a 와 같음)."""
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


def _unique_pairs(pairs) -> dict:
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"중복 키 {k!r}")
        d[k] = v
    return d


def _one_block(text: str, tag: str, where: str) -> tuple:
    """블록이 정확히 하나 (여는 줄도 하나 · 닫힘) · JSON 객체 (중복 키 거부) → (객체 또는 None, 문제).
    c (D1 · run-a `_one_block` 648–651 과 같게): 아주 깊은 중첩의 RecursionError 도 ValueError 와 같이 거부 문제 (예외를 올리지 않는다) — 문구도
    run-a 의 C4AStop 과 글자까지 같다 (자르지 않는다 · 양쪽이 같은 거부 기록)."""
    blocks, opens = _fenced(text, tag)
    if len(blocks) != 1 or opens != 1 or blocks[0] is None:
        return None, [f"{where}: ```{tag} 블록이 정확히 하나가 아니다 (블록 {len(blocks)} · 여는 줄 {opens})"]
    try:
        doc = json.loads(blocks[0], object_pairs_hook=_unique_pairs)
    except (ValueError, RecursionError) as e:                    # RecursionError — 아주 깊은 중첩 (run-a 와 같은 거부)
        return None, [f"{where}: ```{tag} 블록이 JSON 이 아니다 — {type(e).__name__}: {e}"]
    if not isinstance(doc, dict):
        return None, [f"{where}: ```{tag} 블록이 JSON 객체가 아니다"]
    return doc, []


def _key(k) -> str:
    """JSON 객체 키 — json.dumps 의 바꿈과 같게 (run-a `_key`)."""
    if isinstance(k, str):
        return k
    if k is None or isinstance(k, (bool, int, float)):
        return json.dumps(k)
    return str(k)


def _plain(o):
    """JSON 사본의 꼴 (run-a `_plain` — 키는 str · tuple → list · 경로 → str · 그 밖은 repr)."""
    if isinstance(o, dict):
        return {_key(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if o is None or isinstance(o, (str, bool, int, float)):
        return o
    if isinstance(o, PurePath):
        return str(o)
    if hasattr(o, "tolist"):
        return _plain(o.tolist())
    if hasattr(o, "item"):
        return _plain(o.item())
    return repr(o)


def _canon(o) -> str:
    """결속 값 대조의 정본 — 형까지 같아야 같다 (4 ≠ 4.0 · True ≠ 1 · run-a `_canon`)."""
    return json.dumps(_plain(o), ensure_ascii=False, sort_keys=True)


def _short(v, n=300) -> str:
    return repr(v)[:n]


def _approval_doc_problems(doc: dict, request, request_sha256, bms) -> list:
    """§4-2 2 — 승인 블록 하나의 키 · 뜻 · 승인한 요청서 (run-a 와 같은 규칙)."""
    probs = []
    if set(doc) != set(APPROVAL_KEYS):
        probs.append(f"c4a-approval 키 집합 {sorted(doc)} ≠ {sorted(APPROVAL_KEYS)}")
    if doc.get("kind") != APPROVAL_KIND:
        probs.append(f"c4a-approval kind {doc.get('kind')!r} ≠ {APPROVAL_KIND} — 구현 전용 승인 (C4A_IMPLEMENTATION) 등은 실행 승인이 아니다")
    if doc.get("decision") != APPROVAL_DECISION:
        probs.append(f"c4a-approval decision {doc.get('decision')!r} ≠ {APPROVAL_DECISION} (거절 · 보류)")
    if doc.get("scope") != APPROVAL_SCOPE:
        probs.append(f"c4a-approval scope {doc.get('scope')!r} ≠ {APPROVAL_SCOPE!r}")
    er = doc.get("execution_request")
    if not isinstance(er, dict) or set(er) != {"path", "sha256"}:
        probs.append(f"c4a-approval execution_request 가 {{path, sha256}} 이 아니다: {_short(er)}")
    else:
        rel = er.get("path")
        if not isinstance(rel, str) or not rel or PurePosixPath(rel).is_absolute() or ".." in PurePosixPath(rel).parts:
            probs.append(f"c4a-approval execution_request.path {rel!r} 가 bms 기준 상대 경로가 아니다")
        else:
            try:
                same = (Path(bms) / rel).resolve() == Path(request).resolve()
            except (OSError, ValueError, RuntimeError) as e:
                same = False
                probs.append(f"c4a-approval execution_request.path {rel!r} 를 풀지 못했다 ({e.__class__.__name__})")
            if not same:
                probs.append(f"c4a-approval 이 다른 요청서를 가리킨다: {rel} ≠ {request}")
        if er.get("sha256") != request_sha256:
            probs.append(f"c4a-approval 의 요청서 sha256 {er.get('sha256')!r} ≠ 인자 {request_sha256}")
    ut = doc.get("user_text")
    if not (isinstance(ut, str) and ut.strip()):
        probs.append("c4a-approval user_text 가 비어 있다 (사용자 원문 인용)")
    return probs


def _binding_doc_problems(doc: dict, consumed) -> list:
    """§4-2 3 — 결속 블록 하나의 키 · 범위 · 값마다 실제 소비값 (`_canon` — 형까지 같아야 같다 · run-a 와 같은 규칙)."""
    probs = []
    if set(doc) != set(BINDING_KEYS):
        probs.append(f"c4a-binding 키 집합 {sorted(doc)} ≠ {sorted(BINDING_KEYS)}")
    if doc.get("approval_scope") != APPROVAL_SCOPE:
        probs.append(f"c4a-binding approval_scope {doc.get('approval_scope')!r} ≠ {APPROVAL_SCOPE!r}")
    have = consumed if isinstance(consumed, dict) else {}
    for k in BINDING_KEYS:
        if k == "approval_scope":
            continue
        if k not in doc:
            probs.append(f"c4a-binding {k} 없음")
        elif k not in have:
            probs.append(f"c4a-binding {k} (소비값 없음)")
        elif _canon(doc[k]) != _canon(have[k]):
            probs.append(f"c4a-binding {k} ≠ 실제 소비값 — 결속 {_short(doc[k])} · 소비 {_short(have[k])}")
    return probs


def _tree_bytes(roots) -> tuple:
    """루트들의 파일 바이트 합 (감시 `output_bytes` 와 같은 규칙 — resolve · 겹친 루트는 한 번 · 같은 파일은 한 번) → (합, 오류)."""
    real, errors = [], []
    for r in roots:
        p = Path(r)
        try:
            if p.exists():
                real.append(p.resolve())
        except OSError as e:
            errors.append(f"{p}: {e.__class__.__name__}: {e}")
    keep = [p for p in real if not any(q != p and q in p.parents for q in real)]
    total, seen = 0, set()
    for root in sorted(set(keep)):
        try:
            files = [root] if root.is_file() else list(root.rglob("*"))
        except OSError as e:
            errors.append(f"{root}: {e.__class__.__name__}: {e}")
            continue
        for f in files:
            try:
                if f.is_file() and f not in seen:
                    seen.add(f)
                    total += f.stat().st_size
            except OSError as e:
                errors.append(f"{f}: {e.__class__.__name__}: {e}")
    return total, errors


# ---------------------------------------------------------------- 자식 · 프로세스 그룹 (v6 그대로 · 주입값만)
def _proc_members(pgid, *, proc, read) -> dict:
    """/proc 에서 프로세스 그룹 pgid 의 구성원 [(pid, 상태)] · 사라진 PID 수 · 오류 (v6 — 바이트로 읽고 comm 은 해석하지 않는다 · PID 소멸만 사라짐)."""
    read = read or (lambda p: p.read_bytes())
    out = {"members": [], "vanished": 0, "errors": []}
    try:
        entries = [d for d in Path(proc).iterdir() if d.name.isdigit()]
    except Exception as e:  # noqa: BLE001 — 목록 실패는 관측 불능
        out["errors"].append({"where": "list", "error": f"{e.__class__.__name__}: {e}"})
        return out
    for d in entries:
        try:
            s = read(d / "stat")
        except (FileNotFoundError, ProcessLookupError):
            out["vanished"] += 1
            continue
        except Exception as e:  # noqa: BLE001 — 소멸이 아닌 모든 읽기 예외는 그 PID 의 오류
            out["errors"].append({"pid": d.name, "error": f"{e.__class__.__name__}: {e}"})
            continue
        try:
            b = s if isinstance(s, bytes) else s.encode("utf-8", "surrogateescape")
            rest = b[b.rindex(b")") + 2:].split()
            state, pgrp = rest[0].decode("ascii"), int(rest[2])
        except Exception as e:  # noqa: BLE001 — 파싱 · 디코딩 실패
            out["errors"].append({"pid": d.name, "error": f"파싱 실패: {e.__class__.__name__}: {e}"})
            continue
        if pgrp == pgid:
            out["members"].append((int(d.name), state))
    return out


def _group_status(pgid, *, grace, until, clock, sleep, proc, read) -> dict:
    """그룹 관측 창 (v6 V3-01) — 관측은 until (없으면 지금 + grace) 전에만 시작한다. empty · unknown · alive · unverified."""
    until = clock() + grace if until is None else until
    n, alive, zombies = 0, None, []
    while clock() < until:
        o = _proc_members(pgid, proc=proc, read=read)
        n += 1
        alive = [m for m in o["members"] if m[1] != "Z"]
        zombies = [m for m in o["members"] if m[1] == "Z"]
        if o["errors"]:
            return {"status": "unknown", "alive": alive, "zombies": zombies, "errors": o["errors"], "observations": n}
        if not alive:
            return {"status": "empty", "alive": [], "zombies": zombies, "errors": [], "observations": n}
        left = until - clock()
        if left > 0:
            sleep(min(POLL_S, left))
    if n == 0:
        return {"status": "unverified", "alive": None, "zombies": [], "errors": [], "observations": 0}
    return {"status": "alive", "alive": alive, "zombies": zombies, "errors": [], "observations": n}


def _kill_group(pgid, killpg) -> dict:
    """그룹 SIGKILL 요청 (주입한 killpg) — 결과를 버리지 않고 돌려준다."""
    try:
        killpg(pgid, signal.SIGKILL)
        return {"utc": _utc(), "result": "sent"}
    except ProcessLookupError:
        return {"utc": _utc(), "result": "no_process"}
    except PermissionError as e:
        return {"utc": _utc(), "result": "permission", "error": str(e)}
    except OSError as e:
        return {"utc": _utc(), "result": "error", "error": f"{e.__class__.__name__}: {e}"}


def _cleanup_group(p, timed_out, *, deadline, clock, sleep, killpg, kill_wait, grace, proc, read) -> dict:
    """정리 (launcher 운영 정리 정책 · v6 731–774 그대로) — 기한은 받기만 한다. timeout 이면 그룹 SIGKILL → 비차단 종료 확인 → 관측 창 → 살아 있으면
    그룹 SIGKILL → 재관측. 끝 상태 = empty · killed · alive · unverified · unknown (정리 안의 예외 — 우선)."""
    t0 = clock()
    rec = {"kill": [], "exited_after_kill": None, "rc_after_kill": None, "group_first": None, "group": None, "errors": [], "emergency": False}

    def window():
        return _group_status(p.pid, grace=grace, until=min(deadline, clock() + grace), clock=clock, sleep=sleep, proc=proc, read=read)

    try:
        if timed_out:
            rec["kill"].append(_kill_group(p.pid, killpg))
            until = min(deadline, t0 + kill_wait)
            while p.poll() is None and clock() < until:
                left = until - clock()
                if left > 0:
                    sleep(min(POLL_S, left))
            rec["exited_after_kill"] = p.poll() is not None
            if rec["exited_after_kill"]:
                rec["rc_after_kill"] = p.returncode
        g = window()
        if g["status"] == "alive":
            rec["group_first"] = g
            rec["kill"].append(_kill_group(p.pid, killpg))
            g2 = window()
            g = dict(g2, status="killed") if g2["status"] == "empty" else g2
        rec["group"] = g
    except Exception as e:  # noqa: BLE001 — 정리 안의 예외 — 같은 기한으로 비상 동작만 (새 기한 없음)
        rec["errors"].append(f"{e.__class__.__name__}: {e}")
        rec["emergency"] = True
        try:
            if p.poll() is None:
                rec["kill"].append(_kill_group(p.pid, killpg))
            rec["group"] = _group_status(p.pid, grace=grace, until=deadline, clock=clock, sleep=sleep, proc=proc, read=read)
        except Exception as e2:  # noqa: BLE001
            rec["errors"].append(f"비상 동작 {e2.__class__.__name__}: {e2}")
    status = "unknown" if rec["errors"] else (rec["group"] or {}).get("status", "unknown")
    rec["group"] = dict(rec["group"] or {}, status=status)
    rec.update(status=status, deadline_hit=clock() >= deadline, cleanup_s=round(clock() - t0, 3))
    return rec


def _run_child(argv, *, cwd, env, stdout, stderr, timeout, popen, killpg, kill_wait, grace, cleanup_s, proc, read, clock, sleep) -> dict:
    """새 세션에서 자식 하나 (주입한 popen) → 대기 (timeout = 자식 대기 기한까지 남은 시간) → 정리 (공통 절대 기한 한 번 · v6 그대로)."""
    rec = {"started": False, "rc": None, "timed_out": None, "errors": [], "timeout_s": round(timeout, 3)}
    t = clock()
    try:
        p = popen(argv, cwd=str(cwd), env=env, stdout=stdout, stderr=stderr, start_new_session=True)
    except Exception as e:  # noqa: BLE001 — 시작 실패는 기록하고 돌아간다
        rec["start_error"] = f"{e.__class__.__name__}: {e}"
        return rec
    rec.update(started=True, pgid=p.pid, start_utc=_utc())
    try:
        rec["rc"], rec["timed_out"] = p.wait(timeout=timeout), False
    except subprocess.TimeoutExpired:
        rec["timed_out"] = True
    except Exception as e:  # noqa: BLE001 — 대기 자체의 예외도 기록하고 정리로 간다 (timed_out 이 None 이라 판정은 false)
        rec["errors"].append(f"wait {e.__class__.__name__}: {e}")
    t_c0 = clock()
    rec["wait_s"] = round(t_c0 - t, 3)
    c = _cleanup_group(p, rec["timed_out"] is True, deadline=t_c0 + cleanup_s, clock=clock, sleep=sleep, killpg=killpg, kill_wait=kill_wait,
                       grace=grace, proc=proc, read=read)
    if rec["timed_out"] and c["exited_after_kill"]:
        rec["rc"] = c["rc_after_kill"]
    rec.update(kill=c["kill"], exited_after_kill=c["exited_after_kill"], group=c["group"], group_first=c["group_first"],
               deadline_hit=c["deadline_hit"], emergency=c["emergency"], cleanup_deadline_s=cleanup_s)
    rec["errors"] += c["errors"]
    rec["cleanup_s"] = round(clock() - t_c0, 3)
    return rec


# ---------------------------------------------------------------- 고정 argv (T14)
def build_argv(evidence, section, prefix, *, sources, sources_sha256, execution_request, execution_request_sha256, py=PY, bms=BMS, venv=VENV,
               seal=SEAL, seal_manifest_sha256=SEAL_MANIFEST_SHA256, data=DATA, arrays=ARRAYS, work=WORK) -> list:
    """자식 argv (고정 — 같은 인자 → 같은 argv): `[py, "-I", "-B", "-X", "pycache_prefix=<prefix>", <bms/RUN_SCRIPT>, "run-a", "--venv", …,
    "--seal", …, "--seal-manifest-sha256", …, "--arrays", …, "--xlsx", <data/LFP_Data.xlsx>, "--util", <data/util_LFP.py>, "--sources", …,
    "--sources-sha256", …, "--execution-request", <execution_request>, "--execution-request-sha256", …, "--approval-section", <section>,
    "--work", …, "--evidence", <evidence>, "--out", <evidence/run>]`. 승인 인자는 실행 요청서 (§4-2) 이고 `IMPL_REQUEST` 는 argv 어디에도 없다.
    바뀌는 것은 증거 폴더 · 승인 절 · pycache 폴더 · 목록 · 요청서 인자뿐이다. 원소는 모두 str."""
    ev = Path(evidence)
    return _interp(py, prefix) + [
        str(Path(bms) / RUN_SCRIPT), "run-a", "--venv", str(venv), "--seal", str(seal), "--seal-manifest-sha256", str(seal_manifest_sha256),
        "--arrays", str(arrays), "--xlsx", str(Path(data) / "LFP_Data.xlsx"), "--util", str(Path(data) / "util_LFP.py"),
        "--sources", str(sources), "--sources-sha256", str(sources_sha256), "--execution-request", str(execution_request),
        "--execution-request-sha256", str(execution_request_sha256), "--approval-section", str(section), "--work", str(work),
        "--evidence", str(ev), "--out", str(ev / "run")]


# ---------------------------------------------------------------- 대조 부품 (T05 · T14)
def measure_inputs(*, data, p0_result, seal, arrays, e3a_run) -> dict:
    """§4-3 입력의 시작 바이트 → {이름: {"sha256", "bytes"}} (일반 파일만 · 결속 블록 `inputs` 와 같은 꼴). 대상: 자료 둘 (`data/LFP_Data.xlsx` ·
    `data/util_LFP.py`) · P0 (`p0_result`) · C6 봉인 `seal/MANIFEST.json` · 배열 `arrays/MANIFEST.json` · E3a 완료 근거 (`e3a_run` 폴더의 파일
    전부 — 정확한 파일 집합). 읽지 못한 입력은 행에 사유를 남긴다 (대신 채우지 않는다 — sha256 · bytes 는 None · "why").
    이름 규칙 (c 고정 · run-a 의 `_input_files` 와 같다): `LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · `C6_MANIFEST.json` ·
    `ARRAYS_MANIFEST.json` · `E3A_<e3a_run 의 항목 이름>` (그 폴더의 iterdir — 정렬 · 일반 파일이 아니면 사유) · 폴더를 읽지 못하거나 항목이 0 이면
    `E3A_` 한 행에 사유."""
    out = {}

    def take(name, path):
        b, why = _read_regular(path)
        out[name] = {"sha256": _sha256(b), "bytes": len(b)} if b is not None else {"sha256": None, "bytes": None, "why": why}

    for n in INPUT_DATA:
        take(n, Path(data) / n)
    take(INPUT_P0, Path(p0_result))
    take(INPUT_C6, Path(seal) / "MANIFEST.json")
    take(INPUT_ARRAYS, Path(arrays) / "MANIFEST.json")
    root = Path(e3a_run)
    try:
        names = sorted(p.name for p in root.iterdir())
    except OSError as e:
        out[INPUT_E3A] = {"sha256": None, "bytes": None, "why": f"E3a 완료 근거 폴더를 읽지 못했다 ({e.__class__.__name__}: {e})"}
        return out
    if not names:
        out[INPUT_E3A] = {"sha256": None, "bytes": None, "why": "E3a 완료 근거 폴더가 비어 있다"}
    for n in names:
        take(INPUT_E3A + n, root / n)
    return out


def frame_problems(path, sha256, *, relpaths=FRAME_RELPATHS, bms=BMS) -> tuple:
    """SOURCES_A_FRAME 대조 (§4-1 — run-a 의 `load_sources_a` 와 같은 순서) → (행 {경로: {"path", "expected", "sha256", "bytes", "ok"}}, 문제
    목록). 목록 바이트 sha256 = 인자 → JSON · `schema` = `FRAME_SCHEMA` · `files` → 경로 집합 = 정확히 `relpaths` → 항목 형식 → `bms/<경로>` 의 실제
    바이트 (일반 파일 · resolve 일치) = 항목. 문제가 없으면 []. 소스와 목록을 함께 바꾸면 목록 sha 인자에서 거부된다."""
    entries, probs = _load_list(path, sha256, relpaths=relpaths, schema=FRAME_SCHEMA, label="SOURCES_A_FRAME")
    if entries is None:
        return {}, probs
    return _check_files(bms, entries, label="SOURCES_A_FRAME")


def section_text(ledger_bytes, section):
    """원장 바이트에서 §N 원문 — 제목 줄 (`## §N ` 로 시작하는 줄 · 정확히 하나) 부터 다음 `## §` 로 시작하는 줄 전까지 (없으면 끝까지) 의 바이트.
    제목 줄이 없거나 둘 이상이면 None. (run-a · 판정기 v3 도 같은 규칙으로 자른다 — §4-2 4.) 줄 = `\\n` 로 끝나는 바이트."""
    if not isinstance(ledger_bytes, (bytes, bytearray)) or not isinstance(section, str) or not section:
        return None
    head, nxt = f"## {section} ".encode("utf-8"), "## §".encode("utf-8")
    lines = _lines(bytes(ledger_bytes))
    at = [i for i, ln in enumerate(lines) if ln.startswith(head)]
    if len(at) != 1:
        return None
    i = at[0]
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(nxt)), len(lines))
    return b"".join(lines[i:j])


def approval_problems(*, ledger, section, request, request_sha256, consumed, bms=BMS) -> tuple:
    """실행 승인 결속 (§4-2 · launcher 쪽 — run-a 의 `check_approval_a` 와 같은 규칙) → (기록 {"ledger_sha256", "section_sha256",
    "request_sha256", "approval", "binding"}, 문제 목록). 요청서 바이트 sha = 인자 · §N 원문의 `c4a-approval` 블록 정확히 하나 (키 = `APPROVAL_KEYS` ·
    kind = `APPROVAL_KIND` · decision = `APPROVAL_DECISION` · scope = `APPROVAL_SCOPE` · execution_request {"path" (bms 기준) = request ·
    "sha256" = 인자} · user_text 있음) · 요청서의 `c4a-binding` 블록 정확히 하나 (키 = `BINDING_KEYS` · approval_scope = `APPROVAL_SCOPE` · 나머지
    값마다 = consumed). 문제가 없으면 [].
    c 의 세부 (run-a 의 `check_approval_a` 와 같은 규칙 · 그쪽은 첫 문제에서 C4AStop · 여기는 끝까지 보고 목록): 절 인자 §NN · §NNN · 요청서 sha 인자
    소문자 16 진 64 · consumed 는 dict · 원장 · 요청서는 바이트 그대로 읽고 §N 원문 · 요청서는 UTF-8 · 블록 = 앞뒤 공백을 뺀 줄이 ```` ```<tag> ```` 인 줄부터
    ```` ``` ```` 줄 전까지 (여는 줄 하나 · 닫힘 · JSON 객체 · 중복 키 거부) · path 는 `..` 없는 상대 경로이고 `bms/path` 와 request 가 resolve 로 같은
    파일 · user_text 는 공백만이 아닌 문자열 · 결속 값은 `_canon` (형까지) 으로 비교."""
    rec = {"ledger_sha256": None, "section_sha256": None, "request_sha256": None, "approval": None, "binding": None}
    probs = []
    if not isinstance(section, str) or not SECTION.match(section):
        probs.append(f"승인 절 인자 {section!r} 가 §NN · §NNN 꼴이 아니다")
    if not _is_sha256(request_sha256):
        probs.append(f"실행 요청서 sha256 인자가 소문자 16 진 64 자가 아니다: {request_sha256!r}")
    if not isinstance(consumed, dict):
        probs.append("소비값 (consumed) 이 dict 가 아니다")
    rb, why = _read_plain(request)
    if rb is None:
        probs.append(f"실행 요청서 {request} 를 읽지 못한다: {why}")
    else:
        rec["request_sha256"] = _sha256(rb)
        if rec["request_sha256"] != request_sha256:
            probs.append(f"실행 요청서 바이트 sha256 {rec['request_sha256']} ≠ 인자 {request_sha256} (요청서 sha · 본문 불일치)")
    lb, why = _read_plain(ledger)
    if lb is None:
        probs.append(f"원장 {ledger} 를 읽지 못한다: {why}")
    else:
        rec["ledger_sha256"] = _sha256(lb)
        sec = section_text(lb, section)
        if sec is None:
            probs.append(f"원장에 '## {section} ' 제목 줄이 정확히 하나가 아니다 — 실행 승인 없음")
        else:
            rec["section_sha256"] = _sha256(sec)
            try:
                stext = sec.decode("utf-8")
            except UnicodeDecodeError as e:
                stext = None
                probs.append(f"원장 {section} 원문이 UTF-8 이 아니다: {e}")
            if stext is not None:
                doc, p = _one_block(stext, "c4a-approval", f"원장 {section}")
                probs += p
                rec["approval"] = doc
                if doc is not None:
                    probs += _approval_doc_problems(doc, request, request_sha256, bms)
    if rb is not None:
        try:
            rtext = rb.decode("utf-8")
        except UnicodeDecodeError as e:
            rtext = None
            probs.append(f"실행 요청서가 UTF-8 이 아니다: {e}")
        if rtext is not None:
            doc, p = _one_block(rtext, "c4a-binding", "실행 요청서")
            probs += p
            rec["binding"] = doc
            if doc is not None:
                probs += _binding_doc_problems(doc, consumed)
    return rec, probs


def precheck(evidence, argv, prefix, *, env, execution_request, execution_request_sha256, section, sources, sources_sha256, frame_sources,
             frame_sources_sha256, repo, py, seal, seal_manifest_sha256, lock_sha256, work, data, data_files, p0_result, arrays, e3a_run, ledger,
             extra, limits, child_wait_s, run) -> dict:
    """자식 시작 전 대조 (하나라도 문제면 ok false — 자식을 띄우지 않는다): SOURCES_A 목록 (`SOURCES_A_SCHEMA` · `SOURCES_A_RELPATHS` ·
    bms 의 실제 바이트) · SOURCES_A_FRAME (`frame_problems`) · 목록 밖 실행 파일 (`extra` · REPO 기준) · 봉인 lock 결속 (MANIFEST → lock →
    머리줄의 env_profile sha) · 개별 모듈 가림 (`LEAVES`) · 해석기 · 플래그 · 실행 스크립트 (argv) · 탐침 (`run` 으로 · 플래그 · sys.path 가림 ·
    적재 선택 — v6 와 같은 판정) · 자료 둘 (`data_files`) · 입력 (`measure_inputs`) · 실행 승인 결속 (`approval_problems` — consumed = 실제 인자 ·
    `limits` · `TIMES_S` (child_wait = child_wait_s) · `N_WORKERS` · `TICK_S` · `DISK_EVERY_S` · paths {"work", "data", "evidence"}).
    c 에서 더한 것: 실행 요청서가 이 구현 요청서가 아님 · limits 의 disk_new (확인 ④ 의 상한) 가 양의 정수 (승인 절 형식은 `approval_problems`).
    반환 {"ok", "problems", …기록}."""
    bms, probs = Path(repo) / "bms-balancing", []
    entries, p = _load_list(sources, sources_sha256, relpaths=SOURCES_A_RELPATHS, schema=SOURCES_A_SCHEMA, label="SOURCES_A")
    probs += p
    modules, p = _check_files(bms, entries, label="SOURCES_A") if entries else ({}, [])
    probs += p
    frame_rows, p = frame_problems(frame_sources, frame_sources_sha256, relpaths=FRAME_RELPATHS, bms=bms)
    probs += p
    extra_rows, p = _check_files(repo, extra, label="목록 밖 실행 파일")
    probs += p
    seal_rec, p = _seal_lock_problems(seal, seal_manifest_sha256, lock_sha256, (extra.get(ENV_PROFILE) or {}).get("sha256"))
    probs += p
    probs += _leaf_shadow_problems(bms)
    if list(argv[:5]) != _interp(py, prefix):
        probs.append(f"해석기 · 플래그가 고정값과 다르다: {list(argv[:5])}")
    script = argv[5] if len(argv) > 5 else None
    if script != str(bms / RUN_SCRIPT) or script != (modules.get(RUN_SCRIPT) or {}).get("path") or list(argv[6:7]) != ["run-a"]:
        probs.append(f"실행 스크립트 {script} · 명령 {list(argv[6:7])} ≠ 대조한 run-a 모듈 경로 · run-a")
    doc, why = _probe(py, prefix, env=env, cwd=bms, bms=bms, run=run)
    if doc is None:
        probs.append(why)
    else:
        probs += _flag_problems(doc, prefix, py) + _shadow_problems(doc.get("path"), bms) + _spec_problems(doc.get("specs"), bms)
    data_rows, p = _check_files(data, data_files, label="자료")
    probs += p
    inputs = measure_inputs(data=data, p0_result=p0_result, seal=seal, arrays=arrays, e3a_run=e3a_run)
    probs += [f"입력 {n}: {r.get('why')}" for n, r in inputs.items() if r.get("why")]
    consumed = {"sources_a": {"path": str(sources), "sha256": sources_sha256},
                "sources_a_frame": {"path": str(frame_sources), "sha256": frame_sources_sha256},
                "inputs": inputs, "limits_a": dict(limits), "times_s": dict(TIMES_S, child_wait=child_wait_s), "n_workers": N_WORKERS,
                "tick_s": TICK_S, "disk_every_s": DISK_EVERY_S,
                "paths": {"work": str(work), "data": str(data), "evidence": str(evidence)}}
    approval, aprobs = approval_problems(ledger=ledger, section=section, request=execution_request, request_sha256=execution_request_sha256,
                                         consumed=consumed, bms=bms)
    probs += aprobs
    try:
        given = Path(execution_request).resolve()
        for rel in (IMPL_REQUEST, IMPL_REQUEST_OPTS):
            if given == (bms / rel).resolve():
                probs.append(f"실행 요청서 자리에 구현 요청서 {rel} — implementation_basis 는 실행 승인이 아니다")
    except (OSError, ValueError, RuntimeError) as e:
        probs.append(f"실행 요청서 경로 {execution_request} 를 풀지 못했다 ({e.__class__.__name__})")
    if not _is_int(limits.get("disk_new")) or limits["disk_new"] <= 0:
        probs.append(f"limits 의 disk_new (확인 ④ 의 상한) 가 양의 정수가 아니다: {limits.get('disk_new')!r}")
    return {"ok": not probs, "problems": probs, "utc": _utc(), "step": STEP,
            "sources": {"path": str(sources), "sha256_arg": sources_sha256, "entries": entries}, "modules": modules,
            "frame": {"path": str(frame_sources), "sha256_arg": frame_sources_sha256, "rows": frame_rows},
            "extra_executed": extra_rows, "seal_lock": seal_rec, "probe": doc, "data": data_rows, "inputs": inputs, "consumed": consumed,
            "approval": approval, "approval_problems": aprobs, "git": shutil.which("git", path=env.get("PATH"))}


def check4(roots, limit_bytes) -> dict:
    """확인 ④ (§3 I3 · I5) — 자식 종료 뒤 같은 루트 (증거 폴더 — run-a 출력 · stdout / stderr 파일 포함 · 겹친 루트는 한 번) 의 파일 바이트 합 →
    {"ok": 합 ≤ limit_bytes, "bytes", "limit", "roots"}. 쓰기 상한이 아니다 (측정만). c: 재지 못한 파일 · 폴더가 있으면 "errors" 에 남기고 ok false."""
    total, errors = _tree_bytes(roots)
    within = isinstance(limit_bytes, (int, float)) and not isinstance(limit_bytes, bool) and total <= limit_bytes
    return {"ok": within and not errors, "bytes": total, "limit": limit_bytes, "roots": [str(r) for r in roots], "errors": errors}


def postcheck(evidence, pre, prefix, child, *, env, repo, data, data_files, extra, records, sources, sources_sha256, frame_sources,
              frame_sources_sha256) -> dict:
    """자식이 끝난 뒤 대조 (v6 의 사후 대조 — 목록 둘 · 실행 파일 · 자료 다시 · pycache 폴더 파일 0 · 정리 끝 상태 empty · 기한 안 · 미종료 0 ·
    자식 단계 오류 0 · Git 기록 성공 · 단계 중 HEAD 불변) → {"ok", "problems", …}. run-a 의 기록 이름 (`run/`) 은 적기만 한다 (판정은 판정기 v3).
    c (fix batch L-A · v6 619): run-a 의 `run/IDENTITY.json` 시작 · 끝 표의 모듈 행 (path · sha256 · bytes) = 사전 대조한 SOURCES_A 모듈
    (`_identity_link` — 파일 없음 · 읽지 못함 · 다름 = 문제 · 단계 판정 false · 인계 0)."""
    entries = ((pre or {}).get("sources") or {}).get("entries")
    if not entries:
        return {"ok": False, "problems": ["사전 대조의 SOURCES_A 항목이 없다"], "utc": _utc()}
    child = child or {}
    bms = Path(repo) / "bms-balancing"
    again, probs = _load_list(sources, sources_sha256, relpaths=SOURCES_A_RELPATHS, schema=SOURCES_A_SCHEMA, label="SOURCES_A")
    if again is not None and again != entries:
        probs.append("SOURCES_A 목록 항목이 사전 대조 때와 다르다")
    modules, p = _check_files(bms, entries, label="SOURCES_A")
    probs += p
    frame_rows, p = frame_problems(frame_sources, frame_sources_sha256, relpaths=FRAME_RELPATHS, bms=bms)
    probs += p
    extra_rows, p = _check_files(repo, extra, label="목록 밖 실행 파일")
    probs += p
    data_rows, p = _check_files(data, data_files, label="자료")
    probs += p
    link = _identity_link(Path(evidence) / "run" / "IDENTITY.json", (pre or {}).get("modules") or {})   # v6 619 — 실제 적재 경로 ↔ 대조 경로
    probs += link
    left = sorted(str(x) for x in Path(prefix).rglob("*")) if Path(prefix).is_dir() else ["(pycache 폴더가 없다)"]
    if left:
        probs.append(f"pycache 폴더에 남은 것 {left[:5]}")
    group = child.get("group") or {}
    if group.get("status") != "empty":
        probs.append(f"자식 프로세스 그룹 상태 {group.get('status')!r} — 비어 있음이 확인되지 않았다")
    if child.get("deadline_hit") is not False:
        probs.append(f"정리 공통 기한 도달 표시 {child.get('deadline_hit')!r} — 기한 안에 끝난 정리가 아니다")
    if child.get("timed_out") and not child.get("exited_after_kill"):
        probs.append("자식 대기 기한 뒤 자식이 제한 시간 안에 끝나지 않았다 (미종료)")
    if child.get("errors"):
        probs.append(f"자식 단계 오류 {child['errors']}")
    probs += _record_problems(records or {})
    rd = Path(evidence) / "run"
    run_files = sorted(str(x.relative_to(rd)) for x in rd.rglob("*") if x.is_file() or x.is_symlink()) \
        if rd.is_dir() and not rd.is_symlink() else None
    return {"ok": not probs, "problems": probs, "utc": _utc(), "modules": modules, "frame": frame_rows, "extra_executed": extra_rows,
            "data": data_rows, "identity_link": link, "run_files": run_files}


def stage_verdict(*, precheck_ok, child_ok, rc, timed_out, postcheck_ok, check4_ok) -> dict:
    """단계 판정 = 여섯 항의 AND (v6 의 다섯 + 확인 ④) → {"rule", "terms", "complete"}."""
    terms = {"precheck_ok": precheck_ok is True, "child_ok": child_ok is True, "rc_0": _is_int(rc) and rc == 0,
             "timeout_false": timed_out is False, "postcheck_ok": postcheck_ok is True, "check4_ok": check4_ok is True}
    return {"rule": "precheck_ok AND child_ok AND rc_0 AND timeout_false AND postcheck_ok AND check4_ok", "terms": terms,
            "complete": all(terms.values())}


# ---------------------------------------------------------------- 단계 하나 (T14)
def launch_a(evidence, section, *, execution_request, execution_request_sha256, sources, sources_sha256, frame_sources, frame_sources_sha256,
             repo=REPO, py=PY, venv=VENV, seal=SEAL, seal_manifest_sha256=SEAL_MANIFEST_SHA256, lock_sha256=C6_LOCK_SHA256, work=WORK,
             data=DATA, data_files=DATA_FILES, p0_result=P0_RESULT, arrays=ARRAYS, e3a_run=E3A_RUN, ledger=LEDGER, extra=EXTRA_EXECUTED,
             limits=LIMITS_A, child_wait_s=CHILD_WAIT_S, env_base=None, popen=subprocess.Popen, run=subprocess.run, killpg=os.killpg,
             kill_wait=KILL_WAIT_S, grace=GROUP_GRACE_S, cleanup_s=CLEANUP_S, proc=PROC, read=None, clock=time.monotonic,
             sleep=time.sleep) -> int:
    """준비 → 사전 대조 → (통과할 때만) 시작 기록 → (성공할 때만) 자식 하나 (`popen` · 새 세션 · stdout / stderr = 증거 폴더 파일 · 대기 기한
    `child_wait_s` · 넘으면 그룹 SIGKILL — v6 정리 정책) → 끝 기록 → 사후 대조 → 확인 ④ (`check4([evidence], limits["disk_new"])`) → 단계 판정 →
    meta. Git 기록 · 탐침은 `run` 으로만 · 정리는 `killpg` · `proc` · `read` 로만.
    기록 이름 = `evidence/<STEP_NAME>.{precheck.json, meta.json, stdout.log, stderr.log, porcelain_start.txt, porcelain_end.txt}` · pycache 폴더
    = `work/pycache/<STEP_NAME>` (새 빈 폴더). 의도된 거부 (기록 파일 · pycache 폴더가 이미 있음 — lstat · 끊긴 링크 포함) 는 어떤 파일 · 폴더도
    만들기 전 SystemExit.
    meta 키 (적어도): "step" · "name" · "request" (= str(execution_request)) · "approval_section" · "argv" · "launched" (자식 시작 성공 뒤에만 참) ·
    "precheck_ok" · "precheck_problems" · "child" · "postcheck" · "check4" (`check4` 의 반환) · "stage" (`stage_verdict`) · "handoff_allowed"
    (= stage complete AND check4 ok — 아니면 인계 거부) · "errors" · "first_error".
    반환 0 = 단계 판정 complete · 1 = 아님 · 4 = meta 를 쓰지 못함.
    c: 자식 대기 기한 = launcher_a 시작 (첫 `clock()`) + child_wait_s — 자식에게 주는 timeout 은 그때까지 남은 시간이다. 확인 ④ 는 자식이 시작된
    때만 잰다 (아니면 meta 의 "check4" = None · 판정 false)."""
    t_l0 = clock()
    ev, name, bms = Path(evidence), STEP_NAME, Path(repo) / "bms-balancing"
    files = {k: ev / f"{name}.{k}" for k in RECORD_FILES}
    prefix = Path(work) / "pycache" / name
    meta = {"step": STEP, "name": name, "cwd": str(bms), "request": str(execution_request), "approval_section": section,
            "child_wait_s": child_wait_s, "kill_wait_s": kill_wait, "group_grace_s": grace, "cleanup_deadline_s": cleanup_s,
            "pycache_prefix": str(prefix), "start_utc": _utc()}
    errors, records, phase = [], {}, "prepare"
    pre = child = post = detail = c4 = None
    ok = False
    try:
        taken = [str(p) for p in files.values() if _entry_exists(p)]
        if taken:
            raise SystemExit(f"이미 있다 — 덮어쓰지 않는다: {taken}")
        if _entry_exists(prefix):
            raise SystemExit(f"pycache 폴더 {prefix} 가 이미 있다 — 새 빈 폴더만")
        prefix.mkdir(parents=True)
        for k in ("mpl", "tmp"):
            (Path(work) / k).mkdir(parents=True, exist_ok=True)
        env, removed = _child_env(dict(os.environ if env_base is None else env_base), work)
        meta.update(env_removed_names=removed, env_set={k: env[k] for k in ENV_SET_KEYS})
        argv = build_argv(ev, section, prefix, sources=sources, sources_sha256=sources_sha256, execution_request=execution_request,
                          execution_request_sha256=execution_request_sha256, py=py, bms=bms, venv=venv, seal=seal,
                          seal_manifest_sha256=seal_manifest_sha256, data=data, arrays=arrays, work=work)
        meta["argv"] = argv
        me = Path(__file__).resolve()
        meta["launcher"] = {"path": str(me), "sha256": _sha256(me.read_bytes())}
        meta["disk_free_start_bytes"] = shutil.disk_usage(bms).free
        phase = "precheck"
        try:
            pre = precheck(ev, argv, prefix, env=env, execution_request=execution_request, execution_request_sha256=execution_request_sha256,
                           section=section, sources=sources, sources_sha256=sources_sha256, frame_sources=frame_sources,
                           frame_sources_sha256=frame_sources_sha256, repo=repo, py=py, seal=seal, seal_manifest_sha256=seal_manifest_sha256,
                           lock_sha256=lock_sha256, work=work, data=data, data_files=data_files, p0_result=p0_result, arrays=arrays,
                           e3a_run=e3a_run, ledger=ledger, extra=extra, limits=limits, child_wait_s=child_wait_s, run=run)
        except Exception as e:  # noqa: BLE001
            errors.append({"phase": "precheck", "type": e.__class__.__name__, "message": str(e)[:500]})
            pre = {"ok": False, "problems": [f"사전 대조 예외 {e.__class__.__name__}: {e}"]}
        phase = "record"
        _write_new(files["precheck.json"], _dump(pre))
        if pre.get("ok") is True and not errors:
            records["head_start"] = _git_out(run, repo, "rev-parse", "HEAD", env=env)
            records["porcelain_start"] = _git_out(run, repo, "status", "--porcelain=v1", "--untracked-files=all", env=env)
            _write_new(files["porcelain_start.txt"], records["porcelain_start"]["out"])
            start_bad = _record_problems(records, heads=("head_start",), porcelains=("porcelain_start",))
            if start_bad:  # S4 — 시작 기록이 실패하면 자식을 띄우지 않는다
                errors.append({"phase": "record", "type": "GitRecordFailed", "message": "; ".join(start_bad)[:500]})
            else:
                phase = "start"
                timeout = max(0.0, t_l0 + child_wait_s - clock())     # 자식 대기 기한 = launcher_a 시작 + child_wait_s (§8)
                with open(files["stdout.log"], "xb") as fo, open(files["stderr.log"], "xb") as fe:
                    child = _run_child(argv, cwd=bms, env=env, stdout=fo, stderr=fe, timeout=timeout, popen=popen, killpg=killpg,
                                       kill_wait=kill_wait, grace=grace, cleanup_s=cleanup_s, proc=proc, read=read, clock=clock, sleep=sleep)
                if not child.get("started"):
                    errors.append({"phase": "start", "type": "StartError", "message": str(child.get("start_error"))[:500]})
                errors += [{"phase": "wait", "type": "ChildError", "message": str(msg)[:500]} for msg in child.get("errors") or []]
                phase = "record"
                records["porcelain_end"] = _git_out(run, repo, "status", "--porcelain=v1", "--untracked-files=all", env=env)
                _write_new(files["porcelain_end.txt"], records["porcelain_end"]["out"])
                records["head_end"] = _git_out(run, repo, "rev-parse", "HEAD", env=env)
                if child.get("started"):
                    ok, detail = _child_result(files["stdout.log"].read_text(encoding="utf-8", errors="replace"))
                phase = "postcheck"
                post = postcheck(ev, pre, prefix, child, env=env, repo=repo, data=data, data_files=data_files, extra=extra, records=records,
                                 sources=sources, sources_sha256=sources_sha256, frame_sources=frame_sources,
                                 frame_sources_sha256=frame_sources_sha256)
    except Exception as e:  # noqa: BLE001 — 어느 단계의 예외든 기록하고 판정을 false 로 둔다 (SystemExit 는 잡지 않는다)
        errors.append({"phase": phase, "type": e.__class__.__name__, "message": str(e)[:500]})
    launched = bool(child and child.get("started"))
    if launched:  # 확인 ④ — 자식 종료 · stdout / stderr 파일을 닫은 뒤 · meta 전에 같은 루트를 다시 잰다
        try:
            c4 = check4([ev], limits["disk_new"])
        except Exception as e:  # noqa: BLE001 — 재지 못하면 오류로 남기고 판정 false
            errors.append({"phase": "check4", "type": e.__class__.__name__, "message": str(e)[:500]})
    try:
        meta["disk_free_end_bytes"] = shutil.disk_usage(bms).free
    except Exception as e:  # noqa: BLE001 — 끝 관측의 실패도 오류로 남기고 meta 는 계속 쓴다
        errors.append({"phase": "end", "type": e.__class__.__name__, "message": str(e)[:500]})
    check4_ok = bool(c4 and c4.get("ok") is True)
    stage = stage_verdict(precheck_ok=bool(pre and pre.get("ok") is True), child_ok=ok, rc=(child or {}).get("rc"),
                          timed_out=(child or {}).get("timed_out"), postcheck_ok=bool(post and post.get("ok") is True) and not errors,
                          check4_ok=check4_ok)
    handoff_allowed = stage["complete"] is True and check4_ok
    meta.update(launched=launched, child=child, child_result=detail, postcheck=post, check4=c4, stage=stage, handoff_allowed=handoff_allowed,
                errors=errors, first_error=errors[0] if errors else None, precheck_ok=bool(pre and pre.get("ok") is True),
                precheck_problems=(pre or {}).get("problems"),
                records={k: {kk: vv for kk, vv in v.items() if kk != "out"} | ({"out": v.get("out", "").strip()} if k.startswith("head") else {})
                         for k, v in records.items()},
                end_utc=_utc(), child_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    try:
        _write_new(files["meta.json"], _dump(meta))
    except Exception as e:  # noqa: BLE001 — 기록 자체가 불가능하면 외부 stderr · rc 4 로 한계를 분리한다
        sys.stderr.write(json.dumps({"step": STEP, "meta_write_failed": f"{e.__class__.__name__}: {e}", "launched": launched,
                                     "first_error": errors[0] if errors else None, "complete": False}, ensure_ascii=False, default=str) + "\n")
        return 4
    print(json.dumps({"step": STEP, "launched": launched, "complete": stage["complete"], "rc": (child or {}).get("rc"),
                      "timed_out": (child or {}).get("timed_out"), "errors": len(errors), "handoff_allowed": handoff_allowed},
                     ensure_ascii=False))
    return 0 if stage["complete"] else 1


def main(argv=None) -> int:
    """CLI — 모듈 docstring 의 명령 줄. 의도된 거부 (절 형식 · sha 형식 · 상대 경로 · 증거 폴더 규칙 밖) 는 아무것도 만들기 전 SystemExit."""
    ap = argparse.ArgumentParser(prog="reil_c4a_launch", description=(__doc__ or "").splitlines()[0])
    ap.add_argument("step", choices=[STEP])
    ap.add_argument("--evidence", required=True, type=Path)
    ap.add_argument("--approval-section", required=True)
    ap.add_argument("--execution-request", required=True, type=Path)
    ap.add_argument("--execution-request-sha256", required=True)
    ap.add_argument("--sources", required=True, type=Path)
    ap.add_argument("--sources-sha256", required=True)
    ap.add_argument("--frame-sources", required=True, type=Path)
    ap.add_argument("--frame-sources-sha256", required=True)
    a = ap.parse_args(argv)
    if not SECTION.match(a.approval_section):
        raise SystemExit(f"승인 절은 §NN 형식이어야 한다: {a.approval_section!r}")
    for k in ("execution_request_sha256", "sources_sha256", "frame_sources_sha256"):
        if not _is_sha256(getattr(a, k)):
            raise SystemExit(f"--{k.replace('_', '-')} 는 소문자 16 진 64 자여야 한다")
    for k in ("execution_request", "sources", "frame_sources"):
        if not getattr(a, k).is_absolute():
            raise SystemExit(f"--{k.replace('_', '-')} 는 절대 경로여야 한다: {getattr(a, k)}")
    ev = a.evidence
    if ev.parent != BMS / "evidence" or not EVIDENCE_NAME.match(ev.name) or ev.is_symlink() or not ev.is_dir():
        raise SystemExit(f"증거 폴더는 {BMS / 'evidence'}/reil_c4a_YYYYMMDD (미리 만든 폴더 · 링크 아님) 여야 한다: {ev}")
    return launch_a(ev, a.approval_section, execution_request=a.execution_request, execution_request_sha256=a.execution_request_sha256,
                    sources=a.sources, sources_sha256=a.sources_sha256, frame_sources=a.frame_sources,
                    frame_sources_sha256=a.frame_sources_sha256)


if __name__ == "__main__":
    sys.exit(main())
