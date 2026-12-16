"""주 세션 기록용 실행 틀 — run_logged.py (sha256 c7cf5ba1…) 와 같은 꼴이고 다른 점은 셋뿐이다 (2026-12-16 · 주 세션).

  /usr/bin/python3.11 -I -B run_logged_main.py <이름> <스크립트> [인자 …]

- 다른 점 1: meta 의 repo_head 주석이 고정 문구가 아니라 그 자리에서 잰 값이다 — 실행기 · 하네스마다 작업트리 sha256 과 `git show HEAD:<경로>` 바이트의
  sha256 을 견주어 '커밋됨 (작업트리 = HEAD blob)' 또는 '미커밋 (작업트리 ≠ HEAD blob)' 으로 적는다. (run_logged.py 의 주석 '작업트리의 미커밋 파일' 은
  하위 작업의 기록 때 사실이었다 — 주 세션 기록은 보존 커밋 뒤라 그 문구가 맞지 않아 이 틀을 따로 둔다.)
- 다른 점 2: 실제 저장소의 `.git/index` sha256 · `git status --porcelain` 줄 수 (`--no-optional-locks` · 무시 파일 포함) 를 시작 · 끝에 적는다 (읽기만).
- 다른 점 3: LOCAL 에 이 파일 (run_logged_main.py) 을 더한다.
- 나머지 (출력 이름 · x 모드 · TMPDIR · 자식 -I -B · 입력 sha 목록) 는 run_logged.py 그대로.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/user/Yonghoon-DEM-DFT")
INPUTS = ["bms-balancing/scripts/reil_c4_env_rebuild_run.py", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py",
          "bms-balancing/scripts/reil_c4_env_reseal_run.py", "bms-balancing/scripts/reil_c4_env_reseal_harness.py",
          "bms-balancing/scripts/reil_c4_env_reseal_check.py", "bms-balancing/scripts/reil_c6_profile.py",
          "bms-balancing/scripts/reil_c4a_env_gate.py", "degradation-degeneracy/tools/env_profile.py"]
LOCAL = ["sandbox_lib.py", "repro_ce_findings.py", "repro_v3_findings.py", "selftest_runner.py", "mutation_proof_runner.py", "make_prefix_mirror.py",
         "make_diffs.py", "run_logged.py", "run_logged_main.py"]
CODE = ["bms-balancing/scripts/reil_c4_env_rebuild_run.py", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py"]


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "(없음)"


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", *args], capture_output=True)


def commit_state(rel: str) -> str:
    g = git("show", f"HEAD:{rel}")
    if g.returncode != 0:
        return f"{rel.rsplit('/', 1)[-1]} = HEAD 에 없음 (git show rc {g.returncode})"
    head_sha, disk_sha = hashlib.sha256(g.stdout).hexdigest(), sha(REPO / rel)
    word = "커밋됨 (작업트리 = HEAD blob)" if head_sha == disk_sha else f"미커밋 (작업트리 {disk_sha[:12]} ≠ HEAD blob {head_sha[:12]})"
    return f"{rel.rsplit('/', 1)[-1]} {word}"


def repo_snapshot() -> str:
    st = git("status", "--porcelain=v1", "--untracked-files=all", "--ignored")
    lines = len([x for x in st.stdout.decode("utf-8", "replace").splitlines() if x]) if st.returncode == 0 else f"rc {st.returncode}"
    return f".git/index sha256 {sha(REPO / '.git' / 'index')} · status 줄 {lines}"


def main() -> int:
    name, script, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    outs = [HERE / f"{name}.{x}" for x in ("stdout.log", "stderr.log", "meta.txt")]
    if any(p.exists() for p in outs):
        print(f"이미 있다 — 시작하지 않는다: {name}", file=sys.stderr)
        return 2
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%H%M%S")
    tmp = HERE / "_tmp" / f"{name}_{stamp}"
    tmp.mkdir(parents=True)
    env = dict(os.environ)
    env["TMPDIR"] = str(tmp)
    argv = ["/usr/bin/python3.11", "-I", "-B", str(HERE / script), *args]
    head = git("rev-parse", "HEAD").stdout.decode().strip()
    states = " · ".join(commit_state(rel) for rel in CODE)
    snap_start = repo_snapshot()
    start = utc()
    with open(outs[0], "xb") as fo, open(outs[1], "xb") as fe:
        rc = subprocess.run(argv, cwd=str(HERE), env=env, stdout=fo, stderr=fe).returncode
    end = utc()
    shutil.rmtree(tmp, ignore_errors=True)
    head_end = git("rev-parse", "HEAD").stdout.decode().strip()
    snap_end = repo_snapshot()
    lines = [f"argv: {' '.join(argv).replace(str(HERE), '<시험 폴더>')}",
             "cwd: <시험 폴더> = /tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_v3_selftest",
             f"env: 이 세션의 env + TMPDIR=<시험 폴더>/_tmp/{name}_<시각> (임시 파일만 · 끝나고 지움 · 값은 적지 않음)",
             "wrapper: run_logged_main.py (주 세션 기록 · repo_head 주석은 잰 값)",
             f"start_utc: {start}",
             f"repo_head: {head} (읽기만 · 시작 때 잰 값: {states} · v2 대상은 git show f66aa5dd 바이트 · 고치기 전 판 (--code-root 거울) 은 "
             "make_prefix_mirror.py 가 git show 로 만든 바이트 — 시험 출력 머리의 sha)",
             f"repo_start: {snap_start}"]
    lines += [f"in {rel}: sha256 {sha(REPO / rel)}" for rel in INPUTS]
    lines += [f"in <시험 폴더>/{n}: sha256 {sha(HERE / n)}" for n in LOCAL]
    lines += [f"end_utc: {end}", f"repo_head_end: {head_end}", f"repo_end: {snap_end}", f"rc: {rc}",
              f"stdout: {outs[0].stat().st_size} B · sha256 {sha(outs[0])}", f"stderr: {outs[1].stat().st_size} B · sha256 {sha(outs[1])}"]
    with open(outs[2], "x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: rc {rc} ({start} → {end})")
    return rc


if __name__ == "__main__":
    sys.exit(main())
