"""v2 (요청 커밋 f66aa5dd 의 재구축 실행기 · 하네스 바이트) 대비 이 세대 (작업트리 · 미커밋) diff — 검토용 (앞 세대 근거 폴더 make_diffs.py 의 꼴).
저장소는 읽기만 한다 (v2 바이트 = `git --no-optional-locks show f66aa5dd:<경로>` · 고정 sha 와 같아야 한다).

  /usr/bin/python3.11 -I -B make_diffs.py /home/user/Yonghoon-DEM-DFT

출력 (이 폴더 · x 모드): rebuild_run_vs_v2.diff · rebuild_harness_vs_v2.diff · 각 .meta.txt (두 입력의 sha256 · 바이트 · 줄 수 · 출력 sha · 바이트 · +/- 줄 수).
"""
from __future__ import annotations

import datetime
import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2_COMMIT = "f66aa5dd"
V2_COMMIT_FULL = "f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9"   # 요청서 v2 의 요청 커밋 (rev-parse 로 다시 확인한다)
PAIRS = [("rebuild_run_vs_v2", "bms-balancing/scripts/reil_c4_env_rebuild_run.py",
          "8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5", "실행기"),
         ("rebuild_harness_vs_v2", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py",
          "19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8", "하네스")]


def main() -> int:
    repo = Path(sys.argv[1])
    full = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "rev-parse", "--verify", f"{V2_COMMIT}^{{commit}}"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if full != V2_COMMIT_FULL:
        print(f"{V2_COMMIT} 가 고정한 요청 커밋 {V2_COMMIT_FULL} 이 아니다 ({full}) — 쓰지 않는다", file=sys.stderr)
        return 1
    for name, rel, v2_sha, what in PAIRS:
        a_b = subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "show", f"{V2_COMMIT_FULL}:{rel}"], capture_output=True, check=True).stdout
        if hashlib.sha256(a_b).hexdigest() != v2_sha:
            print(f"{rel}: {V2_COMMIT} 의 바이트가 v2 고정값과 다르다 — 쓰지 않는다", file=sys.stderr)
            return 1
        b_b = (repo / rel).read_bytes()
        a, b = a_b.decode("utf-8").splitlines(keepends=True), b_b.decode("utf-8").splitlines(keepends=True)
        a_name, b_name = f"{V2_COMMIT}:{rel}", f"작업트리:{rel}"
        out = "".join(difflib.unified_diff(a, b, a_name, b_name)).encode("utf-8")
        with open(HERE / f"{name}.diff", "xb") as f:
            f.write(out)
        lines = out.decode("utf-8").splitlines()
        plus = sum(1 for ln in lines if ln.startswith("+"))
        minus = sum(1 for ln in lines if ln.startswith("-"))
        meta = [f"kind: 재구축 {what} v2 (요청 커밋 {V2_COMMIT} 의 git 객체 · {v2_sha[:8]}…) 대비 이 세대 (작업트리 · 미커밋 · 원장 §188 · §189) — 검토용",
                f"call: difflib.unified_diff(<a 줄들 (keepends)>, <b 줄들 (keepends)>, \"{a_name}\", \"{b_name}\") → \"\".join → utf-8 · x 모드",
                f"argv: /usr/bin/python3.11 -I -B <시험 폴더>/make_diffs.py {repo}",
                "cwd: <시험 폴더> = /tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_v3_selftest",
                f"utc: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
                f"in_a: git --no-optional-locks show {V2_COMMIT_FULL}:{rel} · sha256 {hashlib.sha256(a_b).hexdigest()} · {len(a_b)} B · {len(a)} 줄",
                f"in_b: {rel} (작업트리) · sha256 {hashlib.sha256(b_b).hexdigest()} · {len(b_b)} B · {len(b)} 줄",
                f"out_sha256: {hashlib.sha256(out).hexdigest()}",
                f"out_bytes: {len(out)} · {len(lines)} 줄 (+ 로 시작 {plus} · - 로 시작 {minus} — 머리 두 줄 포함)"]
        with open(HERE / f"{name}.meta.txt", "x", encoding="utf-8") as f:
            f.write("\n".join(meta) + "\n")
        print(f"{name}: {len(out)} B · {len(lines)} 줄 (+{plus} −{minus})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
