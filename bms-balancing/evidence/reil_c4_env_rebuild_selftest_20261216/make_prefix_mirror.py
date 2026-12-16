"""RED 기록용 코드 거울 — 고치기 전 판의 실행기 · 하네스 바이트를 그대로 되살린 거울을 만든다 (sandbox_lib.make_mirror 위 · 저장소는 읽기만 ·
git 은 --no-optional-locks).

  /usr/bin/python3.11 -I -B make_prefix_mirror.py /home/user/Yonghoon-DEM-DFT <빈 폴더 또는 없는 폴더> {s10p2c|s10p2|t75|v2}

- s10p2c: 3 차 (주 세션 결정 D-a · D-c) 를 고치기 전 판 = 보존 커밋 39c3ef9d (2 차 실행기 · 주 세션이 만듦 · 부모 aefc9cc2 · 실행 승인 아님)
  의 실행기 · 하네스 바이트 (sha256 f637b8d1… · 55e48f5c…). RED: selftest_runner.py --code-root <폴더> --only T77a,T77b,T77d,T77e
- s10p2: 본 세션 검토 묶음 (S10-P2 · P2b · P3 · P4 · PC-1) 을 고치기 전 판 = 보존 커밋 aefc9cc2 (Stop 훅 보존용 · 실행 승인 아님 · 본 세션이 만듦) 의
  실행기 · 하네스 바이트 (`git show aefc9cc2:<경로>` · sha256 3c6c583d… · 55e48f5c…). RED: selftest_runner.py --code-root <폴더> --only T27c,T76a,…,T80b
- t75: 자체 검토 (게시 뒤 index 맞춤) 를 고치기 전 판 = 위 aefc9cc2 실행기에서 자체 검토 고침 7 곳을 거꾸로 되돌린 바이트 (sha256 831ed5ce…) ·
  하네스는 aefc9cc2 그대로. RED: --only T75a,T75b (앞 판의 이 도구는 작업트리에서 되돌렸다 — 작업트리가 바뀌어 이제는 보존 커밋에서 되돌린다)
- v2: 요청 v2 커밋 f66aa5dd 의 바이트 (sandbox_lib target v2 · 고정값 대조). PC-1 이 v2 에도 있는지 (RED): --only T80a,T80b
거울의 다른 파일 (v3 코드 · 대조기 · 프로필 · 게이트 · env_profile · 옛 봉인) 은 작업트리 바이트 (sandbox_lib 고정값 대조). 되살린 실행기 · 하네스의
sha256 이 기대와 바이트까지 같을 때만 rc 0 (다르면 rc 1 · 거울을 쓰지 말 것).
"""
from __future__ import annotations

import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sandbox_lib", HERE / "sandbox_lib.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
RUN, HAR = L.NEW_RUN, L.NEW_HAR
PRESERVE = "aefc9cc2c7cee7d89af1357daf089006d6d8b870"      # 본 세션의 Stop 훅 보존 커밋 (부모 0353801 · 실행기 · 하네스 두 파일만)
PRESERVE_R3 = "39c3ef9dcefe885cbbd467ac249d841fc0ff8b5c"   # 본 세션의 2 차 보존 커밋 (부모 aefc9cc2 · 2 차 실행기 f637b8d1 · 실행 승인 아님)
WANT = {"s10p2c": {RUN: "f637b8d1466ce5cf894a7e118cf6382b8aad4ecb6ae12935304b93e360f15af8",
                   HAR: "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e"},
        "s10p2": {RUN: "3c6c583d71c58bdd2d7bee5a6add009fb3196bf6bb96dcd10929558782c231ac",
                  HAR: "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e"},
        "t75": {RUN: "831ed5cefe2187df3cb3519eaf8b13259eea07cc613e01b77b6fbf02da297cd0",
                HAR: "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e"},
        "v2": dict(L.V2_PINNED)}

