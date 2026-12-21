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
    existing = [p for p in files if p.exists()]
    if not existing:
        print(f"오류: 동기화할 파일이 없습니다: {day_dir}", file=sys.stderr)
        return 1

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

    # Fallback: gdrive CLI
    parent_id = "1dmyHu39L3v58nKftmhZpOVsflXP5NDxY"
    res = subprocess.run(
        ["gdrive", "readonly", "search", f"'{parent_id}' in parents and name='{args.date}' and trashed=false"],
        capture_output=True,
        text=True,
    )
    print(res.stdout or res.stderr)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
