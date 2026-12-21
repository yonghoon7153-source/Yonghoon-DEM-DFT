#!/usr/bin/env python3
"""sync_drive.py — 6컷 만화·브리핑·ready_for_codex.json을 Google Drive 폴더(국장-반등데스크/YYYY-MM-DD)로 동기화.

1순위: 로컬 Google Drive Desktop 마운트(G:\\내 드라이브\\국장-반등데스크\\<date>) — 즉시 동기화 · API 쿼터 제한 없음
2순위: gdrive CLI (로컬 마운트가 없을 때 폴백)
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMICS_DIR = ROOT / "data" / "comics"
US_COMICS_DIR = ROOT / "data" / "us" / "comics"
DRIVE_ROOT_CANDIDATES = [
    Path(r"G:\내 드라이브\국장-반등데스크"),
    Path(r"G:\My Drive\국장-반등데스크"),
]


def _find_local_drive_root() -> Path | None:
    for cand in DRIVE_ROOT_CANDIDATES:
        if cand.parent.exists():
            cand.mkdir(parents=True, exist_ok=True)
            return cand
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="국장·미장 반등데스크 Google Drive 동기화")
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--market", choices=("kr", "us"), default="kr", help="kr 또는 us")
    args = parser.parse_args()

    base_comics = US_COMICS_DIR if args.market == "us" else COMICS_DIR
    day_dir = base_comics / args.date
    if not day_dir.is_dir():
        print(f"오류: 날짜 폴더가 없습니다: {day_dir}", file=sys.stderr)
        return 1

    files = [
        day_dir / f"{args.date}_6cut_comic.jpg",
        day_dir / f"briefing_{args.date}.json",
        day_dir / "ready_for_codex.json",
    ]
    missing = [p.name for p in files if not p.is_file() or p.stat().st_size == 0]
    if missing:
        print(f"오류: 필수 동기화 파일 누락 ({day_dir}): {', '.join(missing)}", file=sys.stderr)
        return 1
    existing = files

    drive_root = _find_local_drive_root()
    if drive_root is not None:
        dst_dir = (drive_root / "US" / args.date) if args.market == "us" else (drive_root / args.date)
        dst_dir.mkdir(parents=True, exist_ok=True)
        synced = []
        for src in existing:
            dst = dst_dir / src.name
            shutil.copy2(src, dst)
            synced.append({"file": src.name, "bytes": dst.stat().st_size, "target": str(dst)})
        print(json.dumps({"mode": "google_drive_desktop", "market": args.market, "date": args.date, "synced": synced}, ensure_ascii=False))
        return 0

    # P1-08: Never fake-succeed without actually uploading when local Drive mount is missing!
    print(
        f"오류: 로컬 Google Drive 마운트(G:\\내 드라이브\\국장-반등데스크)를 찾을 수 없어 "
        f"{args.market.upper()} {args.date} 파일을 동기화하지 못했습니다.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
