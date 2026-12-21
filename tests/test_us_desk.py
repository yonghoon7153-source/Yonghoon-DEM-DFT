"""test_us_desk.py — 미장 반등 데스크 백엔드·웹 라우트·국장/미장 전환 UI·정적 빌드 회귀 테스트."""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEBAPP_DIR = ROOT / "webapp"
for p in (str(ROOT), str(WEBAPP_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from us_desk import analyzer as us_analyzer  # noqa: E402
from us_desk import config as us_config  # noqa: E402
from us_desk import db as us_db  # noqa: E402
from us_desk import run_daily as us_run_daily  # noqa: E402


def test_us_sector_mapping_and_financial_scoring():
    assert us_config.map_us_sector("반도체 및 반도체 장비") == "반도체·AI"
    assert us_config.map_us_sector("소프트웨어 및 IT 서비스") == "소프트웨어·클라우드"
    assert us_config.map_us_sector("전화 및 소형 장치") == "빅테크·하드웨어"
    assert us_config.map_us_sector("", is_etf=True, etf_cat="ETF·미국지수") == "ETF·미국지수"

    # Strong US corporation: positive EBIT/Net, YoY growth, SEC ROE 45%, debt ratio 80%, PER 28 -> 4/4
    score4, checks4 = us_analyzer.score_us_financials({
        "op_income": 65000.0,
        "op_income_prev": 42000.0,
        "net_income": 55000.0,
        "revenue_yoy": 48.2,
        "roe": 45.0,
        "roa": 30.0,
        "debt_ratio": 80.0,
        "per": 28.0,
        "pbr": 5.2,
        "fin_period": "2026.01",
        "fin_basis": "확정",
    })
    assert score4 == 4
    assert all(c["passed"] is True for c in checks4)

    # Capital impairment (negative debt_ratio) must fail both ROE and health
    score_imp, checks_imp = us_analyzer.score_us_financials({
        "op_income": 100.0,
        "op_income_prev": 80.0,
        "net_income": 50.0,
        "revenue_yoy": 10.0,
        "roe": 25.0,
        "debt_ratio": -1.0,
        "per": 15.0,
        "pbr": 2.0,
        "fin_period": "2025.12",
    })
    assert score_imp == 2
    assert checks_imp[2]["passed"] is False and checks_imp[3]["passed"] is False

    # ETF gets 0 with passed=None
    score_etf, checks_etf = us_analyzer.score_us_financials(None, is_etf=True)
    assert score_etf == 0 and checks_etf[0]["passed"] is None


def test_us_full_analysis_and_atomic_release_promotion(tmp_path):
    tdb = tmp_path / "us_test.db"
    us_db.init_db(tdb)

    tdates = []
    cur = date(2026, 12, 18)
    while len(tdates) < 35:
        if cur.weekday() < 5:
            tdates.append(cur.isoformat())
        cur -= timedelta(days=1)
    tdates.reverse()

    # Rebound curve: $200 peak -> dip to $130 -> higher low $136 -> bounce to $155
    closes = (
        [200, 195, 190, 184, 178, 172, 165, 158, 152, 146]
        + [142, 138, 134, 130, 133, 136, 139, 137, 136, 138]
        + [140, 142, 144, 145, 147, 148, 149, 150, 151, 152]
        + [152.5, 153.2, 153.8, 154.4, 155.0]
    )
    syms = [
        {
            "code": "NVDA", "reuters_code": "NVDA.O", "name": "엔비디아", "name_en": "NVIDIA Corporation",
            "market": "NASDAQ", "sector": "반도체·AI", "industry_raw": "반도체",
            "close": 155.0, "change_pct": 1.25, "market_cap": 3_500_000_000_000.0,
            "volume": 200_000_000, "trading_value": 31_000_000_000.0, "is_etf": False,
            "cik": "0001045810", "updated_at": "2026-12-18T16:00:00",
        },
        {
            "code": "SPY", "reuters_code": "SPY", "name": "SPDR S&P 500 ETF", "name_en": "SPDR S&P 500 ETF Trust",
            "market": "ETF", "sector": "ETF·미국지수", "industry_raw": "ETF·미국지수",
            "close": 727.39, "change_pct": 1.46, "market_cap": 600_000_000_000.0,
            "volume": 90_000_000, "trading_value": 65_000_000_000.0, "is_etf": True,
            "cik": "", "updated_at": "2026-12-18T16:00:00",
        },
    ]
    us_db.upsert_symbols(syms, db_path=tdb)
    ohlcv = []
    for k, d in enumerate(tdates):
        c = float(closes[k])
        v = 260_000_000 if k >= 31 else 150_000_000
        ohlcv.append(("NVDA", d, c - 1.0, c + 1.5, c - 1.5, c, v))
        ohlcv.append(("SPY", d, 700.0 + k * 0.8, 702.0 + k * 0.8, 699.0 + k * 0.8, 700.2 + k * 0.8, 90_000_000))
    us_db.upsert_ohlcv_batch(ohlcv, db_path=tdb)
    us_db.upsert_financial("NVDA", {
        "per": 28.5, "pbr": 5.1, "roe": 85.0, "roa": 50.0, "debt_ratio": 55.0,
        "revenue_yoy": 65.4, "op_income": 120000.0, "op_income_prev": 70000.0, "net_income": 100000.0,
        "fin_period": "2026.01", "fin_basis": "확정",
        "statement_json": json.dumps({"annual": {"cols": [{"key": "2026", "title": "2026.01", "est": False}], "rows": {"매출액": [215938.0]}}}),
        "consensus_json": json.dumps({"target_mean": 229.73, "target_high": 425.0, "target_low": 99.56, "rating": 4.06}),
    }, db_path=tdb)

    stage_dir = tmp_path / "releases" / "run_1_20261221_073000"
    snap = us_analyzer.run_full_analysis(
        macro_data={"updated_at": "2026-12-21 07:30 KST", "indices": [], "breadth": {}, "fear_greed": {"score": 40.4, "rating_ko": "공포"}},
        db_path=tdb,
        write_outputs=True,
        output_dir=stage_dir,
        commit_rankings=False,
        run_id=1,
    )
    assert snap["meta"]["market_desk"] == "us"
    assert snap["meta"]["currency"] == "USD"
    assert snap["meta"]["analyzed_count"] == 2
    nvda_item = next(x for x in snap["tabs"]["top30"] if x["code"] == "NVDA")
    assert nvda_item["fin_score"] == 4
    # Verify USD-only tech check details (zero KRW units) & dict-string sanitizer
    for chk in nvda_item.get("rebound_checks") or []:
        det_txt = str(chk.get("detail") or "")
        assert "원" not in det_txt and "억" not in det_txt, f"KRW unit leaked: {det_txt}"
    assert any("$" in str(c.get("detail") or "") for c in (nvda_item.get("rebound_checks") or []))
    assert us_analyzer._clean_industry_text("{'code': '57101010', 'industryGroupKor': '반도체'}") == "반도체"
    (stage_dir / "briefing.json").write_text(json.dumps({"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")

    manifest = us_run_daily._promote_us_release(
        stage_dir=stage_dir,
        latest_dir=tmp_path / "latest",
        run_id=1,
        as_of_date="2026-12-18",
        snapshot=snap,
        db_path=tdb,
    )
    assert manifest["run_id"] == 1
    assert (tmp_path / "current_release.json").exists()
    assert us_db.resolve_active_release_dir(tmp_path, tmp_path / "latest") == stage_dir


def test_webapp_kr_us_switcher_and_us_routes():
    import app as A  # noqa: E402

    client = A.app.test_client()

    # 1. KR home has active KR desk tab & link to /us/
    r_kr = client.get("/")
    assert r_kr.status_code == 200
    html_kr = r_kr.get_data(as_text=True)
    assert 'data-market="kr"' in html_kr
    assert 'href="/us/"' in html_kr
    assert "미장" in html_kr

    # 2. KR screener switcher preserves /us/screener target
    r_kr_sc = client.get("/screener")
    assert r_kr_sc.status_code == 200
    assert 'href="/us/screener"' in r_kr_sc.get_data(as_text=True)

    # 3. US routes all return 200 with data-market="us", USD currency, and KR back-link
    for route, expected_kr_back in (
        ("/us/", 'href="/"'),
        ("/us/screener", 'href="/screener"'),
        ("/us/comic", 'href="/comic"'),
        ("/us/guide", 'href="/guide"'),
    ):
        resp = client.get(route)
        assert resp.status_code == 200, f"{route} returned {resp.status_code}"
        txt = resp.get_data(as_text=True)
        assert 'data-market="us"' in txt
        assert 'data-api-prefix="/api/us"' in txt
        assert 'data-currency="USD"' in txt
        assert expected_kr_back in txt
        # Strict CSP: zero inline scripts
        assert "<script>" not in txt

    # 4. US JSON APIs return 200 valid JSON
    for api_ep in (
        "/api/us/snapshot.json",
        "/api/us/stocks.json",
        "/api/us/featured_details.json",
        "/api/us/briefing.json",
        "/api/us/palette.json",
        "/api/us/release.json",
    ):
        r_api = client.get(api_ep)
        assert r_api.status_code == 200, f"{api_ep} -> {r_api.status_code}"
        payload = r_api.get_json()
        assert isinstance(payload, dict)

    # 5. Browser QA regression guards (when live US release exists): zero dict leaks & USD-only tech checks
    from webapp import us_content  # noqa: E402
    from krx_desk.analyzer import detail_bucket  # noqa: E402

    us_idx = us_content.load_stocks_index().get("items") or []
    if us_idx:
        assert not any("{" in str(s.get("products") or "") for s in us_idx), "Raw dict leaked into US products"
        sample_code = next((s["code"] for s in us_idx if s["code"] == "NVDA"), us_idx[0]["code"])
        sample_det = us_content.load_detail_shard(detail_bucket(sample_code)).get(sample_code) or {}
        checks = sample_det.get("rebound_checks") or []
        assert checks, "US stock detail must include rebound_checks"
        for chk in checks:
            det_txt = str(chk.get("detail") or "")
            assert "원" not in det_txt and "억" not in det_txt, f"KRW unit leaked in US rebound_check: {det_txt}"
        assert any("$" in str(c.get("detail") or "") for c in checks), "US rebound_checks must format prices in USD ($)"
