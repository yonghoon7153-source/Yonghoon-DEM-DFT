#!/usr/bin/env python3
"""register_comic.py — 바나나(Antigravity image-generator)로 생성한 1장 통만화(6컷) 또는 컷별 PNG를 등록."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from krx_desk import comic_pipeline  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="생성된 시황 만화 PNG를 manifest.json에 등록")
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--sheet", default=None, help="1장짜리 2x3(6컷) 통만화 PNG 경로")
    parser.add_argument("--images", nargs="*", default=[], help="컷별 PNG 경로 목록 (선택)")
    parser.add_argument("--generator", default="nano_banana_6cut")
    args = parser.parse_args()
    if not args.sheet and not args.images:
        parser.error("--sheet 또는 --images 중 하나는 반드시 지정해야 합니다.")
    manifest = comic_pipeline.register_comic_images(
        date_str=args.date,
        image_paths=args.images,
        sheet_image=args.sheet,
        generator=args.generator,
    )
    print(json.dumps({
        "date": manifest["date"],
        "sheet_image": manifest.get("sheet_image"),
        "panel_count": manifest.get("panel_count"),
        "generator": manifest.get("generator"),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
