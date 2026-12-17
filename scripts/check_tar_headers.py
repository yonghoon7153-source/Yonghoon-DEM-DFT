#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""리포에 커밋되는 tar 묶음의 헤더 이름 칸 (소유자 · 그룹) 이 비었는가.

    python3 scripts/check_tar_headers.py            # 이 리포 (git 색인)
    python3 scripts/check_tar_headers.py --json     # 같은 결과를 JSON 으로
    python3 scripts/test_check_tar_headers.py       # 시험

═══ 계기 (원장 `SELF-249` · 2026-12-17) ═══

W1H 회수 원본 TGZ 의 tar 헤더에 계정 이름이 있었다 (Codex `HSEAL-P101`).  같은 방법으로 리포를 훑으니
커밋된 tar 묶음 55 개 중 40 개의 헤더 소유자 · 그룹 칸에 계정 이름이 있었다.  반입 위생 검사가 파일 본문 ·
이름만 보고 헤더를 안 봤기 때문이다.  리포는 공개다.
1저자 12-17 Q2 *"권고대로"* = 새로 넣는 묶음만 막는다 (시험 먼저) · 기존 40 개는 예외 목록으로 그대로 둔다
(봉인 · 지문이 걸린 증거이고 git 이력에 이미 있다 · 이력 재작성 없음).

═══ 규칙 ═══

  - 대상 = git 색인 (`git ls-files -s`) 의 일반 파일 중 이름이 .tar · .tgz · .tar.gz · .tbz2 · .tar.bz2 ·
    .txz · .tar.xz 로 끝나는 것 (대소문자 무시).  내용은 **색인의 blob** 을 읽는다 (커밋될 바이트).
    심볼릭 링크 · 하위 모듈은 건너뛴다.
  - 멤버의 uname · gname 이 하나라도 비어 있지 않으면 위반 ("root" 도 — 중립 = 이름 칸 비움).
    uid · gid 숫자는 보지 않는다 (이름이 아님).  읽지 못하는 묶음도 위반 (닫힌 쪽).
  - 예외 = `docs/reviews/tar_header_exceptions.tsv` 의 (경로, blob) 쌍이 **둘 다** 같을 때만.
    같은 경로라도 blob 이 바뀌면 (다시 묶음) 예외가 아니다.  낡은 줄 (파일 없음 · blob 바뀜) 은 알리기만.
  - 출력 · 결과 어디에도 이름 값을 쓰지 않는다 (경로 · 개수 · 오류 형 이름만).
  - rc 0 = 위반 없음 · 1 = 위반 · 2 = 예외 목록 형식 오류 · git 리포를 못 읽음.

새 묶음을 만들 때: `tar --owner=0 --group=0 --numeric-owner -czf …` (GNU tar) 또는 파이썬
`tarfile` 의 `filter` 로 `uname = gname = ""` · `uid = gid = 0`.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

TAR_SUFFIXES = (".tar", ".tgz", ".tar.gz", ".tbz2", ".tar.bz2", ".txz", ".tar.xz")
EXCEPTIONS_REL = "docs/reviews/tar_header_exceptions.tsv"
_BLOB_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_REGULAR_MODES = ("100644", "100755")


class RepoError(RuntimeError):
    """git 색인을 읽지 못함 (rc 2)."""


def _git(root: Path, *args: str) -> bytes:
    #  저장소를 고르는 GIT_* 변수를 지운다 — 다른 저장소를 가리키는 셸에서 불려도 --root 만 읽는다
    #  (scripts/check_all.sh 첫머리와 같은 뜻).
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, env=env)
    if r.returncode != 0:
        msg = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise RepoError(f"git {args[0]} 실패 (rc {r.returncode}): {msg[0] if msg else ''}")
    return r.stdout


def is_tar_name(path: str) -> bool:
    return path.lower().endswith(TAR_SUFFIXES)


def tracked_tarballs(root: Path) -> list[tuple[str, str]]:
    """[(경로, blob)] — 색인의 일반 파일 중 tar 이름인 것 (경로 순)."""
    out = _git(root, "ls-files", "-s", "-z")
    rows: list[tuple[str, str]] = []
    for ent in out.split(b"\0"):
        if not ent:
            continue
        meta, _, path_b = ent.partition(b"\t")
        parts = meta.decode("ascii", "replace").split()
        if len(parts) != 3:
            raise RepoError("ls-files 줄 꼴이 다름")
        mode, blob, _stage = parts
        path = path_b.decode("utf-8", "surrogateescape")
        if mode not in _REGULAR_MODES or not is_tar_name(path):
            continue
        rows.append((path, blob))
    rows.sort()
    return rows


