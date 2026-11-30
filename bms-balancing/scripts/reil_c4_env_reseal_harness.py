"""REIL C4-ENV 새 세대 재봉인 — 바깥 하네스. 실행기 (`reil_c4_env_reseal_run.py`) 를 정확한 argv · cwd 로 **한 번** 부르고, 상한에서
실제 단계까지 **자손 전부**를 끝내고 확인한 뒤, 바깥 반환 (stdout · stderr 원문 · rc · 시각 · 정리 기록) 을 저장소 **밖**에 남긴다.

  /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4_env_reseal_harness.py precheck   → SP/c4env18_outer/precheck/
  /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4_env_reseal_harness.py run        → SP/c4env18_outer/run/

- 상한 (v3 정정 · 검토 §141 Codex V2-N2 · agy B4): precheck 90 s · run 1,860 s 는 **종료 시도를 시작하는 시각**이다 ("절대 반환" 이 아니다).
  그 뒤 정리 예산 = TERM 유예 + KILL 유예 (각 `grace` · 운영 10 s) 와 기록 쓰기가 따른다 — 대기는 모두 유한하다 (timeout 없는 wait 0).
- 정리 (v3): 하네스는 시작할 때 자신을 child subreaper (`prctl(PR_SET_CHILD_SUBREAPER)`) 로 둔다. 그래서 실행기가 멈추거나 먼저 죽어도
  그 자손 (별도 세션의 단계 · 손주 · 고아) 이 init 이 아니라 하네스 밑으로 온다. 끝날 때 (상한이든 실행기 스스로든) `/proc` 에서 하네스의
  자손 트리를 찾아 TERM → 유예 → KILL → 유예로 끝내고, 남은 것이 없는지 확인한다. 신호는 pidfd 로 보낸다 — 열 때 시작 시각을 다시 대조해
  PID 재사용으로 남의 프로세스를 치지 않는다. 등록 파일은 없다 (트리가 곧 대상 — 등록 경쟁 없음).
- rc: 실행기 rc (남은 자손 없음) · 124 = 상한에서 끊음 (정리 완료) · 125 = 정리 뒤에도 남은 자손이 있음 (종료 미확인) · 126 = 실행기는 스스로
  끝났는데 자손이 남아 있었음 (정리함 · 정상 종료로 표시하지 않는다) · 2 = 시작 거부. 125 · 126 은 124 보다 앞선다.
- OS 가정 (밝힘): Linux · `/proc` · `PR_SET_CHILD_SUBREAPER` (3.4+) · pidfd (5.3+). 하네스 자신이 죽으면 정리하지 못한다 — 그래서 하네스를
  부르는 Bash 도구의 timeout (2,400 s) 은 하네스 상한 + 정리 예산보다 길게 준다.
- 출력 폴더가 이미 있으면 시작하지 않는다 (덮어쓰기 · 재시도 없음). 실행기에는 하네스의 env 를 그대로 넘긴다 (이름만 기록 · 자식 env 정리는
  실행기가 한다). 실행기 argv = `/usr/bin/python3.11 -I -B <실행기> <precheck|run>` (-B — 저장소 안 pyc 쓰기 0).
- `outer_return.json` 은 실행기와 정리가 끝난 **뒤**에 쓴다. 이 파일 자신의 쓰기 · 하네스를 부른 쪽의 반환은 증명하지 않는다.
"""
from __future__ import annotations

import ctypes
import datetime
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

PR_SET_CHILD_SUBREAPER = 36


