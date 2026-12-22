"""v4 (커밋 90a915c8 의 재구축 실행기 · 하네스 바이트) 대비 이 세대 v5 (작업트리) diff — 검토용 (v4 근거 폴더 make_diffs.py 의 꼴). 저장소는 읽기만 한다
(v4 바이트 = `git --no-optional-locks show 90a915c8:<경로>` · 고정 sha 와 같아야 한다).

  /usr/bin/python3.11 -I -B make_diffs.py /home/user/Yonghoon-DEM-DFT

출력 (이 폴더 · x 모드): rebuild_run_vs_v4.diff · rebuild_harness_vs_v4.diff · 각 .meta.txt (두 입력의 sha256 · 바이트 · 줄 수 · 출력 sha · 바이트 · +/- 줄 수).
"""
from __future__ import annotations

import datetime
import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4_COMMIT = "90a915c8"
PAIRS = [("rebuild_run_vs_v4", "bms-balancing/scripts/reil_c4_env_rebuild_run.py", "e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4", "실행기"),
         ("rebuild_harness_vs_v4", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py", "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528", "하네스")]


def git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), "--no-optional-locks", *args], capture_output=True, check=True).stdout


def main() -> int:
    repo = Path(sys.argv[1])
    full = git(repo, "rev-parse", "--verify", f"{V4_COMMIT}^{{commit}}").decode().strip()
    head = git(repo, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    for name, rel, v4_sha, what in PAIRS:
        a_b, b_b = git(repo, "show", f"{full}:{rel}"), (repo / rel).read_bytes()
        if hashlib.sha256(a_b).hexdigest() != v4_sha:
            print(f"{rel}: {V4_COMMIT} 의 바이트가 v4 고정값과 다르다 — 쓰지 않는다", file=sys.stderr)
            return 1
        state = f"작업트리 = HEAD {head[:12]} 의 blob (커밋됨)" if git(repo, "show", f"{head}:{rel}") == b_b else f"작업트리 ≠ HEAD {head[:12]} 의 blob (미커밋)"
        a, b = a_b.decode("utf-8").splitlines(keepends=True), b_b.decode("utf-8").splitlines(keepends=True)
        out = "".join(difflib.unified_diff(a, b, f"{V4_COMMIT}:{rel}", f"작업트리:{rel}")).encode("utf-8")
        with open(HERE / f"{name}.diff", "xb") as f:
            f.write(out)
        body = out.decode("utf-8").splitlines()[2:]
        plus, minus = (sum(ln.startswith(c) for ln in body) for c in "+-")
        meta = [f"kind: 재구축 {what} v4 (커밋 {V4_COMMIT} 의 git 객체) 대비 v5 ({state} · 원장 §197 · §198) — 검토용",
                f"argv: /usr/bin/python3.11 -I -B <시험 폴더>/make_diffs.py {repo}",
                f"utc: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
                f"in_a: git show {full}:{rel} · sha256 {v4_sha} · {len(a_b)} B · {len(a)} 줄",
                f"in_b: {rel} · sha256 {hashlib.sha256(b_b).hexdigest()} · {len(b_b)} B · {len(b)} 줄",
                f"out: {len(out)} B · sha256 {hashlib.sha256(out).hexdigest()} · 더한 줄 {plus} · 뺀 줄 {minus} (머리 두 줄 뺌)"]
        with open(HERE / f"{name}.meta.txt", "x", encoding="utf-8") as f:
            f.write("\n".join(meta) + "\n")
        print(f"{name}: +{plus} −{minus} · {len(out)} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
