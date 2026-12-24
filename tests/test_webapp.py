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
        "drawer-fin-tip",
        "drawer-fin-gloss-btn",
        "FIN_TERM_GUIDE",
        "normalizeHttpUrl",
        "fin-stmt-tbl",
        "data-fin-period",
        "st-prod",
        "sc-surge-bar",
        "https://finance.naver.com/item/news.naver?code=",
        "median_tval20_eok",
    ):
        assert token in app_js


def test_non_featured_stock_news_route_no_500_and_live_enrich_reuses_cache(monkeypatch, tmp_path):
    """Codex P0-3 & P0-5: 비대표 종목 뉴스 API는 500 없이 정상 응답하고, 즉석 보강은 점수·상태를 갱신하며 재클릭 시 DB 캐시를 재사용."""
    import json
    from krx_desk import collector, db

    # 1) Non-featured stock news route must iterate stocks_index['items'] cleanly (never HTTP 500!)
    seen_calls = []

    def _fake_news(code, limit=5, name=""):
        seen_calls.append((code, name))
        return [{"title": f"{name} 실적 공시", "press": "테스트", "published": "2026-12-16 10:00", "url": "https://example.com/1"}]

    monkeypatch.setattr(collector, "fetch_stock_recent_news", _fake_news)
    client = web_app.app.test_client()
    r = client.get("/api/stock/012200/news")
    assert r.status_code == 200
    body = r.get_json()
    assert len(body["items"]) == 1
    assert seen_calls and seen_calls[0][0] == "012200" and seen_calls[0][1] != ""

    # 2) Live enrich updates fin_status/fin_score/fin_statement on 1st call and hits SQLite cache on 2nd call
    db_file = tmp_path / "enrich.db"
    db.init_db(db_file)
    monkeypatch.setattr(web_app, "DB_PATH", db_file)
    web_app._enrich_neg_cache.clear()

    fin_fetches = []
    ov_fetches = []
    stmt = {"annual": {"cols": [{"key": "202512", "title": "2025.12", "est": False}], "rows": {"매출액": [500], "영업이익": [60]}}}

    def _fake_fin(code):
        fin_fetches.append(code)
        return {
            "code": code, "per": 10.5, "pbr": 1.2, "roe": 12.0, "debt_ratio": 70.0,
            "revenue_yoy": 15.0, "op_income": 60, "op_income_prev": 40, "net_income": 45,
            "fin_period": "2025.12", "fin_basis": "확정", "statement_json": json.dumps(stmt, ensure_ascii=False),
        }

    def _fake_ov(code):
        ov_fetches.append(code)
        return {"code": code, "overview": ["전동공구 및 자동차 전장모터 제조 기업임."], "live_val": {"per": "10.5배", "pbr": "1.20배"}}

    monkeypatch.setattr(collector, "fetch_stock_financials_naver", _fake_fin)
    monkeypatch.setattr(collector, "fetch_company_overview_and_valuation", _fake_ov)

    base_detail = {"code": "012200", "name": "계양전기", "is_etf": False, "fin_status": "uncollected", "fin_score": 0, "fin_checks": [], "fin_metrics": {}}
    first = web_app._maybe_enrich_stock_detail_live("012200", base_detail)
    assert first["fin_status"] == "collected"
    assert first["fin_score"] == 4
    assert first["fin_statement"]["annual"]["rows"]["매출액"] == [500]
    assert first["profile"]["overview"] == ["전동공구 및 자동차 전장모터 제조 기업임."]
    assert len(fin_fetches) == 1 and len(ov_fetches) == 1

    # Second call with the same stale shard dict must read SQLite cache with ZERO external refetches!
    second = web_app._maybe_enrich_stock_detail_live("012200", base_detail)
    assert second["fin_status"] == "collected" and second["fin_score"] == 4
    assert len(fin_fetches) == 1 and len(ov_fetches) == 1


def test_codex63_partial_enrich_negative_cache_and_loopback_guard(monkeypatch, tmp_path):
    """gpt-6.3-astra P1: 개요 미제공 리츠 부분응답 재클릭 시 중복 외부 호출 차단 및 비로컬/비정상 종목코드 차단."""
    import json
    from krx_desk import collector, db

    db_file = tmp_path / "reit.db"
    db.init_db(db_file)
    monkeypatch.setattr(web_app, "DB_PATH", db_file)
    web_app._enrich_neg_cache.clear()

    ov_calls = []
    fin_calls = []

    def _fake_ov_reit(code):
        ov_calls.append(code)
        # Simulates REITs (e.g. 신한알파리츠) where live_val exists but overview bullets are empty
        return {"code": code, "overview": [], "live_val": {"per": "25.0배", "div_yield": "0.00%"}}

    def _fake_fin_reit(code):
        fin_calls.append(code)
        stmt = {"annual": {"cols": [{"key": "202512", "title": "2025.12", "est": False}], "rows": {"매출액": [100]}}}
        return {
            "code": code, "per": 25.0, "pbr": 0.9, "roe": 6.0, "debt_ratio": 110.0,
            "op_income": 40, "net_income": 30, "div_yield": 0.0,
            "fin_period": "2025.12", "fin_basis": "확정", "statement_json": json.dumps(stmt, ensure_ascii=False),
        }

    monkeypatch.setattr(collector, "fetch_company_overview_and_valuation", _fake_ov_reit)
    monkeypatch.setattr(collector, "fetch_stock_financials_naver", _fake_fin_reit)

    base = {"code": "293940", "name": "신한알파리츠", "is_etf": False, "fin_status": "uncollected", "fin_score": 0, "fin_checks": [], "fin_metrics": {}}
    first = web_app._maybe_enrich_stock_detail_live("293940", base)
    assert first["profile"]["live_val"]["div_yield"] == "0.00%"
    assert len(ov_calls) == 1 and len(fin_calls) == 1

    # Second click must respect per-field overview negative cache (ZERO duplicate WiseReport fetches!)
    second = web_app._maybe_enrich_stock_detail_live("293940", base)
    assert second["profile"]["live_val"]["per"] == "25.0배"
    assert len(ov_calls) == 1 and len(fin_calls) == 1

    # Invalid code rejected with 400; unknown code rejected with 404; non-loopback news/chart blocked; rate limit returns 429
    news_calls = []
    monkeypatch.setattr(collector, "fetch_stock_recent_news", lambda *a, **kw: news_calls.append(a) or [{"title": "x"}])
    client = web_app.app.test_client()
    assert client.get("/api/stock/BAD!/news").status_code == 400
    assert client.get("/api/stock/999999/news").status_code == 404
    assert client.get("/api/stock/999999/chart?tf=day").status_code == 404
    assert client.get("/api/stock/005930/chart?tf=day", environ_base={"REMOTE_ADDR": "192.168.0.99"}).status_code == 403
    r_lan = client.get("/api/stock/012200/news", environ_base={"REMOTE_ADDR": "192.168.0.99"})
    assert r_lan.status_code == 200 and r_lan.get_json()["items"] == []
    assert news_calls == []

    # Rate limiter cleanly throttles excessive news requests with HTTP 429
    with web_app._rate_limit_lock:
        web_app._rate_limit_hits["news"] = [web_app.time.time()] * 35
    r_429 = client.get("/api/stock/012200/news")
    assert r_429.status_code == 429 and r_429.get_json().get("throttled") is True
    with web_app._rate_limit_lock:
        web_app._rate_limit_hits.clear()


