"""test_webapp.py — Flask 호스트 서버 라우트, CSP 보안 헤더(인라인 스크립트 금지), 정적 freeze 검증."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "webapp"))

import app as web_app  # noqa: E402


def test_all_pages_return_200_and_strict_csp():
    client = web_app.app.test_client()
    for route in ("/", "/screener", "/comic", "/guide", "/faq"):
        resp = client.get(route)
        assert resp.status_code == 200, f"{route} failed with {resp.status_code}"
        csp = resp.headers.get("Content-Security-Policy", "")
        assert "script-src 'self'" in csp
        html = resp.get_data(as_text=True)
        # No inline <script> blocks allowed under strict CSP
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html), f"Inline script found on {route}"
        # Mandatory disclaimer present on every page
        assert "투자 권유가 아닙니다." in html


def test_json_apis_and_404():
    client = web_app.app.test_client()
    for api in ("/api/snapshot.json", "/api/stocks.json", "/api/briefing.json", "/api/palette.json", "/api/status"):
        r = client.get(api)
        assert r.status_code == 200
        assert r.is_json

    r404 = client.get("/no-such-page-xyz")
    assert r404.status_code == 404

    # Invalid chart timeframe rejected cleanly with 400
    r_bad_tf = client.get("/api/stock/005930/chart?tf=invalid")
    assert r_bad_tf.status_code == 400


def test_security_headers_and_refresh_auth():
    """P0-8 & P1-9: 보안 헤더 강화 및 외부 Origin/비로컬 /api/refresh 차단 검증."""
    client = web_app.app.test_client()
    r = client.get("/")
    csp = r.headers.get("Content-Security-Policy", "")
    assert "object-src 'none'" in csp
    assert "frame-ancestors 'none'" in csp
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Permissions-Policy")

    # Cross-origin POST to /api/refresh must be rejected with 403
    r_csrf = client.post(
        "/api/refresh",
        json={"fast": True},
        headers={"Origin": "https://evil.example.com"},
    )
    assert r_csrf.status_code == 403

    # Non-loopback client must be rejected with 403
    r_lan = client.post(
        "/api/refresh",
        json={"fast": True},
        environ_base={"REMOTE_ADDR": "192.168.0.99"},
    )
    assert r_lan.status_code == 403

    # Internal comic files (storyboard/codex_review) must never be served via /comics/
    assert client.get("/comics/2026-12-03/storyboard.json").status_code == 404
    assert client.get("/comics/2026-12-03/codex_review_2026-12-03.json").status_code == 404


def test_static_freeze_clean_output():
    """P0-7: 정적 빌드 시 내부 메타 미포함, 전종목 샤드 및 날짜 아카이브 생성 검증."""
    import freeze as F

    dist = F.build_dist()
    assert (dist / "index.html").exists()
    assert (dist / "_headers").exists()
    assert (dist / "robots.txt").exists()
    assert (dist / "api" / "details" / "00.json").exists()
    assert not list(dist.rglob("codex_review*"))
    assert not list(dist.rglob("storyboard.json"))
    assert not list(dist.rglob("ready_for_codex.json"))
    comic_html = (dist / "comic.html").read_text(encoding="utf-8")
    assert "💬 오늘의 국장 · 핫이슈 · 유튜브" in comic_html
    assert "Codex 독립 교차검수" not in comic_html
    assert "data-static-build=\"1\"" in comic_html
    assert 'id="public-refresh-btn"' in comic_html
    assert 'id="refresh-btn"' not in comic_html
    headers_txt = (dist / "_headers").read_text(encoding="utf-8")
    assert "Strict-Transport-Security:" in headers_txt
    assert "X-Frame-Options: DENY" in headers_txt
    assert "object-src 'none'" in headers_txt
    assert (ROOT / "functions" / "api" / "live-macro.js").exists()
    assert (ROOT / "functions" / "api" / "refresh-signal.js").exists()
    assert (ROOT / "functions" / "api" / "faq.js").exists()
    assert (dist / "faq.html").exists()


def test_faq_api_lifecycle_and_security(tmp_path, monkeypatch):
    """F&Q 작성·답글·정리됨·다시열기·삭제·허니팟·CSRF 차단 검증."""
    test_db = tmp_path / "faq_test.db"
    monkeypatch.setattr(web_app, "DB_PATH", test_db)
    client = web_app.app.test_client()

    # Cross-origin POST rejected with 403
    r_csrf = client.post(
        "/api/faq",
        json={"kind": "idea", "body": "csrf test"},
        headers={"Origin": "https://evil.example.com"},
    )
    assert r_csrf.status_code == 403

    # Honeypot trap silently returns 201 without saving
    r_bot = client.post("/api/faq", json={"kind": "idea", "body": "spam", "website": "http://bot.test"})
    assert r_bot.status_code == 201
    assert client.get("/api/faq").get_json()["items"] == []

    # Create note
    r_new = client.post("/api/faq", json={"kind": "idea", "screen": "screener", "name": "테스터", "body": "시총 필터 **추가** 요청"})
    assert r_new.status_code == 201
    note_id = r_new.get_json()["note"]["id"]

    # Add reply
    r_rep = client.post("/api/faq", json={"action": "reply", "note_id": note_id, "name": "답변자", "body": "반영 검토하겠습니다"})
    assert r_rep.status_code == 201
    reply_id = r_rep.get_json()["reply"]["id"]

    # Resolve -> Reopen
    r_res = client.patch("/api/faq", json={"id": note_id, "resolved": True})
    assert r_res.status_code == 200 and r_res.get_json()["note"]["resolved_at"] is not None
    r_reopen = client.patch("/api/faq", json={"id": note_id, "resolved": False})
    assert r_reopen.status_code == 200 and r_reopen.get_json()["note"]["resolved_at"] is None

    # Meta endpoint
    meta = client.get("/api/faq?meta=1").get_json()
    assert meta["enabled"] is True and meta["open_count"] == 1 and meta["latest_updated_at"] > 0

    # Delete reply then note
    assert client.delete(f"/api/faq?id={note_id}&reply_id={reply_id}").status_code == 200
    assert client.delete(f"/api/faq?id={note_id}").status_code == 200
    assert client.get("/api/faq").get_json()["items"] == []


def test_open_graph_kakaotalk_preview_meta_and_png():
    import struct
    from pathlib import Path
    import freeze as F

    og_png = Path(web_app.app.static_folder) / "og-card.png"
    assert og_png.is_file(), "webapp/static/og-card.png must exist for KakaoTalk/SNS previews"
    hdr = og_png.read_bytes()[:24]
    assert hdr[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", hdr[16:24])
    assert (w, h) == (1200, 630), f"OG card must be 1200x630, got {w}x{h}"

    client = web_app.app.test_client()
    for route in ("/", "/comic", "/screener"):
        resp = client.get(route)
        assert resp.status_code == 200
        html = resp.get_data(as_text=True)
        assert 'property="og:image" content="https://todaykospi.bmlwork.kr/static/og-card.png?v=' in html
        assert 'property="og:image:width" content="1200"' in html
        assert 'property="og:image:height" content="630"' in html
        assert 'name="twitter:card" content="summary_large_image"' in html
        m_desc = re.search(r'property="og:description"\s+content="([^"]+)"', html)
        assert m_desc and len(m_desc.group(1)) <= 36, f"og:description too long for KakaoTalk on {route}: {m_desc and m_desc.group(1)}"

    hdr_txt = F.headers_file("default-src 'self'")
    assert "/static/og-card.png" in hdr_txt
    assert "Cross-Origin-Resource-Policy: cross-origin" in hdr_txt


def test_large_font_mode_toggle_present_and_csp_clean():
    client = web_app.app.test_client()
    for route in ("/", "/screener", "/comic", "/guide", "/faq"):
        resp = client.get(route)
        assert resp.status_code == 200
        html = resp.get_data(as_text=True)
        assert 'id="fontbtn"' in html
        assert 'aria-pressed="false"' in html
        assert "큰글자" in html

    tokens_css = (Path(web_app.app.static_folder) / "css" / "tokens.css").read_text(encoding="utf-8")
    boot_js = (Path(web_app.app.static_folder) / "js" / "boot.js").read_text(encoding="utf-8")
    assert ':root[data-font="large"]' in tokens_css
    assert "krx_font_scale" in boot_js
    assert 'setAttribute("data-font", "large")' in boot_js


def test_tradingview_style_chart_assets_wired():
    client = web_app.app.test_client()
    resp = client.get("/screener")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "js/lightweight-charts.standalone.production.js" in html
    assert "js/tv_chart.js" in html
    assert 'id="drawer-refresh"' in html

    lwc_js = Path(web_app.app.static_folder) / "js" / "lightweight-charts.standalone.production.js"
    assert lwc_js.is_file() and lwc_js.stat().st_size > 50_000
    tv_js = (Path(web_app.app.static_folder) / "js" / "tv_chart.js").read_text(encoding="utf-8")
    app_js = (Path(web_app.app.static_folder) / "js" / "app.js").read_text(encoding="utf-8")
    tokens_css = (Path(web_app.app.static_folder) / "css" / "tokens.css").read_text(encoding="utf-8")
    for token in ("calcBB", "calcRSI", "calcMACD", "calcStoch", "openExpandModal", "mountIndexMini", "attachBoxZoom", "tv-zoom-box", "data-tv-dragmode", "INDICATOR_GUIDE", "data-tv-guide", "tv-guide-panel", "LightweightCharts", "KrxTvChart"):
        assert token in tv_js
    assert "https://kr.tradingview.com/chart/?symbol=KRX:" in app_js
    # Open-zero Pretendard tabular numerals (no dotted-zero JetBrains Mono confusing 0 with 8)
    assert '--mono: "Pretendard"' in tokens_css


def test_weekly_surge_ui_and_csp_clean():
    client = web_app.app.test_client()
    r_sc = client.get("/screener")
    assert r_sc.status_code == 200
    sc_html = r_sc.get_data(as_text=True)
    assert 'data-tab="surge"' in sc_html
    assert 'id="sc-surge-bar"' in sc_html
    assert "onclick=" not in sc_html.lower()

    r_home = client.get("/")
    assert r_home.status_code == 200
    home_html = r_home.get_data(as_text=True)
    assert "/screener?tab=surge" in home_html
    assert "onclick=" not in home_html.lower()

    app_js = (Path(web_app.app.static_folder) / "js" / "app.js").read_text(encoding="utf-8")
    for token in (
        "initHomeSurgePanel",
        "drawer-surge-diag",
        "drawer-briefing-match",
        "drawer-company-sec",
        "drawer-fin-stmt-sec",
        "fin-stmt-tbl",
        "data-fin-period",
        "st-prod",
        "sc-surge-bar",
        "https://finance.naver.com/item/news.naver?code=",
        "median_tval20_eok",
    ):
        assert token in app_js
