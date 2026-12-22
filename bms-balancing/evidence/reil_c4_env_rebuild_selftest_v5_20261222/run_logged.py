"""기록용 실행 틀 (v5 판 2026-12-22 · v4 근거 폴더의 run_logged_main.py 를 옮김 — 이 세대는 시험 · 기록을 주 세션이 다 하므로 틀이 하나다) — 시험 스크립트
하나를 부르고 호출 · 입력 sha · 시각 · rc 를 남긴다.

  /usr/bin/python3.11 -I -B run_logged.py <이름> <스크립트> [인자 …]

- 출력: 이 폴더의 <이름>.stdout.log · <이름>.stderr.log · <이름>.meta.txt (모두 x 모드 — 있으면 시작하지 않는다).
- 자식 env = 이 프로세스의 env 에 TMPDIR 만 바꾼다 (<이 폴더>/_tmp/<이름>_<시각> · 임시 파일만 · 끝나면 지운다). 값은 meta 에 적지 않는다.
- 저장소는 읽기만 한다 (git 은 --no-optional-locks). 자식은 -I -B 로 부른다.
- meta 에 실행기 · 하네스마다 작업트리 sha256 = `git show HEAD:<경로>` 의 sha256 인지 (커밋됨 · 미커밋) 와, 시작 · 끝의 `.git/index` sha256 · `git status
  --porcelain` 줄 수를 잰 값으로 적는다 (긴 실행 동안 주 세션이 문서 커밋을 하면 이 둘은 달라질 수 있다 — 시험 대상 두 파일의 sha 는 시작 · 끝 둘 다 적는다).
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
CODE = ["bms-balancing/scripts/reil_c4_env_rebuild_run.py", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py"]
INPUTS = [*CODE, "bms-balancing/scripts/reil_c4_env_reseal_run.py", "bms-balancing/scripts/reil_c4_env_reseal_harness.py",
          "bms-balancing/scripts/reil_c4_env_reseal_check.py", "bms-balancing/scripts/reil_c6_profile.py",
          "bms-balancing/scripts/reil_c4a_env_gate.py", "degradation-degeneracy/tools/env_profile.py"]
LOCAL = ["sandbox_lib.py", "repro_v3_findings.py", "repro_ce_findings.py", "repro_v4_findings.py", "repro_v5_findings.py", "selftest_runner.py",
         "run_parallel.py", "mutation_proof_runner.py", "aggregate_mutation_r5.py", "probe_git_facts.py", "probe_own_config.py", "make_diffs.py",
         "run_logged.py"]


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "(없음)"


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", *args], capture_output=True)


def commit_state(rel: str) -> str:
    g = git("show", f"HEAD:{rel}")
    if g.returncode != 0:
        return f"{rel}: HEAD 에 없음"
    same = hashlib.sha256(g.stdout).hexdigest() == sha(REPO / rel)
    return f"{rel}: {'커밋됨 (작업트리 = HEAD blob)' if same else '미커밋 (작업트리 ≠ HEAD blob)'}"


def repo_state() -> str:
    st = git("status", "--porcelain=v1", "--untracked-files=all")
    return f".git/index sha256 {sha(REPO / '.git/index')} · git status 줄 {len(st.stdout.splitlines()) if st.returncode == 0 else f'rc {st.returncode}'}"


def main() -> int:
    name, script, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    outs = [HERE / f"{name}.{x}" for x in ("stdout.log", "stderr.log", "meta.txt")]
    if any(p.exists() for p in outs):
        print(f"이미 있다 — 시작하지 않는다: {name}", file=sys.stderr)
        return 2
    tmp = HERE / "_tmp" / f"{name}_{datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S')}"
    tmp.mkdir(parents=True)
    env = {**os.environ, "TMPDIR": str(tmp)}
    argv = ["/usr/bin/python3.11", "-I", "-B", str(HERE / script), *args]
    head = git("rev-parse", "HEAD").stdout.decode().strip()
    code0, states = [sha(REPO / c) for c in CODE], [commit_state(c) for c in CODE]
    ins = [f"in {rel}: sha256 {sha(REPO / rel)}" for rel in INPUTS] + [f"in <시험 폴더>/{n}: sha256 {sha(HERE / n)}" for n in LOCAL]
    st0, start = repo_state(), utc()
    with open(outs[0], "xb") as fo, open(outs[1], "xb") as fe:
        rc = subprocess.run(argv, cwd=str(HERE), env=env, stdout=fo, stderr=fe).returncode
    end, st1, code1 = utc(), repo_state(), [sha(REPO / c) for c in CODE]
    shutil.rmtree(tmp, ignore_errors=True)
    lines = [f"argv: {' '.join(argv).replace(str(HERE), '<시험 폴더>')}", f"cwd: <시험 폴더> = {HERE}",
             f"env: 이 세션의 env + TMPDIR=<시험 폴더>/_tmp/{name}_<시각> (임시 파일만 · 끝나고 지움 · 값은 적지 않음)",
             f"start_utc: {start}", f"repo_head: {head} (읽기만)", *(f"repo_code {s}" for s in states), f"repo_start: {st0}", *ins,
             f"end_utc: {end}", f"repo_end: {st1}", f"repo_code_same: {'시작 = 끝 (두 파일)' if code0 == code1 else '달라짐'}", f"rc: {rc}",
             f"stdout: {outs[0].stat().st_size} B · sha256 {sha(outs[0])}", f"stderr: {outs[1].stat().st_size} B · sha256 {sha(outs[1])}"]
    with open(outs[2], "x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: rc {rc} ({start} → {end})")
    return rc


if __name__ == "__main__":
    sys.exit(main())
