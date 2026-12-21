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

    # R2-P1-03 (R5): RE는 복사 전 단일 메모리 스냅샷으로 읽어 모든 메타·해시·내부 날짜·활성 릴리스 일치를 검증하고,
    # 복사 후 대상 해시 재검증 및 동시 승격 경쟁 상태까지 차단!
    verified_payloads: list[tuple[str, bytes]] | None = None
    re_expected_run_id: int | None = None
    re_expected_brief_sha: str | None = None
    re_expected_comic_sha: str | None = None

    if args.market == "re":
        import hashlib
        import os
        import tempfile

        if (ROOT / "data" / "re" / ".release_promoting").exists():
            print("오류: RE 릴리스 승격 진행 중 또는 미복구 상태(.release_promoting 존재) — 동기화 차단", file=sys.stderr)
            return 1

        # 1) 모든 소스 파일을 단일 스냅샷 바이트로 일괄 로드 (TOCTOU 세대 혼합 차단!)
        comic_bytes = (day_dir / f"{args.date}_6cut_comic.jpg").read_bytes()
        brief_bytes = (day_dir / f"briefing_{args.date}.json").read_bytes()
        ready_bytes = (day_dir / "ready_for_codex.json").read_bytes()

        try:
            ready_obj = json.loads(ready_bytes.decode("utf-8-sig"))
        except Exception as exc:
            print(f"오류: ready_for_codex.json 파싱 실패: {exc}", file=sys.stderr)
            return 1
        if not isinstance(ready_obj, dict):
            print("오류: ready_for_codex.json이 객체가 아닙니다.", file=sys.stderr)
            return 1

        ready_date = str(ready_obj.get("date") or "").strip()
        if ready_date != args.date:
            print(f"오류: RE ready date({ready_date!r}) != 동기화 대상 날짜({args.date!r})", file=sys.stderr)
            return 1

        exp_b = str(ready_obj.get("briefing_sha256") or "").strip().lower()
        exp_c = str(ready_obj.get("comic_sha256") or "").strip().lower()
        ready_rid = ready_obj.get("run_id")
        ready_tag = str(ready_obj.get("release_tag") or "").strip()
        if len(exp_b) != 64 or len(exp_c) != 64:
            print("오류: RE ready_for_codex.json에 필수 SHA-256 필드(briefing_sha256/comic_sha256)가 누락되었습니다.", file=sys.stderr)
            return 1
        if type(ready_rid) is not int or ready_rid <= 0:
            print(f"오류: RE ready_for_codex.json에 유효한 run_id가 누락되었습니다: {ready_rid!r}", file=sys.stderr)
            return 1
        if not ready_tag:
            print("오류: RE ready_for_codex.json에 release_tag가 누락되었습니다.", file=sys.stderr)
            return 1

        act_b = hashlib.sha256(brief_bytes).hexdigest().lower()
        act_c = hashlib.sha256(comic_bytes).hexdigest().lower()
        if exp_b != act_b:
            print(f"오류: RE ready briefing_sha256 불일치 (ready={exp_b[:12]} != actual={act_b[:12]})", file=sys.stderr)
            return 1
        if exp_c != act_c:
            print(f"오류: RE ready comic_sha256 불일치 (ready={exp_c[:12]} != actual={act_c[:12]})", file=sys.stderr)
            return 1

        # 공개 시트(sheet.jpg) 존재 및 동기화 만화와 바이트 해시 일치 필수!
        sheet_p = day_dir / "sheet.jpg"
        if not sheet_p.is_file() or hashlib.sha256(sheet_p.read_bytes()).hexdigest().lower() != exp_c:
            print("오류: RE 공개 시트(sheet.jpg) 누락 또는 comic_sha256 불일치", file=sys.stderr)
            return 1

        # 날짜별 브리핑 JSON 내부 as_of_date 검증
        try:
            day_b_obj = json.loads(brief_bytes.decode("utf-8-sig"))
        except Exception as exc:
            print(f"오류: RE 날짜별 브리핑 JSON 파싱 실패: {exc}", file=sys.stderr)
            return 1
        if not isinstance(day_b_obj, dict) or str(day_b_obj.get("as_of_date") or "").strip() != args.date:
            print(f"오류: RE 날짜별 브리핑 내부 as_of_date({day_b_obj.get('as_of_date') if isinstance(day_b_obj, dict) else None!r}) != {args.date!r}", file=sys.stderr)
            return 1

        # 활성 릴리스(latest/release.json · latest/briefing.json · current_release.json) 필수 검증!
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
        if str(lman.get("release_tag") or "").strip() != ready_tag:
            print(f"오류: RE ready release_tag({ready_tag!r}) != 활성 릴리스 release_tag({lman.get('release_tag')!r})", file=sys.stderr)
            return 1
        man_b_sha = str(((lman.get("checksums") or {}).get("briefing.json")) or "").strip().lower()
        if man_b_sha != exp_b:
            print(f"오류: RE 매니페스트 checksums[briefing.json]({man_b_sha[:12]}) != ready({exp_b[:12]})", file=sys.stderr)
            return 1
        man_cc = lman.get("comic_checksums")
        if isinstance(man_cc, dict):
            cc_entry = man_cc.get(args.date)
            if not isinstance(cc_entry, dict) or str(cc_entry.get("sha256") or "").strip().lower() != exp_c:
                print(f"오류: RE 매니페스트 comic_checksums[{args.date}] != ready({exp_c[:12]})", file=sys.stderr)
                return 1
        latest_b_bytes = latest_b.read_bytes()
        latest_b_sha = hashlib.sha256(latest_b_bytes).hexdigest().lower()
        if latest_b_sha != exp_b:
            print(f"오류: RE ready briefing_sha256({exp_b[:12]}) != latest/briefing.json({latest_b_sha[:12]})", file=sys.stderr)
            return 1
        try:
            latest_b_obj = json.loads(latest_b_bytes.decode("utf-8-sig"))
        except Exception as exc:
            print(f"오류: RE latest/briefing.json 파싱 실패: {exc}", file=sys.stderr)
            return 1
        if not isinstance(latest_b_obj, dict) or str(latest_b_obj.get("as_of_date") or "").strip() != args.date:
            print("오류: RE latest/briefing.json 내부 as_of_date 불일치", file=sys.stderr)
            return 1

        ptr_path = ROOT / "data" / "re" / "current_release.json"
        if ptr_path.is_file():
            try:
                ptr_obj = json.loads(ptr_path.read_text(encoding="utf-8-sig"))
            except Exception as exc:
                print(f"오류: RE current_release.json 파싱 실패: {exc}", file=sys.stderr)
                return 1
            if (
                not isinstance(ptr_obj, dict)
                or ptr_obj.get("run_id") != ready_rid
                or str(ptr_obj.get("as_of_date") or "").strip() != args.date
                or str(ptr_obj.get("release_tag") or "").strip() != ready_tag
            ):
                print(f"오류: RE current_release.json 불일치 ({ptr_obj!r})", file=sys.stderr)
                return 1

        verified_payloads = [
            (f"{args.date}_6cut_comic.jpg", comic_bytes),
            (f"briefing_{args.date}.json", brief_bytes),
            ("ready_for_codex.json", ready_bytes),
        ]
        re_expected_run_id = ready_rid
        re_expected_brief_sha = exp_b
        re_expected_comic_sha = exp_c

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
        if verified_payloads is not None:
            import hashlib
            import os
            import tempfile
            prev_dst_bytes: dict[str, bytes | None] = {}
            for fname, _ in verified_payloads:
                dp = dst_dir / fname
                try:
                    prev_dst_bytes[fname] = dp.read_bytes() if dp.is_file() else None
                except OSError:
                    prev_dst_bytes[fname] = None

            def _rollback_dst_files() -> None:
                for fname, prev_b in prev_dst_bytes.items():
                    dp = dst_dir / fname
                    try:
                        if prev_b is not None:
                            fd_rb, tmp_rb = tempfile.mkstemp(prefix=".re_sync_rb_", suffix=".tmp", dir=str(dst_dir))
                            with os.fdopen(fd_rb, "wb") as fh_rb:
                                fh_rb.write(prev_b)
                                fh_rb.flush()
                                os.fsync(fh_rb.fileno())
                            os.replace(tmp_rb, str(dp))
                        elif dp.exists():
                            dp.unlink()
                    except OSError:
                        pass

            try:
                for fname, raw_bytes in verified_payloads:
                    dst = dst_dir / fname
                    fd, tmp_p = tempfile.mkstemp(prefix=".re_sync_", suffix=".tmp", dir=str(dst_dir))
                    try:
                        with os.fdopen(fd, "wb") as fh:
                            fh.write(raw_bytes)
                            fh.flush()
                            os.fsync(fh.fileno())
                        os.replace(tmp_p, str(dst))
                    except Exception:
                        try:
                            os.unlink(tmp_p)
                        except OSError:
                            pass
                        raise
                    synced.append({"file": fname, "bytes": dst.stat().st_size, "target": str(dst)})
                # 복사 완료 후 대상 파일 상호 해시 재검증 + 동시 승격 경쟁 상태 최종 확인 (실패 시 대상 파일 원복/정리!)
                dst_b_sha = hashlib.sha256((dst_dir / f"briefing_{args.date}.json").read_bytes()).hexdigest().lower()
                dst_c_sha = hashlib.sha256((dst_dir / f"{args.date}_6cut_comic.jpg").read_bytes()).hexdigest().lower()
                dst_ready = json.loads((dst_dir / "ready_for_codex.json").read_text(encoding="utf-8-sig"))
                if (
                    dst_b_sha != re_expected_brief_sha
                    or dst_c_sha != re_expected_comic_sha
                    or str(dst_ready.get("briefing_sha256") or "").strip().lower() != dst_b_sha
                    or str(dst_ready.get("comic_sha256") or "").strip().lower() != dst_c_sha
                    or dst_ready.get("run_id") != re_expected_run_id
                ):
                    _rollback_dst_files()
                    print("오류: RE Drive 복사 후 대상 파일 해시/세대 상호 불일치(대상 파일 원복 완료)", file=sys.stderr)
                    return 1
                # 복사 도중 소스가 새 세대로 교체되었는지 최종 검증
                post_lman = json.loads((ROOT / "data" / "re" / "latest" / "release.json").read_text(encoding="utf-8-sig"))
                if (ROOT / "data" / "re" / ".release_promoting").exists() or not isinstance(post_lman, dict) or post_lman.get("run_id") != re_expected_run_id:
                    _rollback_dst_files()
                    print("오류: RE Drive 복사 중 신규 승격이 감지되어 동기화 무효화(대상 파일 원복 완료)", file=sys.stderr)
                    return 1
            except Exception as exc:
                _rollback_dst_files()
                print(f"오류: RE Drive 복사/검증 실패(대상 파일 원복 완료): {exc}", file=sys.stderr)
                return 1
        else:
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
