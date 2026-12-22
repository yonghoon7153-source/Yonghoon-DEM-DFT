"""RED 기록용 코드 거울 — 고치기 전 판의 실행기 · 하네스 바이트를 그대로 되살린 거울을 만든다 (sandbox_lib.make_mirror 위 · 저장소는 읽기만 ·
git 은 --no-optional-locks). v4 판 2 차 (2026-12-21 · 하위 작업) — v3 근거 폴더의 이 파일 (sha256 0fa9d191… · 모드 s10p2c · s10p2 · t75 · v2) 을
이 세대에 맞게 다시 썼다: 모드는 둘 (ms_prev · ms4_prev — v4 판 3 차에 ms4_prev 를 더함 · 둘 다 쓸 수 있다) — v3 의 네 모드는 v3 보존 커밋 · v3
바이트용이라 이 세대에는 쓰지 않는다 (그 RED 는 v3 근거에 있다).

  /usr/bin/python3.11 -I -B make_prefix_mirror.py /home/user/Yonghoon-DEM-DFT <빈 폴더 또는 없는 폴더> ms_prev
  /usr/bin/python3.11 -I -B make_prefix_mirror.py /home/user/Yonghoon-DEM-DFT <빈 폴더 또는 없는 폴더> ms4_prev

- ms_prev: 주 세션 검토 MS-1 · MS-2 · MS-3 (검토 발견 아님 · 요청 전) 을 고치기 전 판 = 보존 커밋 d738c91b (주 세션이 만듦 · 실행 승인 아님 ·
  'Codex CF 지적 고침 첫 판 (주 세션 검토 전)') 의 실행기 · 하네스 바이트 (`git show d738c91b:<경로>` · sha256 270e721d… · c9e7219e…).
  RED: selftest_runner.py --code-root <폴더> --only T94,T107,T108,T109,T110,T111,T112,T113,T114 (README §4-2 · red_ms_prev.*)
- ms4_prev (v4 판 3 차): 주 세션 검토 MS-4 (검토 발견 아님 · 요청 전) 를 고치기 전 판 = 보존 커밋 c8ad40c9 (주 세션이 만듦 · 실행 승인 아님 · 하위
  작업의 2 차 판 실행기를 보존) 의 실행기 · 하네스 바이트 (`git show c8ad40c9:<경로>` · sha256 e35725d9… · c9e7219e…).
  RED: selftest_runner.py --code-root <폴더> --only T1a,T27,T115,T116,T117,T118 (README §4-3 · red_ms4_prev.* · T1a · T118 = 대조)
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
PRESERVE_V4 = "d738c91bbd28aff6a460e9e0380409a3f73aa41b"   # 주 세션의 보존 커밋 (v4 실행기 · 하네스 첫 판 · 주 세션 검토 전 · 실행 승인 아님)
PRESERVE_V4_2 = "c8ad40c9fd7b8c72a91a1e4f9122cdcf99784508"  # 주 세션의 보존 커밋 (v4 판 2 차 실행기 = 하위 작업 e35725d9 · MS-4 전 · 실행 승인 아님)
WANT = {"ms_prev": {RUN: "270e721d9edac96d8745d8e8fb6dffe118e970b87460cbc6e67269b983108ee4",
                    HAR: "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528"},
        "ms4_prev": {RUN: "e35725d91cc55f177c34a9558bf7ab8b453012c141c5359d95662467ef3289e2",
                     HAR: "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528"}}
REV = {"ms_prev": PRESERVE_V4, "ms4_prev": PRESERVE_V4_2}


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
    rev = REV[mode]
    run_b, har_b = show(repo, rev, RUN), show(repo, rev, HAR)
    got = {RUN: hashlib.sha256(run_b).hexdigest(), HAR: hashlib.sha256(har_b).hexdigest()}
    if got != WANT[mode]:                                                  # 쓰기 전에 대조 — 다르면 거울을 만들지 않는다
        for rel in (RUN, HAR):
            print(f"{mode}: {rel} git show {rev[:12]} sha256 {got[rel]} · 기대 {WANT[mode][rel]} · {'같음' if got[rel] == WANT[mode][rel] else '다름'}")
        print("되살린 바이트가 기대와 다르다 — 거울을 만들지 않는다", file=sys.stderr)
        return 1
    dst.mkdir(parents=True, exist_ok=True)
    L.make_mirror(repo, dst)                                               # 다른 파일 = 작업트리 바이트 (고정값 대조) · 대상 둘은 아래에서 바꾼다
    (dst / RUN).write_bytes(run_b)
    (dst / HAR).write_bytes(har_b)
    disk = {rel: hashlib.sha256((dst / rel).read_bytes()).hexdigest() for rel in (RUN, HAR)}
    same = disk == WANT[mode]
    for rel in (RUN, HAR):
        print(f"{mode}: {rel} sha256 {disk[rel]} · 기대 {WANT[mode][rel]} · {'같음' if disk[rel] == WANT[mode][rel] else '다름'}")
    print(f"출처: git show {rev[:12]}:<경로> (보존 커밋 · 읽기만) · 거울 {dst}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
