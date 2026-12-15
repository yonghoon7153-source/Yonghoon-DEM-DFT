"""v3 실행기 · 하네스 대비 재구축 실행기 · 하네스 diff (검토용 · v3 근거 폴더 make_diffs_v3.py 의 꼴) — 저장소는 읽기만 한다.

  /usr/bin/python3.11 -I -B make_diffs.py /home/user/Yonghoon-DEM-DFT

출력 (이 폴더 · x 모드): rebuild_run_vs_v3.diff · rebuild_harness_vs_v3.diff · 각 .meta.txt (두 입력의 sha256 · 줄 수 · 출력 sha · 바이트 · +/- 줄 수).
"""
from __future__ import annotations

import datetime
import difflib
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = [("rebuild_run_vs_v3", "bms-balancing/scripts/reil_c4_env_reseal_run.py", "bms-balancing/scripts/reil_c4_env_rebuild_run.py",
          "v3 실행기 (커밋된 바이트 · 5641fb00…) 대비 재구축 실행기 (작업트리 · 미커밋)"),
         ("rebuild_harness_vs_v3", "bms-balancing/scripts/reil_c4_env_reseal_harness.py", "bms-balancing/scripts/reil_c4_env_rebuild_harness.py",
          "v3 하네스 (커밋된 바이트 · 40936220…) 대비 재구축 하네스 (작업트리 · 미커밋)")]


def main() -> int:
    repo = Path(sys.argv[1])
    for name, a_rel, b_rel, kind in PAIRS:
        a_b, b_b = (repo / a_rel).read_bytes(), (repo / b_rel).read_bytes()
        a, b = a_b.decode("utf-8").splitlines(keepends=True), b_b.decode("utf-8").splitlines(keepends=True)
        out = "".join(difflib.unified_diff(a, b, a_rel, b_rel)).encode("utf-8")
        with open(HERE / f"{name}.diff", "xb") as f:
            f.write(out)
        lines = out.decode("utf-8").splitlines()
        plus = sum(1 for ln in lines if ln.startswith("+"))
        minus = sum(1 for ln in lines if ln.startswith("-"))
        meta = [f"kind: {kind} — 검토용",
                f"call: difflib.unified_diff(<a 줄들 (keepends)>, <b 줄들 (keepends)>, \"{a_rel}\", \"{b_rel}\") → \"\".join → utf-8 · x 모드",
                f"argv: /usr/bin/python3.11 -I -B <시험 폴더>/make_diffs.py {repo}",
                "cwd: <시험 폴더> = /tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_selftest",
                f"utc: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
                f"in_a: {a_rel} · sha256 {hashlib.sha256(a_b).hexdigest()} · {len(a_b)} B · {len(a)} 줄",
                f"in_b: {b_rel} · sha256 {hashlib.sha256(b_b).hexdigest()} · {len(b_b)} B · {len(b)} 줄",
                f"out_sha256: {hashlib.sha256(out).hexdigest()}",
                f"out_bytes: {len(out)} · {len(lines)} 줄 (+ 로 시작 {plus} · - 로 시작 {minus} — 머리 두 줄 포함)"]
        with open(HERE / f"{name}.meta.txt", "x", encoding="utf-8") as f:
            f.write("\n".join(meta) + "\n")
        print(f"{name}: {len(out)} B · {len(lines)} 줄 (+{plus} −{minus})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
