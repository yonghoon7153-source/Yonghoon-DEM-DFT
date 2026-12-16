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
        (d / "snapshot.json").write_text(json.dumps({"meta": {"release_tag": tag, "run_id": rid, "as_of_date": "2026-12-16", "analyzed_count": 1}}), encoding="utf-8")
        (d / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "as_of_date": "2026-12-16", "count": 1, "items": [{"code": "009310", "rebound_score": score}]}), encoding="utf-8")
        (d / "details" / "00.json").write_text(json.dumps({"009310": {"code": "009310", "release_tag": tag, "rebound_score": score}}), encoding="utf-8")
        _write_rel_manifest(d, rid)

    (tmp_path / "current_release.json").write_text(json.dumps({"run_id": 99, "release_dir": r99.name}), encoding="utf-8")
    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", tmp_path / "latest")
    monkeypatch.setattr(C, "active_release_dir", lambda: r99)

    client = web_app.app.test_client()
    res_98 = client.get("/api/stocks.json?r=run98_20261216141000").get_json()
    res_99 = client.get("/api/stocks.json?r=run99_20261216143500").get_json()
    res_trav = client.get("/api/stocks.json?r=../../etc/passwd").get_json()
    assert res_98["release_tag"] == "run98_20261216141000" and res_98["items"][0]["rebound_score"] == 0
    assert res_99["release_tag"] == "run99_20261216143500" and res_99["items"][0]["rebound_score"] == 1
    assert res_trav["release_tag"] == "run99_20261216143500"  # Unsafe tag falls back safely to active release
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
    (tmp_path / "current_release.json").write_text(json.dumps({"run_id": 104, "release_dir": "run_104_20261216_161037"}), encoding="utf-8")
    r_missing_active = client.get("/api/snapshot.json")
    assert r_missing_active.status_code == 503
    assert "no-store" in (r_missing_active.headers.get("Cache-Control") or "")

    # Codex 6.3 R10 P0-A & P1-C: Enforce generation-ID equality across pointer run_id, snapshot meta.run_id, and release_tag,
    # AND reject float/bool/1e999(inf) analyzed_count or run_id with HTTP 503 (ZERO HTTP 500!)
    r105 = rel_root / "run_105_20261216_163000"
    r105.mkdir(parents=True, exist_ok=True)
    (r105 / "stocks_index.json").write_text(json.dumps({"release_tag": "run105_20261216163000", "as_of_date": "2026-12-16", "count": 4418, "items": []}), encoding="utf-8")
    (tmp_path / "current_release.json").write_text(
        json.dumps({"run_id": 105, "release_dir": "run_105_20261216_163000"}),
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
        json.dumps({"meta": {"analyzed_count": 4418, "as_of_date": "2026-12-16", "run_id": 105, "release_tag": "run105_20261216163000"}}),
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
        det = {"code": "005930", "name": "삼성전자", "release_tag": tag, "as_of": "2026-12-16", "close": close_px, "last_vol": 1000, "fin_score": 4, "rebound_score": 5, "chart": [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": 1000}]}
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
