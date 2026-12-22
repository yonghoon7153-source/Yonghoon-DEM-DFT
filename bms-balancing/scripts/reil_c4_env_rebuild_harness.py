"""REIL C4-ENV 재구축 (요청 ID `REIL-C4ENV-REBUILD` · 2a) — 바깥 하네스. 실행기 (`reil_c4_env_rebuild_run.py`) 를 정확한 argv · cwd 로 **한 번** 부르고,
상한에서 실제 단계까지 **자손 전부**를 끝내고 확인한 뒤, 바깥 반환 (stdout · stderr 원문 · rc · 시각 · 정리 기록) 을 저장소 **밖**에 남긴다.
v3 하네스 (`reil_c4_env_reseal_harness.py` · 11 월 실행 증거와 짝 · 고치지 않음) 를 바탕으로 한 새 세대다 (요청서 §3-5 · D2).

  /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4_env_rebuild_harness.py precheck   → SP₀/c4env18r_outer/precheck/
  /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4_env_rebuild_harness.py run        → SP₀/c4env18r_outer/run/

- 경로 (D1 (A) · 요청서 §3-2 · §4-3 16): `SP₀` 는 11 월과 같은 경로 문자열을 **다시 만든** 것이다 (이전 컨테이너의 파일이 아니다). 이 하네스의 precheck 가
  절차 전체의 첫 쓰기이므로 경로 확인을 쓰기 **전에** 한다 — `SP₀` 의 부모가 디렉터리가 아니거나 `SP₀` 가 이미 있으면 (링크 포함) 아무것도 쓰지 않고 rc 2
  (부모를 만들지 않음 · 다른 경로 fallback 없음). 맞으면 `SP₀` 한 단계 · 출력 폴더 `c4env18r_outer` (11 월의 `c4env18_outer` 와 이름을 가른다 · r = rebuild) ·
  `precheck/` 를 차례로 만든다 (모두 있으면 실패). run 은 precheck 가 만든 `SP₀` · 출력 폴더가 링크 아닌 디렉터리로 있어야 하고 `run/` 은 없어야 한다 —
  아니면 쓰기 0 · rc 2 (precheck 없이 run 을 부르면 여기서 멈춘다 · 출력 폴더를 만들지 않는다).
- 상한 (v3 그대로 · 검토 §141 Codex V2-N2 · agy B4): precheck 90 s · run 1,860 s 는 **종료 시도를 시작하는 시각**이다 ("절대 반환" 이 아니다).
  그 뒤 정리 예산 = TERM 유예 + KILL 유예 (각 `grace` · 운영 10 s) 와 기록 쓰기가 따른다 — 대기는 모두 유한하다 (timeout 없는 wait 0).
- 정리 (v3 그대로): 하네스는 시작할 때 자신을 child subreaper (`prctl(PR_SET_CHILD_SUBREAPER)`) 로 둔다. 그래서 실행기가 멈추거나 먼저 죽어도
  그 자손 (별도 세션의 단계 · 손주 · 고아) 이 init 이 아니라 하네스 밑으로 온다. 끝날 때 (상한이든 실행기 스스로든) `/proc` 에서 하네스의
  자손 트리를 찾아 TERM → 유예 → KILL → 유예로 끝내고, 남은 것이 없는지 확인한다. 신호는 pidfd 로 보낸다 — 열 때 시작 시각을 다시 대조해
  PID 재사용으로 남의 프로세스를 치지 않는다. 등록 파일은 없다 (트리가 곧 대상 — 등록 경쟁 없음).
- (V3-N3) 정리에서 '이미 보냄' 의 키는 (pid, 시작 시각) 이다 — 유예 중 같은 pid 를 새 프로세스가 다시 쓰면 그 프로세스에도 같은 신호를 보낸다 (v3 는 pid
  키라 다음 신호 단계까지 건너뛰었다). 기록 (`term_sent` · `kill_sent`) 도 [pid, 시작 시각] 쌍이다. `prctl` 은 argtypes (int · unsigned long ×4) ·
  restype (int) 를 밝혀 부른다.
- rc: 실행기 rc (남은 자손 없음) · 124 = 상한에서 끊음 (정리 완료) · 125 = 정리 뒤에도 남은 자손이 있음 (종료 미확인) · 126 = 실행기는 스스로
  끝났는데 자손이 남아 있었음 (정리함 · 정상 종료로 표시하지 않는다) · 2 = 시작 거부. 125 · 126 은 124 보다 앞선다.
- OS 가정 (밝힘): Linux · `/proc` · `PR_SET_CHILD_SUBREAPER` (3.4+) · pidfd (5.3+). 하네스 자신이 죽으면 정리하지 못한다 — 그래서 하네스를
  부르는 Bash 도구의 timeout (2,400 s) 은 하네스 상한 + 정리 예산보다 길게 준다.
- 출력 폴더가 이미 있으면 시작하지 않는다 (덮어쓰기 · 재시도 없음). 실행기에는 하네스의 env 를 넘긴다 (+ 종료 시각 · 아래 · 이름만 기록 · 자식 env · git env
  정리는 실행기가 한다). 실행기 argv = `/usr/bin/python3.11 -I -B <실행기> <precheck|run>` (-B — 저장소 안 pyc 쓰기 0).
- `outer_return.json` 은 실행기와 정리가 끝난 **뒤**에 쓴다. 이 파일 자신의 쓰기 · 하네스를 부른 쪽의 반환은 증명하지 않는다.
- 시험만 `main(argv, cfg=...)` 으로 경로를 바꾼다 — 명령줄 · 환경 변수로는 바꿀 수 없다 (v3 와 같은 장치 · 운영은 늘 `production()`).
- (v3 판 · 검토 §188 CE-B2) 조상 링크: 첫 쓰기 전에 '/' 부터 `SP₀` 의 부모까지 있는 조상마다 lstat 으로 링크 아닌 디렉터리인지 보고, 부모의 실제 경로
  (realpath) = 고정 문자열 · 부모가 저장소 밖 (실제 경로) 인지 본다 — 하나라도 어긋나면 쓰기 0 · rc 2. 출력 폴더는 '/' 부터 한 조각씩
  `O_NOFOLLOW | O_DIRECTORY` 로 연 부모 fd 기준으로 만든다 (`mkdir(dir_fd=…)` 뒤 `stat(follow_symlinks=False)`) — 확인 뒤 조상이 링크로 바뀌어도
  따라가지 않는다 (그때는 열기가 실패해 rc 2). run 도 같은 확인 · 같은 열기 뒤 `run/` 만 만든다.
- (v3 판 · CE-B3) `outer_return.json` 은 실행기 S0 가 precheck 사본을 받아들이는 근거다: mode · rc · argv · cwd · 실행기 sha (시작 때) · 이 하네스 sha ·
  stdout.log / stderr.log 의 크기 · sha (실행기가 끝나고 로그를 닫은 **뒤** 출력 폴더 fd 기준 `O_NOFOLLOW` 로 다시 읽어 잰다). 로그 · 이 파일은
  출력 폴더 fd 기준 `O_EXCL | O_NOFOLLOW` 로 만든다.
- (v3 판 · CE-IF2) 시각의 원점은 하네스 시작 한 번이다 (`t_start`) — 준비 (경로 확인 · 폴더 · sha) 에 쓴 시간은 상한에서 빠지고, 실행기 대기는
  `Popen` 바로 뒤 다시 잰 남은 몫만 쓴다 (남은 몫이 없으면 실행기를 시작하지 않고 rc 2). `outer_return.json` 의 `t_rel` 에 준비 끝 · 실행기 시작 ·
  종료 시도 · 실행기 스스로 끝남 · 정리 끝 · 반환 직전 시각 (원점 기준 s) 을 따로 적는다 (`elapsed_s` 도 원점 기준). 남은 자손은 정리의 **모든** 표본에서
  본 것을 모은다 (`sweep.seen`) — 실행기가 스스로 끝난 뒤 어느 표본에서든 자손을 봤으면 rc 0 이 아니다 (126).
- (v3 판 · agy CE-N1 ②) `SP₀` · 출력 폴더 · `run/` 을 만들다 OSError 가 나면 traceback 이 아니라 사유 한 줄 · rc 2 로 끝낸다.
- (v4 판 · 2026-12-21 · 원장 §193 · §194 — Codex 검토 CF-B2 · IF2 · 요청서 v4) 고친 것:
  - CF-B2 재지정: git 재지정 env (`REDIRECT_VARS` — GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE · GIT_COMMON_DIR · GIT_OBJECT_DIRECTORY ·
    GIT_ALTERNATE_OBJECT_DIRECTORIES · GIT_NAMESPACE) 가 하나라도 있으면 main 에서 경로 확인 (`refusal`) · 어떤 쓰기보다 먼저 거부한다 (SP₀ · 출력 폴더
    쓰기 0 · stderr 한 줄 · 이름만 · 값은 적지 않음 · rc 2). (v5 에서 바뀜: 막는 목록이 아니라 허용 목록이다 — 아래 CG-B1.)
    실행기에는 env 를 밝혀 넘긴다 — 하네스 env + 종료 시각 (아래). 기록 `env_names` 는 넘긴 env 의 이름 (값은 적지 않음).
  - CF-IF2 공통 종료 시각: 실행기에 env `REIL_C4ENV_HARNESS_DEADLINE_MONO` = 하네스 시작 (`t_start` · CLOCK_MONOTONIC) + 상한 (절대값) 을 준다 —
    실행기는 그것으로 게시 앞 몫 · du 를 잰다 (없거나 깨졌으면 실행기가 시작하지 않는다). run 에서 실행기가 정상으로 끝나지 않았으면 (rc 124 · 125 ·
    126 · 신호로 죽음) 바깥 반환 `manual_check` 와 stderr 에 '게시 상태 · 가지 · 기본 index · E2 를 손으로 확인한다' 를 적는다 (자동 정리 · 복구 없음).
- (v5 판 · 2026-12-22 · 원장 §197 · §198 — Codex 검토 CG-B1 · IF1 · 요청서 v5) 고친 것:
  - CG-B1: 이름이 `GIT_` 로 시작하는 env 가 알려진 것 밖이거나 주입된 설정 키가 허용된 것이 아니면 (`foreign_git_env` — 실행기와 같은 함수) 경로 확인 ·
    어떤 쓰기보다 먼저 거부한다 (SP₀ · 출력 폴더 쓰기 0 · stderr 한 줄 · 이름만 · rc 2). v4 의 재지정 일곱 이름은 이 안에 든다.
  - CG-IF1: 손 확인 안내 (`MANUAL_CHECK` · push 보류) 는 이제 run 의 rc 가 0 (정상) · 2 (시작 전 거부) 가 아닌 **모든** 끝에 붙고 (v4 는 124 · 125 · 126 ·
    신호뿐 — 실행기가 rc 1 · 3 으로 끝났는데 그 stderr 줄을 못 썼을 수 있다), 바깥 기록 (`outer_return.json`) 쓰기보다 **먼저** stderr 에 나간다 (`say` —
    stderr 가 끊겨도 기록 쓰기를 막지 않는다). 그 쓰기가 실패하면 예외로 빠져나가지 않고 사유 (run 이면 안내도) 를 적고 rc 0 이 아니게 끝난다. 로그
    (stdout · stderr) 의 해시를 얻지 못한 실행도 rc 0 이 아니고 (`log_hash_missing` · 실행기 rc 0 이면 1) run 이면 손 확인 대상이다.
"""
from __future__ import annotations

