"""test_news_comic.py — 뉴스 노이즈 필터, 스토리보드 멀티컷 생성, 만화 등록 테스트."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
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
    assert news_youtube._detect_topic("AI발 암호 공포에 비트코인 11% 폭락") == "AI 보안·양자컴·비트코인"


def test_rss_utc_timestamp_converted_to_kst():
    """P0-6: RSS UTC(+00:00) 및 매일경제 콜론 오프셋(+09:00) 시각이 한국시간(KST)으로 정확히 변환되어야 한다."""
    ref = datetime(2026, 12, 4, 14, 0, tzinfo=timezone(timedelta(hours=9)))
    entry = {"published": "Thu, 03 Dec 2026 09:00:00 GMT"}
    assert news_youtube._fmt_parsed_time(entry, now_kst=ref) == "2026-12-03 18:00"
    entry_iso = {"updated": "2026-12-03T06:05:00+00:00"}
    assert news_youtube._fmt_parsed_time(entry_iso, now_kst=ref) == "2026-12-03 15:05"
    # Maeil Business RSS non-standard RFC-2822 '+09:00' with colon must NOT double-add +9h
    entry_mk = {"published": "Fri, 04 Dec 2026 11:14:33 +09:00"}
    assert news_youtube._fmt_parsed_time(entry_mk, now_kst=ref) == "2026-12-04 11:14"
    # Future-timestamp guard: KST value wrongly tagged GMT (+9h ahead of ref_now) recovers to KST
    entry_future_bad = {"published": "Fri, 04 Dec 2026 11:14:33 GMT"}
    assert news_youtube._fmt_parsed_time(entry_future_bad, now_kst=ref) == "2026-12-04 11:14"
    # Explicit +09:00 slightly ahead of ref_now (e.g. 13:25 vs 13:10) MUST preserve 13:25 (never corrupt to 04:25!)
    ref_1310 = datetime(2026, 12, 4, 13, 10, tzinfo=timezone(timedelta(hours=9)))
    entry_explicit_future = {"published": "Fri, 04 Dec 2026 13:25:00 +09:00"}
    assert news_youtube._fmt_parsed_time(entry_explicit_future, now_kst=ref_1310) == "2026-12-04 13:25"


def test_validate_briefing_timestamps_and_sync_sources():
    briefing = {
        "date": "2026-12-04",
        "generated_at": "2026-12-04 13:10 KST",
        "news": [
            {"title": "정상 기사", "url": "https://example.com/1", "published": "2026-12-04 11:14", "topic": "반도체·AI"},
            {"title": "미래 오기 기사", "url": "https://example.com/2", "published": "2026-12-04 20:14", "topic": "기타 증시"},
        ],
        "youtube": [
            {"title": "정상 영상", "video_id": "vid1", "published": "2026-12-04 12:30", "topic": "반도체·AI"},
        ],
        "hot_topics": [
            {
                "topic": "커스텀 주제",
                "news_urls": ["https://example.com/1", "https://example.com/missing", "https://example.com/1"],
                "video_ids": ["vid1", "missing_vid"],
                "news_count": 99,
                "video_count": 99,
            }
        ],
    }
    anomalies = news_youtube.validate_briefing_timestamps(briefing)
    assert len(anomalies) == 1
    assert anomalies[0]["url"] == "https://example.com/2"

    # Codex 6.3 R20 P2-2: Strict 0-minute future tolerance rejects +1 min and +10 min while accepting exact == generated_at!
    b_strict = {
        "date": "2026-12-04",
        "generated_at": "2026-12-04 13:10 KST",
        "news": [
            {"title": "정시 기사", "url": "https://example.com/exact", "published": "2026-12-04 13:10", "topic": "반도체·AI"},
            {"title": "1분 미래", "url": "https://example.com/p1", "published": "2026-12-04 13:11", "topic": "반도체·AI"},
            {"title": "10분 미래", "url": "https://example.com/p10", "published": "2026-12-04 13:20", "topic": "반도체·AI"},
        ],
        "youtube": [],
    }
    strict_anom = news_youtube.validate_briefing_timestamps(b_strict)
    assert [a["url"] for a in strict_anom] == ["https://example.com/p1", "https://example.com/p10"]

    news_youtube.sync_hot_topic_sources(briefing)
    tp = briefing["hot_topics"][0]
    assert tp["news_urls"] == ["https://example.com/1"]
    assert tp["news_count"] == 1
    assert tp["video_ids"] == ["vid1"]
    assert tp["video_count"] == 1

    # Codex 6.3 R20 P2-3: Legacy card missing news_urls/video_ids deterministically derives them by topic!
    b_legacy = {
        "date": "2026-12-03",
        "news": [{"title": "A", "url": "https://example.com/a", "topic": "반도체·AI"}],
        "youtube": [{"title": "V", "video_id": "vidA", "topic": "반도체·AI"}],
        "hot_topics": [{"topic": "반도체·AI", "news_count": 1, "video_count": 1}],
    }
    news_youtube.sync_hot_topic_sources(b_legacy)
    assert b_legacy["hot_topics"][0]["news_urls"] == ["https://example.com/a"]
    assert b_legacy["hot_topics"][0]["video_ids"] == ["vidA"]


def test_clean_ci_stdlib_only_imports_without_feedparser_or_requests():
    """Cloudflare Pages 클린 CI(Flask + 표준 라이브러리) 환경에서 news_youtube·content·freeze가 정상 임포트되어야 한다."""
    import subprocess
    import sys

    code = (
        "import importlib.abc, sys\n"
        "BLOCKED = {'feedparser', 'requests', 'numpy', 'pandas', 'bs4', 'lxml', 'PIL', 'apscheduler'}\n"
        "class Blocker(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname.split('.')[0] in BLOCKED:\n"
        "            raise ModuleNotFoundError(f'blocked in clean CI: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, Blocker())\n"
        "from krx_desk import news_youtube\n"
        "from webapp import content, freeze\n"
        "assert callable(news_youtube.validate_briefing_timestamps)\n"
        "assert callable(news_youtube.sync_hot_topic_sources)\n"
        "assert callable(content.load_briefing)\n"
        "assert callable(freeze.build_dist)\n"
    )
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr


def test_letter_comic_blank_and_flood_wipe(tmp_path):
    """scripts/letter_comic.py가 말풍선 내부만 안전하게 비우고 둥근 TTF 한글 식자 + 푸터를 정상 렌더링해야 한다."""
    import importlib.util
    from PIL import Image, ImageDraw

    mod_path = Path(__file__).resolve().parent.parent / "scripts" / "letter_comic.py"
    spec_loader = importlib.util.spec_from_file_location("letter_comic", mod_path)
    lc = importlib.util.module_from_spec(spec_loader)
    assert spec_loader and spec_loader.loader
    spec_loader.loader.exec_module(lc)

    # Create synthetic comic panel with black-outlined white speech bubble containing dark draft pixels + bottom frame
    src_img = tmp_path / "blank_panel.png"
    out_img = tmp_path / "lettered.jpg"
    im = Image.new("RGB", (400, 320), (240, 232, 218))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 380, 280], outline=(0, 0, 0), width=3)
    d.ellipse([50, 40, 350, 150], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    # Draft smudge inside bubble that flood+hole-fill must cleanly wipe
    d.rectangle([160, 80, 240, 105], fill=(30, 30, 30))
    im.save(src_img)

    info = lc.letter_comic(
        src_img,
        {
            "bubbles": [{"seed": [90, 90], "text": "오전 코스피\n5,600 뚫었대요!", "font_size": 20}],
            "footer": "2026-12-04 13:09 장중 기준 · 투자 권유가 아닙니다.",
            "footer_size": 12,
        },
        out_img,
    )
    assert out_img.exists() and out_img.stat().st_size > 2000
    assert info["bubbles_lettered"] == 1
    # Verify outer panel black border remained untouched
    res_im = Image.open(out_img).convert("RGB")
    assert sum(res_im.getpixel((200, 280))) < 120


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


def test_reconcile_kr_index_quote_fixes_stale_open_but_keeps_genuine_flat():
    from krx_desk.collector import _reconcile_kr_index_quote

    # Case 1: Stale 09:00 /basic returning prev close 5010.04 outside today's [4883.31, 4883.31]
    stale_entry = {"close": 5010.04, "change": 0.0, "change_pct": 0.0, "trade_date": "2026-12-16"}
    bars_gap_down = [
        {"d": "2026-12-15", "o": 5105.12, "h": 5105.4, "l": 4899.99, "c": 5010.04},
        {"d": "2026-12-16", "o": 4883.31, "h": 4883.31, "l": 4883.31, "c": 4883.31},
    ]
    assert _reconcile_kr_index_quote(stale_entry, bars_gap_down) is True
    assert stale_entry["close"] == 4883.31
    assert stale_entry["change"] == -126.73
    assert stale_entry["change_pct"] == -2.53

    # Case 2: Genuine 0.00% flat return where prev close IS inside today's [l, h]
    flat_entry = {"close": 5010.04, "change": 0.0, "change_pct": 0.0, "trade_date": "2026-12-16"}
    bars_flat = [
        {"d": "2026-12-15", "o": 5105.12, "h": 5105.4, "l": 4899.99, "c": 5010.04},
        {"d": "2026-12-16", "o": 5005.0, "h": 5020.0, "l": 4995.0, "c": 5010.04},
    ]
    assert _reconcile_kr_index_quote(flat_entry, bars_flat) is False
    assert flat_entry["close"] == 5010.04
    assert flat_entry["change_pct"] == 0.0


def test_check_codex_revise_idempotent_and_capped(tmp_path, monkeypatch):
    import json
    import scripts.check_codex_revise as ccr

    monkeypatch.setattr(ccr, "COMICS_DIR", tmp_path)
    day = tmp_path / "2026-12-16"
    day.mkdir()

    # No review yet -> OK
    assert ccr.inspect_date("2026-12-16")["status"] == "OK"

    # REVISE on rev 1 with ready rev 1 -> NEEDS_REVISE (next=2)
    (day / "ready_for_codex.json").write_text(json.dumps({"date": "2026-12-16", "revision": 1}), encoding="utf-8")
    (day / "codex_review_2026-12-16.json").write_text(
        json.dumps({"date": "2026-12-16", "reviewed_revision": 1, "verdict": "REVISE", "score": 74}),
        encoding="utf-8",
    )
    res = ccr.inspect_date("2026-12-16")
    assert res["status"] == "NEEDS_REVISE"
    assert res["next_revision"] == 2

    # Once ready_for_codex is bumped to rev 2 -> OK (waiting for Codex recheck, zero duplicate fix)
    (day / "ready_for_codex.json").write_text(json.dumps({"date": "2026-12-16", "revision": 2}), encoding="utf-8")
    assert ccr.inspect_date("2026-12-16")["status"] == "OK"

    # Cap at MAX_AUTO_REVISION (3) -> rev 3 REVISE does NOT trigger rev 4 infinite loop
    (day / "ready_for_codex.json").write_text(json.dumps({"date": "2026-12-16", "revision": 3}), encoding="utf-8")
    (day / "codex_review_2026-12-16.json").write_text(
        json.dumps({"date": "2026-12-16", "reviewed_revision": 3, "verdict": "REVISE", "score": 80}),
        encoding="utf-8",
    )
    assert ccr.inspect_date("2026-12-16")["status"] == "OK"


def test_validate_comic_spec_blocks_infodump_and_passes_satire():
    """scripts/validate_comic_spec.py는 정보 나열·숫자 폭탄·AI 훈계 엔딩을 차단하고 깔끔한 풍자 대본은 통과시킨다."""
    import scripts.validate_comic_spec as vcs

    bad_spec = {
        "footer": "2026-12-28 기준 · 투자 권유가 아닙니다.",
        "bubbles": [
            {"seed": [100, 100], "text": "S&P 7,430 (+0.71%)\n나스닥+0.63·다우+0.86"},
            {"seed": [200, 100], "text": "VIX 14.82·탐욕 54\nSOX만 -0.90%!"},
            {"seed": [100, 300], "text": "DSR 3.0%p 가산\n40%·4.2~5.55%!"},
            {"seed": [200, 300], "text": "재무 4/4·기술 5/5로\n마지막 3거래일 돌파!"},
            {"seed": [100, 500], "text": "전세난에 조급 말고\n예산부터 꽉 잡자!"},
            {"seed": [200, 500], "text": "무리는 금물! 한도\n맞는 역세권 임장 고!"},
        ],
    }
    errs = vcs.validate_comic_spec(bad_spec)
    assert len(errs) >= 6
    assert any("정보 나열" in e for e in errs)
    assert any("재무 4/4" in e or "기술 5/5" in e for e in errs)
    assert any("예산부터" in e for e in errs)

    good_spec = {
        "footer": "2026-12-24 미국장 마감 기준 · 투자 권유가 아닙니다.",
        "bubbles": [
            {"seed": [100, 100], "text": "와, S&P랑 나스닥\n다 올랐대요!\n산타 오셨다!"},
            {"seed": [200, 100], "text": "드디어 연말\n산타랠리인가?\n축하주 가자!"},
            {"seed": [100, 300], "text": "어? 왜 반도체 지수만\n혼자 -0.90%예요?!"},
            {"seed": [200, 300], "text": "대중 칩통제법,\n난 서명 안 할게!"},
            {"seed": [100, 500], "text": "대신 거부권도 안 써!\n알아서 발효되겠지?"},
            {"seed": [200, 500], "text": "너도 손절 안 눌렀더니\n자동 장투 발효됐잖아!"},
        ],
    }
    assert vcs.validate_comic_spec(good_spec) == []