def production() -> dict:
    sp = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")
    return {"repo": Path(__file__).resolve().parents[2], "py": "/usr/bin/python3.11",
            "runner_rel": "bms-balancing/scripts/reil_c4_env_reseal_run.py", "outer": sp / "c4env18_outer",
            "limits": {"precheck": 90.0, "run": 1860.0}, "grace": 10.0}


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def set_subreaper(on: bool) -> bool:
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return libc.prctl(PR_SET_CHILD_SUBREAPER, 1 if on else 0, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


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
    """하네스의 자손 전부를 TERM → grace → KILL → grace 로 끝내고 남은 것을 확인한다 (유한 대기)."""
    t = time.monotonic()
    found = live_descendants(me)
    rec = {"found": [{"pid": p, **{k: e[k] for k in ("ppid", "pgrp", "sid", "state", "comm")}} for p, e in sorted(found.items())],
           "term_sent": [], "kill_sent": [], "remaining": [], "complete": None}
    for sig, key in ((signal.SIGTERM, "term_sent"), (signal.SIGKILL, "kill_sent")):
        sent = set()
        end = time.monotonic() + grace
        while True:
            runner.poll()
            reap_orphans(me, runner.pid)
            cur = live_descendants(me)
            for p, e in cur.items():
                if p not in sent and signal_exact(p, e["start"], sig):
                    sent.add(p)
                    rec[key].append(p)
            if not cur or time.monotonic() >= end:
                break
            time.sleep(0.05)
        if not live_descendants(me):
            break
    runner.poll()
    reap_orphans(me, runner.pid)
    left = live_descendants(me)
    rec["remaining"] = [{"pid": p, "state": e["state"], "comm": e["comm"]} for p, e in sorted(left.items())]
    rec["complete"] = not left
    rec["elapsed_s"] = round(time.monotonic() - t, 3)
    return rec


def main(argv=None, cfg=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["precheck"], ["run"]):
        print(__doc__, file=sys.stderr)
        return 2
    cfg = cfg or production()
    mode = argv[0]
    out = cfg["outer"] / mode
    if out.exists():
        print(f"이미 있다 — 시작하지 않는다 (덮어쓰기 · 재시도 없음): {out}", file=sys.stderr)
        return 2
    if not set_subreaper(True):
        print("child subreaper 를 둘 수 없다 — 자손 정리를 보장할 수 없어 시작하지 않는다 (Linux 필요)", file=sys.stderr)
        return 2
    try:
        out.mkdir(parents=True)
        runner = cfg["repo"] / cfg["runner_rel"]
        cmd = [cfg["py"], "-I", "-B", str(runner), mode]     # -B: 저장소 안에 pyc 를 쓰지 않는다 (샌드박스 시험이 잡은 것)
        me = os.getpid()
        rec = {"kind": "C4ENV_RESEAL_OUTER_RETURN", "mode": mode, "argv": cmd, "cwd": str(cfg["repo"]), "env_names": sorted(os.environ),
               "limit_s": cfg["limits"][mode], "limit_meaning": "종료 시도 시작 시각 (원점 = 하네스 시작) — 그 뒤 정리 예산 · 기록 쓰기",
               "grace_s": cfg["grace"], "cleanup_budget_s": 2 * cfg["grace"], "subreaper": True, "harness_sha256": sha(Path(__file__)),
               "runner_sha256_at_launch": sha(runner), "start_utc": utc()}
        t = time.monotonic()
        with open(out / "stdout.log", "xb") as fo, open(out / "stderr.log", "xb") as fe:
            p = subprocess.Popen(cmd, cwd=str(cfg["repo"]), stdout=fo, stderr=fe, start_new_session=True)
            killed = False
            try:
                p.wait(timeout=cfg["limits"][mode])
            except subprocess.TimeoutExpired:
                killed = True
            exited_alone = not killed
            sw = sweep(me, p, cfg["grace"])
        leftover = exited_alone and bool(sw["found"])
        rec.update({"end_utc": utc(), "elapsed_s": round(time.monotonic() - t, 3), "rc_runner": p.returncode, "killed_at_limit": killed,
                    "runner_reaped": p.returncode is not None, "sweep": sw, "leftover_after_exit": leftover,
                    "stdout": {"bytes": (out / "stdout.log").stat().st_size, "sha256": sha(out / "stdout.log")},
                    "stderr": {"bytes": (out / "stderr.log").stat().st_size, "sha256": sha(out / "stderr.log")}})
        if not sw["complete"] or p.returncode is None:
            rc = 125
        elif leftover:
            rc = 126
        elif killed:
            rc = 124
        else:
            rc = p.returncode
        rec["rc"] = rc
        with open(out / "outer_return.json", "x", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True, indent=1) + "\n")
        print(f"harness {mode}: rc={rc} runner_rc={p.returncode} killed_at_limit={killed} sweep_complete={sw['complete']} "
              f"found={len(sw['found'])} elapsed={rec['elapsed_s']}s → {out}", flush=True)
        return rc
    finally:
        set_subreaper(False)


if __name__ == "__main__":
    sys.exit(main())