import ctypes
import datetime
import hashlib
import json
import os
import re
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

PR_SET_CHILD_SUBREAPER = 36
GIT_ENV_KNOWN = ("GIT_ASKPASS", "GIT_CONFIG_COUNT", "GIT_EDITOR", "GIT_SSL_CAINFO", "GIT_TERMINAL_PROMPT")   # v5 · CG-B1 (AA2) — 알려진 git env (실행기와 같음)
GIT_ENV_PAIR = re.compile(r"GIT_CONFIG_(KEY|VALUE)_[0-9]+")                                      # 주입된 설정의 n 번째 키 · 값
GIT_KEY_KNOWN = re.compile(r"credential\.interactive|url\.[^\x00-\x1f\x7f]+\.insteadof", re.I | re.A)   # 주입해도 되는 설정 키 (ASCII 로만 견줌)
DEADLINE_ENV = "REIL_C4ENV_HARNESS_DEADLINE_MONO"      # v4 · CF-IF2 — 실행기에 주는 절대 종료 시각 (CLOCK_MONOTONIC · t_start + 상한)
MANUAL_CHECK = ("이 실행을 정상으로 보지 않는다 — 게시 상태 (update-ref 를 불렀는지 · 가지 값) · 가지 · HEAD · 기본 index · E2 (기록 폴더) 를 손으로 "
                "확인한다 (git rev-parse <가지> HEAD · git status · git diff --cached -- <E2>) · 확인이 끝날 때까지 push 하지 않는다 · 자동 정리 · 복구는 "
                "하지 않는다 (CF-IF2 · CG-IF1)")
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC          # CE-B2 — 조상을 따라가지 않고 연다
NEW_FILE_FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC   # CE-B3 — 있으면 실패 · 링크 거부


