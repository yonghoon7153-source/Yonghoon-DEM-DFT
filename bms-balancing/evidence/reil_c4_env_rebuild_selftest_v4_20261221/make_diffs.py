"""v3 (요청 v3 커밋 b447eb7e 의 재구축 실행기 · 하네스 바이트) 대비 이 세대 v4 (작업트리) diff — 검토용 (v3 근거 폴더 make_diffs.py 의 꼴).
저장소는 읽기만 한다 (v3 바이트 = `git --no-optional-locks show b447eb7e:<경로>` · 고정 sha 와 같아야 한다).
v4 판 2 차 (2026-12-21): 작업트리 파일이 HEAD 의 blob 과 같은지 (커밋됨 · 미커밋) 를 그때 재서 meta 에 적는다 — 보존 커밋 d738c91b 뒤에는 하네스가
HEAD 와 같고 실행기만 미커밋이라 '미커밋' 을 고정 글자로 적으면 틀린다.

  /usr/bin/python3.11 -I -B make_diffs.py /home/user/Yonghoon-DEM-DFT

출력 (이 폴더 · x 모드): rebuild_run_vs_v3.diff · rebuild_harness_vs_v3.diff · 각 .meta.txt (두 입력의 sha256 · 바이트 · 줄 수 · 출력 sha · 바이트 · +/- 줄 수).
"""
from __future__ import annotations

import datetime
import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3_COMMIT = "b447eb7e"
V3_COMMIT_FULL = "b447eb7e9afb394f672f0fb4dc238a246459e83a"   # 요청서 v3 의 요청 커밋 (rev-parse 로 다시 확인한다)
PAIRS = [("rebuild_run_vs_v3", "bms-balancing/scripts/reil_c4_env_rebuild_run.py",
          "81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3", "실행기"),
         ("rebuild_harness_vs_v3", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py",
          "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e", "하네스")]


def main() -> int:
    repo = Path(sys.argv[1])
    full = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "rev-parse", "--verify", f"{V3_COMMIT}^{{commit}}"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if full != V3_COMMIT_FULL:
        print(f"{V3_COMMIT} 가 고정한 요청 커밋 {V3_COMMIT_FULL} 이 아니다 ({full}) — 쓰지 않는다", file=sys.stderr)
        return 1
    for name, rel, v3_sha, what in PAIRS:
        a_b = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "show", f"{V3_COMMIT_FULL}:{rel}"], capture_output=True, check=True).stdout
        if hashlib.sha256(a_b).hexdigest() != v3_sha:
            print(f"{rel}: {V3_COMMIT} 의 바이트가 v3 고정값과 다르다 — 쓰지 않는다", file=sys.stderr)
            return 1
        b_b = (repo / rel).read_bytes()
        head = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "rev-parse", "--verify", "HEAD^{commit}"], capture_output=True, text=True,
                              check=True).stdout.strip()
        h_b = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "show", f"{head}:{rel}"], capture_output=True).stdout
        state = f"작업트리 = HEAD {head[:12]} 의 blob (커밋됨)" if h_b == b_b else f"작업트리 ≠ HEAD {head[:12]} 의 blob (미커밋)"
        a, b = a_b.decode("utf-8").splitlines(keepends=True), b_b.decode("utf-8").splitlines(keepends=True)
        a_name, b_name = f"{V3_COMMIT}:{rel}", f"작업트리:{rel}"
        out = "".join(difflib.unified_diff(a, b, a_name, b_name)).encode("utf-8")
        with open(HERE / f"{name}.diff", "xb") as f:
            f.write(out)
        lines = out.decode("utf-8").splitlines()
        plus = sum(1 for ln in lines if ln.startswith("+"))
        minus = sum(1 for ln in lines if ln.startswith("-"))
        meta = [f"kind: 재구축 {what} v3 (요청 v3 커밋 {V3_COMMIT} 의 git 객체 · {v3_sha[:8]}…) 대비 이 세대 v4 ({state} · 원장 §193 · §194 · 2 차 주 세션 "
                f"검토 MS-1–3) — 검토용",
                f"call: difflib.unified_diff(<a 줄들 (keepends)>, <b 줄들 (keepends)>, \"{a_name}\", \"{b_name}\") → \"\".join → utf-8 · x 모드",
                f"argv: /usr/bin/python3.11 -I -B <시험 폴더>/make_diffs.py {repo}",
                "cwd: <시험 폴더> = /tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_v4_selftest",
                f"utc: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
                f"in_a: git --no-optional-locks show {V3_COMMIT_FULL}:{rel} · sha256 {hashlib.sha256(a_b).hexdigest()} · {len(a_b)} B · {len(a)} 줄",
                f"in_b: {rel} ({state}) · sha256 {hashlib.sha256(b_b).hexdigest()} · {len(b_b)} B · {len(b)} 줄",
                f"out_sha256: {hashlib.sha256(out).hexdigest()}",
                f"out_bytes: {len(out)} · {len(lines)} 줄 (+ 로 시작 {plus} · - 로 시작 {minus} — 머리 두 줄 포함)"]
        with open(HERE / f"{name}.meta.txt", "x", encoding="utf-8") as f:
            f.write("\n".join(meta) + "\n")
        print(f"{name}: {len(out)} B · {len(lines)} 줄 (+{plus} −{minus})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