#: 자체 검토 고침 7 곳 (3c6c583d → 831ed5ce · 앞 판 make_prefix_mirror.py 0c4f69b1… 의 REVERSE 그대로)
REVERSE_T75 = [
    ("    `commit-tree -S` 로 `git commit` 과 맞춘다. (자체 검토) 게시는 게시 뒤 두 단계 (실제 index 맞춤 · HEAD 확인) 몫까지 10 s 가 남았을 때만 하고,\n"
     "    게시한 뒤의 두 단계는 남은 시간으로 건너뛰지 않는다 — 건너뛰면 실제 index 에 'E2 삭제' 가 스테이지된 채 남는다.\n",
     "    `commit-tree -S` 로 `git commit` 과 맞춘다.\n"),
    ("    다시 본다 — 게시 (update-ref) 는 게시 뒤 두 단계 몫까지 10 s · 게시한 뒤의 두 단계 (reset · HEAD 확인) 는 시간으로 건너뛰지 않는다 (정체는 본다).\n"
     "    plumbing 이라 git 훅은 돌지 않는다.",
     "    다시 본다. plumbing 이라 git 훅은 돌지 않는다."),
    ("    def guard(name: str, need: float | None) -> None:\n"
     "        left = min(run.group_left(), run.total_left())               # CE-B5 — 그 단계 바로 앞에서 다시 잰다\n"
     "        if need is not None and left < need:\n"
     "            c[\"skipped_reason\"] = (f\"S10 또는 전체 배정이 {need:g} s 미만 남음 ({left:.2f} s · git {name} 앞) — 시작하지 않음 \"\n",
     "    def guard(name: str) -> None:\n"
     "        left = min(run.group_left(), run.total_left())               # CE-B5 — 그 단계 바로 앞에서 다시 잰다\n"
     "        if left < 5.0:\n"
     "            c[\"skipped_reason\"] = (f\"S10 또는 전체 배정이 5 s 미만 남음 ({left:.2f} s · git {name} 앞) — 시작하지 않음 \"\n"),
    ("    def step(name: str, *args, ok=(0,), need: float | None = 5.0, **kw):\n"
     "        \"\"\"need = 시작에 필요한 남은 몫 (s). None = 시간으로 건너뛰지 않음 (게시 뒤 두 단계 — 아래 update-ref 의 주석).\"\"\"\n"
     "        guard(name, need)\n",
     "    def step(name: str, *args, ok=(0,), **kw):\n"
     "        guard(name)\n"),
    ("    # 자체 검토 (v3 판 · 2026-12-16): 게시는 게시 뒤 두 단계 (실제 index 맞춤 reset · HEAD 확인) 몫까지 (5 s × 2 = 10 s) 남았을 때만 한다. 게시한 뒤의\n"
     "    # 두 단계는 남은 시간으로 건너뛰지 않는다 — 건너뛰면 가지에는 E2 가 있는데 실제 index 에는 없어 'E2 삭제' 가 스테이지된 채 남는다 (다음 `git commit`\n"
     "    # 이 E2 를 지운다). 소유 정체 확인 (CE-B1) 은 그대로 한다.\n"
     "    try:\n"
     "        step(\"update-ref\", \"update-ref\", \"-m\", \"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)\", branch, new, head_before, need=10.0)\n",
     "    try:\n"
     "        step(\"update-ref\", \"update-ref\", \"-m\", \"REIL C4-ENV 재구축 S10 (E2 만 · 기대 HEAD 대조)\", branch, new, head_before)\n"),
    ("    step(\"reset\", \"reset\", \"-q\", new, \"--\", E_rel, need=None)          # 실제 index",
     "    step(\"reset\", \"reset\", \"-q\", new, \"--\", E_rel)                     # 실제 index"),
    ("    head_after = step(\"rev-parse HEAD\", \"rev-parse\", \"HEAD\", need=None).stdout.strip()",
     "    head_after = step(\"rev-parse HEAD\", \"rev-parse\", \"HEAD\").stdout.strip()"),
]


def show(repo: Path, rev: str, rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), "--no-optional-locks", "show", f"{rev}:{rel}"], capture_output=True, check=True).stdout


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[3] not in WANT:
        print(__doc__, file=sys.stderr)
        return 2
    repo, dst, mode = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), sys.argv[3]
    if dst.exists() and any(dst.iterdir()):
        print(f"{dst} 가 비어 있지 않다 — 만들지 않는다", file=sys.stderr)
        return 2
    dst.mkdir(parents=True, exist_ok=True)
    if mode == "v2":
        L.make_mirror(repo, dst, target="v2")                              # v2 바이트 · 고정값 대조 (sandbox_lib)
    else:
        L.make_mirror(repo, dst)                                           # 다른 파일 = 작업트리 바이트 (고정값 대조) · 대상 둘은 아래에서 바꾼다
        rev = PRESERVE_R3 if mode == "s10p2c" else PRESERVE
        run_b, har_b = show(repo, rev, RUN), show(repo, rev, HAR)
        if mode == "t75":
            t = run_b.decode("utf-8")
            for old, new in REVERSE_T75:
                n = t.count(old)
                if n != 1:
                    print(f"되돌릴 원문이 {n} 번 나온다 — {old[:70]!r}", file=sys.stderr)
                    return 1
                t = t.replace(old, new)
            run_b = t.encode("utf-8")
        (dst / RUN).write_bytes(run_b)
        (dst / HAR).write_bytes(har_b)
    got = {rel: hashlib.sha256((dst / rel).read_bytes()).hexdigest() for rel in (RUN, HAR)}
    same = got == WANT[mode]
    for rel in (RUN, HAR):
        print(f"{mode}: {rel} sha256 {got[rel]} · 기대 {WANT[mode][rel]} · {'같음' if got[rel] == WANT[mode][rel] else '다름'}")
    if mode != "v2":
        print(f"출처: git show {rev[:12]}:<경로> (보존 커밋 · 읽기만){' + 자체 검토 고침 7 곳 되돌림' if mode == 't75' else ''}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
