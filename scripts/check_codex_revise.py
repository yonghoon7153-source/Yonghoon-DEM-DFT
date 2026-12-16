"""check_codex_revise.py — 당일 Codex 검수 결과(REVISE) 자동 감지 및 무한루프 방지 가드.

사용 예:
    .venv\\Scripts\\python.exe scripts\\check_codex_revise.py
    .venv\\Scripts\\python.exe scripts\\check_codex_revise.py --date 2026-12-16
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMICS_DIR = ROOT / "data" / "comics"
KST = timezone(timedelta(hours=9))
MAX_AUTO_REVISION = 3  # rev 1 -> rev 2 -> rev 3 상한 (무한 수정 루프 원천 차단)


def inspect_date(date_str: str) -> dict:
    day_dir = COMICS_DIR / date_str
    review_json_path = day_dir / f"codex_review_{date_str}.json"
    review_md_path = day_dir / f"codex_review_{date_str}.md"
    ready_path = day_dir / "ready_for_codex.json"

    if not review_json_path.is_file():
        return {"status": "OK", "reason": "no_codex_review_yet", "date": date_str}

    review = json.loads(review_json_path.read_text(encoding="utf-8-sig"))
    verdict = str(review.get("verdict") or "").strip().upper()
    reviewed_rev = int(review.get("reviewed_revision") or 1)
    ready_rev = 0
    if ready_path.is_file():
        ready = json.loads(ready_path.read_text(encoding="utf-8-sig"))
        ready_rev = int(ready.get("revision") or 0)

    if verdict != "REVISE":
        return {
            "status": "OK",
            "reason": f"verdict_{verdict.lower() or 'unknown'}",
            "date": date_str,
            "reviewed_revision": reviewed_rev,
            "ready_revision": ready_rev,
            "score": review.get("score"),
        }

    if ready_rev > reviewed_rev:
        return {
            "status": "OK",
            "reason": "already_revised_waiting_for_codex_recheck",
            "date": date_str,
            "reviewed_revision": reviewed_rev,
            "ready_revision": ready_rev,
        }

    next_rev = reviewed_rev + 1
    if next_rev > MAX_AUTO_REVISION:
        return {
            "status": "OK",
            "reason": f"max_auto_revision_reached_{MAX_AUTO_REVISION}",
            "date": date_str,
            "reviewed_revision": reviewed_rev,
            "ready_revision": ready_rev,
        }

    return {
        "status": "NEEDS_REVISE",
        "date": date_str,
        "reviewed_revision": reviewed_rev,
        "ready_revision": ready_rev,
        "next_revision": next_rev,
        "score": review.get("score"),
        "comic_score": review.get("comic_score"),
        "briefing_score": review.get("briefing_score"),
        "summary": review.get("summary", ""),
        "review_json": str(review_json_path),
        "review_md": str(review_md_path) if review_md_path.is_file() else "",
        "fix_instructions": review.get("fix_instructions") or [],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Codex REVISE 자동 감지 도구")
    ap.add_argument("--date", default="", help="대상 날짜 YYYY-MM-DD (기본: 오늘 KST)")
    args = ap.parse_args()
    date_str = args.date.strip() or datetime.now(KST).strftime("%Y-%m-%d")
    result = inspect_date(date_str)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
