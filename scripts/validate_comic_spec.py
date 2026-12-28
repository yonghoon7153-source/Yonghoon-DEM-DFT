#!/usr/bin/env python3
"""validate_comic_spec.py — 6컷 시사 풍자 만화 대본(letter_spec.json) 자동 품질 게이트.

정보 나열·숫자 폭탄·AI 훈계/앱홍보 엔딩·떠다니는 요약박스 남발을 기계적으로 차단합니다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# 수치/지표 패턴 (예: +6.8%, 16.40억, 4.63%, 3.0%p, 9,743, 5/5, 4/4, 4.5만건, 84㎡ 등)
_STAT_RE = re.compile(
    r"(?:[+\-−]?\d[\d,]*(?:\.\d+)?(?:\s*(?:%p|%|억|조|만|천|원|달러|불|건|가구|종목|배|년|개월|일|㎡|평|p|pt))|"
    r"\d+\s*/\s*\d+|"
    r"[+\-−]\d[\d,]*(?:\.\d+)?)"
)

# 중점(·)으로 여러 지표를 이어붙인 보고서식 압축체 패턴
_BULLET_STAT_RE = re.compile(r"\d[^\n]{0,8}·[^\n]{0,12}\d")

# AI 교훈체 · 뉴스 앵커체 · 앱 자체 홍보 금지 문구
_BANNED_PHRASES: tuple[tuple[str, str], ...] = (
    ("기술 5/5", "앱 내부 지표 홍보 문구 금지"),
    ("재무 4/4", "앱 내부 지표 홍보 문구 금지"),
    ("어떻게 대응", "AI 앵커/교과서 질문체 금지"),
    ("예산부터", "AI 훈계/교훈 엔딩 금지"),
    ("무리는 금물", "AI 훈계/교훈 엔딩 금지"),
    ("임장 고", "AI 억지 구호 엔딩 금지"),
    ("돌파!", "AI 상투적 마무리 구호 금지"),
    ("주시하며", "뉴스 브리핑 설명체 금지"),
    ("경계 속", "뉴스 브리핑 설명체 금지"),
    ("신중히 접근", "AI 훈계 엔딩 금지"),
    ("체크하자", "AI 교훈 엔딩 금지"),
    ("잡자!", "AI 구호 엔딩 금지"),
)


def validate_comic_spec(
    spec: dict[str, Any],
    *,
    max_total_stats: int = 4,
    max_stats_per_bubble: int = 2,
    max_two_stat_bubbles: int = 1,
    max_chars_per_bubble: int = 30,
    max_screens: int = 1,
) -> list[str]:
    """letter_spec dict를 검사해 위반 사유 목록을 반환 (빈 리스트 = PASS)."""
    errors: list[str] = []
    bubbles = spec.get("bubbles")
    if not isinstance(bubbles, list) or len(bubbles) < 6:
        errors.append(f"말풍선 수 부족: {len(bubbles) if isinstance(bubbles, list) else 0}개 (최소 6개 필요)")
        return errors
    if len(bubbles) > 12:
        errors.append(f"말풍선 과다: {len(bubbles)}개 (6컷 기준 최대 12개)")

    total_stats = 0
    two_stat_bubbles = 0
    for idx, b in enumerate(bubbles, 1):
        txt = str((b or {}).get("text") or "").strip()
        if not txt:
            errors.append(f"말풍선 #{idx}: 빈 대사")
            continue

        # 1) 글자 수 (공백·줄바꿈 제외)
        compact_len = len(re.sub(r"\s+", "", txt))
        if compact_len > max_chars_per_bubble:
            errors.append(
                f"말풍선 #{idx}: 대사 과다 ({compact_len}자 > 최대 {max_chars_per_bubble}자) — 짧은 구어체로 줄이세요: {txt!r}"
            )

        # 2) 줄 수
        lines = [ln for ln in txt.splitlines() if ln.strip()]
        if len(lines) > 3:
            errors.append(f"말풍선 #{idx}: 줄 수 과다 ({len(lines)}줄 > 최대 3줄): {txt!r}")

        # 3) 수치/지표 밀도 검사 (정보 나열 차단!)
        stats = _STAT_RE.findall(txt)
        total_stats += len(stats)
        if len(stats) > max_stats_per_bubble:
            errors.append(
                f"말풍선 #{idx}: 수치 정보 나열 금지 ({len(stats)}개: {stats} > 말풍선당 최대 {max_stats_per_bubble}개): {txt!r}"
            )
        elif len(stats) == 2:
            two_stat_bubbles += 1

        if _BULLET_STAT_RE.search(txt):
            errors.append(
                f"말풍선 #{idx}: 중점(·) 지표 나열 압축체 금지 (예: 'A 3.2%·B 4.1%'): {txt!r}"
            )

        # 4) 금지된 AI 훈계/홍보/브리핑 문구
        for phrase, reason in _BANNED_PHRASES:
            if phrase in txt:
                errors.append(f"말풍선 #{idx}: {reason} ('{phrase}' 포함): {txt!r}")

    if total_stats > max_total_stats:
        errors.append(
            f"전체 수치 과다 (정보 나열 위반): 6컷 합계 {total_stats}개 > 허용 최대 {max_total_stats}개 "
            "(숫자는 갈등을 살리는 핵심 1~4개만 남기고 자연스러운 대화로 푸세요)"
        )
    if two_stat_bubbles > max_two_stat_bubbles:
        errors.append(
            f"수치 2개 밀집 말풍선 과다: {two_stat_bubbles}개 > 허용 최대 {max_two_stat_bubbles}개"
        )

    # 5) 공중 부양 미니 정보 박스(screens) 남발 차단
    screens = spec.get("screens") or []
    if isinstance(screens, list) and len(screens) > max_screens:
        errors.append(
            f"미니 정보 박스(screens) 과다: {len(screens)}개 > 허용 최대 {max_screens}개 "
            "(허공에 뜨는 요약 카드 남발 금지 — 실제 폰/전광판 1개 이하만 허용)"
        )

    # 6) 하단 고지 확인
    footer = str(spec.get("footer") or "").strip()
    if "투자 권유가 아닙니다" not in footer:
        errors.append("footer 누락: '투자 권유가 아닙니다' 면책 고지를 반드시 포함하세요.")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="6컷 시사 풍자 만화 letter_spec.json 자동 품질 게이트")
    parser.add_argument("--spec", required=True, help="letter_spec.json 경로")
    args = parser.parse_args()
    spec_path = Path(args.spec)
    if not spec_path.is_file():
        print(json.dumps({"ok": False, "errors": [f"파일 없음: {spec_path}"]}, ensure_ascii=False), file=sys.stderr)
        return 2
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    errs = validate_comic_spec(spec)
    result = {"ok": len(errs) == 0, "spec": str(spec_path), "error_count": len(errs), "errors": errs}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
