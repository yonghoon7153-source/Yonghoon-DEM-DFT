"""기록용 실행 틀 (앞 세대 근거 폴더의 *.meta.txt · *.stdout.log · *.stderr.log 꼴) — 시험 스크립트 하나를 부르고 호출 · 입력 sha · 시각 · rc 를 남긴다.

  /usr/bin/python3.11 -I -B run_logged.py <이름> <스크립트> [인자 …]

- 출력: 이 폴더의 <이름>.stdout.log · <이름>.stderr.log · <이름>.meta.txt (모두 x 모드 — 있으면 시작하지 않는다).
- 자식 env = 이 프로세스의 env 에 TMPDIR 만 바꾼다 (<이 폴더>/_tmp/<이름>_<시각> · 임시 파일만 · 끝나면 지운다). 값은 meta 에 적지 않는다.
- 저장소는 읽기만 한다 (HEAD · 입력 sha · git 은 --no-optional-locks). 자식은 -I -B 로 부른다.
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
         "make_diffs.py", "run_logged.py"]          # 2 차 (2026-12-16): repro_v3 · make_prefix_mirror · make_diffs 를 더함 (고치기 전 판 RED 의 거울 도구 sha)


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "(없음)"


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
    head = subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    start = utc()
    with open(outs[0], "xb") as fo, open(outs[1], "xb") as fe:
        rc = subprocess.run(argv, cwd=str(HERE), env=env, stdout=fo, stderr=fe).returncode
    end = utc()
    shutil.rmtree(tmp, ignore_errors=True)
    lines = [f"argv: {' '.join(argv).replace(str(HERE), '<시험 폴더>')}",
             "cwd: <시험 폴더> = /tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_v3_selftest",
             f"env: 이 세션의 env + TMPDIR=<시험 폴더>/_tmp/{name}_<시각> (임시 파일만 · 끝나고 지움 · 값은 적지 않음)",
             f"start_utc: {start}",
             f"repo_head: {head} (읽기만 · 고친 실행기 · 하네스는 작업트리의 미커밋 파일 — 아래 sha 가 그 시점의 바이트 · v2 대상은 git show f66aa5dd 바이트 · "
             "고치기 전 판 (--code-root 거울) 은 make_prefix_mirror.py 가 git show 로 만든 바이트 — 시험 출력 머리의 sha)"]
    lines += [f"in {rel}: sha256 {sha(REPO / rel)}" for rel in INPUTS]
    lines += [f"in <시험 폴더>/{n}: sha256 {sha(HERE / n)}" for n in LOCAL]
    lines += [f"end_utc: {end}", f"rc: {rc}",
              f"stdout: {outs[0].stat().st_size} B · sha256 {sha(outs[0])}", f"stderr: {outs[1].stat().st_size} B · sha256 {sha(outs[1])}"]
    with open(outs[2], "x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: rc {rc} ({start} → {end})")
    return rc


if __name__ == "__main__":
    sys.exit(main())