def test_codex63_r2_macro_single_flight_and_non_overlapping_cache_headers(monkeypatch):
    """gpt-6.3-astra R2 P1-7 & P1-10: /api/live-macro 동시 요청 단일화(8요청 -> 1호출) 및 _headers 중복 Cache-Control 제거."""
    import threading
    import time as _t
    import freeze as F
    from krx_desk import collector

    # 1) Non-overlapping Cache-Control rules in Cloudflare Pages _headers
    hdr = F.headers_file("default-src 'self'")
    assert "/static/*\n" not in hdr
    assert "/static/js/*\n  Cache-Control: public, max-age=300, must-revalidate" in hdr
    assert "/static/css/*\n  Cache-Control: public, max-age=300, must-revalidate" in hdr

    # 2) Single-flight lock coalesces 8 concurrent /api/live-macro cache-miss requests into 1 upstream call
    calls = []

    def _slow_macro():
        calls.append(1)
        _t.sleep(0.12)
        return {"updated_at": "2026-12-16 13:50", "indices": [], "breadth": {}}

    monkeypatch.setattr(collector, "fetch_macro_and_breadth", _slow_macro)
    web_app._live_macro_cache["ts"] = 0.0
    web_app._live_macro_cache["data"] = None

    statuses = []
    barrier = threading.Barrier(8)

    def _worker():
        c = web_app.app.test_client()
        barrier.wait()
        r = c.get("/api/live-macro")
        statuses.append(r.status_code)

    threads = [threading.Thread(target=_worker) for _ in range(8)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    assert statuses == [200] * 8
    assert len(calls) == 1  # Coalesced cleanly into a single upstream fetch!


def test_codex63_r5_immutable_release_tag_routing(monkeypatch, tmp_path):
    """gpt-6.3-astra R5 P0-C: Flask /api/stocks.json?r=run<N>_... 가 해당 불변 릴리스 세대를 격리 반환하고 경로 탈출을 차단."""
    import hashlib
    import json
    import content as C

    def _write_rel_manifest(d, rid):
        def _sha(p):
            return hashlib.sha256(p.read_bytes()).hexdigest()
        for fn, default_body in (
            ("featured_details.json", "{}"),
            ("briefing.json", json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []})),
        ):
            if not (d / fn).exists():
                (d / fn).write_text(default_body, encoding="utf-8")
        (d / "details").mkdir(exist_ok=True)
        sh_hashes = {}
        for bi in range(64):
            bn = f"{bi:02d}.json"
            sp = d / "details" / bn
            if not sp.exists():
                sp.write_text("{}", encoding="utf-8")
            sh_hashes[bn] = _sha(sp)
        rel_obj = {
            "run_id": rid, "release_dir": d.name, "as_of_date": "2026-12-16",
            "promoted_at": "2026-12-16 14:35:00", "analyzed_count": 1, "shard_count": 64,
            "checksums": {fn: _sha(d / fn) for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")},
            "shard_checksums": sh_hashes,
        }
        (d / "release.json").write_text(json.dumps(rel_obj), encoding="utf-8")

    rel_root = tmp_path / "releases"
    r98 = rel_root / "run_98_20261216_141000"
    r99 = rel_root / "run_99_20261216_143500"
    for d, rid, tag, score in ((r98, 98, "run98_20261216141000", 0), (r99, 99, "run99_20261216143500", 1)):
        (d / "details").mkdir(parents=True)
        (d / "snapshot.json").write_text(
            json.dumps({
                "meta": {"release_tag": tag, "run_id": rid, "as_of_date": "2026-12-16", "analyzed_count": 1, "market_counts": {}},
                "macro": {"updated_at": "", "indices": [], "breadth": {}},
                "sectors": [],
                "tabs": {"top30": [], "top100": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
            }),
            encoding="utf-8",
        )
        (d / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "as_of_date": "2026-12-16", "count": 1, "items": [{"code": "009310", "rebound_score": score}]}), encoding="utf-8")
        (d / "details" / "00.json").write_text(json.dumps({"009310": {"code": "009310", "release_tag": tag, "rebound_score": score}}), encoding="utf-8")
        _write_rel_manifest(d, rid)

    (tmp_path / "current_release.json").write_text(json.dumps({"run_id": 99, "release_dir": r99.name, "as_of_date": "2026-12-16", "analyzed_count": 1}), encoding="utf-8")
    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", tmp_path / "latest")
    monkeypatch.setattr(C, "active_release_dir", lambda: r99)

    client = web_app.app.test_client()
    res_98 = client.get("/api/stocks.json?r=run98_20261216141000").get_json()
    res_99 = client.get("/api/stocks.json?r=run99_20261216143500").get_json()
    res_trav_resp = client.get("/api/stocks.json?r=../../etc/passwd")
    assert res_98["release_tag"] == "run98_20261216141000" and res_98["items"][0]["rebound_score"] == 0
    assert res_99["release_tag"] == "run99_20261216143500" and res_99["items"][0]["rebound_score"] == 1
    assert res_trav_resp.status_code == 503  # R16 P1-4: Malformed/unsafe explicit ?r= MUST reject (NEVER fall back to active!)
    assert "no-store" in (res_trav_resp.headers.get("Cache-Control") or "")
    sh_98 = client.get("/api/details/00.json?r=run98_20261216141000").get_json()
    assert sh_98["009310"]["rebound_score"] == 0

    # Codex 6.3 R7 P0-2: Missing or corrupt shard for a stock present in promoted stocks_index MUST return 503 (NEVER live DB price under active release_tag!)
    (r99 / "details" / "00.json").unlink()
    r_missing = client.get("/api/stock/009310")
    assert r_missing.status_code == 503
    (r99 / "details" / "00.json").write_text("{CORRUPT JSON", encoding="utf-8")
    r_corrupt = client.get("/api/stock/009310")
    assert r_corrupt.status_code == 503

    # Codex 6.3 R8/R9 P0-2/P0-A: Corrupt, non-int analyzed_count, missing release_tag, or missing active pointer snapshot MUST all return HTTP 503 (no-store)!
    (r99 / "snapshot.json").write_text("{CORRUPT SNAPSHOT", encoding="utf-8")
    r_snap_bad = client.get("/api/snapshot.json")
    assert r_snap_bad.status_code == 503
    assert "no-store" in (r_snap_bad.headers.get("Cache-Control") or "")

    (r99 / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": "bad", "as_of_date": "2026-12-16", "release_tag": "run99_x"}}), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 503

    (r99 / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16"}}), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 503

    # External pointer points to run_104 whose snapshot.json is missing while latest/ holds older run_99 -> MUST return 503 (never leak run_99!)
    (r99 / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "release_tag": "run99_x", "run_id": 99}}), encoding="utf-8")
    (tmp_path / "latest").mkdir(exist_ok=True)
    (tmp_path / "latest" / "snapshot.json").write_text((r99 / "snapshot.json").read_text(encoding="utf-8"), encoding="utf-8")
    (rel_root / "run_104_20261216_161037").mkdir(parents=True, exist_ok=True)
    (tmp_path / "current_release.json").write_text(json.dumps({"run_id": 104, "release_dir": "run_104_20261216_161037", "as_of_date": "2026-12-16", "analyzed_count": 4418}), encoding="utf-8")
    r_missing_active = client.get("/api/snapshot.json")
    assert r_missing_active.status_code == 503
    assert "no-store" in (r_missing_active.headers.get("Cache-Control") or "")

    # Codex 6.3 R10 P0-A & P1-C: Enforce generation-ID equality across pointer run_id, snapshot meta.run_id, and release_tag,
    # AND reject float/bool/1e999(inf) analyzed_count or run_id with HTTP 503 (ZERO HTTP 500!)
    r105 = rel_root / "run_105_20261216_163000"
    r105.mkdir(parents=True, exist_ok=True)
    (r105 / "stocks_index.json").write_text(json.dumps({"release_tag": "run105_20261216163000", "as_of_date": "2026-12-16", "count": 4418, "items": []}), encoding="utf-8")
    (tmp_path / "current_release.json").write_text(
        json.dumps({"run_id": 105, "release_dir": "run_105_20261216_163000", "as_of_date": "2026-12-16", "analyzed_count": 4418}),
        encoding="utf-8",
    )
    bad_snap_payloads = [
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 104, "release_tag": "run104_20261216161000"}}),
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "release_tag": "run104_20261216161000"}}),
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run104_20261216161000"}}),
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run103_20261216154723"}}),
        json.dumps({"meta": {"analyzed_count": 4418.5, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run105_20261216163000"}}),
        json.dumps({"meta": {"analyzed_count": True, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run105_20261216163000"}}),
        '{"meta": {"analyzed_count": 1e999, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run105_20261216163000"}}',
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": True, "release_tag": "run105_20261216163000"}}),
        '{"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 1e999, "release_tag": "run105_20261216163000"}}',
    ]
    for bad_raw in bad_snap_payloads:
        (r105 / "snapshot.json").write_text(bad_raw, encoding="utf-8")
        _write_rel_manifest(r105, 105)
        resp_bad = client.get("/api/snapshot.json")
        assert resp_bad.status_code == 503, f"Expected 503 for {bad_raw}, got {resp_bad.status_code}"
        assert "no-store" in (resp_bad.headers.get("Cache-Control") or "")

    # Valid matched run_105 snapshot with valid manifest MUST return HTTP 200
    (r105 / "snapshot.json").write_text(
        json.dumps({
            "meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run105_20261216163000", "market_counts": {}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {"top30": [], "top100": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
        }),
        encoding="utf-8",
    )
    _write_rel_manifest(r105, 105)
    rel_105 = json.loads((r105 / "release.json").read_text(encoding="utf-8"))
    rel_105["analyzed_count"] = 4418
    (r105 / "release.json").write_text(json.dumps(rel_105), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 200
    # Non-int / 1e999 pointer run_id MUST also return 503 (never 500)
    for bad_ptr in (
        '{"run_id": 1e999, "release_dir": "run_105_20261216_163000"}',
        '{"run_id": true, "release_dir": "run_105_20261216_163000"}',
        '{"run_id": 105.5, "release_dir": "run_105_20261216_163000"}',
    ):
        (tmp_path / "current_release.json").write_text(bad_ptr, encoding="utf-8")
        assert client.get("/api/snapshot.json").status_code == 503


def test_codex63_r11_manifest_sha256_ssr_and_freeze_generation_guards(monkeypatch, tmp_path):
    """gpt-6.3-astra R11 P0-1: 외부 포인터 부재 시 latest/current.json·release.json·SHA-256 교차 검증,
    정적 빌드(freeze.build_dist) 사전 68/68 SHA-256 차단, SSR 홈/스크리너 손상 스냅샷 가격 비노출(503)."""
    import hashlib
    import json
    import content as C
    import freeze as F

    latest = tmp_path / "latest"
    (latest / "details").mkdir(parents=True)
    snap_106 = {
        "meta": {
            "run_id": 106, "release_tag": "run106_20261216170000", "as_of_date": "2026-12-16",
            "analyzed_count": 1, "corp_liquid_count": 1, "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
            "market_counts": {"KOSPI": 1, "KOSDAQ": 0, "ETF": 0},
        },
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": [{"code": "005930", "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": 70000, "change_1d": 1.2, "dd_5y": -25.0, "dd_1y": -10.0, "dd_6m": -8.0, "dd_3m": -5.0, "dd_1m": -2.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
    }
    snap_103 = {
        "meta": {
            "run_id": 103, "release_tag": "run103_20261216154807", "as_of_date": "2026-12-16",
            "analyzed_count": 1, "corp_liquid_count": 1, "confirmed_5_5_count": 0, "fin_and_rebound_count": 0,
            "market_counts": {"KOSPI": 0, "KOSDAQ": 1, "ETF": 0},
        },
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": [{"code": "261780", "name": "아리바이오랩", "market": "KOSDAQ", "sector": "바이오", "close": 4510, "change_1d": 0.5, "dd_5y": -30.0, "dd_1y": -20.0, "dd_6m": -12.0, "dd_3m": -8.0, "dd_1m": -4.0, "ret_1w": 1.0, "fin_score": 2, "rebound_score": 3}], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
    }

    def _sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    # Write clean run_106 files first to compute genuine 68/68 SHA-256 hashes
    (latest / "snapshot.json").write_text(json.dumps(snap_106), encoding="utf-8")
    (latest / "stocks_index.json").write_text(json.dumps({"as_of_date": "2026-12-16", "release_tag": "run106_20261216170000", "count": 1, "items": [{"code": "005930"}]}), encoding="utf-8")
    (latest / "featured_details.json").write_text(json.dumps({"005930": {"code": "005930", "release_tag": "run106_20261216170000"}}), encoding="utf-8")
    (latest / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    shard_hashes = {}
    for bi in range(64):
        bname = f"{bi:02d}.json"
        sp = latest / "details" / bname
        sp.write_text("{}", encoding="utf-8")
        shard_hashes[bname] = _sha(sp)
    rel_manifest = {
        "run_id": 106,
        "release_dir": "run_106_20261216_170000",
        "as_of_date": "2026-12-16",
        "promoted_at": "2026-12-16 17:00:00",
        "analyzed_count": 1,
        "shard_count": 64,
        "checksums": {fn: _sha(latest / fn) for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")},
        "shard_checksums": shard_hashes,
    }
    (latest / "release.json").write_text(json.dumps(rel_manifest), encoding="utf-8")
    (latest / "current.json").write_text(
        json.dumps({"run_id": 106, "release_dir": "run_106_20261216_170000", "as_of_date": "2026-12-16", "analyzed_count": 1}),
        encoding="utf-8",
    )

    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", latest)
    monkeypatch.setattr(F, "STAGING", tmp_path / "dist_staging")
    monkeypatch.setattr(F, "DIST", tmp_path / "dist_out")

    client = web_app.app.test_client()
    # Baseline valid run_106 without external pointer -> 200!
    assert client.get("/api/snapshot.json").status_code == 200
    assert client.get("/").status_code == 200

    # Fault A (R11 P0-1): Overwrite snapshot.json with old-gen run_103 while current.json & release.json declare 106!
    (latest / "snapshot.json").write_text(json.dumps(snap_103), encoding="utf-8")
    r_api = client.get("/api/snapshot.json")
    assert r_api.status_code == 503 and "no-store" in (r_api.headers.get("Cache-Control") or "")
    assert client.get("/api/release.json").status_code == 503
    r_home = client.get("/")
    assert r_home.status_code == 503 and "no-store" in (r_home.headers.get("Cache-Control") or "")
    assert "4,510" not in r_home.get_data(as_text=True)
    try:
        F.build_dist()
        assert False, "Expected freeze.build_dist() to abort on mismatched manifest/SHA-256!"
    except SystemExit:
        pass

    # Fault B (R11 P0-1 SSR leak): Tamper snapshot.json with fake price 987,654,321 (even keeping run_id=106!) -> SHA-256 catches it and SSR returns 503 with ZERO leak!
    snap_tampered = json.loads(json.dumps(snap_106))
    snap_tampered["tabs"]["top30"][0]["close"] = 987654321
    (latest / "snapshot.json").write_text(json.dumps(snap_tampered), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 503
    r_home2 = client.get("/")
    assert r_home2.status_code == 503 and "987,654,321" not in r_home2.get_data(as_text=True) and "987654321" not in r_home2.get_data(as_text=True)
    assert client.get("/screener").status_code == 503

    # Fault C (R11 P0-1): Missing meta.run_id without external pointer -> 503!
    (latest / "release.json").unlink()
    (latest / "current.json").unlink()
    snap_no_rid = json.loads(json.dumps(snap_106))
    del snap_no_rid["meta"]["run_id"]
    (latest / "snapshot.json").write_text(json.dumps(snap_no_rid), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 503
    assert client.get("/").status_code == 503


def test_codex63_r12_stale_internal_pointer_and_all_68_file_sha256_guards(monkeypatch, tmp_path):
    """gpt-6.3-astra R12 P0-1 & P0-2: 외부 포인터 부재 시 구세대 latest/current.json 우회 차단 +
    Flask 68개 전체 파일(snapshot/stocks/featured/briefing/details 00..63, ?r= 태그, /api/stock/<code>, 체크섬 누락) SHA-256 강제."""
    import hashlib
    import json
    import content as C
    import freeze as F
    from krx_desk.analyzer import detail_bucket

    def _sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def _write_complete_release(rdir, rid, tag, code, close_px):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        bkt = detail_bucket(code)
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": "2026-12-16",
                "analyzed_count": 1, "corp_liquid_count": 1, "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
                "market_counts": {"KOSPI": 1, "KOSDAQ": 0, "ETF": 0},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {"top30": [{"code": code, "name": "테스트", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
        }
        detail_obj = {"code": code, "name": "테스트", "release_tag": tag, "as_of": "2026-12-16", "close": close_px, "last_vol": 1000, "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}]}
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": 1, "items": [{"code": code, "close": close_px}]}), encoding="utf-8")
        (rdir / "featured_details.json").write_text(json.dumps({code: detail_obj}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "market_line": f"LINE_{rid}", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        sh_hashes = {}
        for bi in range(64):
            bn = f"{bi:02d}.json"
            sp = rdir / "details" / bn
            sp.write_text(json.dumps({code: detail_obj} if f"{bi:02d}" == bkt else {}), encoding="utf-8")
            sh_hashes[bn] = _sha(sp)
        rel_obj = {
            "run_id": rid, "release_dir": rdir.name, "as_of_date": "2026-12-16",
            "promoted_at": "2026-12-16 17:20:00", "analyzed_count": 1, "shard_count": 64,
            "checksums": {fn: _sha(rdir / fn) for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")},
            "shard_checksums": sh_hashes,
        }
        (rdir / "release.json").write_text(json.dumps(rel_obj), encoding="utf-8")
        (rdir / "current.json").write_text(
            json.dumps({"run_id": rid, "release_dir": rdir.name, "as_of_date": "2026-12-16", "analyzed_count": 1}),
            encoding="utf-8",
        )
        return bkt, rel_obj

    rel_root = tmp_path / "releases"
    r103 = rel_root / "run_103_20261216_154800"
    r107 = rel_root / "run_107_20261216_172000"
    _write_complete_release(r103, 103, "run103_20261216154800", "252670", 115)
    bkt107, rel107_manifest = _write_complete_release(r107, 107, "run107_20261216172000", "005930", 70000)

    import shutil
    latest = tmp_path / "latest"
    shutil.copytree(r107, latest)

    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", latest)
    monkeypatch.setattr(F, "STAGING", tmp_path / "dist_staging")
    monkeypatch.setattr(F, "DIST", tmp_path / "dist_out")
    client = web_app.app.test_client()

    # Control: clean run_107 without external pointer -> 200 across all routes!
    assert client.get("/api/snapshot.json").status_code == 200
    assert client.get("/api/stocks.json").status_code == 200
    assert client.get("/api/featured_details.json").status_code == 200
    assert client.get(f"/api/details/{bkt107}.json").status_code == 200
    assert client.get("/api/briefing.json").status_code == 200
    assert client.get("/api/stock/005930").status_code == 200

    # P0-1: Replace ONLY latest/current.json with old-gen run_103 while latest/release.json is run_107 and releases/run_103 exists!
    (latest / "current.json").write_text((r103 / "current.json").read_text(encoding="utf-8"), encoding="utf-8")
    for path in ("/api/snapshot.json", "/api/release.json", "/api/stocks.json", "/api/briefing.json", "/api/stock/005930", "/api/stock/252670", "/", "/screener"):
        r = client.get(path)
        assert r.status_code == 503, f"P0-1 expected 503 on {path}, got {r.status_code}"
        assert "no-store" in (r.headers.get("Cache-Control") or "")
    try:
        F.build_dist()
        assert False, "P0-1 expected freeze.build_dist() to abort on stale latest/current.json!"
    except SystemExit:
        pass
    # Restore valid latest/current.json
    (latest / "current.json").write_text((r107 / "current.json").read_text(encoding="utf-8"), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 200

    # P0-2: Point external pointer to r107, tamper each non-snapshot file & verify HTTP 503 (both active AND ?r=tag AND /api/stock/<code>)!
    (tmp_path / "current_release.json").write_text((r107 / "current.json").read_text(encoding="utf-8"), encoding="utf-8")
    tag107 = "run107_20261216172000"

    # (a) Tamper stocks_index.json -> stocks API AND /api/stock/<code> (both active & ?r=tag) MUST return 503 (R13 P0-2 68/68)!
    orig_idx = (r107 / "stocks_index.json").read_text(encoding="utf-8")
    (r107 / "stocks_index.json").write_text(orig_idx.replace("70000", "987654321"), encoding="utf-8")
    assert client.get("/api/stocks.json").status_code == 503
    assert client.get(f"/api/stocks.json?r={tag107}").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag107}").status_code == 503
    (r107 / "stocks_index.json").write_text(orig_idx, encoding="utf-8")

    # (b) Tamper featured_details.json
    orig_feat = (r107 / "featured_details.json").read_text(encoding="utf-8")
    (r107 / "featured_details.json").write_text(orig_feat.replace("70000", "987654321"), encoding="utf-8")
    assert client.get("/api/featured_details.json").status_code == 503
    assert client.get(f"/api/featured_details.json?r={tag107}").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag107}").status_code == 503
    (r107 / "featured_details.json").write_text(orig_feat, encoding="utf-8")

    # (c) Tamper detail shard
    shard_p = r107 / "details" / f"{bkt107}.json"
    orig_sh = shard_p.read_text(encoding="utf-8")
    shard_p.write_text(orig_sh.replace("70000", "987654321"), encoding="utf-8")
    assert client.get(f"/api/details/{bkt107}.json").status_code == 503
    assert client.get(f"/api/details/{bkt107}.json?r={tag107}").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag107}").status_code == 503
    shard_p.write_text(orig_sh, encoding="utf-8")

    # (d) Tamper briefing.json -> briefing API, /, AND /api/stock/<code> (both active & ?r=tag) MUST return 503 (R13 P0-2 68/68)!
    orig_br = (r107 / "briefing.json").read_text(encoding="utf-8")
    (r107 / "briefing.json").write_text(orig_br.replace("LINE_107", "TAMPERED_LINE"), encoding="utf-8")
    assert client.get("/api/briefing.json").status_code == 503
    assert client.get("/").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag107}").status_code == 503
    (r107 / "briefing.json").write_text(orig_br, encoding="utf-8")

    # (e) Remove snapshot.json entry from release.json checksums AND tamper snapshot price -> MUST fail closed (503, ZERO 987,654,321 leak!)
    orig_snap = (r107 / "snapshot.json").read_text(encoding="utf-8")
    bad_rel = json.loads(json.dumps(rel107_manifest))
    del bad_rel["checksums"]["snapshot.json"]
    (r107 / "release.json").write_text(json.dumps(bad_rel), encoding="utf-8")
    (r107 / "snapshot.json").write_text(orig_snap.replace("70000", "987654321"), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 503
    r_h = client.get("/")
    assert r_h.status_code == 503 and "987,654,321" not in r_h.get_data(as_text=True) and "987654321" not in r_h.get_data(as_text=True)

    # (f) R13 P0-2: Delete BOTH current.json AND release.json inside active immutable dir -> MUST fail closed (503, ZERO bypass!)
    (r107 / "release.json").unlink()
    (r107 / "current.json").unlink()
    assert client.get("/api/snapshot.json").status_code == 503
    assert client.get("/").status_code == 503
    assert client.get("/api/stocks.json").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503

    # (g) R13 P0-2: Active release is r103, explicit ?r=run107_... requested while r107/snapshot.json is missing -> MUST return 503 (NEVER fall back to r103!)
    (r107 / "snapshot.json").unlink()
    (tmp_path / "current_release.json").write_text((r103 / "current.json").read_text(encoding="utf-8"), encoding="utf-8")
    assert client.get("/api/snapshot.json").status_code == 200
    assert client.get(f"/api/stocks.json?r={tag107}").status_code == 503
    assert client.get(f"/api/details/{bkt107}.json?r={tag107}").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag107}").status_code == 503
    assert client.get(f"/api/stock/252670?r={tag107}").status_code == 503


def test_codex63_r14_swap_window_http_503_across_all_routes_and_retries(monkeypatch, tmp_path):
    """gpt-6.3-astra R14 P0-1: 외부 포인터 부재 승격 교체 구간(1차·2차 rename 사이 및 재시도 중)에
    77개 전체 Flask 경로가 빈 200이나 미승격 SQLite 조회 대신 100% HTTP 503(no-store)을 유지하는지 검증."""
    import hashlib
    import json
    import shutil
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    tdb = tmp_path / "swap_test.db"
    db.init_db(tdb)
    with db.get_conn(tdb) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("005930", "삼성전자", "KOSPI", "반도체", 70000, 1.0, 400_000_000_000_000, 987654321, 1_000_000_000, 0, "2026-12-16T15:46:00"),
        )
        for day_i in range(30):
            conn.execute(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                ("005930", f"2026-11-{day_i+1:02d}" if day_i < 30 else "2026-12-16", 70000, 70500, 69500, 70000, 987654321),
            )
        conn.execute(
            "INSERT INTO active_releases(as_of_date, run_id, release_dir, promoted_at) VALUES (?,?,?,?)",
            ("2026-12-16", 109, "run_109_20261216_180235", "2026-12-16 18:02:53"),
        )

    def _sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def _mk_rel(rdir, rid, tag, close_px):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        bkt = detail_bucket("005930")
        snap = {
            "meta": {"run_id": rid, "release_tag": tag, "as_of_date": "2026-12-16", "analyzed_count": 1, "corp_liquid_count": 1, "confirmed_5_5_count": 1, "fin_and_rebound_count": 1, "market_counts": {"KOSPI": 1}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {"top30": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}], "top100": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "fin_score": 4, "rebound_score": 5}], "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
        }
        det = {"code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": "2026-12-16", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000, "fin_score": 4, "rebound_score": 5, "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}]}
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": 1, "items": [{"code": "005930", "as_of": "2026-12-16", "close": close_px, "fin_score": 4, "rebound_score": 5}]}), encoding="utf-8")
        (rdir / "featured_details.json").write_text(json.dumps({"005930": det}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        sh_hashes = {}
        for bi in range(64):
            bn = f"{bi:02d}.json"
            sp = rdir / "details" / bn
            sp.write_text(json.dumps({"005930": det} if f"{bi:02d}" == bkt else {}), encoding="utf-8")
            sh_hashes[bn] = _sha(sp)
        rel_obj = {"run_id": rid, "release_dir": rdir.name, "as_of_date": "2026-12-16", "promoted_at": "2026-12-16 18:02:53", "analyzed_count": 1, "shard_count": 64, "checksums": {fn: _sha(rdir / fn) for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")}, "shard_checksums": sh_hashes}
        (rdir / "release.json").write_text(json.dumps(rel_obj), encoding="utf-8")
        (rdir / "current.json").write_text(json.dumps({"run_id": rid, "release_dir": rdir.name, "as_of_date": "2026-12-16", "analyzed_count": 1}), encoding="utf-8")
        return snap

    rel_root = tmp_path / "releases"
    r103 = rel_root / "run_103_20261216_154800"
    r109 = rel_root / "run_109_20261216_180235"
    r110 = rel_root / "run_110_20261216_182000"
    _mk_rel(r103, 103, "run103_20261216154800", 60000)
    _mk_rel(r109, 109, "run109_20261216180250", 70000)
    sn110 = _mk_rel(r110, 110, "run110_20261216182000", 71000)

    latest = tmp_path / "latest"
    shutil.copytree(r109, latest)
    # Tamper ONLY latest/current.json to stale 103 while external current_release.json is ABSENT
    (latest / "current.json").write_text((r103 / "current.json").read_text(encoding="utf-8"), encoding="utf-8")

    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", latest)
    monkeypatch.setattr(web_app, "DB_PATH", tdb)
    client = web_app.app.test_client()

    all_77_routes = [
        "/", "/screener", "/comic", "/guide", "/faq",
        "/api/snapshot.json", "/api/release.json", "/api/stocks.json",
        "/api/featured_details.json", "/api/briefing.json", "/api/palette.json",
        "/api/stock/005930", "/api/stock/252670",
    ] + [f"/api/details/{bi:02d}.json" for bi in range(64)]

    def _assert_all_77_503(phase: str):
        for p in all_77_routes:
            resp = client.get(p)
            assert resp.status_code == 503, f"[{phase}] expected 503 on {p}, got {resp.status_code}"
            assert "no-store" in (resp.headers.get("Cache-Control") or ""), f"[{phase}] missing no-store on {p}"
            assert "987654321" not in resp.get_data(as_text=True), f"[{phase}] leaked unpromoted DB value on {p}"

    _assert_all_77_503("pre_promote")

    orig_rn = run_daily._rename_retry
    calls = {"n": 0}
    checked_mid_swap = {"ok": False}

    def _inspect_mid_swap_and_fail(src, dst):
        calls["n"] += 1
        if calls["n"] == 2:
            # Right between 1st rename (latest -> backup) and 2nd rename (mirror -> latest): latest/ does NOT exist!
            assert not latest.exists()
            assert not (tmp_path / "current_release.json").exists()
            _assert_all_77_503("mid_swap_between_renames")
            checked_mid_swap["ok"] = True
            raise PermissionError("Simulated lock on 2nd rename")
        return orig_rn(src, dst)

    monkeypatch.setattr(run_daily, "_rename_retry", _inspect_mid_swap_and_fail)
    try:
        run_daily._promote_release(r110, latest, run_id=110, as_of_date="2026-12-16", snapshot=sn110, db_path=tdb)
        assert False, "Expected PermissionError on 2nd rename!"
    except PermissionError:
        pass
    assert checked_mid_swap["ok"] is True
    assert not (tmp_path / "current_release.json").exists()
    assert not (tmp_path / ".release_promoting").exists()
    _assert_all_77_503("post_rollback")
    # R15 P0-1 Repro B: Rolled-back run_110 MUST NOT be queryable via full OR short ?r= tag!
    assert client.get("/api/stocks.json?r=run110_20261216182000").status_code == 503
    assert client.get("/api/stocks.json?r=run110").status_code == 503
    assert client.get("/api/stock/005930?r=run110_20261216182000").status_code == 503
    assert client.get("/api/stock/005930?r=run110").status_code == 503
    # Already-committed r109 remains queryable via explicit tag
    assert client.get("/api/stocks.json?r=run109_20261216180250").status_code == 200

    # R15 P0-1 Repro A: 2nd rename SUCCEEDS (latest=run_111), pointer replace FAILS -> MUST block ALL 77 routes,
    # ?r=run111 tags, AND freeze.build_dist() BEFORE pointer flip, then isolate run_111 after rollback!
    import freeze as F
    monkeypatch.setattr(run_daily, "_rename_retry", orig_rn)
    monkeypatch.setattr(F, "STAGING", tmp_path / "dist_st_r15")
    monkeypatch.setattr(F, "DIST", tmp_path / "dist_out_r15")
    r111 = rel_root / "run_111_20261216_183500"
    sn111 = _mk_rel(r111, 111, "run111_20261216183500", 72000)

    orig_path_replace = Path.replace
    checked_pre_ptr = {"ok": False}

    def _fail_ext_ptr_replace(self: Path, target: Path):
        if Path(target).name == "current_release.json":
            # At this exact instant: 2nd rename SUCCEEDED (latest has run_111), .release_promoting exists, ext pointer NOT flipped yet!
            assert latest.exists() and (tmp_path / ".release_promoting").exists()
            _assert_all_77_503("post_rename2_pre_pointer")
            assert client.get("/api/stocks.json?r=run111_20261216183500").status_code == 503
            assert client.get("/api/stocks.json?r=run111").status_code == 503
            assert client.get("/api/stock/005930?r=run111_20261216183500").status_code == 503
            try:
                F.build_dist()
                assert False, "Expected freeze.build_dist() to abort during .release_promoting before pointer flip!"
            except SystemExit:
                pass
            checked_pre_ptr["ok"] = True
            raise PermissionError("Simulated pointer replace failure")
        return orig_path_replace(self, target)

    monkeypatch.setattr(Path, "replace", _fail_ext_ptr_replace)
    try:
        run_daily._promote_release(r111, latest, run_id=111, as_of_date="2026-12-16", snapshot=sn111, db_path=tdb)
        assert False, "Expected PermissionError on pointer replace!"
    except PermissionError:
        pass
    monkeypatch.setattr(Path, "replace", orig_path_replace)
    assert checked_pre_ptr["ok"] is True
    assert not (tmp_path / "current_release.json").exists()
    assert not (tmp_path / ".release_promoting").exists()
    _assert_all_77_503("post_ptr_rollback")
    assert client.get("/api/stocks.json?r=run111_20261216183500").status_code == 503
    assert client.get("/api/stocks.json?r=run111").status_code == 503
    assert client.get("/api/stock/005930?r=run111_20261216183500").status_code == 503

    # R15 P2-1: Glossary observed-bar counts MUST match analyzer/app.js (1,250봉 / 250봉)
    g_txt = " ".join(item["desc"] for item in C.BEGINNER_GLOSSARY)
    assert "1,250봉" in g_txt and "250봉" in g_txt and "1,000봉" not in g_txt and "200봉" not in g_txt


def test_codex63_r16_p0_1_p0_2_p1_4_p2_1_p2_2_promotion_recovery_tags_and_briefing(tmp_path, monkeypatch):
    """gpt-6.3-astra R16 P0-1, P0-2, P1-4, P2-1, P2-2 종합 회귀 검증:
    1) P0-1: latest 부재 + 포인터 교체 실패 + latest 삭제 잠금 시 미승격 112 전 경로 503 & freeze 중단
    2) P0-2: 포인터 교체 직후 크래시 / current.json 실패 / .uncommitted·.release_promoting 삭제 권한 오류 후
       reconcile_runtime_state() 68/68 해시 재검증 복구 -> 77/77 200, ?r= 200, freeze 성공
    3) P1-4: 잘못된 명시적 ?r= 태그(run0111, run111_, not-a-tag, ../run111, 빈값) 모두 503 차단 (활성 세대 폴백 금지)
    4) P2-1: 승격 초기 실패(copytree/마커/1차 rename/백업 복원 실패) 시 스테이징 랭킹 0행 & 스테이지 격리
    5) P2-2: 동적 Flask(비루프백) /api/briefing.json 및 날짜별 브리핑 API 내부 메타 노출 0건."""
    import hashlib
    import json
    import shutil
    from pathlib import Path
    import freeze as F
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    tdb = tmp_path / "r16_web.db"
    db.init_db(tdb)

    def _sha(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def _mk_rel(rdir: Path, rid: int, tag: str, close_px: int):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        bkt = detail_bucket("005930")
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": "2026-12-16",
                "analyzed_count": 1, "corp_liquid_count": 1,
                "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
                "market_counts": {"KOSPI": 1},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5}],
                "top100": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}],
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        det = {
            "code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": "2026-12-16",
            "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000,
            "fin_score": 4, "rebound_score": 5,
            "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}],
        }
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": 1, "items": [{"code": "005930", "as_of": "2026-12-16", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}]}),
            encoding="utf-8",
        )
        (rdir / "featured_details.json").write_text(json.dumps({"005930": det}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        for bi in range(64):
            (rdir / "details" / f"{bi:02d}.json").write_text(
                json.dumps({"005930": det} if f"{bi:02d}" == bkt else {}),
                encoding="utf-8",
            )
        return snap

    all_77_routes = [
        "/", "/screener", "/comic", "/guide", "/faq",
        "/api/snapshot.json", "/api/release.json", "/api/stocks.json",
        "/api/featured_details.json", "/api/briefing.json", "/api/palette.json",
        "/api/stock/005930", "/api/stock/252670",
    ] + [f"/api/details/{bi:02d}.json" for bi in range(64)]

    # ── 1) P0-1: had_prev=False + no ext pointer + pointer replace fails + latest locked during rollback! ──
    p01_dir = tmp_path / "p01"
    p01_rel = p01_dir / "releases"
    p01_lat = p01_dir / "latest"
    r112 = p01_rel / "run_112_20261216_190000"
    sn112 = _mk_rel(r112, 112, "run112_20261216190000", 72000)

    monkeypatch.setattr(C, "DATA_DIR", p01_dir)
    monkeypatch.setattr(C, "LATEST_DIR", p01_lat)
    monkeypatch.setattr(web_app, "DB_PATH", tdb)
    monkeypatch.setattr(F, "STAGING", p01_dir / "dist_st")
    monkeypatch.setattr(F, "DIST", p01_dir / "dist_out")
    client = web_app.app.test_client()

    orig_replace = Path.replace
    orig_rn = run_daily._rename_retry
    orig_rmtree = shutil.rmtree
    lock_active = {"on": True}

    def _p01_replace(self: Path, target: Path):
        if Path(target).name == "current_release.json":
            raise PermissionError("Simulated ext pointer replace failure")
        return orig_replace(self, target)

    def _p01_rename(src: Path, dst: Path):
        if lock_active["on"] and Path(src).resolve() == p01_lat.resolve():
            raise PermissionError("Simulated Windows lock preventing latest rename-out")
        return orig_rn(src, dst)

    def _p01_rmtree(path, *a, **kw):
        if lock_active["on"] and Path(path).resolve() == p01_lat.resolve():
            if kw.get("ignore_errors"):
                return None  # Simulates locked files left behind under ignore_errors=True!
            raise PermissionError("Simulated Windows lock on latest rmtree")
        return orig_rmtree(path, *a, **kw)

    monkeypatch.setattr(Path, "replace", _p01_replace)
    monkeypatch.setattr(run_daily, "_rename_retry", _p01_rename)
    monkeypatch.setattr(shutil, "rmtree", _p01_rmtree)
    try:
        run_daily._promote_release(r112, p01_lat, run_id=112, as_of_date="2026-12-16", snapshot=sn112, db_path=tdb)
        assert False, "Expected PermissionError!"
    except PermissionError:
        pass
    monkeypatch.setattr(Path, "replace", orig_replace)
    monkeypatch.setattr(run_daily, "_rename_retry", orig_rn)
    monkeypatch.setattr(shutil, "rmtree", orig_rmtree)

    assert not (p01_dir / "current_release.json").exists()
    assert (p01_dir / ".release_promoting").exists()  # MUST NOT clear promote_marker on failed rollback!
    assert (p01_lat / ".uncommitted").exists()  # Mirror KEPT .uncommitted!
    assert not r112.exists()  # Stage quarantined to .failed_releases/
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 112").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM ranking_version_tabs WHERE run_id = 112").fetchone()[0] == 0
    for route in all_77_routes:
        resp = client.get(route)
        assert resp.status_code == 503, f"[P0-1] expected 503 on {route}, got {resp.status_code}"
        assert "no-store" in (resp.headers.get("Cache-Control") or "")
    for tq in ("run112_20261216190000", "run112"):
        assert client.get(f"/api/stocks.json?r={tq}").status_code == 503
        assert client.get(f"/api/stock/005930?r={tq}").status_code == 503
    try:
        F.build_dist()
        assert False, "Expected SystemExit in freeze.build_dist()!"
    except SystemExit:
        pass
    assert not (p01_dir / "dist_out").exists()

    # Once lock releases, reconcile_runtime_state() cleans uncommitted latest & .release_promoting!
    lock_active["on"] = False
    db.reconcile_runtime_state(db_path=tdb, data_dir=p01_dir, latest_dir=p01_lat, hold_lock=True)
    assert not p01_lat.exists()
    assert not (p01_dir / ".release_promoting").exists()

    # ── 2) P0-2: Post-commit crash & PermissionError recovery across all 4 failure points ──
    p02_dir = tmp_path / "p02"
    p02_rel = p02_dir / "releases"
    p02_lat = p02_dir / "latest"
    monkeypatch.setattr(C, "DATA_DIR", p02_dir)
    monkeypatch.setattr(C, "LATEST_DIR", p02_lat)
    monkeypatch.setattr(F, "STAGING", p02_dir / "dist_st")
    monkeypatch.setattr(F, "DIST", p02_dir / "dist_out")

    # Baseline committed run 111
    r111 = p02_rel / "run_111_20261216_183800"
    sn111 = _mk_rel(r111, 111, "run111_20261216183800", 71000)
    run_daily._promote_release(r111, p02_lat, run_id=111, as_of_date="2026-12-16", snapshot=sn111, db_path=tdb)

    # (a) Crash right after pointer flip (before DB commit / current.json / .uncommitted / .release_promoting cleanup)
    r112a = p02_rel / "run_112_20261216_190100"
    sn112a = _mk_rel(r112a, 112, "run112_20261216190100", 72000)
    orig_commit = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("Simulated post-ptr crash")))
    try:
        run_daily._promote_release(r112a, p02_lat, run_id=112, as_of_date="2026-12-16", snapshot=sn112a, db_path=tdb)
        assert False, "Expected simulated crash!"
    except RuntimeError:
        pass
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)
    assert (p02_dir / "current_release.json").exists()
    assert (r112a / ".uncommitted").exists() and (p02_lat / ".uncommitted").exists() and (p02_dir / ".release_promoting").exists()
    db.reconcile_runtime_state(db_path=tdb, data_dir=p02_dir, latest_dir=p02_lat, hold_lock=True)
    assert not (r112a / ".uncommitted").exists() and (r112a / "current.json").exists()
    assert not (p02_lat / ".uncommitted").exists() and (p02_lat / "current.json").exists()
    assert not (p02_dir / ".release_promoting").exists()
    for route in all_77_routes:
        if route != "/api/stock/252670":
            assert client.get(route).status_code == 200, f"[P0-2a] {route}"
    assert client.get("/api/stocks.json?r=run112_20261216190100").status_code == 200
    assert client.get("/api/stocks.json?r=run112").status_code == 200
    assert F.build_dist().exists()

    # (b) .uncommitted unlink PermissionError -> MUST raise RuntimeError (never silent success), and recover cleanly!
    r113 = p02_rel / "run_113_20261216_190200"
    sn113 = _mk_rel(r113, 113, "run113_20261216190200", 73000)
    orig_unlink = run_daily._unlink_retry
    monkeypatch.setattr(run_daily, "_unlink_retry", lambda p: (_ for _ in ()).throw(PermissionError("locked")) if Path(p).name == ".uncommitted" else orig_unlink(p))
    try:
        run_daily._promote_release(r113, p02_lat, run_id=113, as_of_date="2026-12-16", snapshot=sn113, db_path=tdb)
        assert False, "Expected RuntimeError when .uncommitted unlink fails!"
    except RuntimeError as exc:
        assert ".uncommitted" in str(exc)
    monkeypatch.setattr(run_daily, "_unlink_retry", orig_unlink)
    assert (r113 / ".uncommitted").exists()
    # Even before recovery, committed pointer keeps live routes 200 (zero 503 bricking!)
    assert client.get("/api/snapshot.json").status_code == 200
    assert client.get("/api/stocks.json?r=run113_20261216190200").status_code == 200
    db.reconcile_runtime_state(db_path=tdb, data_dir=p02_dir, latest_dir=p02_lat, hold_lock=True)
    assert not (r113 / ".uncommitted").exists() and not (p02_lat / ".uncommitted").exists() and not (p02_dir / ".release_promoting").exists()

    # (c) .release_promoting unlink PermissionError -> MUST raise RuntimeError, ?r= stays 200, reconcile cleans marker!
    r114 = p02_rel / "run_114_20261216_190300"
    sn114 = _mk_rel(r114, 114, "run114_20261216190300", 74000)
    monkeypatch.setattr(run_daily, "_unlink_retry", lambda p: (_ for _ in ()).throw(PermissionError("locked")) if Path(p).name == ".release_promoting" else orig_unlink(p))
    try:
        run_daily._promote_release(r114, p02_lat, run_id=114, as_of_date="2026-12-16", snapshot=sn114, db_path=tdb)
        assert False, "Expected RuntimeError when .release_promoting unlink fails!"
    except RuntimeError as exc:
        assert ".release_promoting" in str(exc)
    monkeypatch.setattr(run_daily, "_unlink_retry", orig_unlink)
    assert (p02_dir / ".release_promoting").exists()
    assert client.get("/api/stocks.json?r=run114_20261216190300").status_code == 200
    assert client.get("/api/stock/005930?r=run114_20261216190300").status_code == 200
    db.reconcile_runtime_state(db_path=tdb, data_dir=p02_dir, latest_dir=p02_lat, hold_lock=True)
    assert not (p02_dir / ".release_promoting").exists()

    # ── 3) P1-4: Malformed explicit ?r= tags MUST return HTTP 503 (NEVER fall back to active release!) ──
    for bad_tag in ("run0114", "run114_", "not-a-tag", "../run114", "run115/../run999", "run11", "run114_wrong", "", "   "):
        for ep in ("/api/stocks.json", "/api/featured_details.json", "/api/details/00.json", "/api/stock/005930"):
            resp = client.get(f"{ep}?r={bad_tag}")
            assert resp.status_code == 503, f"[P1-4] expected 503 for {ep}?r={bad_tag!r}, got {resp.status_code}"
            assert "no-store" in (resp.headers.get("Cache-Control") or "")

    # ── 4) P2-1: Pre-commit failures (copytree, 1st rename, backup restore failure) clean DB rows & quarantine stage ──
    for fail_mode, rid_f in (("copytree", 115), ("first_rename", 116), ("backup_restore_fail", 117)):
        rf = p02_rel / f"run_{rid_f}_20261216_191000"
        snf = _mk_rel(rf, rid_f, f"run{rid_f}_20261216191000", 75000)
        if fail_mode == "copytree":
            orig_ct = shutil.copytree
            monkeypatch.setattr(shutil, "copytree", lambda *a, **kw: (_ for _ in ()).throw(OSError("copytree fail")))
        elif fail_mode == "first_rename":
            monkeypatch.setattr(run_daily, "_rename_retry", lambda s, d: (_ for _ in ()).throw(PermissionError("1st rename fail")) if Path(s).resolve() == p02_lat.resolve() else orig_rn(s, d))
        else:
            # Pointer replace fails AND restoring backup -> latest also fails!
            monkeypatch.setattr(Path, "replace", lambda self, t: (_ for _ in ()).throw(PermissionError("ptr fail")) if Path(t).name == "current_release.json" else orig_replace(self, t))
            monkeypatch.setattr(run_daily, "_rename_retry", lambda s, d: (_ for _ in ()).throw(PermissionError("backup restore fail")) if "_backup_" in Path(s).name else orig_rn(s, d))
        try:
            run_daily._promote_release(rf, p02_lat, run_id=rid_f, as_of_date="2026-12-16", snapshot=snf, db_path=tdb)
            assert False, f"Expected failure for {fail_mode}"
        except OSError:
            pass
        if fail_mode == "copytree":
            monkeypatch.setattr(shutil, "copytree", orig_ct)
        elif fail_mode == "first_rename":
            monkeypatch.setattr(run_daily, "_rename_retry", orig_rn)
        else:
            monkeypatch.setattr(Path, "replace", orig_replace)
            monkeypatch.setattr(run_daily, "_rename_retry", orig_rn)
        assert not rf.exists(), f"[P2-1] {fail_mode} failed to quarantine stage"
        with db.get_conn(tdb) as conn:
            assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = ?", (rid_f,)).fetchone()[0] == 0
            assert conn.execute("SELECT COUNT(*) FROM ranking_version_tabs WHERE run_id = ?", (rid_f,)).fetchone()[0] == 0
    # Restore p02_lat cleanly via reconcile_runtime_state after backup_restore_fail
    db.reconcile_runtime_state(db_path=tdb, data_dir=p02_dir, latest_dir=p02_lat, hold_lock=True)
    assert not (p02_dir / ".release_promoting").exists()

    # ── 5) P2-2: Dynamic Flask non-loopback briefing APIs MUST strip internal metadata ──
    fake_raw_brief = {
        "date": "2026-12-16",
        "generated_at": "2026-12-16 09:00",
        "market_line": "테스트 시황",
        "hot_topics": [], "news": [], "youtube": [],
        "comic": {"date": "2026-12-16", "title": "제목", "subtitle": "부제", "topic": "주제", "panel_count": 6, "sheet_image": "/comics/2026-12-16/sheet.jpg", "generator": "nano_banana", "revision": 5},
        "archive": [{"date": "2026-12-16", "title": "제목", "sheet_image": "/comics/2026-12-16/sheet.jpg", "generator": "nano_banana", "revision": 5}],
        "codex_review": {"verdict": "PASS", "score": 95},
        "date_consistent": True,
    }
    monkeypatch.setattr(C, "load_briefing", lambda target_date=None: fake_raw_brief)
    web_app.app.config["STATIC_FREEZE"] = False
    for ep in ("/api/briefing.json", "/api/briefing/2026-12-16.json"):
        resp_b = client.get(ep, environ_base={"REMOTE_ADDR": "203.0.113.10"})
        assert resp_b.status_code == 200
        raw_txt = resp_b.get_data(as_text=True)
        for forbidden in ('"generator"', '"revision"', '"codex_review"', "nano_banana"):
            assert forbidden not in raw_txt, f"[P2-2] leaked {forbidden} on dynamic {ep}"


def test_codex63_r17_p0_1_p0_2_p1_4_corrupt_active_backup_restore_and_lock_release(tmp_path, monkeypatch):
    """gpt-6.3-astra R17 P0-1, P0-2 & P1-4 종합 회귀 검증:
    1) P0-1: 포인터가 커밋된 활성 릴리스의 샤드가 손상(67/68)된 상태에서 reconcile_runtime_state() 실행 시
       활성 디렉터리 격리 금지, DB 활성화 금지(111 유지), 스테이징 랭킹 보존, intact 미러 보존.
    2) P0-2A: 외부 포인터 부재 + 백업 복원 rename 실패 시 이전 세대 보호 포인터 유지 -> 즉시 200 & 복구 후 latest 복원.
    3) P0-2B: 외부 포인터 부재 + latest 부재 + 정상 백업 잔존 시 재시작 복구로 백업에서 latest 복원 (잠금 중 마커 조기 삭제 금지).
    4) P1-4: run_pipeline() 시작 직후 reconcile_runtime_state() 예외 발생 시 배치 락 확실히 해제."""
    import json
    import shutil
    from pathlib import Path
    import freeze as F
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    tdb = tmp_path / "r17.db"
    db.init_db(tdb)

    def _mk_rel(rdir: Path, rid: int, tag: str, close_px: int):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        bkt = detail_bucket("005930")
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": "2026-12-16",
                "analyzed_count": 1, "corp_liquid_count": 1,
                "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
                "market_counts": {"KOSPI": 1},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5}],
                "top100": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}],
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        det = {
            "code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": "2026-12-16",
            "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000,
            "fin_score": 4, "rebound_score": 5,
            "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}],
        }
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": 1, "items": [{"code": "005930", "as_of": "2026-12-16", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}]}),
            encoding="utf-8",
        )
        (rdir / "featured_details.json").write_text(json.dumps({"005930": det}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        for bi in range(64):
            (rdir / "details" / f"{bi:02d}.json").write_text(
                json.dumps({"005930": det} if f"{bi:02d}" == bkt else {}),
                encoding="utf-8",
            )
        return snap

    # ── 1) R17 P0-1: Corrupted committed active release MUST NOT be quarantined or DB-activated! ──
    d1 = tmp_path / "p01_corrupt"
    lat1 = d1 / "latest"
    r111 = d1 / "releases" / "run_111_20261216_183800"
    sn111 = _mk_rel(r111, 111, "run111_20261216183800", 71000)
    run_daily._promote_release(r111, lat1, run_id=111, as_of_date="2026-12-16", snapshot=sn111, db_path=tdb)

    r112 = d1 / "releases" / "run_112_20261216_190000"
    sn112 = _mk_rel(r112, 112, "run112_20261216190000", 72000)
    orig_commit = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("crash after ptr")))
    try:
        run_daily._promote_release(r112, lat1, run_id=112, as_of_date="2026-12-16", snapshot=sn112, db_path=tdb)
        assert False
    except RuntimeError:
        pass
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)

    # Corrupt 1 byte in r112/details/63.json (67/68 SHA-256)
    s63 = r112 / "details" / "63.json"
    s63.write_bytes(s63.read_bytes() + b" ")
    res_p01 = db.reconcile_runtime_state(db_path=tdb, data_dir=d1, latest_dir=lat1, hold_lock=True)
    assert res_p01["reconciled_run_id"] is None
    assert r112.is_dir(), "Committed active dir MUST NOT be quarantined on hash failure!"
    assert (r112 / ".uncommitted").exists() and (d1 / ".release_promoting").exists()
    assert lat1.is_dir() and (lat1 / "details" / "63.json").exists()
    with db.get_conn(tdb) as conn:
        act_rid = conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-16'").fetchone()[0]
        assert act_rid == 111, f"Corrupted 112 must NOT activate in DB (got {act_rid})"
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 112").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM ranking_version_tabs WHERE run_id = 112").fetchone()[0] == 2

    # ── 2) R17 P0-2A: Missing ext pointer + backup restore fail MUST keep guard pointer & recover cleanly ──
    d2 = tmp_path / "p02a"
    lat2 = d2 / "latest"
    r111_2 = d2 / "releases" / "run_111_20261216_183800"
    sn111_2 = _mk_rel(r111_2, 111, "run111_20261216183800", 71000)
    run_daily._promote_release(r111_2, lat2, run_id=111, as_of_date="2026-12-16", snapshot=sn111_2, db_path=tdb)
    (d2 / "current_release.json").unlink()  # External pointer absent, latest/ & r111_2 valid

    monkeypatch.setattr(C, "DATA_DIR", d2)
    monkeypatch.setattr(C, "LATEST_DIR", lat2)
    monkeypatch.setattr(web_app, "DB_PATH", tdb)
    monkeypatch.setattr(F, "STAGING", d2 / "dist_st")
    monkeypatch.setattr(F, "DIST", d2 / "dist_out")
    client = web_app.app.test_client()

    r112_2 = d2 / "releases" / "run_112_20261216_191000"
    sn112_2 = _mk_rel(r112_2, 112, "run112_20261216191000", 72000)
    orig_replace = Path.replace
    orig_rn = run_daily._rename_retry
    monkeypatch.setattr(Path, "replace", lambda self, t: (_ for _ in ()).throw(PermissionError("ptr fail")) if Path(t).name == "current_release.json" and "init" not in self.name else orig_replace(self, t))
    monkeypatch.setattr(run_daily, "_rename_retry", lambda s, d: (_ for _ in ()).throw(PermissionError("backup restore fail")) if "_backup_" in Path(s).name else orig_rn(s, d))
    try:
        run_daily._promote_release(r112_2, lat2, run_id=112, as_of_date="2026-12-16", snapshot=sn112_2, db_path=tdb)
        assert False
    except PermissionError:
        pass
    monkeypatch.setattr(Path, "replace", orig_replace)
    monkeypatch.setattr(run_daily, "_rename_retry", orig_rn)

    # Guard pointer MUST survive failed rollback -> service immediately serves run_111 HTTP 200!
    assert (d2 / "current_release.json").exists()
    assert json.loads((d2 / "current_release.json").read_text(encoding="utf-8"))["run_id"] == 111
    assert client.get("/api/snapshot.json").status_code == 200
    res_p02a = db.reconcile_runtime_state(db_path=tdb, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_p02a["mirror_repaired"] is True and res_p02a["markers_cleaned"] is True
    assert lat2.is_dir() and not (d2 / ".release_promoting").exists()
    assert client.get("/api/snapshot.json").status_code == 200
    assert F.build_dist().exists()

    # ── 3) R17 P0-2B: Even if ext pointer AND latest/ are BOTH absent while valid backup remains -> recover! ──
    (d2 / "current_release.json").unlink()
    shutil.move(str(lat2), str(d2 / ".latest_backup_112"))
    (d2 / ".release_promoting").write_text(json.dumps({"run_id": 112, "release_dir": "run_112_x"}), encoding="utf-8")
    assert not lat2.exists() and not (d2 / "current_release.json").exists()

    # First reconcile while rename is still locked -> MUST NOT clear .release_promoting early!
    orig_db_rn = db._rename_retry_local
    monkeypatch.setattr(db, "_rename_retry_local", lambda s, d: (_ for _ in ()).throw(PermissionError("locked")))
    res_locked = db.reconcile_runtime_state(db_path=tdb, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_locked["mirror_repaired"] is False and res_locked["markers_cleaned"] is False
    assert (d2 / ".release_promoting").exists() and (d2 / ".latest_backup_112").is_dir()
    monkeypatch.setattr(db, "_rename_retry_local", orig_db_rn)

    # Lock released -> reconcile restores latest/ from backup and clears .release_promoting!
    res_p02b = db.reconcile_runtime_state(db_path=tdb, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_p02b["mirror_repaired"] is True and res_p02b["markers_cleaned"] is True
    assert lat2.is_dir() and not (d2 / ".release_promoting").exists()
    assert client.get("/api/snapshot.json").status_code == 200
    assert F.build_dist().exists()

    # ── 4) R17 P1-4: Batch lock MUST be released when reconcile_runtime_state raises in run_pipeline()! ──
    d4 = tmp_path / "p14_lock"
    d4.mkdir()
    lp4 = d4 / "run_daily.lock"
    orig_acq = db.acquire_batch_lock
    orig_rec = db.reconcile_runtime_state
    monkeypatch.setattr(db, "acquire_batch_lock", lambda *a, **kw: orig_acq(lock_path=lp4))
    monkeypatch.setattr(db, "reconcile_runtime_state", lambda *a, **kw: (_ for _ in ()).throw(PermissionError("shard lock")))
    try:
        run_daily.run_pipeline(fast=True, db_path=tdb)
        assert False, "Expected PermissionError from reconcile_runtime_state!"
    except PermissionError:
        pass
    monkeypatch.setattr(db, "acquire_batch_lock", orig_acq)
    monkeypatch.setattr(db, "reconcile_runtime_state", orig_rec)
    assert not lp4.exists(), "Batch lock MUST be released in finally even if reconcile_runtime_state raises!"
    lk_next = db.acquire_batch_lock(lock_path=lp4)
    assert lk_next is not None
    db.release_batch_lock(lk_next)


def test_codex63_r18_p0_1_p0_2_p0_3_p1_4_ptr_read_err_missing_reldir_multi_backup_and_padded_tags(tmp_path, monkeypatch):
    """gpt-6.3-astra R18 P0-1, P0-2, P0-3, P1-4 종합 회귀 검증:
    1) P0-1: current_release.json 읽기 1회 PermissionError 시 활성 릴리스 격리·스테이징 삭제 금지, 다음 복구 시 정상 수렴.
    2) P0-2: current_release.json에서 release_dir 누락 + 67/68 손상 시 DB 활성화·격리·스테이징 삭제 전면 차단.
    3) P0-3: 정상 백업 2개(.latest_backup_113[112], .latest_backup_112[111]) 동시 잔존 시 112 복원, 구백업·마커 정리, 77/77 HTTP 200 & freeze 성공.
    4) P1-4: 공백 포함 release_tag 저장 산출물을 Flask 및 freeze가 엄격 차단."""
    import hashlib
    import json
    import shutil
    from pathlib import Path
    import freeze as F
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    tdb = tmp_path / "r18.db"
    db.init_db(tdb)

    def _mk_rel(rdir: Path, rid: int, tag: str, close_px: int):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        bkt = detail_bucket("005930")
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": "2026-12-16",
                "analyzed_count": 1, "corp_liquid_count": 1,
                "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
                "market_counts": {"KOSPI": 1},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5}],
                "top100": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}],
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        det = {
            "code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": "2026-12-16",
            "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000,
            "fin_score": 4, "rebound_score": 5,
            "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}],
        }
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": 1, "items": [{"code": "005930", "as_of": "2026-12-16", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}]}),
            encoding="utf-8",
        )
        (rdir / "featured_details.json").write_text(json.dumps({"005930": det}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        for bi in range(64):
            (rdir / "details" / f"{bi:02d}.json").write_text(
                json.dumps({"005930": det} if f"{bi:02d}" == bkt else {}),
                encoding="utf-8",
            )
        return snap

    # ── 1) R18 P0-1: Transient PermissionError reading current_release.json MUST NOT quarantine active release! ──
    d1 = tmp_path / "r18_p01"
    lat1 = d1 / "latest"
    r112 = d1 / "releases" / "run_112_20261216_190000"
    sn112 = _mk_rel(r112, 112, "run112_20261216190000", 72000)
    run_daily._promote_release(r112, lat1, run_id=112, as_of_date="2026-12-16", snapshot=sn112, db_path=tdb)

    r113 = d1 / "releases" / "run_113_20261216_194700"
    sn113 = _mk_rel(r113, 113, "run113_20261216194700", 73000)
    orig_commit = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("crash after ptr")))
    try:
        run_daily._promote_release(r113, lat1, run_id=113, as_of_date="2026-12-16", snapshot=sn113, db_path=tdb)
        assert False
    except RuntimeError:
        pass
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)

    orig_read_text = Path.read_text
    monkeypatch.setattr(
        Path,
        "read_text",
        lambda self, *a, **kw: (_ for _ in ()).throw(PermissionError("transient ptr lock")) if self.name == "current_release.json" else orig_read_text(self, *a, **kw),
    )
    res_err = db.reconcile_runtime_state(db_path=tdb, data_dir=d1, latest_dir=lat1, hold_lock=True)
    monkeypatch.setattr(Path, "read_text", orig_read_text)
    assert res_err == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    assert r113.is_dir(), "Active committed release MUST NOT be quarantined on transient pointer read error!"
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-16'").fetchone()[0] == 112
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 113").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM ranking_version_tabs WHERE run_id = 113").fetchone()[0] == 2

    # Next reconcile once lock clears MUST converge cleanly to 113 and pass ALL 77 routes!
    def _assert_all_77_routes_ok(cli, exp_rid: int, exp_tag: str):
        routes = [
            "/", "/screener", "/comic", "/guide", "/faq",
            "/api/snapshot.json", "/api/stocks.json", f"/api/stocks.json?r={exp_tag}",
            "/api/featured_details.json", "/api/briefing.json", "/api/release.json",
            "/api/palette.json", "/api/stock/005930",
        ] + [f"/api/details/{bi:02d}.json" for bi in range(64)]
        assert len(routes) == 77
        for rpath in routes:
            resp = cli.get(rpath)
            assert resp.status_code == 200, f"Expected 200 for {rpath}, got {resp.status_code}"
        assert cli.get("/api/snapshot.json").get_json()["meta"]["run_id"] == exp_rid

    monkeypatch.setattr(C, "DATA_DIR", d1)
    monkeypatch.setattr(C, "LATEST_DIR", lat1)
    monkeypatch.setattr(web_app, "DB_PATH", tdb)
    monkeypatch.setattr(F, "STAGING", d1 / "dist_st")
    monkeypatch.setattr(F, "DIST", d1 / "dist_out")
    client = web_app.app.test_client()
    res_ok = db.reconcile_runtime_state(db_path=tdb, data_dir=d1, latest_dir=lat1, hold_lock=True)
    assert res_ok["reconciled_run_id"] == 113 and res_ok["markers_cleaned"] is True
    _assert_all_77_routes_ok(client, 113, "run113_20261216194700")
    assert F.build_dist().exists()

    # ── 2) R18 P0-2: Missing release_dir in external pointer + 67/68 tampered shard MUST NOT activate DB! ──
    d2 = tmp_path / "r18_p02"
    lat2 = d2 / "latest"
    tdb2 = tmp_path / "r18_p02.db"
    db.init_db(tdb2)
    r2_112 = d2 / "releases" / "run_112_20261216_190000"
    sn2_112 = _mk_rel(r2_112, 112, "run112_20261216190000", 72000)
    run_daily._promote_release(r2_112, lat2, run_id=112, as_of_date="2026-12-16", snapshot=sn2_112, db_path=tdb2)
    r2_113 = d2 / "releases" / "run_113_20261216_194700"
    sn2_113 = _mk_rel(r2_113, 113, "run113_20261216194700", 73000)
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("crash")))
    try:
        run_daily._promote_release(r2_113, lat2, run_id=113, as_of_date="2026-12-16", snapshot=sn2_113, db_path=tdb2)
        assert False
    except RuntimeError:
        pass
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)
    # Tamper shard 63 AND strip release_dir from current_release.json
    (r2_113 / "details" / "63.json").write_bytes((r2_113 / "details" / "63.json").read_bytes() + b" ")
    ptr2 = json.loads((d2 / "current_release.json").read_text(encoding="utf-8"))
    del ptr2["release_dir"]
    (d2 / "current_release.json").write_text(json.dumps(ptr2), encoding="utf-8")

    assert db.reconcile_active_release(db_path=tdb2, data_dir=d2) is None
    db.get_active_rankings("2026-12-16", "top30", db_path=tdb2, data_dir=d2)
    res_p02 = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_p02 == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    assert r2_113.is_dir()
    with db.get_conn(tdb2) as conn:
        assert conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-16'").fetchone()[0] == 112
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 113").fetchone()[0] == 2

    # ── 3) R18 P0-3: Multiple valid backups (.latest_backup_113[112] & .latest_backup_112[111]) MUST recover cleanly! ──
    d3 = tmp_path / "r18_p03"
    lat3 = d3 / "latest"
    tdb3 = tmp_path / "r18_p03.db"
    db.init_db(tdb3)
    r3_111 = d3 / "releases" / "run_111_20261216_183800"
    sn3_111 = _mk_rel(r3_111, 111, "run111_20261216183800", 71000)
    run_daily._promote_release(r3_111, lat3, run_id=111, as_of_date="2026-12-16", snapshot=sn3_111, db_path=tdb3)
    shutil.copytree(lat3, d3 / ".latest_backup_112")
    r3_112 = d3 / "releases" / "run_112_20261216_190000"
    sn3_112 = _mk_rel(r3_112, 112, "run112_20261216190000", 72000)
    run_daily._promote_release(r3_112, lat3, run_id=112, as_of_date="2026-12-16", snapshot=sn3_112, db_path=tdb3)
    (d3 / "current_release.json").unlink()
    shutil.move(str(lat3), str(d3 / ".latest_backup_113"))
    (d3 / ".release_promoting").write_text(json.dumps({"run_id": 113, "release_dir": "run_113_x"}), encoding="utf-8")

    monkeypatch.setattr(C, "DATA_DIR", d3)
    monkeypatch.setattr(C, "LATEST_DIR", lat3)
    monkeypatch.setattr(web_app, "DB_PATH", tdb3)
    monkeypatch.setattr(F, "STAGING", d3 / "dist_st")
    monkeypatch.setattr(F, "DIST", d3 / "dist_out")

    res_p03 = db.reconcile_runtime_state(db_path=tdb3, data_dir=d3, latest_dir=lat3, hold_lock=True)
    assert res_p03["mirror_repaired"] is True and res_p03["markers_cleaned"] is True
    assert lat3.is_dir() and not (d3 / ".release_promoting").exists()
    assert not (d3 / ".latest_backup_112").exists() and not (d3 / ".latest_backup_113").exists()
    _assert_all_77_routes_ok(client, 112, "run112_20261216190000")
    assert F.build_dist().exists()

    # ── 4) R18 P1-4: Padded release_tag in persisted snapshot.json or stocks_index.json MUST fail closed in Flask & freeze! ──
    def _rehash_rel(rdir: Path):
        rel = json.loads((rdir / "release.json").read_text(encoding="utf-8"))
        for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
            rel["checksums"][fn] = hashlib.sha256((rdir / fn).read_bytes()).hexdigest()
        (rdir / "release.json").write_text(json.dumps(rel), encoding="utf-8")

    # (a) Padded stocks_index.json release_tag -> /api/stocks.json 503 & freeze SystemExit
    idx_p = r3_112 / "stocks_index.json"
    orig_idx = idx_p.read_text(encoding="utf-8")
    idx_obj = json.loads(orig_idx)
    idx_obj["release_tag"] = " run112_20261216190000 "
    idx_p.write_text(json.dumps(idx_obj), encoding="utf-8")
    _rehash_rel(r3_112)
    (d3 / "current_release.json").write_text(json.dumps({"run_id": 112, "release_dir": r3_112.name, "as_of_date": "2026-12-16", "analyzed_count": 1}), encoding="utf-8")
    assert client.get("/api/stocks.json").status_code == 503
    try:
        F.build_dist()
        assert False, "Expected SystemExit on padded stocks_index release_tag"
    except SystemExit:
        pass
    idx_p.write_text(orig_idx, encoding="utf-8")
    _rehash_rel(r3_112)

    # (b) Padded snapshot.json release_tag -> /api/snapshot.json 503 & freeze SystemExit
    sn_p = r3_112 / "snapshot.json"
    sn_obj = json.loads(sn_p.read_text(encoding="utf-8"))
    sn_obj["meta"]["release_tag"] = " run112_20261216190000 "
    sn_p.write_text(json.dumps(sn_obj), encoding="utf-8")
    _rehash_rel(r3_112)
    assert client.get("/api/snapshot.json").status_code == 503
    try:
        F.build_dist()
        assert False, "Expected SystemExit on padded snapshot release_tag"
    except SystemExit:
        pass


