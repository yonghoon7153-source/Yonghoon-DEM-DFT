"""test_news_comic.py — 뉴스 노이즈 필터, 스토리보드 멀티컷 생성, 만화 등록 테스트."""
from __future__ import annotations

from pathlib import Path

from krx_desk import comic_pipeline, news_youtube


def test_noise_filter_blocks_shopping_ads():
    assert news_youtube._is_noise("[MTN mall] 인생 닭도리탕 특가 발견") is True
    assert news_youtube._is_noise("코스피 5,500선 돌파…반도체 외국인 순매수") is False


def test_topic_detection():
    assert news_youtube._detect_topic("삼성전자 HBM 수요 급증에 반도체주 강세") == "반도체·AI"
    assert news_youtube._detect_topic("원/달러 환율 1,320원대 하락 마감") == "환율·금리·거시"
    assert news_youtube._detect_topic("美 뉴욕증시, 기술주 약세에 하락 출발") == "미국증시·글로벌"
    assert news_youtube._detect_topic("일주일 만에 30% 급등한 전력 ETF") == "조선·방산·전력"
    assert news_youtube._detect_topic("AI발 암호 공포에 비트코인 11% 폭락") == "환율·금리·거시"


def test_rss_utc_timestamp_converted_to_kst():
    """P0-6: RSS UTC(+00:00) 시각이 한국시간(KST, +9h)으로 정확히 변환되어야 한다."""
    entry = {"published": "Thu, 03 Dec 2026 09:00:00 GMT"}
    assert news_youtube._fmt_parsed_time(entry) == "2026-12-03 18:00"
    entry_iso = {"updated": "2026-12-03T06:05:00+00:00"}
    assert news_youtube._fmt_parsed_time(entry_iso) == "2026-12-03 15:05"


def test_dedupe_videos_prefers_full_watch_over_shorts():
    vids = [
        {"channel": "한국경제TV", "title": "코스피 5500선 탈환! 전력설비 급등", "url": "https://www.youtube.com/shorts/aaa"},
        {"channel": "한국경제TV", "title": "코스피 5500선 탈환! 전력설비 급등", "url": "https://www.youtube.com/watch?v=bbb"},
        {"channel": "삼프로TV", "title": "다른 영상 제목", "url": "https://www.youtube.com/watch?v=ccc"},
    ]
    deduped = news_youtube._dedupe_videos(vids)
    assert len(deduped) == 2
    assert deduped[0]["url"] == "https://www.youtube.com/watch?v=bbb"


def test_storyboard_multicut_dynamic_length():
    briefing = {
        "date": "2026-12-03",
        "market_line": "코스피 5,518 (+3.17%) · 원/달러 1,323원",
        "hot_topics": [
            {"topic": "반도체·AI", "headline": "반도체 대형주 외국인 매수 유입", "bullets": ["a", "b"], "news_count": 5, "video_count": 3},
            {"topic": "환율·금리·거시", "headline": "원/달러 환율 안정세", "bullets": ["c", "d"], "news_count": 4, "video_count": 2},
            {"topic": "조선·방산·전력", "headline": "전력망·조선 수주 모멘텀", "bullets": ["e", "f"], "news_count": 3, "video_count": 1},
        ],
    }
    sb = comic_pipeline.build_storyboard(briefing=briefing, snapshot=None)
    # 1 opening + 3 topics + 1 screener + 1 closing = 6 cuts (not capped at 4!)
    assert sb["panel_count"] == 6
    assert len(sb["panels"]) == 6
    assert all(p.get("visual_prompt") for p in sb["panels"])


def test_register_comic_images_isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(comic_pipeline, "COMICS_DIR", tmp_path / "comics")
    monkeypatch.setattr(comic_pipeline, "LATEST_DIR", tmp_path / "latest")
    (tmp_path / "latest").mkdir(parents=True)

    # Create dummy PNG bytes
    imgs = []
    for i in range(1, 5):
        p = tmp_path / f"gen_{i}.png"
        p.write_bytes(b"\x89PNG\r\n\x1a\n" + bytes([i]) * 16)
        imgs.append(p)

    manifest = comic_pipeline.register_comic_images("2026-12-03", imgs)
    assert manifest["panel_count"] == 4
    assert manifest["panels"][0]["image"] == "/comics/2026-12-03/panel_01.png"
    assert (tmp_path / "comics" / "2026-12-03" / "panel_04.png").exists()