def production() -> dict:
    sp = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")   # SP₀ — D1 (A) · 다시 만든 경로 문자열
    return {"repo": Path(__file__).resolve().parents[2], "py": "/usr/bin/python3.11", "sp": sp,
            "runner_rel": "bms-balancing/scripts/reil_c4_env_rebuild_run.py", "outer": sp / "c4env18r_outer",
            "limits": {"precheck": 90.0, "run": 1860.0}, "grace": 10.0}


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def foreign_git_env(environ) -> list:
    """v5 · CG-B1 (AA2) — `GIT_` 로 시작하는 env 가운데 시작을 막을 것의 이름 (정렬 · ASCII 로만). 알려진 이름 (GIT_ENV_KNOWN) 과 주입된 설정의 키 · 값 칸은
    두되, 키 칸의 내용이 허용된 설정 키 (GIT_KEY_KNOWN) 가 아니면 그 칸 이름을 돌려준다. 값 · 설정 키의 내용은 돌려주지 않는다 (자격 증명이 들 수 있다).
    실행기와 글자까지 같은 함수다 (시험 T27d)."""
    bad = []
    for name, value in environ.items():
        if not name.startswith("GIT_") or name in GIT_ENV_KNOWN:
            continue
        m = GIT_ENV_PAIR.fullmatch(name)
        if m is None or (m.group(1) == "KEY" and GIT_KEY_KNOWN.fullmatch(value) is None):
            bad.append(ascii(name)[1:-1])
    return sorted(bad)