def test_codex63_r19_p0_1_p0_2_p1_1_pointer_date_mismatch_corrupt_backup_and_flask_tags(tmp_path, monkeypatch):
    """gpt-6.3-astra R19 P0-1, P0-2, P1-1 종합 회귀 검증:
    1) P0-1: 외부 포인터 as_of_date 불일치(2026-12-16 -> 2026-12-15) 시 과거 확정 랭킹 오염·current.json 덮어쓰기 전면 차단.
    2) P0-2: 내부 current.json 세대 불일치 백업(.latest_backup_114[113/112]) 거부 및 정상 백업(.latest_backup_113[112/112]) 보존·복원 후 77/77 HTTP 200 & freeze 성공.
    3) P1-1: 68/68 SHA-256 재계산 상태에서도 featured_details·details 샤드·stocks_index의 공백/누락/null/타세대 release_tag를 Flask 전 경로(/api/featured_details.json, /api/details/<bkt>.json, /api/stock/<code>, /api/stocks.json, ?r= 포함)가 HTTP 503으로 차단."""
    import hashlib
    import json
    import shutil
    from pathlib import Path
    import freeze as F
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    bkt = detail_bucket("005930")

    def _mk_rel(rdir: Path, rid: int, tag: str, as_of: str, close_px: int):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": as_of,
                "analyzed_count": 1, "corp_liquid_count": 1,
                "confirmed_5_5_count": 1, "fin_and_rebound_count": 1,
                "market_counts": {"KOSPI": 1},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5}],
                "top100": [{"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}],
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        det = {
            "code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": as_of,
            "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000,
            "fin_score": 4, "rebound_score": 5,
            "chart": [{"d": as_of, "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}],
        }
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": as_of, "release_tag": tag, "count": 1, "items": [{"code": "005930", "as_of": as_of, "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5}]}),
            encoding="utf-8",
        )
        (rdir / "featured_details.json").write_text(json.dumps({"005930": det}), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": as_of, "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        for bi in range(64):
            (rdir / "details" / f"{bi:02d}.json").write_text(
                json.dumps({"005930": det} if f"{bi:02d}" == bkt else {}),
                encoding="utf-8",
            )
        return snap

    def _rehash_all_68(rdir: Path):
        rel = json.loads((rdir / "release.json").read_text(encoding="utf-8"))
        for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
            rel["checksums"][fn] = hashlib.sha256((rdir / fn).read_bytes()).hexdigest()
        for bi in range(64):
            bn = f"{bi:02d}.json"
            rel["shard_checksums"][bn] = hashlib.sha256((rdir / "details" / bn).read_bytes()).hexdigest()
        (rdir / "release.json").write_text(json.dumps(rel), encoding="utf-8")

    def _assert_all_77_ok(cli, exp_rid: int, exp_tag: str):
        routes = [
            "/", "/screener", "/comic", "/guide", "/faq",
            "/api/snapshot.json", "/api/stocks.json", f"/api/stocks.json?r={exp_tag}",
            "/api/featured_details.json", "/api/briefing.json", "/api/release.json",
            "/api/palette.json", "/api/stock/005930",
        ] + [f"/api/details/{bi:02d}.json" for bi in range(64)]
        assert len(routes) == 77
        for rpath in routes:
            resp = cli.get(rpath)
            assert resp.status_code == 200, f"Expected 200 for {rpath}, got {resp.status_code}"
        assert cli.get("/api/snapshot.json").get_json()["meta"]["run_id"] == exp_rid

    # ── 1) R19 P0-1: Tampered external pointer as_of_date MUST NOT pollute prior-day active_releases/daily_rankings or current.json! ──
    d1 = tmp_path / "r19_p01"
    lat1 = d1 / "latest"
    tdb1 = tmp_path / "r19_p01.db"
    db.init_db(tdb1)
    r83 = d1 / "releases" / "run_83_20261215_160000"
    sn83 = _mk_rel(r83, 83, "run83_20261215160000", "2026-12-15", 68000)
    run_daily._promote_release(r83, lat1, run_id=83, as_of_date="2026-12-15", snapshot=sn83, db_path=tdb1)
    r114 = d1 / "releases" / "run_114_20261216_201115"
    sn114 = _mk_rel(r114, 114, "run114_20261216201143", "2026-12-16", 74000)
    run_daily._promote_release(r114, lat1, run_id=114, as_of_date="2026-12-16", snapshot=sn114, db_path=tdb1)

    ptr1_path = d1 / "current_release.json"
    orig_ptr1 = ptr1_path.read_text(encoding="utf-8")
    tampered_ptr1 = json.loads(orig_ptr1)
    tampered_ptr1["as_of_date"] = "2026-12-15"
    ptr1_path.write_text(json.dumps(tampered_ptr1), encoding="utf-8")

    monkeypatch.setattr(C, "DATA_DIR", d1)
    monkeypatch.setattr(C, "LATEST_DIR", lat1)
    monkeypatch.setattr(web_app, "DB_PATH", tdb1)
    monkeypatch.setattr(F, "STAGING", d1 / "dist_st")
    monkeypatch.setattr(F, "DIST", d1 / "dist_out")
    client = web_app.app.test_client()

    assert db.reconcile_active_release(db_path=tdb1, data_dir=d1) is None
    res_p01 = db.reconcile_runtime_state(db_path=tdb1, data_dir=d1, latest_dir=lat1, hold_lock=True)
    assert res_p01 == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    with db.get_conn(tdb1) as conn:
        assert conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-15'").fetchone()[0] == 83
        assert conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-16'").fetchone()[0] == 114
        assert conn.execute("SELECT close FROM daily_rankings WHERE as_of_date='2026-12-15' AND tab='top30' AND code='005930'").fetchone()[0] == 68000
    assert json.loads((r114 / "current.json").read_text(encoding="utf-8"))["as_of_date"] == "2026-12-16"
    assert client.get("/api/snapshot.json").status_code == 503

    # Restore valid external pointer -> 77/77 HTTP 200 & freeze succeeds!
    ptr1_path.write_text(orig_ptr1, encoding="utf-8")
    _assert_all_77_ok(client, 114, "run114_20261216201143")
    assert F.build_dist().exists()

    # ── 2) R19 P0-2: Corrupt internal current.json backup (113/112) MUST be rejected while intact backup (112/112) is restored! ──
    d2 = tmp_path / "r19_p02"
    lat2 = d2 / "latest"
    tdb2 = tmp_path / "r19_p02.db"
    db.init_db(tdb2)
    r2_112 = d2 / "releases" / "run_112_20261216_190000"
    sn2_112 = _mk_rel(r2_112, 112, "run112_20261216190000", "2026-12-16", 72000)
    run_daily._promote_release(r2_112, lat2, run_id=112, as_of_date="2026-12-16", snapshot=sn2_112, db_path=tdb2)
    cur_112_bytes = (lat2 / "current.json").read_bytes()

    r2_113 = d2 / "releases" / "run_113_20261216_194700"
    sn2_113 = _mk_rel(r2_113, 113, "run113_20261216194700", "2026-12-16", 73000)
    run_daily._promote_release(r2_113, lat2, run_id=113, as_of_date="2026-12-16", snapshot=sn2_113, db_path=tdb2)
    (d2 / "current_release.json").unlink()
    shutil.move(str(lat2), str(d2 / ".latest_backup_114"))
    # Corrupt ONLY internal current.json of .latest_backup_114 (release.json=113, current.json=112, SHA-256 68/68 intact!)
    (d2 / ".latest_backup_114" / "current.json").write_bytes(cur_112_bytes)
    (d2 / ".release_promoting").write_text(json.dumps({"run_id": 114, "release_dir": "run_114_x"}), encoding="utf-8")

    monkeypatch.setattr(C, "DATA_DIR", d2)
    monkeypatch.setattr(C, "LATEST_DIR", lat2)
    monkeypatch.setattr(web_app, "DB_PATH", tdb2)
    monkeypatch.setattr(F, "STAGING", d2 / "dist_st")
    monkeypatch.setattr(F, "DIST", d2 / "dist_out")

    # (2a) With ONLY corrupt backup present -> MUST NOT restore corrupt backup or strip .release_promoting!
    res_p02_corrupt_only = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_p02_corrupt_only == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    assert not lat2.exists() and (d2 / ".release_promoting").exists()

    # (2b) Add intact backup (.latest_backup_113: 112/112, 68/68) alongside corrupt .latest_backup_114 (113/112, 68/68)!
    shutil.copytree(r2_112, d2 / ".latest_backup_113")
    res_p02 = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_p02["mirror_repaired"] is True and res_p02["markers_cleaned"] is True
    assert lat2.is_dir() and not (d2 / ".release_promoting").exists()
    assert not (d2 / ".latest_backup_114").exists() and not (d2 / ".latest_backup_113").exists()
    assert json.loads((lat2 / "release.json").read_text(encoding="utf-8"))["run_id"] == 112
    assert json.loads((lat2 / "current.json").read_text(encoding="utf-8"))["run_id"] == 112
    _assert_all_77_ok(client, 112, "run112_20261216190000")
    assert F.build_dist().exists()

    # ── 3) R19 P1-1: Rehashed 68/68 tampered release_tag in featured_details, details shard, and stocks_index MUST ALL return 503! ──
    monkeypatch.setattr(C, "DATA_DIR", d1)
    monkeypatch.setattr(C, "LATEST_DIR", lat1)
    monkeypatch.setattr(web_app, "DB_PATH", tdb1)
    tag114 = "run114_20261216201143"

    # (a) Padded tag in featured_details.json (with rehashed 68/68 release.json)
    feat_p = r114 / "featured_details.json"
    orig_feat = feat_p.read_text(encoding="utf-8")
    f_obj = json.loads(orig_feat)
    f_obj["005930"]["release_tag"] = f" {tag114} "
    feat_p.write_text(json.dumps(f_obj), encoding="utf-8")
    _rehash_all_68(r114)
    assert client.get("/api/featured_details.json").status_code == 503
    assert client.get(f"/api/featured_details.json?r={tag114}").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag114}").status_code == 503
    feat_p.write_text(orig_feat, encoding="utf-8")
    _rehash_all_68(r114)

    # (b) Padded tag in details/<bkt>.json (with rehashed 68/68 release.json)
    sh_p = r114 / "details" / f"{bkt}.json"
    orig_sh = sh_p.read_text(encoding="utf-8")
    sh_obj = json.loads(orig_sh)
    sh_obj["005930"]["release_tag"] = f" {tag114} "
    sh_p.write_text(json.dumps(sh_obj), encoding="utf-8")
    _rehash_all_68(r114)
    assert client.get(f"/api/details/{bkt}.json").status_code == 503
    assert client.get(f"/api/details/{bkt}.json?r={tag114}").status_code == 503
    assert client.get("/api/stock/005930").status_code == 503
    assert client.get(f"/api/stock/005930?r={tag114}").status_code == 503
    sh_p.write_text(orig_sh, encoding="utf-8")
    _rehash_all_68(r114)

    # (c) Missing, null, and cross-generation valid-format tag in stocks_index.json -> ALL 503!
    idx_p = r114 / "stocks_index.json"
    orig_idx = idx_p.read_text(encoding="utf-8")
    for bad_idx_mode in ("missing", "null", "other_gen"):
        idx_o = json.loads(orig_idx)
        if bad_idx_mode == "missing":
            del idx_o["release_tag"]
        elif bad_idx_mode == "null":
            idx_o["release_tag"] = None
        else:
            idx_o["release_tag"] = "run113_20261216194700"
        idx_p.write_text(json.dumps(idx_o), encoding="utf-8")
        _rehash_all_68(r114)
        assert client.get("/api/stocks.json").status_code == 503, f"Expected 503 for stocks_index mode={bad_idx_mode}"
        assert client.get(f"/api/stocks.json?r={tag114}").status_code == 503, f"Expected 503 for ?r stocks_index mode={bad_idx_mode}"
    idx_p.write_text(orig_idx, encoding="utf-8")
    _rehash_all_68(r114)
    _assert_all_77_ok(client, 114, tag114)


