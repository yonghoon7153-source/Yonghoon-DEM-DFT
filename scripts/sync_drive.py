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
RE_COMICS_DIR = ROOT / "data" / "re" / "comics"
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
    parser = argparse.ArgumentParser(description="국장·미장·부동산 데스크 Google Drive 동기화")
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--market", choices=("kr", "us", "re"), default="kr", help="kr, us 또는 re")
    args = parser.parse_args()

    if args.market == "us":
        base_comics = US_COMICS_DIR
    elif args.market == "re":
        base_comics = RE_COMICS_DIR
    else:
        base_comics = COMICS_DIR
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
    # R2-P1-03 (R3): ready_for_codex.json 필수 해시·run_id 존재 및 실제 파일·활성 릴리스 일치 엄격 검증!
    if args.market == "re":
        import hashlib
        try:
            ready_obj = json.loads((day_dir / "ready_for_codex.json").read_text(encoding="utf-8-sig"))
        except Exception as exc:
            print(f"오류: ready_for_codex.json 파싱 실패: {exc}", file=sys.stderr)
            return 1
        if not isinstance(ready_obj, dict):
            print("오류: ready_for_codex.json이 객체가 아닙니다.", file=sys.stderr)
            return 1
        exp_b = str(ready_obj.get("briefing_sha256") or "").strip().lower()
        exp_c = str(ready_obj.get("comic_sha256") or "").strip().lower()
        ready_rid = ready_obj.get("run_id")
        if len(exp_b) != 64 or len(exp_c) != 64:
            print("오류: RE ready_for_codex.json에 필수 SHA-256 필드(briefing_sha256/comic_sha256)가 누락되었습니다.", file=sys.stderr)
            return 1
        if type(ready_rid) is not int or ready_rid <= 0:
            print(f"오류: RE ready_for_codex.json에 유효한 run_id가 누락되었습니다: {ready_rid!r}", file=sys.stderr)
            return 1
        act_b = hashlib.sha256((day_dir / f"briefing_{args.date}.json").read_bytes()).hexdigest().lower()
        act_c = hashlib.sha256((day_dir / f"{args.date}_6cut_comic.jpg").read_bytes()).hexdigest().lower()
        if exp_b != act_b:
            print(f"오류: RE ready briefing_sha256 불일치 (ready={exp_b[:12]} != actual={act_b[:12]})", file=sys.stderr)
            return 1
        if exp_c != act_c:
            print(f"오류: RE ready comic_sha256 불일치 (ready={exp_c[:12]} != actual={act_c[:12]})", file=sys.stderr)
            return 1
        # R2-P1-03 (R4): 활성 릴리스 필수 파일(release.json·briefing.json)·승격 표식·날짜·run_id·SHA-256 필수 검증 (누락 시 생략 금지!)
        if (ROOT / "data" / "re" / ".release_promoting").exists():
            print("오류: RE 릴리스 승격 진행 중 또는 미복구 상태(.release_promoting 존재) — 동기화 차단", file=sys.stderr)
            return 1
        latest_rel = ROOT / "data" / "re" / "latest" / "release.json"
        latest_b = ROOT / "data" / "re" / "latest" / "briefing.json"
        if not latest_rel.is_file() or latest_rel.stat().st_size == 0:
            print(f"오류: RE 활성 릴리스 매니페스트 누락 ({latest_rel})", file=sys.stderr)
            return 1
        if not latest_b.is_file() or latest_b.stat().st_size == 0:
            print(f"오류: RE 활성 릴리스 브리핑 누락 ({latest_b})", file=sys.stderr)
            return 1
        try:
            lman = json.loads(latest_rel.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            print(f"오류: RE 활성 릴리스 매니페스트 파싱 실패: {exc}", file=sys.stderr)
            return 1
        if not isinstance(lman, dict):
            print("오류: RE 활성 릴리스 매니페스트가 유효한 객체(dict)가 아닙니다.", file=sys.stderr)
            return 1
        if str(lman.get("as_of_date") or "").strip() != args.date:
            print(f"오류: RE 활성 릴리스 날짜({lman.get('as_of_date')!r}) != 동기화 대상 날짜({args.date!r})", file=sys.stderr)
            return 1
        if lman.get("run_id") != ready_rid:
            print(f"오류: RE ready run_id({ready_rid}) != 활성 릴리스 run_id({lman.get('run_id')})", file=sys.stderr)
            return 1
        latest_b_sha = hashlib.sha256(latest_b.read_bytes()).hexdigest().lower()
        if latest_b_sha != exp_b:
            print(f"오류: RE ready briefing_sha256({exp_b[:12]}) != latest/briefing.json({latest_b_sha[:12]})", file=sys.stderr)
            return 1
        ptr_path = ROOT / "data" / "re" / "current_release.json"
        if ptr_path.is_file():
            try:
                ptr_obj = json.loads(ptr_path.read_text(encoding="utf-8-sig"))
            except Exception as exc:
                print(f"오류: RE current_release.json 파싱 실패: {exc}", file=sys.stderr)
                return 1
            if not isinstance(ptr_obj, dict) or ptr_obj.get("run_id") != ready_rid or str(ptr_obj.get("as_of_date") or "").strip() != args.date:
                print(f"오류: RE current_release.json 불일치 ({ptr_obj!r})", file=sys.stderr)
                return 1
    existing = files

    drive_root = _find_local_drive_root()
    if drive_root is not None:
        if args.market == "us":
            dst_dir = drive_root / "US" / args.date
        elif args.market == "re":
            dst_dir = drive_root / "RE" / args.date
        else:
            dst_dir = drive_root / args.date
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