def say(text: str) -> None:
    """stderr 한 줄 — 못 써도 (끊긴 파이프 · 닫힘 · 디스크 가득) 던지지 않는다. 안내를 바깥 기록보다 먼저 내므로, 안내의 실패가 그 기록을 막지 않게 한다 (v5)."""
    try:
        print(text, file=sys.stderr, flush=True)
    except (OSError, ValueError):
        pass


def set_subreaper(on: bool) -> bool:
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]   # V3-N3: int prctl(int, unsigned long ×4)
        libc.prctl.restype = ctypes.c_int
        return libc.prctl(PR_SET_CHILD_SUBREAPER, 1 if on else 0, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


def ancestor_problem(parent: Path, repo: Path) -> str | None:
    """CE-B2 — '/' 부터 부모까지 있는 조상마다 lstat (링크 아닌 디렉터리) · realpath(부모) = 고정 문자열 · 부모가 저장소 밖 (실제 경로). 거부 사유 또는 None."""
    if not parent.is_absolute():
        return f"SP₀ 의 부모가 절대 경로가 아니다 — 설정 오류: {parent}"
    cur = Path("/")
    for part in parent.parts[1:]:
        cur = cur / part
        try:
            st = os.lstat(cur)
        except FileNotFoundError:
            return f"SP₀ 의 부모가 없다 — 만들지 않는다 (다른 경로 fallback 없음): {parent}"
        except OSError as exc:
            return f"SP₀ 의 조상을 확인하지 못함 ({exc.strerror}) — 쓰지 않는다: {cur}"
        if stat.S_ISLNK(st.st_mode):
            return f"SP₀ 의 조상이 링크다 — 따라가지 않는다 (쓰기 0 · rc 2): {cur}"
        if not stat.S_ISDIR(st.st_mode):
            return f"SP₀ 의 조상이 디렉터리가 아니다 — 쓰지 않는다: {cur}"
    real = os.path.realpath(parent)
    if real != str(parent):
        return f"SP₀ 의 부모의 실제 경로가 고정 문자열과 다르다 ({real}) — 쓰지 않는다: {parent}"
    repo_real = os.path.realpath(repo)
    if os.path.commonpath([repo_real, real]) == repo_real:
        return f"SP₀ 의 부모가 저장소 안이다 ({repo_real}) — 쓰지 않는다: {parent}"
    return None


def refusal(cfg: dict, mode: str) -> str | None:
    """첫 쓰기 전 경로 확인 (요청서 §3-2 · §4-3 16 · CE-B2) — 거부 사유 (쓰기 0 · rc 2) 또는 None."""
    sp, outer = cfg["sp"], cfg["outer"]
    if outer.parent != sp:
        return f"출력 폴더가 SP₀ 바로 아래가 아니다 — 설정 오류: {outer}"
    why = ancestor_problem(sp.parent, cfg["repo"])
    if why:
        return why
    if mode == "precheck":
        if os.path.lexists(sp):
            return f"SP₀ 가 이미 있다 — 시작하지 않는다 (다시 만든 경로 문자열만 쓴다 · 있던 것을 쓰지 않는다): {sp}"
        return None
    if os.path.islink(sp) or not sp.is_dir() or os.path.islink(outer) or not outer.is_dir():
        return f"precheck 가 만든 SP₀ · 출력 폴더가 없다 — run 은 precheck 1 회 뒤에만 (만들지 않는다): {outer}"
    if os.path.lexists(outer / mode):
        return f"이미 있다 — 시작하지 않는다 (덮어쓰기 · 재시도 없음): {outer / mode}"
    return None


def open_dir(path: Path) -> int:
    """'/' 부터 한 조각씩 O_NOFOLLOW · O_DIRECTORY 로 연다 (CE-B2 — 확인 뒤 링크로 바뀐 조상을 따라가지 않는다). 실패는 OSError."""
    fd = os.open("/", DIR_FLAGS)
    try:
        for part in path.parts[1:]:
            nfd = os.open(part, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = nfd
    except BaseException:
        os.close(fd)
        raise
    return fd


def make_out(cfg: dict, mode: str) -> int:
    """출력 폴더를 확인한 부모의 fd 기준으로 만든다 (CE-B2): precheck = SP₀ · c4env18r_outer · precheck/ (있으면 실패) · run = SP₀ · 출력 폴더를
    링크를 따라가지 않고 열고 run/ 만. 만든 · 연 것마다 stat(follow_symlinks=False) 로 링크 아닌 디렉터리 · 연 fd 와 같은 정체인지 본다.
    돌려주는 것 = 출력 폴더의 fd. 실패는 OSError (부른 쪽이 rc 2)."""
    fds = [open_dir(cfg["sp"].parent)]
    try:
        for name, make in ((cfg["sp"].name, mode == "precheck"), (cfg["outer"].name, mode == "precheck"), (mode, True)):
            if make:
                os.mkdir(name, 0o777, dir_fd=fds[-1])           # 한 단계만 — 부모는 만들지 않는다 (있으면 실패)
            st = os.stat(name, dir_fd=fds[-1], follow_symlinks=False)
            if not stat.S_ISDIR(st.st_mode):
                raise NotADirectoryError(f"링크 아닌 디렉터리가 아니다: {name}")
            fd = os.open(name, DIR_FLAGS, dir_fd=fds[-1])
            fds.append(fd)
            fst = os.fstat(fd)
            if (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
                raise OSError(f"연 폴더의 정체가 stat 과 다르다: {name}")
    except BaseException:
        for fd in fds:
            os.close(fd)
        raise
    for fd in fds[:-1]:
        os.close(fd)
    return fds[-1]


def read_size_sha(dir_fd: int, name: str) -> dict:
    """CE-B3 — 실행기가 끝나고 로그를 닫은 뒤, 출력 폴더 fd 기준 O_NOFOLLOW 로 다시 읽어 크기 · sha 를 잰다."""
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dir_fd)
    try:
        h, n = hashlib.sha256(), 0
        while True:
            b = os.read(fd, 1 << 20)
            if not b:
                break
            h.update(b)
            n += len(b)
        return {"bytes": n, "sha256": h.hexdigest()}
    finally:
        os.close(fd)


def write_new(dir_fd: int, name: str, data: bytes) -> None:
    fd = os.open(name, NEW_FILE_FLAGS, 0o644, dir_fd=dir_fd)
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)


def proc_stat(pid: int) -> dict | None:
    """`/proc/<pid>/stat` — 읽기만. comm 에 공백 · 괄호가 있어도 마지막 ')' 뒤를 나눈다."""
    try:
        s = Path(f"/proc/{pid}/stat").read_bytes().decode("utf-8", "replace")
    except OSError:
        return None
    r = s.rfind(")")
    f = s[r + 2:].split()
    return {"state": f[0], "ppid": int(f[1]), "pgrp": int(f[2]), "sid": int(f[3]), "start": int(f[19]), "comm": s[s.find("(") + 1:r]}


def live_descendants(root: int) -> dict:
    """root 의 자손 (좀비 제외) — /proc 의 ppid 연결로 찾는다."""
    table = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            e = proc_stat(int(d))
            if e is not None:
                table[int(d)] = e
    kids: dict[int, list] = {}
    for pid, e in table.items():
        kids.setdefault(e["ppid"], []).append(pid)
    out, stack = {}, [root]
    while stack:
        for c in kids.get(stack.pop(), []):
            if c not in out:
                out[c] = table[c]
                stack.append(c)
    return {p: e for p, e in out.items() if e["state"] != "Z"}


def signal_exact(pid: int, start: int, sig: int) -> bool:
    """pidfd 를 연 뒤 시작 시각이 같을 때만 보낸다 (PID 재사용 방지). 이미 없으면 False."""
    try:
        fd = os.pidfd_open(pid)
    except OSError:
        return False
    try:
        e = proc_stat(pid)
        if e is None or e["start"] != start:
            return False
        signal.pidfd_send_signal(fd, sig)
        return True
    except OSError:
        return False
    finally:
        os.close(fd)


def reap_orphans(me: int, keep: int) -> None:
    """subreaper 로 넘어와 죽은 자식 (좀비) 만 거둔다 — 실행기 (keep) 는 Popen 이 거둔다 (rc 를 잃지 않게)."""
    for d in os.listdir("/proc"):
        if d.isdigit() and int(d) != keep:
            e = proc_stat(int(d))
            if e is not None and e["ppid"] == me and e["state"] == "Z":
                try:
                    os.waitpid(int(d), os.WNOHANG)
                except ChildProcessError:
                    pass


def sweep(me: int, runner: subprocess.Popen, grace: float) -> dict:
    """하네스의 자손 전부를 TERM → grace → KILL → grace 로 끝내고 남은 것을 확인한다 (유한 대기).
    CE-IF2: 첫 표본 (`found`) 만이 아니라 정리의 **모든** 표본에서 본 자손을 (pid, 시작 시각) 으로 모은다 (`seen`) — 첫 표본 뒤에 나타난 자손도
    '실행기가 끝난 뒤 남은 자손' 판정에 든다."""
    t = time.monotonic()
    seen: dict = {}

    def look() -> dict:
        cur = live_descendants(me)
        for p, e in cur.items():
            seen.setdefault((p, e["start"]), {"pid": p, "start": e["start"], **{k: e[k] for k in ("ppid", "pgrp", "sid", "state", "comm")}})
        return cur

    found = look()
    rec = {"found": [{"pid": p, **{k: e[k] for k in ("ppid", "pgrp", "sid", "state", "comm")}} for p, e in sorted(found.items())],
           "term_sent": [], "kill_sent": [], "remaining": [], "complete": None}
    for sig, key in ((signal.SIGTERM, "term_sent"), (signal.SIGKILL, "kill_sent")):
        sent = set()                                  # V3-N3: (pid, 시작 시각) — pid 를 다시 쓴 새 프로세스도 이 단계의 신호를 받는다
        end = time.monotonic() + grace
        while True:
            runner.poll()
            reap_orphans(me, runner.pid)
            cur = look()
            for p, e in cur.items():
                if (p, e["start"]) not in sent and signal_exact(p, e["start"], sig):
                    sent.add((p, e["start"]))
                    rec[key].append([p, e["start"]])
            if not cur or time.monotonic() >= end:
                break
            time.sleep(0.05)
        if not look():
            break
    runner.poll()
    reap_orphans(me, runner.pid)
    left = look()
    rec["remaining"] = [{"pid": p, "state": e["state"], "comm": e["comm"]} for p, e in sorted(left.items())]
    rec["complete"] = not left
    rec["seen"] = [v for _, v in sorted(seen.items())]
    rec["elapsed_s"] = round(time.monotonic() - t, 3)
    return rec


def main(argv=None, cfg=None) -> int:
    t_start = time.monotonic()                                # CE-IF2 — 시각의 원점 (하네스 시작 한 번 · 준비 시간도 상한 안)
    start_utc = utc()
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["precheck"], ["run"]):
        print(__doc__, file=sys.stderr)
        return 2
    bad = foreign_git_env(os.environ)
    if bad:                                                   # v4 CF-B2 · v5 CG-B1 — 경로 확인 · 어떤 쓰기보다 먼저 (SP₀ · 출력 폴더 쓰기 0 · 이름만)
        print(f"모르는 git env 가 있다 ({' · '.join(bad)}) — 시작하지 않는다 (쓰기 0 · rc 2 · 값은 적지 않음 · CG-B1) · 코드를 고치지 않고 1저자에게 묻는다 (이 이름이 없는 셸에서 다시 부를지 · AA2)",
              file=sys.stderr)
        return 2
    cfg = cfg or production()
    mode = argv[0]
    limit = cfg["limits"][mode]
    out = cfg["outer"] / mode

    def rel() -> float:
        return round(time.monotonic() - t_start, 3)

    why = refusal(cfg, mode)                                  # 재구축 §3-2 · §4-3 16 · CE-B2 — 쓰기 전에 (쓰기 0 · rc 2)
    if why:
        print(why, file=sys.stderr)
        return 2
    if not set_subreaper(True):
        print("child subreaper 를 둘 수 없다 — 자손 정리를 보장할 수 없어 시작하지 않는다 (Linux 필요)", file=sys.stderr)
        return 2
    out_fd = None
    try:
        try:
            out_fd = make_out(cfg, mode)                      # CE-B2 — 확인한 부모의 fd 기준 · 링크를 따라가지 않음
        except OSError as exc:                                # agy CE-N1 ② — traceback 이 아니라 통제된 rc 2
            print(f"출력 폴더를 만들지 못함 ({type(exc).__name__}: {exc}) — 시작하지 않는다 (rc 2 · 다른 경로 fallback 없음): {out}", file=sys.stderr)
            return 2
        runner = cfg["repo"] / cfg["runner_rel"]
        cmd = [cfg["py"], "-I", "-B", str(runner), mode]     # -B: 저장소 안에 pyc 를 쓰지 않는다 (샌드박스 시험이 잡은 것)
        deadline = t_start + limit                            # v4 · CF-IF2 — 실행기와 같은 종료 시각 (CLOCK_MONOTONIC 절대값)
        env = {**os.environ, DEADLINE_ENV: repr(deadline)}    # v4 · CF-B2 — 밝혀 넘기는 env (모르는 GIT_* 는 위에서 거부 · git 의 env 는 실행기가 정한다)
        me = os.getpid()
        t_rel = {"prepare_end_rel": None, "runner_start_rel": None, "terminate_attempt_rel": None, "runner_exit_rel": None,
                 "cleanup_end_rel": None, "return_rel": None}
        try:
            rec = {"kind": "C4ENV_REBUILD_OUTER_RETURN", "mode": mode, "argv": cmd, "cwd": str(cfg["repo"]), "env_names": sorted(env),
                   "deadline": {"env": DEADLINE_ENV, "monotonic": deadline, "meaning": "하네스 시작 (t_start) + 상한 — 실행기가 게시 앞 몫 · du 를 이것으로 잰다"},
                   "limit_s": limit, "limit_meaning": "종료 시도 시작 시각 (원점 = 하네스 시작 · 준비 시간 포함) — 그 뒤 정리 예산 · 기록 쓰기",
                   "grace_s": cfg["grace"], "cleanup_budget_s": 2 * cfg["grace"], "subreaper": True, "harness_sha256": sha(Path(__file__)),
                   "runner_sha256_at_launch": sha(runner), "sp_made_by_this_call": mode == "precheck", "start_utc": start_utc,
                   "t_rel": t_rel, "t_rel_note": "하네스 시작 (원점) 기준 s — return_rel 은 이 파일을 쓰기 바로 전 (이 파일 쓰기 · 반환은 담지 않는다)"}
            fo = os.open("stdout.log", NEW_FILE_FLAGS, 0o644, dir_fd=out_fd)
            fe = os.open("stderr.log", NEW_FILE_FLAGS, 0o644, dir_fd=out_fd)
        except OSError as exc:
            print(f"준비 실패 ({type(exc).__name__}: {exc}) — 실행기를 시작하지 않는다 (rc 2): {out}", file=sys.stderr)
            return 2
        t_rel["prepare_end_rel"] = rel()
        p, start_error = None, None
        share = limit - (time.monotonic() - t_start)          # CE-IF2 — 준비에 쓴 시간은 상한에서 빠진다
        try:
            if share <= 0:
                start_error = f"준비가 상한 {limit} s 를 다 씀 ({rel()} s) — 실행기를 시작하지 않음"
            else:
                try:
                    p = subprocess.Popen(cmd, cwd=str(cfg["repo"]), env=env, stdout=fo, stderr=fe, start_new_session=True)
                except OSError as exc:
                    start_error = f"실행기를 시작하지 못함 ({type(exc).__name__}: {exc})"
        finally:
            os.close(fo)
            os.close(fe)
        killed, exited_alone, sw = False, False, None
        if p is not None:
            t_rel["runner_start_rel"] = rel()
            try:
                p.wait(timeout=max(0.0, limit - (time.monotonic() - t_start)))   # CE-IF2 — Popen 바로 뒤 다시 잰 남은 몫만
            except subprocess.TimeoutExpired:
                killed = True
            else:
                t_rel["runner_exit_rel"] = rel()
            exited_alone = not killed
            t_rel["terminate_attempt_rel"] = rel()            # 정리 (TERM → KILL) 시작 — 상한에서 끊든 스스로 끝났든
            sw = sweep(me, p, cfg["grace"])
            t_rel["cleanup_end_rel"] = rel()
        leftover = exited_alone and bool(sw and sw["seen"])   # CE-IF2 — 정리의 어느 표본에서든 본 자손
        logs = {}
        for name in ("stdout.log", "stderr.log"):
            try:
                logs[name] = read_size_sha(out_fd, name)      # CE-B3 — 실행기가 끝나고 로그를 닫은 뒤 다시 읽어 잰다
            except OSError as exc:
                logs[name] = {"bytes": None, "sha256": None, "error": f"{type(exc).__name__}: {exc}"}
        rec.update({"end_utc": utc(), "rc_runner": None if p is None else p.returncode, "killed_at_limit": killed,
                    "runner_started": p is not None, "runner_start_error": start_error,
                    "runner_reaped": p is not None and p.returncode is not None, "sweep": sw, "leftover_after_exit": leftover,
                    "stdout": logs["stdout.log"], "stderr": logs["stderr.log"]})
        if p is None:
            rc = 2
        elif not sw["complete"] or p.returncode is None:
            rc = 125
        elif leftover:
            rc = 126
        elif killed:
            rc = 124
        else:
            rc = p.returncode
        missing = sorted(n for n, v in logs.items() if v["sha256"] is None)       # v5 · CG-IF1 — 로그 해시를 못 얻은 실행은 rc 0 이 아니다
        rc = rc or int(bool(missing))
        rec["rc"], rec["log_hash_missing"] = rc, missing
        abnormal = mode == "run" and p is not None and (rc not in (0, 2) or bool(missing))     # v5 · CG-IF1 — rc 0 (정상) · 2 (시작 전 거부) 밖의 모든 끝
        rec["manual_check"] = MANUAL_CHECK if abnormal else None          # v4 · CF-IF2 — 자동 정리 · 복구 없음 (안내만)
        t_rel["return_rel"] = rel()
        rec["elapsed_s"] = t_rel["return_rel"]
        if start_error:
            say(f"{start_error}: {out}")
        if abnormal:                                          # v5 · CG-IF1 — 바깥 기록 쓰기보다 먼저 (그 쓰기가 실패해도 안내가 남는다)
            say(f"{MANUAL_CHECK} (rc {rc} · 로그 해시 누락 {missing} · {out})")
        try:
            write_new(out_fd, "outer_return.json", (json.dumps(rec, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8"))
        except OSError as exc:                                # v5 · CG-IF1 — 예외로 빠져나가지 않는다 (다시 쓰지 않음 · rc 0 이면 1)
            rc = rc or 1
            say(f"바깥 기록 outer_return.json 을 쓰지 못함 ({type(exc).__name__}: {exc}) — 없거나 불완전하다 · 다시 쓰지 않는다 (rc {rc}): {out}")
            if mode == "run" and p is not None and not abnormal:
                say(f"{MANUAL_CHECK} (rc {rc} · {out})")
        print(f"harness {mode}: rc={rc} runner_rc={rec['rc_runner']} killed_at_limit={killed} sweep_complete={sw and sw['complete']} "
              f"found={len(sw['found']) if sw else 0} seen={len(sw['seen']) if sw else 0} elapsed={rec['elapsed_s']}s → {out}", flush=True)
        return rc
    finally:
        if out_fd is not None:
            os.close(out_fd)
        set_subreaper(False)


if __name__ == "__main__":
    sys.exit(main())