def test_codex63_r20_p0_1_p0_2_p1_1_p1_5_unified_pointer_backup_single_read_and_staging_parity(tmp_path, monkeypatch):
    """gpt-6.3-astra R20 P0-1, P0-2, P1-1, P1-5 근본 통일 회귀 검증:
    1) P0-1: 외부 포인터에서 analyzed_count 누락/null 또는 run_id 누락 시 복구 거부, 불변 current.json 미손상, Flask 503.
    2) P0-2: 백업 내부 snapshot.meta.run_id 또는 release_tag 삭제 + 68해시 재계산 백업 거부 및 정상 백업 보존·복원 후 77/77 HTTP 200 & freeze 성공.
    3) P1-1: 단일 snapshot 읽기로 태그 확정 + 타세대 featured/shard/index 요청 및 읽기 장애 시 모두 HTTP 503.
    4) P1-5: DB 스테이징 ranking_versions에서 TOP30 1위 행 누락 시 복구·직접 커밋 모두 거부, 기존 활성 세대 보존."""
    import hashlib
    import json
    import shutil
    from pathlib import Path
    import freeze as F
    import content as C
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    bkt = detail_bucket("005930")

    def _mk_rel(rdir: Path, rid: int, tag: str, as_of: str, close_px: int):
        (rdir / "details").mkdir(parents=True, exist_ok=True)
        top_rows = [
            {"code": "005930", "rank": 1, "name": "삼성전자", "market": "KOSPI", "sector": "반도체", "close": close_px, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5},
            {"code": "000660", "rank": 2, "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체", "close": close_px + 1000, "change_1d": 1.0, "ret_1w": 2.0, "dd_5y": -10.0, "dd_1y": -5.0, "dd_6m": -4.0, "dd_3m": -3.0, "dd_1m": -1.0, "fin_score": 4, "rebound_score": 5},
        ]
        snap = {
            "meta": {
                "run_id": rid, "release_tag": tag, "as_of_date": as_of,
                "analyzed_count": 2, "corp_liquid_count": 2,
                "confirmed_5_5_count": 2, "fin_and_rebound_count": 2,
                "market_counts": {"KOSPI": 2},
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": top_rows, "top100": top_rows,
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        dets = {}
        for r in top_rows:
            dets[r["code"]] = {
                "code": r["code"], "name": r["name"], "release_tag": tag, "as_of": as_of,
                "close": r["close"], "change_1d": 1.0, "ret_1w": 2.0, "last_vol": 1000,
                "fin_score": 4, "rebound_score": 5,
                "chart": [{"d": as_of, "o": r["close"], "h": r["close"], "l": r["close"], "c": r["close"], "v": 1000}],
            }
        (rdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({
                "as_of_date": as_of, "release_tag": tag, "count": 2,
                "items": [{"code": r["code"], "as_of": as_of, "close": r["close"], "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5} for r in top_rows],
            }),
            encoding="utf-8",
        )
        (rdir / "featured_details.json").write_text(json.dumps(dets), encoding="utf-8")
        (rdir / "briefing.json").write_text(json.dumps({"date": as_of, "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        shards = {f"{bi:02d}": {} for bi in range(64)}
        for cd, dobj in dets.items():
            shards[detail_bucket(cd)][cd] = dobj
        for bk, mp in shards.items():
            (rdir / "details" / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap

    def _rehash_all_68(rdir: Path):
        rel = json.loads((rdir / "release.json").read_text(encoding="utf-8"))
        for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
            rel["checksums"][fn] = hashlib.sha256((rdir / fn).read_bytes()).hexdigest()
        for bi in range(64):
            bn = f"{bi:02d}.json"
            rel["shard_checksums"][bn] = hashlib.sha256((rdir / "details" / bn).read_bytes()).hexdigest()
        (rdir / "release.json").write_text(json.dumps(rel), encoding="utf-8")

    def _assert_all_77_ok(cli, exp_rid: int, exp_tag: str):
        routes = [
            "/", "/screener", "/comic", "/guide", "/faq",
            "/api/snapshot.json", "/api/stocks.json", f"/api/stocks.json?r={exp_tag}",
            "/api/featured_details.json", "/api/briefing.json", "/api/release.json",
            "/api/palette.json", "/api/stock/005930",
        ] + [f"/api/details/{bi:02d}.json" for bi in range(64)]
        assert len(routes) == 77
        for rpath in routes:
            resp = cli.get(rpath)
            assert resp.status_code == 200, f"Expected 200 for {rpath}, got {resp.status_code}"
        assert cli.get("/api/snapshot.json").get_json()["meta"]["run_id"] == exp_rid

    # ── 1) R20 P0-1: Missing/null analyzed_count OR missing run_id in current_release.json MUST NOT corrupt immutable current.json! ──
    d1 = tmp_path / "r20_p01"
    lat1 = d1 / "latest"
    tdb1 = tmp_path / "r20_p01.db"
    db.init_db(tdb1)
    r115 = d1 / "releases" / "run_115_20261216_204000"
    sn115 = _mk_rel(r115, 115, "run115_20261216204021", "2026-12-16", 75000)
    run_daily._promote_release(r115, lat1, run_id=115, as_of_date="2026-12-16", snapshot=sn115, db_path=tdb1)

    ptr1_path = d1 / "current_release.json"
    orig_ptr1 = ptr1_path.read_text(encoding="utf-8")
    orig_cur1 = (r115 / "current.json").read_text(encoding="utf-8")

    monkeypatch.setattr(C, "DATA_DIR", d1)
    monkeypatch.setattr(C, "LATEST_DIR", lat1)
    monkeypatch.setattr(web_app, "DB_PATH", tdb1)
    monkeypatch.setattr(F, "STAGING", d1 / "dist_st")
    monkeypatch.setattr(F, "DIST", d1 / "dist_out")
    client = web_app.app.test_client()

    for bad_mode in ("del_acnt", "null_acnt", "del_rid"):
        bad_p = json.loads(orig_ptr1)
        if bad_mode == "del_acnt":
            del bad_p["analyzed_count"]
        elif bad_mode == "null_acnt":
            bad_p["analyzed_count"] = None
        else:
            del bad_p["run_id"]
        ptr1_path.write_text(json.dumps(bad_p), encoding="utf-8")
        assert db.reconcile_active_release(db_path=tdb1, data_dir=d1) is None
        assert db.reconcile_latest_mirror(data_dir=d1, latest_dir=lat1, hold_lock=True) is False
        assert db.reconcile_runtime_state(db_path=tdb1, data_dir=d1, latest_dir=lat1, hold_lock=True) == {
            "reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False,
        }
        # Immutable current.json MUST remain untouched!
        assert (r115 / "current.json").read_text(encoding="utf-8") == orig_cur1
        assert client.get("/api/snapshot.json").status_code == 503

    # Restoring ONLY external pointer immediately restores 77/77 HTTP 200 & freeze!
    ptr1_path.write_text(orig_ptr1, encoding="utf-8")
    _assert_all_77_ok(client, 115, "run115_20261216204021")
    assert F.build_dist().exists()

    # ── 2) R20 P0-2: Backup missing snapshot.meta.run_id or release_tag (68/68 rehashed) MUST be rejected & intact backup restored! ──
    for missing_meta_field in ("run_id", "release_tag"):
        d2 = tmp_path / f"r20_p02_{missing_meta_field}"
        lat2 = d2 / "latest"
        tdb2 = tmp_path / f"r20_p02_{missing_meta_field}.db"
        db.init_db(tdb2)
        r2_113 = d2 / "releases" / "run_113_20261216_194700"
        sn2_113 = _mk_rel(r2_113, 113, "run113_20261216194700", "2026-12-16", 73000)
        run_daily._promote_release(r2_113, lat2, run_id=113, as_of_date="2026-12-16", snapshot=sn2_113, db_path=tdb2)
        r2_114 = d2 / "releases" / "run_114_20261216_201115"
        sn2_114 = _mk_rel(r2_114, 114, "run114_20261216201143", "2026-12-16", 74000)
        run_daily._promote_release(r2_114, lat2, run_id=114, as_of_date="2026-12-16", snapshot=sn2_114, db_path=tdb2)
        (d2 / "current_release.json").unlink()
        shutil.move(str(lat2), str(d2 / ".latest_backup_115"))
        # Strip snapshot.meta.<field> in backup 115 & rehash all 68 SHA-256!
        s_bad_p = d2 / ".latest_backup_115" / "snapshot.json"
        s_bad_o = json.loads(s_bad_p.read_text(encoding="utf-8"))
        del s_bad_o["meta"][missing_meta_field]
        s_bad_p.write_text(json.dumps(s_bad_o), encoding="utf-8")
        _rehash_all_68(d2 / ".latest_backup_115")
        # Place intact backup 114 (run 113) alongside it, remove releases/ so latest/ stands alone
        shutil.copytree(r2_113, d2 / ".latest_backup_114")
        shutil.rmtree(d2 / "releases")
        (d2 / ".release_promoting").write_text(json.dumps({"run_id": 115, "release_dir": "run_115_x"}), encoding="utf-8")

        monkeypatch.setattr(C, "DATA_DIR", d2)
        monkeypatch.setattr(C, "LATEST_DIR", lat2)
        monkeypatch.setattr(web_app, "DB_PATH", tdb2)
        monkeypatch.setattr(F, "STAGING", d2 / "dist_st")
        monkeypatch.setattr(F, "DIST", d2 / "dist_out")

        res_p02 = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
        assert res_p02["mirror_repaired"] is True and res_p02["markers_cleaned"] is True
        assert json.loads((lat2 / "release.json").read_text(encoding="utf-8"))["run_id"] == 113
        _assert_all_77_ok(client, 113, "run113_20261216194700")
        assert F.build_dist().exists()

    # ── 3) R20 P1-1: Single-read snapshot context -> cross-gen featured/shard/index MUST return 503 even if 2nd read fails! ──
    monkeypatch.setattr(C, "DATA_DIR", d1)
    monkeypatch.setattr(C, "LATEST_DIR", lat1)
    monkeypatch.setattr(web_app, "DB_PATH", tdb1)
    tag115 = "run115_20261216204021"
    other_tag = "run114_20261216201143"

    orig_feat = (r115 / "featured_details.json").read_text(encoding="utf-8")
    orig_sh = (r115 / "details" / f"{bkt}.json").read_text(encoding="utf-8")
    orig_idx = (r115 / "stocks_index.json").read_text(encoding="utf-8")
    # Put cross-gen tag in featured, shard, and stocks_index + rehash 68/68
    (r115 / "featured_details.json").write_text(orig_feat.replace(tag115, other_tag), encoding="utf-8")
    (r115 / "details" / f"{bkt}.json").write_text(orig_sh.replace(tag115, other_tag), encoding="utf-8")
    (r115 / "stocks_index.json").write_text(orig_idx.replace(tag115, other_tag), encoding="utf-8")
    _rehash_all_68(r115)

    orig_load_json = C._load_json
    orig_read_bytes = Path.read_bytes
    for endpoint in (
        "/api/featured_details.json", f"/api/featured_details.json?r={tag115}",
        f"/api/details/{bkt}.json", f"/api/details/{bkt}.json?r={tag115}",
        "/api/stocks.json", f"/api/stocks.json?r={tag115}",
    ):
        snap_reads = {"n": 0}
        def _fail_2nd_snap(self):
            if self.name == "snapshot.json":
                snap_reads["n"] += 1
                if snap_reads["n"] >= 2:
                    raise PermissionError("simulated 2nd snapshot read fail")
            return orig_read_bytes(self)
        monkeypatch.setattr(Path, "read_bytes", _fail_2nd_snap)
        resp = client.get(endpoint)
        monkeypatch.setattr(Path, "read_bytes", orig_read_bytes)
        assert resp.status_code == 503, f"Expected 503 on {endpoint}, got {resp.status_code}"
        assert snap_reads["n"] == 1, f"Expected single snapshot.json read on {endpoint}, got {snap_reads['n']}"

    # Restore clean artifacts & verify 77/77 HTTP 200
    (r115 / "featured_details.json").write_text(orig_feat, encoding="utf-8")
    (r115 / "details" / f"{bkt}.json").write_text(orig_sh, encoding="utf-8")
    (r115 / "stocks_index.json").write_text(orig_idx, encoding="utf-8")
    _rehash_all_68(r115)
    _assert_all_77_ok(client, 115, tag115)

    # R21 P1-04: PermissionError on 1st snapshot.json read (hash+parse) MUST return HTTP 503 (NEVER 500 or 200 fallback!)
    for endpoint in (
        "/api/featured_details.json", f"/api/featured_details.json?r={tag115}",
        f"/api/details/{bkt}.json", f"/api/details/{bkt}.json?r={tag115}",
        "/api/stocks.json", f"/api/stocks.json?r={tag115}",
    ):
        first_fail = {"n": 0}
        def _fail_1st_snap(self):
            if self.name == "snapshot.json":
                first_fail["n"] += 1
                if first_fail["n"] == 1:
                    raise PermissionError("simulated 1st snapshot PermissionError")
            return orig_read_bytes(self)
        monkeypatch.setattr(Path, "read_bytes", _fail_1st_snap)
        resp = client.get(endpoint)
        monkeypatch.setattr(Path, "read_bytes", orig_read_bytes)
        assert resp.status_code == 503, f"Expected 503 (not 500/200) on 1st snapshot read fail for {endpoint}, got {resp.status_code}"
        assert first_fail["n"] == 1, f"Must NOT re-read snapshot.json on {endpoint}, got {first_fail['n']} reads"

    # ── 4) R20 P1-5 & R21 P1-02: Partial OR totally wiped DB staging MUST fail closed & committed mismatch MUST self-heal! ──
    d4 = tmp_path / "r20_p15"
    lat4 = d4 / "latest"
    tdb4 = tmp_path / "r20_p15.db"
    db.init_db(tdb4)
    r4_114 = d4 / "releases" / "run_114_20261216_201115"
    sn4_114 = _mk_rel(r4_114, 114, "run114_20261216201143", "2026-12-16", 74000)
    run_daily._promote_release(r4_114, lat4, run_id=114, as_of_date="2026-12-16", snapshot=sn4_114, db_path=tdb4)

    r4_115 = d4 / "releases" / "run_115_20261216_204000"
    sn4_115 = _mk_rel(r4_115, 115, "run115_20261216204021", "2026-12-16", 75000)
    orig_commit_fn = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("crash before commit")))
    try:
        run_daily._promote_release(r4_115, lat4, run_id=115, as_of_date="2026-12-16", snapshot=sn4_115, db_path=tdb4)
        assert False
    except RuntimeError:
        pass
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit_fn)

    # (4a) Delete TOP30 rank #1 from ranking_versions (leaving only rank #2!)
    with db.get_conn(tdb4) as conn:
        conn.execute("DELETE FROM ranking_versions WHERE run_id = 115 AND tab = 'top30' AND rank_pos = 1")

    assert db.reconcile_active_release(db_path=tdb4, data_dir=d4) is None
    res_p15 = db.reconcile_runtime_state(db_path=tdb4, data_dir=d4, latest_dir=lat4, hold_lock=True)
    assert res_p15 == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    with db.get_conn(tdb4) as conn:
        assert conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-16'").fetchone()[0] == 114
        assert conn.execute("SELECT COUNT(*) FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30'").fetchone()[0] == 2
    try:
        db.commit_release_rankings(115, "2026-12-16", db_path=tdb4)
        assert False, "Expected ValueError on partial ranking_versions!"
    except ValueError:
        pass

    # (4b) R21/R22 P1-02: Failed DB commit already preserved .latest_backup_115 & .release_promoting;
    # total staging wipe for run 115 while DB active is 114 MUST fail closed AND keep both intact!
    assert (d4 / ".latest_backup_115").is_dir() and (d4 / ".release_promoting").exists()
    with db.get_conn(tdb4) as conn:
        conn.execute("DELETE FROM ranking_versions WHERE run_id = 115")
        conn.execute("DELETE FROM ranking_version_tabs WHERE run_id = 115")
    res_wipe = db.reconcile_runtime_state(db_path=tdb4, data_dir=d4, latest_dir=lat4, hold_lock=True)
    assert res_wipe == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    assert (d4 / ".release_promoting").exists() and (d4 / ".latest_backup_115").is_dir()

    # (4c) R21 P1-02: Committed daily_rankings tampered close when active_releases already says 115 -> reconcile self-heals!
    db.stage_release_rankings(115, "2026-12-16", {"top30": sn4_115["tabs"]["top30"], "top100": sn4_115["tabs"]["top100"]}, db_path=tdb4)
    assert db.reconcile_active_release(db_path=tdb4, data_dir=d4) == 115
    with db.get_conn(tdb4) as conn:
        conn.execute("UPDATE daily_rankings SET close = 999999 WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1")
    assert db.reconcile_active_release(db_path=tdb4, data_dir=d4) == 115
    with db.get_conn(tdb4) as conn:
        assert conn.execute("SELECT close FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1").fetchone()[0] == 75000

    # ── 5) R21 P0-01: Corrupt priority backups (missing count, emptied shard, briefing hot_topics=[null]) MUST be rejected! ──
    for corrupt_kind in ("del_count", "empty_shard", "null_topic"):
        d5 = tmp_path / f"r21_p001_{corrupt_kind}"
        lat5 = d5 / "latest"
        tdb5 = tmp_path / f"r21_p001_{corrupt_kind}.db"
        db.init_db(tdb5)
        r5_113 = d5 / "releases" / "run_113_20261216_194700"
        sn5_113 = _mk_rel(r5_113, 113, "run113_20261216194700", "2026-12-16", 73000)
        run_daily._promote_release(r5_113, lat5, run_id=113, as_of_date="2026-12-16", snapshot=sn5_113, db_path=tdb5)
        r5_114 = d5 / "releases" / "run_114_20261216_201115"
        sn5_114 = _mk_rel(r5_114, 114, "run114_20261216201143", "2026-12-16", 74000)
        run_daily._promote_release(r5_114, lat5, run_id=114, as_of_date="2026-12-16", snapshot=sn5_114, db_path=tdb5)
        (d5 / "current_release.json").unlink()
        b_bad = d5 / ".latest_backup_115"
        shutil.move(str(lat5), str(b_bad))
        if corrupt_kind == "del_count":
            ix = json.loads((b_bad / "stocks_index.json").read_text(encoding="utf-8"))
            del ix["count"]
            (b_bad / "stocks_index.json").write_text(json.dumps(ix), encoding="utf-8")
        elif corrupt_kind == "empty_shard":
            (b_bad / "details" / f"{bkt}.json").write_text("{}", encoding="utf-8")
        else:
            br = json.loads((b_bad / "briefing.json").read_text(encoding="utf-8"))
            br["hot_topics"] = [None]
            (b_bad / "briefing.json").write_text(json.dumps(br), encoding="utf-8")
        _rehash_all_68(b_bad)
        shutil.copytree(r5_113, d5 / ".latest_backup_114")
        shutil.rmtree(d5 / "releases")
        (d5 / ".release_promoting").write_text(json.dumps({"run_id": 115, "release_dir": "run_115_x"}), encoding="utf-8")

        monkeypatch.setattr(C, "DATA_DIR", d5)
        monkeypatch.setattr(C, "LATEST_DIR", lat5)
        monkeypatch.setattr(web_app, "DB_PATH", tdb5)
        monkeypatch.setattr(F, "STAGING", d5 / "dist_st")
        monkeypatch.setattr(F, "DIST", d5 / "dist_out")

        res_p001 = db.reconcile_runtime_state(db_path=tdb5, data_dir=d5, latest_dir=lat5, hold_lock=True)
        assert res_p001["mirror_repaired"] is True and res_p001["markers_cleaned"] is True
        assert json.loads((lat5 / "release.json").read_text(encoding="utf-8"))["run_id"] == 113
        _assert_all_77_ok(client, 113, "run113_20261216194700")
        assert F.build_dist().exists()


def test_codex63_r22_hardening_all_p0_p1_p2(tmp_path, monkeypatch):
    """gpt-6.3-astra R22 전 항목(P0-01~02, P1-01~05, P2-01~02) 회귀 검증:
    1) P0-01: tabs 삭제 / top30 삭제 / macro=null 후 68해시 재계산 백업 거부 및 정상 예비 백업 복원.
    2) P1-01: commit_release_rankings BEGIN IMMEDIATE 쓰기 트랜잭션 선점 + expected_tabs 필수화.
    3) P1-02: DB OperationalError 지속 시 .release_promoting/.latest_backup/.uncommitted 보존.
    4) P1-03: daily_rankings 소수점 종가(382000.5) 및 종목명 위조(현대모비스→삼성전자) 자동 탐지·복구.
    5) P1-05: releases/ iterdir()·snapshot stat() PermissionError→503, 홈/팔레트/명시적 상세 snapshot 1회 읽기, 색인 TOCTOU 차단.
    6) P2-01/P2-02: watch_refresh_sensor -DryRun 시 git fetch 차단, 클라이언트 isValidStocksPayload count 필수 검증."""
    import hashlib
    import json
    import shutil
    import sqlite3
    import subprocess
    from pathlib import Path

    from krx_desk import analyzer, db, run_daily
    import content as C
    import freeze as F

    bkt = analyzer.detail_bucket("012330")
    bkt2 = analyzer.detail_bucket("000660")

    def _mk_rel(rdir: Path, rid: int, tag: str, as_of: str, px: int):
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "details").mkdir(exist_ok=True)
        row1 = {
            "code": "012330", "rank": 1, "name": "현대모비스", "market": "KOSPI", "sector": "자동차·모빌리티",
            "close": px, "change_1d": 1.0, "ret_1w": 2.0, "dd_1y": -25.0, "dd_1m": -2.0, "dd_5y": -35.0,
            "fin_score": 4, "rebound_score": 5, "is_confirmed": True, "is_surge": False,
        }
        row2 = {
            "code": "000660", "rank": 2, "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체",
            "close": px + 5000, "change_1d": 1.0, "ret_1w": 2.0, "dd_1y": -20.0, "dd_1m": -1.5, "dd_5y": -30.0,
            "fin_score": 4, "rebound_score": 5, "is_confirmed": True, "is_surge": False,
        }
        sn = {
            "meta": {
                "run_id": rid, "as_of_date": as_of, "generated_at": f"{as_of} 20:00",
                "quotes_updated_at": f"{as_of} 15:46", "release_tag": tag,
                "analyzed_count": 2, "corp_liquid_count": 2, "is_intraday_snapshot": False,
                "market_counts": {"KOSPI": 2},
                "confirmed_5_5_count": 2, "fin_and_rebound_count": 2, "surge_warn_count": 0,
                "weekly_surge_threshold": 15.0, "weekly_surge_count": 0,
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [row1, row2], "top100": [row1, row2],
                "weekly_surge": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": [],
            },
        }
        (rdir / "snapshot.json").write_text(json.dumps(sn, ensure_ascii=False), encoding="utf-8")
        (rdir / "stocks_index.json").write_text(
            json.dumps({
                "as_of_date": as_of, "release_tag": tag, "count": 2,
                "items": [
                    {"code": "012330", "name": "현대모비스", "market": "KOSPI", "sector": "자동차·모빌리티", "as_of": as_of, "close": px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5},
                    {"code": "000660", "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체", "as_of": as_of, "close": px + 5000, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5},
                ],
            }, ensure_ascii=False),
            encoding="utf-8",
        )
        d1 = {"code": "012330", "name": "현대모비스", "market": "KOSPI", "sector": "자동차·모빌리티", "release_tag": tag, "as_of": as_of, "close": px, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "chart": []}
        d2 = {"code": "000660", "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": as_of, "close": px + 5000, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "chart": []}
        (rdir / "featured_details.json").write_text(json.dumps({"012330": d1, "000660": d2}, ensure_ascii=False), encoding="utf-8")
        (rdir / "briefing.json").write_text(
            json.dumps({"date": as_of, "generated_at": f"{as_of} 09:00", "market_line": "테스트", "hot_topics": [], "news": [], "youtube": []}, ensure_ascii=False),
            encoding="utf-8",
        )
        for bi in range(64):
            bk = f"{bi:02d}"
            mp = {}
            if bk == bkt:
                mp["012330"] = d1
            if bk == bkt2:
                mp["000660"] = d2
            (rdir / "details" / f"{bk}.json").write_text(json.dumps(mp, ensure_ascii=False), encoding="utf-8")
        return sn

    def _rehash_68(rdir: Path):
        rel = json.loads((rdir / "release.json").read_text(encoding="utf-8"))
        for fn in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
            rel["checksums"][fn] = hashlib.sha256((rdir / fn).read_bytes()).hexdigest()
        for bi in range(64):
            bn = f"{bi:02d}.json"
            rel["shard_checksums"][bn] = hashlib.sha256((rdir / "details" / bn).read_bytes()).hexdigest()
        (rdir / "release.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    client = web_app.app.test_client()

    # ── 1) P0-01: Priority backup with tabs deleted / top30 deleted / macro=null (even after 68-hash recompute!) MUST be rejected ──
    for kind in ("del_tabs", "del_top30", "null_macro"):
        d1 = tmp_path / f"p001_{kind}"
        lat1 = d1 / "latest"
        tdb1 = tmp_path / f"p001_{kind}.db"
        db.init_db(tdb1)
        r116 = d1 / "releases" / "run_116_20261216_210000"
        sn116 = _mk_rel(r116, 116, "run116_20261216210000", "2026-12-16", 381000)
        run_daily._promote_release(r116, lat1, run_id=116, as_of_date="2026-12-16", snapshot=sn116, db_path=tdb1)
        r117 = d1 / "releases" / "run_117_20261216_213850"
        sn117 = _mk_rel(r117, 117, "run117_20261216213850", "2026-12-16", 382000)
        run_daily._promote_release(r117, lat1, run_id=117, as_of_date="2026-12-16", snapshot=sn117, db_path=tdb1)

        (d1 / "current_release.json").unlink()
        b_bad = d1 / ".latest_backup_118"
        shutil.move(str(lat1), str(b_bad))
        sobj = json.loads((b_bad / "snapshot.json").read_text(encoding="utf-8"))
        if kind == "del_tabs":
            del sobj["tabs"]
        elif kind == "del_top30":
            del sobj["tabs"]["top30"]
        else:
            sobj["macro"] = None
        (b_bad / "snapshot.json").write_text(json.dumps(sobj, ensure_ascii=False), encoding="utf-8")
        _rehash_68(b_bad)
        shutil.copytree(r116, d1 / ".latest_backup_117")
        shutil.rmtree(d1 / "releases")
        (d1 / ".release_promoting").write_text(json.dumps({"run_id": 118, "release_dir": "run_118_x"}), encoding="utf-8")

        monkeypatch.setattr(C, "DATA_DIR", d1)
        monkeypatch.setattr(C, "LATEST_DIR", lat1)
        monkeypatch.setattr(web_app, "DB_PATH", tdb1)
        monkeypatch.setattr(F, "STAGING", d1 / "dist_st")
        monkeypatch.setattr(F, "DIST", d1 / "dist_out")

        res = db.reconcile_runtime_state(db_path=tdb1, data_dir=d1, latest_dir=lat1, hold_lock=True)
        assert res["mirror_repaired"] is True and res["markers_cleaned"] is True
        assert json.loads((lat1 / "release.json").read_text(encoding="utf-8"))["run_id"] == 116
        assert client.get("/").status_code == 200
        assert client.get("/screener").status_code == 200
        assert F.build_dist().exists()

    # ── 2) P1-01 + P1-02 + P1-03: BEGIN IMMEDIATE atomicity, persistent OperationalError preservation, float/name tamper self-heal ──
    d2 = tmp_path / "p1_db"
    lat2 = d2 / "latest"
    tdb2 = tmp_path / "p1_db.db"
    db.init_db(tdb2)
    r2_116 = d2 / "releases" / "run_116_20261216_210000"
    sn2_116 = _mk_rel(r2_116, 116, "run116_20261216210000", "2026-12-16", 381000)
    run_daily._promote_release(r2_116, lat2, run_id=116, as_of_date="2026-12-16", snapshot=sn2_116, db_path=tdb2)

    # P1-01(a): Direct commit without expected_tabs or matching release_dir MUST fail!
    db.stage_release_rankings(117, "2026-12-16", {"top30": sn2_116["tabs"]["top30"], "top100": sn2_116["tabs"]["top100"]}, db_path=tdb2)
    try:
        db.commit_release_rankings(117, "2026-12-16", db_path=tdb2)
        assert False, "Expected ValueError when expected_tabs and release_dir are both omitted!"
    except ValueError:
        pass

    # P1-01(b): BEGIN IMMEDIATE locks out a second concurrent SQLite connection during commit_release_rankings!
    orig_verify_rows = db._verify_ranking_rows_match_snapshot
    concurrent_blocked = {"locked": False, "in_tx": False}

    def _probe_concurrent(rows_by_tab, snap_tabs):
        # Verify a second connection CANNOT write while commit_release_rankings holds BEGIN IMMEDIATE!
        c2 = sqlite3.connect(tdb2, timeout=0.05)
        try:
            c2.execute("UPDATE ranking_versions SET close = close + 1 WHERE run_id = 117 AND tab = 'top30' AND rank_pos = 1")
            c2.commit()
        except sqlite3.OperationalError:
            concurrent_blocked["locked"] = True
        finally:
            c2.close()
        return orig_verify_rows(rows_by_tab, snap_tabs)

    monkeypatch.setattr(db, "_verify_ranking_rows_match_snapshot", _probe_concurrent)
    db.commit_release_rankings(117, "2026-12-16", release_dir="", db_path=tdb2, expected_tabs=sn2_116["tabs"])
    monkeypatch.setattr(db, "_verify_ranking_rows_match_snapshot", orig_verify_rows)
    assert concurrent_blocked["locked"] is True, "BEGIN IMMEDIATE did not lock out concurrent writer!"
    with db.get_conn(tdb2) as conn:
        assert conn.execute("SELECT close FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1").fetchone()[0] == 381000

    # P1-02: Persistent SQLite OperationalError during Phase 3 & reconcile MUST preserve backup, .release_promoting, .uncommitted!
    r2_118 = d2 / "releases" / "run_118_20261216_220000"
    sn2_118 = _mk_rel(r2_118, 118, "run118_20261216220000", "2026-12-16", 382000)
    orig_commit = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(sqlite3.OperationalError("database is locked")))
    try:
        run_daily._promote_release(r2_118, lat2, run_id=118, as_of_date="2026-12-16", snapshot=sn2_118, db_path=tdb2)
        assert False
    except sqlite3.OperationalError:
        pass
    assert (d2 / ".release_promoting").exists()
    assert (d2 / ".latest_backup_118").is_dir()
    assert (r2_118 / ".uncommitted").exists()
    res_operr = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_operr == {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
    assert (d2 / ".release_promoting").exists()
    assert (d2 / ".latest_backup_118").is_dir()
    assert (r2_118 / ".uncommitted").exists()
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)

    # Once DB recovers, reconcile converges cleanly to 118!
    res_ok = db.reconcile_runtime_state(db_path=tdb2, data_dir=d2, latest_dir=lat2, hold_lock=True)
    assert res_ok["reconciled_run_id"] == 118 and res_ok["markers_cleaned"] is True
    assert not (d2 / ".release_promoting").exists()

    # P1-03: Float close 382000.5 and forged name '삼성전자' in daily_rankings MUST be detected & self-healed!
    with db.get_conn(tdb2) as conn:
        conn.execute("UPDATE daily_rankings SET close = 382000.5 WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1")
    assert db.reconcile_active_release(db_path=tdb2, data_dir=d2) == 118
    with db.get_conn(tdb2) as conn:
        cl_healed = conn.execute("SELECT close FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1").fetchone()[0]
        assert type(cl_healed) is int and cl_healed == 382000

    with db.get_conn(tdb2) as conn:
        conn.execute("UPDATE daily_rankings SET name = '삼성전자' WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1")
    assert db.reconcile_active_release(db_path=tdb2, data_dir=d2) == 118
    with db.get_conn(tdb2) as conn:
        nm_healed = conn.execute("SELECT name FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30' AND rank_pos=1").fetchone()[0]
        assert nm_healed == "현대모비스"

    # ── 3) P1-05: Single-read per request (/ , /api/palette.json, /api/stock/<code>?r=) + PermissionError -> 503 + TOCTOU-proof index ──
    monkeypatch.setattr(C, "DATA_DIR", d2)
    monkeypatch.setattr(C, "LATEST_DIR", lat2)
    monkeypatch.setattr(web_app, "DB_PATH", tdb2)

    orig_read_bytes = Path.read_bytes
    snap_reads = {"n": 0}

    def _counting_read_bytes(self: Path):
        if self.name == "snapshot.json":
            snap_reads["n"] += 1
        return orig_read_bytes(self)

    monkeypatch.setattr(Path, "read_bytes", _counting_read_bytes)
    for url in ("/", "/api/palette.json", "/api/stock/012330?r=run118_20261216220000"):
        snap_reads["n"] = 0
        resp = client.get(url)
        assert resp.status_code == 200, f"{url} -> {resp.status_code}"
        assert snap_reads["n"] == 1, f"{url} read snapshot.json {snap_reads['n']} times (expected 1)!"

    # Second-read failure injection on `/` cannot happen because snapshot.json is read only ONCE (and response shows 2 stocks, NEVER 0)!
    snap_reads["n"] = 0
    r_home = client.get("/")
    assert r_home.status_code == 200 and "분석 2종목" in r_home.get_data(as_text=True)

    # releases/ iterdir() PermissionError -> HTTP 503 (NOT 500)!
    orig_iterdir = Path.iterdir

    def _perm_iterdir(self: Path):
        if self.name == "releases":
            raise PermissionError("denied releases iterdir")
        return orig_iterdir(self)

    monkeypatch.setattr(Path, "iterdir", _perm_iterdir)
    assert client.get("/api/stocks.json?r=run118_20261216220000").status_code == 503
    monkeypatch.setattr(Path, "iterdir", orig_iterdir)

    # snapshot.json / release.json stat() PermissionError -> NEVER HTTP 500 (503 when stat blocks, or 200 if bypassed via direct read_bytes)!
    orig_stat = Path.stat

    def _perm_stat(self: Path, *args, **kwargs):
        if self.name in ("snapshot.json", "release.json"):
            raise PermissionError("denied stat")
        return orig_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", _perm_stat)
    assert client.get("/api/snapshot.json").status_code == 503
    assert client.get("/").status_code == 503
    assert client.get("/api/stocks.json?r=run118_20261216220000").status_code == 503
    monkeypatch.setattr(Path, "stat", orig_stat)

    # TOCTOU proof on stocks_index.json: mutating file on disk AFTER read_bytes() returns CANNOT affect parsed JSON!
    idx_path = r2_118 / "stocks_index.json"
    orig_idx_bytes = idx_path.read_bytes()

    def _toctou_read_bytes(self: Path):
        data = orig_read_bytes(self)
        if self.name == "stocks_index.json":
            mut = json.loads(data.decode("utf-8"))
            mut["items"][0]["close"] = 999999
            self.write_text(json.dumps(mut, ensure_ascii=False), encoding="utf-8")
        return data

    monkeypatch.setattr(Path, "read_bytes", _toctou_read_bytes)
    r_idx = client.get("/api/stocks.json")
    monkeypatch.setattr(Path, "read_bytes", orig_read_bytes)
    idx_path.write_bytes(orig_idx_bytes)
    assert r_idx.status_code == 200
    assert r_idx.get_json()["items"][0]["close"] == 382000

    # ── 4) P2-01 & P2-02: watch_refresh_sensor -DryRun skips git fetch, app.js rejects missing count ──
    watcher_src = (Path(__file__).resolve().parent.parent / "scripts" / "watch_refresh_sensor.ps1").read_text(encoding="utf-8")
    assert "if ($DryRun) { return $false }" in watcher_src

    node_bin = shutil.which("node")
    if node_bin:
        app_js_path = Path(__file__).resolve().parent.parent / "webapp" / "static" / "js" / "app.js"
        js_probe = (
            "const fs = require('fs');\n"
            f"const src = fs.readFileSync({json.dumps(str(app_js_path))}, 'utf8');\n"
            "const m0 = src.match(/(?:const|let|var)\\s+STRICT_RELEASE_TAG_RE\\s*=[^;]+;/)[0];\n"
            "const m1 = src.match(/function isStrictReleaseTag\\([\\s\\S]*?\\n  \\}/)[0];\n"
            "const m2 = src.match(/function isPayloadTagCompatible\\([\\s\\S]*?\\n  \\}/)[0];\n"
            "const m3 = src.match(/function isValidStocksPayload\\([\\s\\S]*?\\n  \\}/)[0];\n"
            "const fn = new Function(m0 + '\\n' + m1 + '\\n' + m2 + '\\n' + m3 + '\\nreturn isValidStocksPayload;')();\n"
            "const snap = { meta: { analyzed_count: 1, as_of_date: '2026-12-16', release_tag: 'run118_1' } };\n"
            "const good = { release_tag: 'run118_1', as_of_date: '2026-12-16', count: 1, items: [{ code: '012330' }] };\n"
            "const noCount = { release_tag: 'run118_1', as_of_date: '2026-12-16', items: [{ code: '012330' }] };\n"
            "if (fn(good, snap, 'run118_1') !== true) process.exit(2);\n"
            "if (fn(noCount, snap, 'run118_1') !== false) process.exit(3);\n"
            "console.log('P2_02_OK');\n"
        )
        res_node = subprocess.run([node_bin, "-e", js_probe], capture_output=True, text=True, encoding="utf-8", timeout=15, check=False)
        assert res_node.returncode == 0 and "P2_02_OK" in res_node.stdout, res_node.stderr


def test_kr_and_us_guide_term_dictionaries():
    """국장(/guide)과 미장(/us/guide) 초보자 용어 설명집(각 36개·6카테고리) 데이터 무결성, SSR, 검색/필터 JS 검증."""
    from webapp import app as webapp_app
    from webapp import content as C
    from webapp import us_content as UC

    # 1) 데이터 무결성 (KR 36개, US 36개, 공백·원시 백틱 없음)
    for label, cats, items, kws in (
        ("kr", C.KR_TERM_DICT_CATEGORIES, C.KR_TERM_DICTIONARY, C.KR_TERM_QUICK_KWS),
        ("us", UC.US_TERM_DICT_CATEGORIES, UC.US_TERM_DICTIONARY, UC.US_TERM_QUICK_KWS),
    ):
        cat_ids = {c["id"] for c in cats}
        assert len(cat_ids) == 6, f"{label} expected 6 categories"
        assert len(items) >= 36, f"{label} expected >=36 terms"
        assert len(kws) >= 8, f"{label} expected >=8 quick keywords"
        seen = set()
        for it in items:
            assert it["id"] not in seen, f"Duplicate id {it['id']} in {label}"
            seen.add(it["id"])
            assert it["cat"] in cat_ids, f"Unknown cat {it['cat']} in {label}"
            for fld in ("term", "alias", "cat_label", "short", "desc", "tip", "keywords"):
                val = str(it.get(fld) or "").strip()
                assert val, f"Empty {fld} in {label}.{it['id']}"
                assert "`" not in val, f"Raw backtick in {label}.{it['id']}.{fld}"

    # 2) SSR HTML 검증 (/guide 및 /us/guide)
    client = webapp_app.app.test_client()
    r_kr = client.get("/guide")
    assert r_kr.status_code == 200
    h_kr = r_kr.get_data(as_text=True)
    assert 'id="guide-dictionary"' in h_kr and 'id="mkt-dict-search"' in h_kr
    assert h_kr.count("data-mkt-dict-card") == len(C.KR_TERM_DICTIONARY)
    for tok in ("매수 · 매도 · 체결", "PER (주가수익비율)", "PBR (주가순자산비율)", "RSI (상대강도지수)", "공매도", "유상증자", "ISA"):
        assert tok in h_kr

    r_us = client.get("/us/guide")
    assert r_us.status_code == 200
    h_us = r_us.get_data(as_text=True)
    assert 'id="guide-dictionary"' in h_us and 'id="mkt-dict-search"' in h_us
    assert h_us.count("data-mkt-dict-card") == len(UC.US_TERM_DICTIONARY)
    for tok in ("티커 (Ticker)", "필라델피아 반도체지수 (SOX)", "연준 (Fed) · FOMC", "SEC EDGAR · 10-K", "해외주식 양도소득세", "SPY · VOO · QQQ"):
        assert tok in h_us

    # 3) app.js initGuideDictionary & app.css webkit cancel button hide 확인
    app_js = (Path(__file__).resolve().parent.parent / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    app_css = (Path(__file__).resolve().parent.parent / "webapp" / "static" / "css" / "app.css").read_text(encoding="utf-8")
    assert "function initGuideDictionary()" in app_js and "initGuideDictionary();" in app_js
    assert ".mkt-dict-search::-webkit-search-cancel-button" in app_css