def load_exceptions(path) -> dict[str, tuple[str, str]]:
    """{경로: (blob, 이유)} · 형식이 어긋나면 ValueError (닫힌 쪽).  파일이 없으면 빈 목록."""
    p = Path(path)
    if not p.is_file():
        return {}
    rows: dict[str, tuple[str, str]] = {}
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 3:
            raise ValueError(f"{p.name}:{n} 칸 수 {len(cols)} (경로 · blob · 이유 = 3)")
        rel, blob, reason = cols
        if not rel or rel.startswith("/") or "\\" in rel or ".." in rel.split("/") or rel != rel.strip():
            raise ValueError(f"{p.name}:{n} 경로 꼴이 틀림")
        if not _BLOB_RE.match(blob):
            raise ValueError(f"{p.name}:{n} blob 꼴이 틀림 (소문자 16 진 40 · 64 자)")
        if not reason.strip():
            raise ValueError(f"{p.name}:{n} 이유가 빔")
        if rel in rows:
            raise ValueError(f"{p.name}:{n} 같은 경로가 두 번")
        rows[rel] = (blob, reason)
    return rows


def count_named(data: bytes) -> tuple[int, int, str | None]:
    """(멤버 수, 이름 칸이 빈 것이 아닌 멤버 수, 읽기 오류 형 이름 또는 None).  이름 값은 돌려주지 않는다."""
    members = named = 0
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tf:
            for m in tf:
                members += 1
                if m.uname or m.gname:
                    named += 1
    except Exception as exc:  # ReadError · EOFError · zlib · lzma · OSError — 못 읽으면 위반 (닫힌 쪽)
        return members, named, type(exc).__name__
    return members, named, None


def scan(root, exceptions_path=None) -> dict:
    root = Path(root)
    exc_path = Path(exceptions_path) if exceptions_path is not None else root / EXCEPTIONS_REL
    exceptions = load_exceptions(exc_path)
    tars = tracked_tarballs(root)
    present = dict(tars)
    res: dict = {"tarballs": len(tars), "clean": [], "exempt": [], "violations": [],
                 "stale_exceptions": [], "exceptions_listed": len(exceptions)}
    for rel, blob in tars:
        ex = exceptions.get(rel)
        if ex is not None and ex[0] == blob:
            res["exempt"].append(rel)            # 기존 묶음 · 그대로 (읽지 않음)
            continue
        members, named, err = count_named(_git(root, "cat-file", "blob", blob))
        if err is None and named == 0:
            res["clean"].append(rel)
            continue
        res["violations"].append({"path": rel, "blob": blob, "members": members, "named": named,
                                  "error": err, "exception_blob_mismatch": ex is not None})
    for rel, (blob, _reason) in sorted(exceptions.items()):
        if rel not in present:
            res["stale_exceptions"].append({"path": rel, "reason": "missing"})
        elif present[rel] != blob:
            res["stale_exceptions"].append({"path": rel, "reason": "blob_changed"})
    return res


def _print_text(res: dict) -> None:
    print(f"tar 헤더 검사 — 묶음 {res['tarballs']} 개 · 깨끗 {len(res['clean'])} · "
          f"예외 {len(res['exempt'])} (SELF-249 기존 묶음) · 위반 {len(res['violations'])}")
    for v in res["violations"]:
        why = (f"읽기 실패 ({v['error']})" if v["error"]
               else f"이름 있는 헤더 {v['named']} / {v['members']} 멤버")
        tail = " · 예외 목록과 blob 다름" if v["exception_blob_mismatch"] else ""
        print(f"  ✗ {v['path']} — {why}{tail}")
    for s in res["stale_exceptions"]:
        what = "파일 없음" if s["reason"] == "missing" else "blob 바뀜"
        print(f"  · 예외 목록 낡음: {s['path']} ({what})")
    if res["violations"]:
        print("✗ 위반 — 새 묶음은 이름 칸을 비워 다시 만든다 (tar --owner=0 --group=0 --numeric-owner)")
    else:
        print("✓ 위반 없음")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="커밋되는 tar 묶음의 헤더 이름 칸 검사 (SELF-249)")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[1]),
                    help="git 리포 뿌리 (기본 = 이 스크립트의 리포)")
    ap.add_argument("--exceptions", default=None,
                    help=f"예외 목록 (기본 = <root>/{EXCEPTIONS_REL})")
    ap.add_argument("--json", action="store_true", help="결과를 JSON 으로")
    a = ap.parse_args(argv)
    try:
        res = scan(a.root, a.exceptions)
    except ValueError as exc:
        print(f"✗ 예외 목록 형식 오류: {exc}", file=sys.stderr)
        return 2
    except (RepoError, OSError) as exc:
        print(f"✗ git 리포를 읽지 못함: {exc}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        _print_text(res)
    return 1 if res["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
