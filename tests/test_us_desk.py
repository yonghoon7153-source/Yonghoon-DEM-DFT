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

    # Capital impairment (negative debt_ratio) must fail both ROE and health — even with ROE=None & high ROA!
    score_imp, checks_imp = us_analyzer.score_us_financials({
        "op_income": 100.0,
        "op_income_prev": 80.0,
        "net_income": 50.0,
        "revenue_yoy": 10.0,
        "roe": None,
        "roa": 25.0,
        "debt_ratio": -1.0,
        "per": 15.0,
        "pbr": 2.0,
        "fin_period": "2025.12",
    })
    assert score_imp == 2
    assert checks_imp[2]["passed"] is False and checks_imp[3]["passed"] is False

    # Missing debt_ratio must NEVER be awarded verified 4/4 (c4 passed must be None, score capped at 3)
    score_no_debt, checks_no_debt = us_analyzer.score_us_financials({
        "op_income": 50000.0,
        "op_income_prev": 30000.0,
        "net_income": 40000.0,
        "revenue_yoy": 40.0,
        "roe": 40.0,
        "roa": 25.0,
        "debt_ratio": None,
        "per": 22.0,
        "pbr": 4.0,
        "fin_period": "2026.01",
    })
    assert score_no_debt == 3
    assert checks_no_debt[3]["passed"] is None

    # ETF gets 0 with passed=None
    score_etf, checks_etf = us_analyzer.score_us_financials(None, is_etf=True)
    assert score_etf == 0 and checks_etf[0]["passed"] is None

    # Canonical ticker normalization (BRK B / BRK-B / BRK.B -> BRK.B)
    for variant in ("BRK B", "BRK-B", "BRK.B", "brk b"):
        assert us_config.canonical_us_ticker(variant) == "BRK.B"


def test_us_ohlcv_decimal_precision_rebase_guard_and_sec_period_isolation(tmp_path):
    """P0-01 (sub-$1 & $141.22 decimal OHLC), P0-03 (no cross-period COALESCE), P0-04 (rebase min_rows guard)."""
    import numpy as np
    from krx_desk.analyzer import analyze_ohlcv_series

    tdates = []
    cur = date(2026, 12, 18)
    while len(tdates) < 35:
        if cur.weekday() < 5:
            tdates.append(cur.isoformat())
        cur -= timedelta(days=1)
    tdates.reverse()

    # Sub-$1 penny stock ($0.7564) and standard decimal stock ($141.22) must preserve exact decimals in chart
    for px, exp_dec in ((0.7564, 4), (141.22, 2)):
        arr = np.linspace(px * 0.9, px, 35)
        res = analyze_ohlcv_series(
            tdates, arr * 0.99, arr * 1.01, arr * 0.98, arr,
            np.full(35, 2_000_000.0), currency="USD",
        )
        assert res is not None
        last_bar = res["chart"][-1]
        assert last_bar["c"] == round(px, exp_dec)
        assert last_bar["c"] > 0 and last_bar["o"] > 0 and last_bar["h"] > 0 and last_bar["l"] > 0

    # Rebase guard: replacing 500-bar history with 25 bars MUST fail and preserve existing 500 bars
    tdb = tmp_path / "rebase_guard.db"
    us_db.init_db(tdb)
    long_rows = [
        ("NVDA", (date(2024, 1, 1) + timedelta(days=i)).isoformat(), 100.0, 102.0, 99.0, 101.25, 1_000_000)
        for i in range(500)
    ]
    us_db.upsert_ohlcv_batch(long_rows, db_path=tdb)
    short_rows = long_rows[-25:]
    try:
        us_db.replace_ohlcv_for_code("NVDA", short_rows, db_path=tdb, min_rows=350, min_max_date=long_rows[-1][1])
        assert False, "Expected replace_ohlcv_for_code to reject truncated 25-bar history"
    except RuntimeError:
        pass
    with us_db.get_conn(tdb) as conn:
        cnt = conn.execute("SELECT COUNT(*) FROM daily_ohlcv WHERE code='NVDA'").fetchone()[0]
    assert cnt == 500

    # P0-03: upsert_financial across different fin_period must NOT coalesce stale prior-period debt_ratio/ROE
    us_db.upsert_financial("NVDA", {
        "op_income": 50000.0, "net_income": 40000.0, "roe": 80.0, "debt_ratio": 45.0,
        "fin_period": "2025.01", "fin_basis": "확정",
    }, db_path=tdb)
    us_db.upsert_financial("NVDA", {
        "op_income": 70000.0, "net_income": 60000.0, "roe": None, "debt_ratio": None,
        "fin_period": "2026.01", "fin_basis": "확정",
    }, db_path=tdb)
    with us_db.get_conn(tdb) as conn:
        row = dict(conn.execute("SELECT fin_period, op_income, roe, debt_ratio FROM financials WHERE code='NVDA'").fetchone())
    assert row["fin_period"] == "2026.01"
    assert row["op_income"] == 70000.0
    assert row["roe"] is None and row["debt_ratio"] is None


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
        allow_small_universe=True,
    )
    assert manifest["run_id"] == 1
    assert (tmp_path / "current_release.json").exists()
    assert us_db.resolve_active_release_dir(tmp_path, tmp_path / "latest") == stage_dir

    # P0-07: verify_release_manifest passes on clean release and FAILS if any shard is tampered/deleted
    from webapp import us_content as UC  # noqa: E402
    ok_m, m_rid, m_msg = UC.verify_release_manifest(stage_dir, check_hashes=True)
    assert ok_m and m_rid == 1, f"Expected manifest ok, got {m_msg}"
    (stage_dir / "details" / "00.json").write_text('{"TAMPERED": {}}', encoding="utf-8")
    ok_bad, _, bad_msg = UC.verify_release_manifest(stage_dir, check_hashes=True)
    assert not ok_bad and "checksum_mismatch" in bad_msg

    # P0-06: Failed promotion (DB commit exception) must preserve previous active pointer untouched!
    stage2 = tmp_path / "releases" / "run_2_20261221_080000"
    snap2 = us_analyzer.run_full_analysis(
        macro_data={"updated_at": "2026-12-21 08:00 KST", "indices": [], "breadth": {}, "fear_greed": {}},
        db_path=tdb,
        write_outputs=True,
        output_dir=stage2,
        commit_rankings=False,
        run_id=2,
    )
    (stage2 / "briefing.json").write_text(json.dumps({"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    orig_stage = us_db.stage_ranking_version

    def _boom(*args, **kwargs):
        raise RuntimeError("simulated DB staging failure")

    us_db.stage_ranking_version = _boom
    try:
        try:
            us_run_daily._promote_us_release(
                stage_dir=stage2, latest_dir=tmp_path / "latest",
                run_id=2, as_of_date="2026-12-18", snapshot=snap2,
                db_path=tdb, allow_small_universe=True,
            )
            assert False, "Expected promotion to fail on DB staging error"
        except RuntimeError:
            pass
    finally:
        us_db.stage_ranking_version = orig_stage
    # Active pointer must STILL point to run_1!
    assert us_db.resolve_active_release_dir(tmp_path, tmp_path / "latest") == stage_dir
    assert not (tmp_path / ".release_promoting").exists()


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
        # Strict CSP: zero inline scripts (with or without attrs) AND zero inline event handlers (on*=)
        import re as _re
        assert not _re.search(r"<script(?![^>]*\bsrc=)[^>]*>", txt, _re.I), f"Inline script in {route}"
        assert not _re.search(r"\son[a-z]{2,20}\s*=", txt, _re.I), f"Inline event handler in {route}"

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

    # 5. Browser QA & Codex P0 regression guards (when live US release exists)
    from webapp import us_content  # noqa: E402
    from krx_desk.analyzer import detail_bucket  # noqa: E402

    us_idx = us_content.load_stocks_index().get("items") or []
    if us_idx:
        assert not any("{" in str(s.get("products") or "") for s in us_idx), "Raw dict leaked into US products"
        assert not any(" " in str(s.get("code") or "") for s in us_idx), "Space-containing ticker leaked into US index"
        sample_code = next((s["code"] for s in us_idx if s["code"] == "NVDA"), us_idx[0]["code"])
        sample_det = us_content.load_detail_shard(detail_bucket(sample_code)).get(sample_code) or {}
        checks = sample_det.get("rebound_checks") or []
        assert checks, "US stock detail must include rebound_checks"
        for chk in checks:
            det_txt = str(chk.get("detail") or "")
            assert "원" not in det_txt and "억" not in det_txt, f"KRW unit leaked in US rebound_check: {det_txt}"
        assert any("$" in str(c.get("detail") or "") for c in checks), "US rebound_checks must format prices in USD ($)"
        # Verify decimal OHLC precision matches displayed close
        if sample_det.get("chart"):
            assert abs(float(sample_det["chart"][-1]["c"]) - float(sample_det["close"])) <= 0.005
        # Verify BRK.B / BRK-B / BRK%20B resolve identically if BRK.B is present
        if any(s["code"] == "BRK.B" for s in us_idx):
            for variant in ("BRK.B", "BRK-B", "BRK%20B"):
                rb = client.get(f"/api/us/stock/{variant}")
                assert rb.status_code == 200, f"/api/us/stock/{variant} -> {rb.status_code}"
                assert rb.get_json()["code"] == "BRK.B"

    # 6. Edge function null-number safety & partial-null prev-close logic check (P1-G)
    edge_js = (ROOT / "functions" / "api" / "us" / "live-macro.js").read_text(encoding="utf-8")
    assert "function parseFiniteNum" in edge_js
    assert "sessionFromMarketState" in edge_js
    assert "lastRawIsNull" in edge_js
    assert "Number(meta.regularMarketPrice)" not in edge_js


def test_us_round2_p0_p1_regressions(tmp_path):
    """Codex 6.3-astra (persistent) R2 10대 필수 회귀 테스트."""
    from datetime import timezone
    from unittest.mock import patch
    from webapp import us_content as UC  # noqa: E402
    from us_desk import collector as us_collector  # noqa: E402

    # 1. SEC prior fiscal year vs newer Naver annual period -> prior SEC ROE/debt MUST be excluded from current scoring (P0-A)
    fake_fin_a = {
        "trTitleList": [
            {"key": "202412", "title": "2024.12", "isConsensus": "N"},
            {"key": "202512", "title": "2025.12", "isConsensus": "N"},
        ],
        "rowList": [
            {"title": "매출액", "columns": {"202412": {"value": "1000"}, "202512": {"value": "1500"}}},
            {"title": "EBIT", "columns": {"202412": {"value": "200"}, "202512": {"value": "350"}}},
            {"title": "당기순이익", "columns": {"202412": {"value": "150"}, "202512": {"value": "280"}}},
            {"title": "PER", "columns": {"202412": {"value": "20.0"}, "202512": {"value": "24.0"}}},
            {"title": "PBR", "columns": {"202412": {"value": "3.0"}, "202512": {"value": "3.5"}}},
            {"title": "ROA", "columns": {"202412": {"value": "12.0"}, "202512": {"value": "14.0"}}},
        ],
    }

    class _FakeResp:
        def __init__(self, payload, status=200):
            self._p = payload
            self.status_code = status

        def json(self):
            return self._p

    class _FakeSess:
        def get(self, url, timeout=8):
            if "/finance/annual" in url:
                return _FakeResp(fake_fin_a)
            return _FakeResp({}, status=404)

    with patch.object(us_collector, "_session", return_value=_FakeSess()), \
         patch.object(us_collector, "_fetch_sec_xbrl_ratios", return_value={"roe": 17.7, "debt_ratio": 120.0, "sec_period": "2024.12"}):
        fin_r, _ = us_collector.fetch_us_financial_and_profile("HOOD", "HOOD.O", cik="0001783879", use_sec_xbrl=True)
    assert fin_r is not None and fin_r["fin_period"] == "2025.12"
    assert fin_r["roe"] is None and fin_r["debt_ratio"] is None, "Prior-year SEC ratios must not leak into 2025.12 scoring"
    sc_hood, ch_hood = us_analyzer.score_us_financials(fin_r)
    assert sc_hood == 3 and ch_hood[3]["passed"] is None

    # 2. 2-day apart annual columns (TTMI: 2025.12.29 vs 2025.12.31) must NOT be treated as YoY (P0-B)
    fake_ttmi = {
        "trTitleList": [
            {"key": "20241230", "title": "2024.12", "isConsensus": "N"},
            {"key": "20251229", "title": "2025.12", "isConsensus": "N"},
            {"key": "20251231", "title": "2025.12", "isConsensus": "N"},
        ],
        "rowList": [
            {"title": "매출액", "columns": {"20241230": {"value": "2000"}, "20251229": {"value": "2500"}, "20251231": {"value": "2500"}}},
            {"title": "EBIT", "columns": {"20241230": {"value": "200"}, "20251229": {"value": "268"}, "20251231": {"value": "268"}}},
            {"title": "당기순이익", "columns": {"20241230": {"value": "150"}, "20251229": {"value": "180"}, "20251231": {"value": "180"}}},
        ],
    }

    class _FakeTtmiSess:
        def get(self, url, timeout=8):
            return _FakeResp(fake_ttmi if "/finance/annual" in url else {}, status=200 if "/finance/annual" in url else 404)

    with patch.object(us_collector, "_session", return_value=_FakeTtmiSess()):
        fin_t, _ = us_collector.fetch_us_financial_and_profile("TTMI", "TTMI.O", cik="", use_sec_xbrl=False)
    assert fin_t is not None
    # Must compare 2025.12.31 against 2024.12.30 (366 days apart, +25% YoY & $200M prev EBIT), NOT 2025.12.29 (2 days apart)!
    assert fin_t["op_income_prev"] == 200.0
    assert fin_t["revenue_yoy"] == 25.0

    # 3. LF-only JSON bytes guarantee exact 68/68 SHA-256 on Linux clean checkout (P0-C)
    p_lf = tmp_path / "lf_test.json"
    us_db.atomic_write_json(p_lf, {"hello": "world", "nums": [1, 2, 3]})
    raw_b = p_lf.read_bytes()
    assert b"\r\n" not in raw_b and raw_b.endswith(b"\n")

    # 4. Pointer failure leaves previous active release intact & DB active_releases untouched; latest failure preserves stage_dir + .release_promoting for reconciliation (P0-D)
    tdb = tmp_path / "promo_fail.db"
    us_db.init_db(tdb)
    tdates = []
    cur_d = date(2026, 12, 18)
    while len(tdates) < 35:
        if cur_d.weekday() < 5:
            tdates.append(cur_d.isoformat())
        cur_d -= timedelta(days=1)
    tdates.reverse()
    us_db.upsert_symbols([{
        "code": "NVDA", "reuters_code": "NVDA.O", "name": "엔비디아", "name_en": "NVIDIA",
        "market": "NASDAQ", "sector": "반도체·AI", "close": 141.22, "change_pct": 1.0,
        "market_cap": 3e12, "volume": 100_000_000, "trading_value": 1.4e10, "is_etf": False,
        "updated_at": "2026-12-18T16:00:00",
    }], db_path=tdb)
    closes_r = (
        [180.0 - i * 3.0 for i in range(15)]
        + [135.0 - i * 1.5 for i in range(5)]
        + [129.0 + i * 0.8 for i in range(14)]
        + [141.22]
    )
    us_db.upsert_ohlcv_batch(
        [("NVDA", d, c - 0.5, c + 1.0, c - 1.0, c, 150_000_000 if idx >= 30 else 90_000_000) for idx, (d, c) in enumerate(zip(tdates, closes_r))],
        db_path=tdb,
    )
    us_db.upsert_financial("NVDA", {
        "per": 25.0, "pbr": 4.5, "roe": 60.0, "roa": 35.0, "debt_ratio": 50.0,
        "revenue_yoy": 50.0, "op_income": 90000.0, "op_income_prev": 60000.0, "net_income": 75000.0,
        "fin_period": "2026.01", "fin_basis": "확정",
    }, db_path=tdb)

    st1 = tmp_path / "releases" / "run_1_20261221_070000"
    sn1 = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb, write_outputs=True, output_dir=st1, commit_rankings=False, run_id=1)
    us_db.atomic_write_json(st1 / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    us_run_daily._promote_us_release(st1, tmp_path / "latest", 1, "2026-12-18", sn1, db_path=tdb, allow_small_universe=True)

    # Inject pointer write failure on run_2 -> active_releases DB & pointer must STAY at run_1!
    st2 = tmp_path / "releases" / "run_2_20261221_080000"
    sn2 = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb, write_outputs=True, output_dir=st2, commit_rankings=False, run_id=2)
    us_db.atomic_write_json(st2 / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    orig_awj = us_db.atomic_write_json

    def _fail_ptr(path, payload):
        if Path(path).name == "current_release.json":
            raise OSError("disk full on pointer")
        return orig_awj(path, payload)

    promo_st2 = {"promoted": False}
    with patch.object(us_db, "atomic_write_json", side_effect=_fail_ptr):
        try:
            us_run_daily._promote_us_release(st2, tmp_path / "latest", 2, "2026-12-18", sn2, db_path=tdb, allow_small_universe=True, state_ref=promo_st2)
            assert False, "Expected pointer failure"
        except OSError:
            pass
    assert promo_st2["promoted"] is False
    assert us_db.resolve_active_release_dir(tmp_path, tmp_path / "latest") == st1
    with us_db.get_conn(tdb) as conn:
        ar = conn.execute("SELECT run_id FROM active_releases WHERE as_of_date='2026-12-18'").fetchone()
    assert ar[0] == 1, "DB active_releases must remain at run_1 when pointer commit fails"

    # Inject latest mirror failure on run_3 -> pointer committed (promoted=True), stage3 preserved, .release_promoting kept & reconciled!
    st3 = tmp_path / "releases" / "run_3_20261221_090000"
    sn3 = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb, write_outputs=True, output_dir=st3, commit_rankings=False, run_id=3)
    us_db.atomic_write_json(st3 / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    promo_st3 = {"promoted": False}
    with patch.object(us_run_daily, "_mirror_release_to_latest", side_effect=OSError("latest locked")):
        try:
            us_run_daily._promote_us_release(st3, tmp_path / "latest", 3, "2026-12-18", sn3, db_path=tdb, allow_small_universe=True, state_ref=promo_st3)
            assert False, "Expected mirror failure"
        except OSError:
            pass
    assert promo_st3["promoted"] is True
    assert (tmp_path / ".release_promoting").exists()
    assert us_run_daily.reconcile_incomplete_promotion(tmp_path, tmp_path / "latest", db_path=tdb) is True
    assert not (tmp_path / ".release_promoting").exists()
    assert UC.verify_release_manifest(tmp_path / "latest", check_hashes=True)[0] is True

    # 5. Date regression (2026-12-17 < active 2026-12-18) MUST be rejected by _promote_us_release (P0-E)
    st4 = tmp_path / "releases" / "run_4_20261221_093000"
    sn4 = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb, write_outputs=True, output_dir=st4, commit_rankings=False, run_id=4)
    sn4["meta"]["as_of_date"] = "2026-12-17"
    us_db.atomic_write_json(st4 / "snapshot.json", sn4)
    us_db.atomic_write_json(st4 / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    try:
        us_run_daily._promote_us_release(st4, tmp_path / "latest", 4, "2026-12-17", sn4, db_path=tdb, allow_small_universe=True)
        assert False, "Expected date regression to be rejected"
    except RuntimeError as exc:
        assert "후퇴" in str(exc)

    # 6. Null detail / empty chart / precision mismatch (>1e-6) MUST be rejected by _promote_us_release (P0-G)
    from krx_desk.analyzer import detail_bucket
    bk_nvda = detail_bucket("NVDA")
    st5 = tmp_path / "releases" / "run_5_20261221_094500"
    sn5 = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb, write_outputs=True, output_dir=st5, commit_rankings=False, run_id=5)
    us_db.atomic_write_json(st5 / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    sh_p = st5 / "details" / f"{bk_nvda}.json"
    sh_obj = json.loads(sh_p.read_text(encoding="utf-8"))
    sh_obj["NVDA"]["chart"] = []
    us_db.atomic_write_json(sh_p, sh_obj)
    try:
        us_run_daily._promote_us_release(st5, tmp_path / "latest", 5, "2026-12-18", sn5, db_path=tdb, allow_small_universe=True)
        assert False, "Expected empty chart to be rejected"
    except RuntimeError as exc:
        assert "차트" in str(exc)

    # 7. DST transition intraday chart timestamps (Oct 30 EDT vs Nov 2 EST both 09:30 ET) (P1-F)
    from datetime import datetime as _dt
    ts_edt = int(_dt(2026, 10, 30, 13, 30, tzinfo=timezone.utc).timestamp())  # 09:30 EDT (UTC-4)
    ts_est = int(_dt(2026, 11, 2, 14, 30, tzinfo=timezone.utc).timestamp())   # 09:30 EST (UTC-5)
    fake_y_dst = {
        "chart": {"result": [{
            "meta": {"exchangeTimezoneName": "America/New_York", "gmtoffset": -18000},
            "timestamp": [ts_edt, ts_est],
            "indicators": {"quote": [{"open": [100.0, 101.0], "high": [102.0, 103.0], "low": [99.0, 100.0], "close": [101.0, 102.0], "volume": [1000, 1200]}]},
        }]}
    }

    class _FakeDstSess:
        def get(self, url, timeout=10):
            return _FakeResp(fake_y_dst, status=200)

    with patch.object(us_collector, "_session", return_value=_FakeDstSess()):
        intra = us_collector.fetch_us_intraday_chart("NVDA", interval="5m")
    assert [b["d"] for b in intra["bars"]] == ["10-30 09:30", "11-02 09:30"]

    # 8. USD top-level MA precision matches chart[-1] MA precision identically (P1-A)
    nvda_det_live = sn1["tabs"]["top30"][0] if sn1["tabs"]["top30"] else None
    assert nvda_det_live is not None
    sh1 = json.loads((st1 / "details" / f"{bk_nvda}.json").read_text(encoding="utf-8"))["NVDA"]
    assert sh1["ma20"] == sh1["chart"][-1]["m20"]
    assert sh1["close"] == sh1["chart"][-1]["c"]

    # 9. Flask ?r= mismatched tag returns 409 Conflict instead of silently serving wrong generation (P0-G)
    import app as A  # noqa: E402
    client = A.app.test_client()
    r_bad_tag = client.get("/api/us/snapshot.json?r=run999999_20990101000000")
    assert r_bad_tag.status_code == 409

    # 10. TV chart USD priceFormatter & screener ticker alias normalization present in JS (P1-C, P1-D)
    tv_js = (ROOT / "webapp" / "static" / "js" / "tv_chart.js").read_text(encoding="utf-8")
    app_js = (ROOT / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert "priceFormatter: function (p) { return fmtStockPx(p); }" in tv_js
    assert "usdMinMove" in tv_js
    assert 'q.replace(/[\\s\\-_/]+/g, ".")' in app_js
    assert '"배당수익률":' in app_js


def test_us_r3_same_month_financial_overwrite_and_exact_key_yoy(tmp_path):
    """P0-A (same-month re-upsert overwrites stale ROE/debt) + P0-B (exact 8-digit key 299d/300d/425d YoY boundary)."""
    from unittest.mock import patch
    from us_desk import collector as us_collector  # noqa: E402

    tdb = tmp_path / "fin_overwrite.db"
    us_db.init_db(tdb)
    # Seed polluted run-7 style record for 2025.12 with stale ROE/debt
    us_db.upsert_financial("HOOD", {
        "per": 25.0, "pbr": 4.0, "roe": 17.7, "roa": 5.0, "debt_ratio": 228.5,
        "op_income": 500.0, "op_income_prev": 300.0, "net_income": 400.0,
        "fin_period": "2025.12", "fin_basis": "확정",
    }, db_path=tdb)
    # Re-upsert clean record for SAME fin_period 2025.12 where SEC 2025.12 is uncollected (None)
    us_db.upsert_financial("HOOD", {
        "per": 25.0, "pbr": 4.0, "roe": None, "roa": 5.0, "debt_ratio": None,
        "op_income": 500.0, "op_income_prev": 300.0, "net_income": 400.0,
        "fin_period": "2025.12", "fin_basis": "확정",
    }, db_path=tdb)
    with us_db.get_conn(tdb) as conn:
        row = dict(conn.execute("SELECT roe, debt_ratio FROM financials WHERE code='HOOD'").fetchone())
    assert row["roe"] is None and row["debt_ratio"] is None

    # P0-B exact 8-digit key boundary checks: 299d rejected, 300d accepted, 425d rejected
    class _R:
        def __init__(self, p, s=200):
            self._p, self.status_code = p, s
        def json(self):
            return self._p

    def _run_pair(k_prev, t_prev, k_cur, t_cur):
        payload = {
            "trTitleList": [
                {"key": k_prev, "title": t_prev, "isConsensus": "N"},
                {"key": k_cur, "title": t_cur, "isConsensus": "N"},
            ],
            "rowList": [
                {"title": "매출액", "columns": {k_prev: {"value": "1000"}, k_cur: {"value": "1200"}}},
                {"title": "EBIT", "columns": {k_prev: {"value": "100"}, k_cur: {"value": "130"}}},
                {"title": "당기순이익", "columns": {k_prev: {"value": "80"}, k_cur: {"value": "110"}}},
            ],
        }
        class _S:
            def get(self, url, timeout=8):
                return _R(payload if "/finance/annual" in url else {}, 200 if "/finance/annual" in url else 404)
        with patch.object(us_collector, "_session", return_value=_S()):
            fin, _ = us_collector.fetch_us_financial_and_profile("TEST", "TEST.O", use_sec_xbrl=False)
        return fin

    assert _run_pair("20240630", "2024.06", "20250425", "2025.04")["revenue_yoy"] is None   # 299 days -> reject
    assert _run_pair("20240203", "2024.02", "20241129", "2024.11")["revenue_yoy"] == 20.0   # 300 days -> accept
    assert _run_pair("20241101", "2024.11", "20251231", "2025.12")["revenue_yoy"] is None   # 425 days -> reject


def test_us_r3_decimal_ma_r1_detail_and_discontinuity_parity():
    """P1-A (exact Decimal ROUND_HALF_UP MA 259.665->259.67, discontinuity null MA) + P1-B (r1_detail $188.20 match)."""
    import numpy as np
    from krx_desk.analyzer import analyze_ohlcv_series

    tdates = []
    cur = date(2026, 12, 18)
    while len(tdates) < 30:
        if cur.weekday() < 5:
            tdates.append(cur.isoformat())
        cur -= timedelta(days=1)
    tdates.reverse()

    # SBAC half-cent test (188.195 -> $188.20 in close, chart[-1].c, AND r1_detail)
    closes_sbac = np.full(30, 188.195, dtype=np.float64)
    res_s = analyze_ohlcv_series(tdates, closes_sbac, closes_sbac, closes_sbac, closes_sbac, np.full(30, 1_000_000.0), currency="USD")
    assert res_s["close"] == 188.20
    assert res_s["chart"][-1]["c"] == 188.20
    assert "$188.20" in res_s["rebound_checks"][0]["detail"]

    # ZS exact midpoint MA20 test (10 bars at 259.66 + 10 bars at 259.67 => exact mean 259.665 -> 259.67)
    closes_zs = np.array([259.66] * 20 + [259.67] * 10, dtype=np.float64)
    res_z = analyze_ohlcv_series(tdates, closes_zs, closes_zs, closes_zs, closes_zs, np.full(30, 1_000_000.0), currency="USD")
    assert res_z["ma20"] == 259.67
    assert res_z["chart"][-1]["m20"] == 259.67

    # Price discontinuity (last bar jumps +60%) -> top-level ma5/ma20/ma60 MUST be None matching chart[-1]!
    closes_disc = np.full(30, 10.0, dtype=np.float64)
    closes_disc[-1] = 16.0
    res_d = analyze_ohlcv_series(tdates, closes_disc, closes_disc, closes_disc, closes_disc, np.full(30, 1_000_000.0), currency="USD")
    assert res_d["has_price_discontinuity"] is True
    assert res_d["ma5"] is None and res_d["ma20"] is None and "m20" not in res_d["chart"][-1]


def test_us_r3_featured_chart_tamper_under220_rebase_and_api_409(tmp_path):
    """P0-G (featured_details empty chart rejected + /api/us/release.json?r=bad -> 409) + P0-H (<220 bar rebase guard)."""
    from unittest.mock import patch
    from us_desk import collector as us_collector  # noqa: E402
    import app as A  # noqa: E402

    # 1. All US API endpoints return 409 on unknown ?r= tag
    client = A.app.test_client()
    for ep in ("/api/us/release.json", "/api/us/briefing.json", "/api/us/palette.json", "/api/us/snapshot.json"):
        assert client.get(f"{ep}?r=run999999_20990101000000").status_code == 409

    # 2. Under-220 bar existing history (MWH 216 bars) rejects truncated 25-bar zero-overlap refetch (P0-H)
    tdb = tmp_path / "mwh_rebase.db"
    us_db.init_db(tdb)
    old_rows = [("MWH", (date(2025, 1, 1) + timedelta(days=i)).isoformat(), 20.0, 21.0, 19.0, 20.0, 500_000) for i in range(216)]
    us_db.upsert_ohlcv_batch(old_rows, db_path=tdb)
    new_25 = [("MWH", (date(2026, 11, 20) + timedelta(days=i)).isoformat(), 10.0, 10.5, 9.5, 10.0, 500_000) for i in range(25)]
    with patch.object(us_collector, "fetch_naver_us_ohlcv", return_value=new_25), \
         patch.object(us_collector, "fetch_yahoo_us_ohlcv", return_value=[]):
        st = us_collector.collect_ohlcv_incremental([{"code": "MWH", "reuters_code": "MWH"}], workers=1, db_path=tdb)
    assert st["succeeded"] == 0 and "MWH" in st["rebase_failed"]
    with us_db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM daily_ohlcv WHERE code='MWH'").fetchone()[0] == 216

    # 3. Featured details empty chart tampering MUST be blocked by _promote_us_release (P0-G)
    tdb2 = tmp_path / "feat_tamper.db"
    us_db.init_db(tdb2)
    tdates = []
    cur_d = date(2026, 12, 18)
    while len(tdates) < 35:
        if cur_d.weekday() < 5:
            tdates.append(cur_d.isoformat())
        cur_d -= timedelta(days=1)
    tdates.reverse()
    us_db.upsert_symbols([{
        "code": "SCCO", "reuters_code": "SCCO", "name": "서던 코퍼", "name_en": "Southern Copper",
        "market": "NYSE", "sector": "에너지·원자재", "close": 142.08, "change_pct": 1.0,
        "market_cap": 1e11, "volume": 10_000_000, "trading_value": 1.4e9, "is_etf": False,
        "updated_at": "2026-12-18T16:00:00",
    }], db_path=tdb2)
    cl_seq = [180.0 - i * 3.0 for i in range(15)] + [135.0 - i * 1.5 for i in range(5)] + [129.0 + i * 0.9 for i in range(14)] + [142.08]
    us_db.upsert_ohlcv_batch([("SCCO", d, c - 0.5, c + 1.0, c - 1.0, c, 20_000_000 if i >= 30 else 10_000_000) for i, (d, c) in enumerate(zip(tdates, cl_seq))], db_path=tdb2)
    us_db.upsert_financial("SCCO", {
        "per": 22.0, "pbr": 4.0, "roe": 30.0, "roa": 15.0, "debt_ratio": 80.0,
        "revenue_yoy": 15.0, "op_income": 5000.0, "op_income_prev": 4000.0, "net_income": 3500.0,
        "fin_period": "2025.12", "fin_basis": "확정",
    }, db_path=tdb2)
    st_f = tmp_path / "releases" / "run_1_20261221_100000"
    sn_f = us_analyzer.run_full_analysis(macro_data={"indices": [], "breadth": {}, "fear_greed": {}}, db_path=tdb2, write_outputs=True, output_dir=st_f, commit_rankings=False, run_id=1)
    us_db.atomic_write_json(st_f / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    # Mutate featured_details.json chart to [] while leaving shard intact
    fp = st_f / "featured_details.json"
    fobj = json.loads(fp.read_text(encoding="utf-8"))
    fobj["SCCO"]["chart"] = []
    us_db.atomic_write_json(fp, fobj)
    try:
        us_run_daily._promote_us_release(st_f, tmp_path / "latest", 1, "2026-12-18", sn_f, db_path=tdb2, allow_small_universe=True)
        assert False, "Expected mutated featured_details chart to be rejected"
    except RuntimeError as exc:
        assert "대표 상세" in str(exc)


def test_us_r3_python_macro_and_breadth_exact_trade_date(tmp_path):
    """P1-E (breadth excludes prior-day stale quote) + P1-G/H (Python macro matches Edge on trailing null & unknown marketState)."""
    from unittest.mock import patch
    from us_desk import collector as us_collector  # noqa: E402

    # 1. Breadth strictly excludes 1-day stale quote (2026-12-17 when latest is 2026-12-18)
    tdb = tmp_path / "breadth_exact.db"
    us_db.init_db(tdb)
    us_db.upsert_symbols([
        {"code": "AAPL", "market": "NASDAQ", "close": 330.0, "change_pct": 1.2, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-21"},
        {"code": "LNW", "market": "NASDAQ", "close": 90.0, "change_pct": -1.5, "is_etf": False, "updated_at": "2026-12-17T16:00:00", "last_seen_date": "2026-12-21"},
    ], db_path=tdb)
    br = us_collector.compute_us_breadth_from_db(db_path=tdb)
    assert br["IXIC"]["total"] == 1 and br["IXIC"]["rise"] == 1 and br["IXIC"]["fall"] == 0

    # 2. Python _fetch_yahoo_macro_item matches Edge API on [95, 100, None] + live 105 -> +5.00% & empty session on unknown marketState
    fake_y = {
        "chart": {"result": [{
            "meta": {"regularMarketPrice": 105.0, "chartPreviousClose": 90.0, "marketState": "UNKNOWN_STATE", "gmtoffset": -18000},
            "timestamp": [1734359400, 1734445800, 1734532200],
            "indicators": {"quote": [{"open": [94, 99, None], "high": [96, 101, None], "low": [93, 98, None], "close": [95.0, 100.0, None]}]},
        }]}
    }
    class _R:
        status_code = 200
        def json(self): return fake_y
    class _S:
        def get(self, url, timeout=10): return _R()
    with patch.object(us_collector, "_session", return_value=_S()):
        item = us_collector._fetch_yahoo_macro_item("SPX", "^GSPC", "S&P 500", "pt")
    assert item is not None
    assert item["change_pct"] == 5.0
    assert item["session"] == ""

    # 2b. Interior null gap ([10125.62, None, 9831.26]) fetches range=1d for authoritative chartPreviousClose (9662.64 -> +1.75%)
    fake_gap = {
        "chart": {"result": [{
            "meta": {"regularMarketPrice": 9831.265, "chartPreviousClose": 9369.93, "marketState": "CLOSED", "gmtoffset": -18000},
            "timestamp": [1734705000, 1734791400, 1734877800],
            "indicators": {"quote": [{"open": [10100.0, None, 9750.0], "high": [10150.0, None, 9850.0], "low": [10050.0, None, 9700.0], "close": [10125.62, None, 9831.26]}]},
        }]}
    }
    fake_1d = {
        "chart": {"result": [{
            "meta": {"regularMarketPrice": 9831.265, "chartPreviousClose": 9662.635, "marketState": "CLOSED", "gmtoffset": -18000},
        }]}
    }
    class _RGap:
        def __init__(self, d): self._d = d; self.status_code = 200
        def json(self): return self._d
    class _SGap:
        def get(self, url, timeout=10):
            return _RGap(fake_1d if "range=1d" in url else fake_gap)
    with patch.object(us_collector, "_session", return_value=_SGap()):
        item_gap = us_collector._fetch_yahoo_macro_item("SOX", "^SOX", "반도체 SOX", "pt")
    assert item_gap is not None
    assert item_gap["close"] == 9831.27
    assert item_gap["change_pct"] == 1.75


def test_us_r4_uncommitted_prewrite_and_fast_exchange_guard(tmp_path):
    """P0-D (uncommitted before snapshot + missing release.json -> None/409) + P0-E (failed universe does not poison DB & Fast/promote enforces exchange coverage)."""
    from unittest.mock import patch
    from us_desk import collector as us_collector  # noqa: E402
    from us_desk import run_daily as us_run_daily  # noqa: E402
    from webapp import us_content as UC  # noqa: E402

    # 1. P0-D: Directory with snapshot.json ONLY (no release.json, even without .uncommitted) MUST return None!
    rel_root = tmp_path / "releases"
    half_dir = rel_root / "run_77_20261221_110000"
    half_dir.mkdir(parents=True)
    us_db.atomic_write_json(half_dir / "snapshot.json", {"meta": {"release_tag": "run77_20261221110000"}})
    with patch.object(UC, "RELEASES_DIR", rel_root), patch.object(UC, "DATA_DIR", tmp_path), patch.object(UC, "LATEST_DIR", tmp_path / "latest"):
        assert UC.resolve_release_dir_for_tag("run77_20261221110000") is None

    # 2. P0-E: Failed collect_universe (AMEX/ETF missing) MUST NOT persist to DB, and Fast mode MUST reject incomplete last_seen_date!
    tdb = tmp_path / "cov_guard.db"
    us_db.init_db(tdb)
    # Seed valid prior day universe
    old_syms = (
        [{"code": f"N{i}", "market": "NASDAQ", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-20"} for i in range(120)]
        + [{"code": f"Y{i}", "market": "NYSE", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-20"} for i in range(120)]
        + [{"code": f"A{i}", "market": "AMEX", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-20"} for i in range(25)]
        + [{"code": f"E{i}", "market": "ETF", "close": 50.0, "change_pct": 1.0, "is_etf": True, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-20"} for i in range(25)]
    )
    us_db.upsert_symbols(old_syms, db_path=tdb)
    # Simulate collect_universe returning 600 NASDAQ+NYSE only (0 AMEX, 0 ETF)
    partial_u = (
        [{"code": f"PN{i}", "market": "NASDAQ", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(300)]
        + [{"code": f"PY{i}", "market": "NYSE", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(300)]
    )
    with (
        patch.object(us_run_daily, "DATA_DIR", tmp_path),
        patch.object(us_run_daily, "RELEASES_DIR", rel_root),
        patch.object(us_run_daily, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_run_daily, "LOCK_PATH", tmp_path / ".pipeline.lock"),
        patch.object(us_collector, "collect_universe", return_value=partial_u),
    ):
        try:
            us_run_daily.run_pipeline(fast=False, db_path=tdb, allow_small_universe=False)
            assert False, "Expected coverage guard failure"
        except RuntimeError as exc:
            assert "커버리지 부족" in str(exc)
    # Confirm symbols.last_seen_date was NOT poisoned to 2026-12-21!
    with us_db.get_conn(tdb) as conn:
        assert conn.execute("SELECT MAX(last_seen_date) FROM symbols").fetchone()[0] == "2026-12-20"
    # Even if DB is manually poisoned with AMEX/ETF missing, Fast mode MUST also reject!
    us_db.upsert_symbols(partial_u, db_path=tdb)
    with (
        patch.object(us_run_daily, "DATA_DIR", tmp_path),
        patch.object(us_run_daily, "RELEASES_DIR", rel_root),
        patch.object(us_run_daily, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_run_daily, "LOCK_PATH", tmp_path / ".pipeline.lock"),
    ):
        try:
            us_run_daily.run_pipeline(fast=True, db_path=tdb, allow_small_universe=False)
            assert False, "Expected Fast mode exchange coverage guard failure"
        except RuntimeError as exc:
            assert "Fast 모드 유니버스" in str(exc)


def test_us_r4_overlap_1_2_split_rebase_and_breadth_outlier_and_macro_parity(tmp_path):
    """P0-H (1~2 bar split overlap triggers full rebase) + P1-E (single Sunday/inactive outlier does not wipe breadth) + P1-G (missing regularMarketPrice matches Edge +5.26%)."""
    from unittest.mock import patch
    from us_desk import collector as us_collector  # noqa: E402

    # 1. P0-H: 40-bar DB + 2-bar split-adjusted overlap -> MUST trigger rebase, NOT mix 262.15 -> 134.455 (-48.7%)!
    tdb = tmp_path / "split_2bar.db"
    us_db.init_db(tdb)
    us_db.upsert_symbols([{"code": "ZS", "reuters_code": "ZS.O", "market": "NASDAQ", "close": 265.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-21"}], db_path=tdb)
    old_dates = [f"2026-10-{i:02d}" for i in range(1, 31)] + [f"2026-11-{i:02d}" for i in range(1, 11)]
    us_db.upsert_ohlcv_batch([("ZS", d, 260.0, 266.0, 258.0, 262.15, 1_000_000) for d in old_dates], db_path=tdb)
    # 2 overlapping bars split 2:1 (134.455, 142.225) + 1 new bar
    split_2bar = [
        ("ZS", "2026-11-09", 130.0, 136.0, 129.0, 134.455, 2_000_000),
        ("ZS", "2026-11-10", 135.0, 143.0, 134.0, 142.225, 2_000_000),
        ("ZS", "2026-11-11", 142.0, 145.0, 140.0, 144.000, 2_000_000),
    ]
    full_split = [("ZS", d, 130.0, 133.0, 129.0, 131.075, 2_000_000) for d in old_dates[:-2]] + split_2bar
    calls = []
    def _fake_fetch(code, rc, days_back=1900):
        calls.append(days_back)
        return full_split if days_back >= 1000 else split_2bar
    with patch.object(us_collector, "fetch_naver_us_ohlcv", side_effect=_fake_fetch):
        st = us_collector.collect_ohlcv_incremental([{"code": "ZS", "reuters_code": "ZS.O"}], workers=1, db_path=tdb)
    assert st["succeeded"] == 1
    assert any(d >= 1000 for d in calls), "Expected 2-bar split overlap to trigger full 5Y rebase!"
    with us_db.get_conn(tdb) as conn:
        closes_db = [float(r[0]) for r in conn.execute("SELECT close FROM daily_ohlcv WHERE code='ZS' ORDER BY trade_date").fetchall()]
    assert max(closes_db) < 150.0, f"Mixed pre-split close survived: {max(closes_db)}"

    # 2. P1-E: 100 normal Friday stocks + 1 Sunday AAPL outlier + 1 inactive Monday stock -> breadth preserves Friday 100 stocks!
    bdb = tmp_path / "breadth_outlier.db"
    us_db.init_db(bdb)
    bs = (
        [{"code": f"Q{i}", "market": "NASDAQ", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-21"} for i in range(50)]
        + [{"code": f"N{i}", "market": "NYSE", "close": 50.0, "change_pct": -1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-21"} for i in range(50)]
        + [{"code": "AAPL", "market": "NASDAQ", "close": 250.0, "change_pct": 0.5, "is_etf": False, "updated_at": "2026-12-20T12:00:00", "last_seen_date": "2026-12-21"}]
        + [{"code": "OLDX", "market": "NYSE", "close": 10.0, "change_pct": 2.0, "is_etf": False, "updated_at": "2026-12-21T12:00:00", "last_seen_date": "2026-12-19"}]
        + [{"code": "NOTS", "market": "NASDAQ", "close": 20.0, "change_pct": 1.0, "is_etf": False, "updated_at": "", "last_seen_date": "2026-12-21"}]
    )
    us_db.upsert_symbols(bs, db_path=bdb)
    with us_db.get_conn(bdb) as conn:
        assert conn.execute("SELECT updated_at FROM symbols WHERE code='NOTS'").fetchone()[0] == ""
    br = us_collector.compute_us_breadth_from_db(db_path=bdb)
    assert br["IXIC"]["total"] == 50 and br["SPX"]["total"] == 50

    # 3. P1-G: [95, 100, None] with NO regularMarketPrice -> Python MUST match Edge +5.26% (NOT 0.00%)!
    fake_y = {
        "chart": {"result": [{
            "meta": {"chartPreviousClose": 90.0, "marketState": "CLOSED", "gmtoffset": -18000},
            "timestamp": [1734359400, 1734445800, 1734532200],
            "indicators": {"quote": [{"open": [94, 99, None], "high": [96, 101, None], "low": [93, 98, None], "close": [95.0, 100.0, None]}]},
        }]}
    }
    class _R:
        status_code = 200
        def json(self): return fake_y
    class _S:
        def get(self, url, timeout=10): return _R()
    with patch.object(us_collector, "_session", return_value=_S()):
        item = us_collector._fetch_yahoo_macro_item("SPX", "^GSPC", "S&P 500", "pt")
    assert item is not None
    assert item["close"] == 100.0
    assert item["change_pct"] == 5.26
    assert item["session"] == "마감"


def test_us_r4_generation_isolation_threads_briefing_html_and_ps1(tmp_path):
    """P0-G (dated briefing ?r= honors older release + thread-safe ContextVar + 409 on live-macro/chart/news) + P1-H (mm-sess always emitted) + P0-F (PS1 splat & cooldown)."""
    import threading
    from unittest.mock import patch
    from webapp import app as webapp_mod  # noqa: E402
    UC = webapp_mod.UC

    # 1. P0-G: Older valid tag ?r=run2_... returns run2's 09:31 briefing even when shared comic archive has newer 09:41 briefing!
    rel_root = tmp_path / "releases"
    r2 = rel_root / "run_2_20261221_093100"
    r2.mkdir(parents=True)
    us_db.atomic_write_json(r2 / "snapshot.json", {"meta": {"release_tag": "run2_20261221093100", "as_of_date": "2026-12-18"}, "macro": {"indices": [], "breadth": {}, "fear_greed": {}}, "sectors": [], "tabs": {}})
    us_db.atomic_write_json(r2 / "release.json", {"run_id": 2, "release_dir": r2.name, "as_of_date": "2026-12-18", "analyzed_count": 1})
    us_db.atomic_write_json(r2 / "briefing.json", {"date": "2026-12-21", "generated_at": "2026-12-21 09:31 KST", "market_line": "OLD_0931", "hot_topics": [], "news": [], "youtube": []})
    cdir = tmp_path / "comics" / "2026-12-21"
    cdir.mkdir(parents=True)
    us_db.atomic_write_json(cdir / "briefing_2026-12-21.json", {"date": "2026-12-21", "generated_at": "2026-12-21 09:41 KST", "market_line": "NEW_0941", "hot_topics": [], "news": [], "youtube": []})

    with patch.object(UC, "RELEASES_DIR", rel_root), patch.object(UC, "COMICS_DIR", tmp_path / "comics"), patch.object(UC, "DATA_DIR", tmp_path), patch.object(UC, "LATEST_DIR", tmp_path / "latest"):
        client = webapp_mod.app.test_client()
        resp = client.get("/api/us/briefing/2026-12-21.json?r=run2_20261221093100")
        assert resp.status_code == 200
        assert resp.get_json()["market_line"] == "OLD_0931"
        # Invalid ?r= returns 409 on live-macro, chart, and news
        assert client.get("/api/us/live-macro?r=run999_20261221000000").status_code == 409
        assert client.get("/api/us/stock/AAPL/chart?r=run999_20261221000000").status_code == 409
        assert client.get("/api/us/stock/AAPL/news?r=run999_20261221000000").status_code == 409

    # 2. P0-G: pin_release_dir uses ContextVar (strictly isolated across concurrent threads)
    seen_in_threads = {}
    barrier = threading.Barrier(2)
    def _worker(name, p):
        with UC.pin_release_dir(p):
            barrier.wait(timeout=3)
            seen_in_threads[name] = UC.active_release_dir()
    t1 = threading.Thread(target=_worker, args=("a", tmp_path / "rel_a"))
    t2 = threading.Thread(target=_worker, args=("b", tmp_path / "rel_b"))
    t1.start(); t2.start(); t1.join(); t2.join()
    assert seen_in_threads["a"] == tmp_path / "rel_a"
    assert seen_in_threads["b"] == tmp_path / "rel_b"

    # 3. P1-H: Home page mini-cards ALWAYS emit data-live-sess (hidden when empty) so live JS can restore CLOSED/REGULAR
    client = webapp_mod.app.test_client()
    r_home = client.get("/us/")
    assert r_home.status_code == 200
    html = r_home.get_data(as_text=True)
    assert html.count('class="macro-mini-card"') >= 6
    assert html.count('class="mm-sess" data-live-sess') == html.count('class="macro-mini-card"')

    # 4. P0-F: Verify auto_sync_and_publish_ready.ps1 parses cleanly in PowerShell 5.1, has no @usFastArg splat,
    #    and blocks deploy during 5-min/10-min cooldown (even when KR -Fast promotes briefing!) + retries failed publish!
    import subprocess
    ps1_path = ROOT / "scripts" / "auto_sync_and_publish_ready.ps1"
    ps1_src = ps1_path.read_text(encoding="utf-8")
    code_lines = "\n".join(ln for ln in ps1_src.splitlines() if not ln.lstrip().startswith("#"))
    assert "@usFastArg" not in code_lines
    assert '"run_us_daily.ps1") -Fast' in code_lines
    assert "$krStalePending" in code_lines
    assert "$krMacroRefreshed" in code_lines
    assert "stale_macro_last_failed = $false" in code_lines
    assert "publish_pending = $false" in code_lines
    assert "$needUsRunPublish" in code_lines
    # Execute REAL contiguous guard block from scripts/auto_sync_and_publish_ready.ps1 in PowerShell 5.1
    # (testing BOTH blocked cases AND a positive control case where $shouldPublishNow MUST be $true!)
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$src = Get-Content -Path '{ps1_path}' -Raw -Encoding UTF8
$tokens = $null; $errs = $null
[System.Management.Automation.Language.Parser]::ParseInput($src, [ref]$tokens, [ref]$errs) | Out-Null
if ($errs -and $errs.Count -gt 0) {{ throw ("PS1 parse error: " + ($errs -join '; ')) }}
$lines = $src -split "`r?`n"
$needLines = @($lines | Where-Object {{ $_ -match '^\\s*\\$(needUsRunPublish|needRetryPublish|needStaleMacroRefresh)\\s*=' }})
$startIdx = -1; $endIdx = -1
for ($i = 0; $i -lt $lines.Count; $i++) {{
  if ($lines[$i] -match '^  \\$usBlocked\\s*=') {{ $startIdx = $i }}
  if ($startIdx -ge 0 -and $lines[$i] -match '^  if \\(\\$shouldPublishNow\\)') {{ $endIdx = $i - 1; break }}
}}
if ($startIdx -lt 0 -or $endIdx -le $startIdx) {{ throw "Failed to locate publish guard block" }}
$blockSrc = (($needLines -join "`n") + "`n" + (($lines[$startIdx..$endIdx]) -join "`n"))
$evalBlock = [scriptblock]::Create($blockSrc)
function Write-AutoLog($lvl, $msg) {{}}
function Test-StaleOpeningSnapshot {{ return $script:mockStillStale }}

# Case A (Blocked): 5min & 10min cooldown after failure, even if KR -Fast promoted briefing ($refreshSucceeded=$true, $krMacroRefreshed=$false)
$script:mockStillStale = $true
foreach ($mins in @(5, 10)) {{
  $Force = $false; $isStaleOpening = $true; $attemptsToday = 1; $successesToday = 0; $minsSinceStale = $mins
  $staleLastFailedToday = $true; $needPromoteBriefing = $true; $needCloseRefresh = $false
  $needUsDailyRefresh = $false; $needUsPromoteBriefing = $false; $usRefreshSucceeded = $false
  $usLockedWait = $false; $readyValid = $false; $needClosePublish = $false; $needUnpushedPush = $false
  $needUsContentPublish = $true; $fp = ""; $usActiveRunId = 14
  $st = [pscustomobject]@{{ published_fingerprint = ""; us_published_run_id = 0; publish_pending = $true }}
  $refreshSucceeded = $true; $krMacroRefreshed = $false
  . $evalBlock
  if (-not $krBlocked) {{ throw "Case A: expected krBlocked=True at $mins min" }}
  if ($shouldPublishNow) {{ throw "Case A: expected shouldPublishNow=False at $mins min" }}
}}

# Case B (Blocked): 1 prior FAILURE (attemptsToday=1, successesToday=0) followed by 1 SUCCESS ($krMacroRefreshed=$true, still stale) MUST STILL BLOCK!
$script:mockStillStale = $true
$Force = $false; $isStaleOpening = $true; $attemptsToday = 1; $successesToday = 0; $minsSinceStale = 15
$staleLastFailedToday = $false; $needPromoteBriefing = $false; $needCloseRefresh = $false
$needUsDailyRefresh = $false; $needUsPromoteBriefing = $false; $usRefreshSucceeded = $false
$usLockedWait = $false; $readyValid = $false; $needClosePublish = $false; $needUnpushedPush = $false
$needUsContentPublish = $true; $fp = ""; $usActiveRunId = 14
$st = [pscustomobject]@{{ published_fingerprint = ""; us_published_run_id = 14; publish_pending = $false }}
$refreshSucceeded = $true; $krMacroRefreshed = $true
. $evalBlock
if (-not $krBlocked) {{ throw "Case B: expected krBlocked=True after 1 fail + 1 success still stale" }}
if ($shouldPublishNow) {{ throw "Case B: expected shouldPublishNow=False after 1 fail + 1 success still stale" }}

# Case B2 (Date rollover): Yesterday had stale_macro_successes=1 or 2 -> today's first FAILURE resets stale_macro_successes to 0!
foreach ($prevSucc in @(1, 2)) {{
  $todayStr = "2026-12-22"
  $stRoll = [pscustomobject]@{{ stale_macro_date = "2026-12-21"; stale_macro_attempts = $prevSucc; stale_macro_successes = $prevSucc; stale_macro_last_epoch = 0; stale_macro_last_failed = $false }}
  $attemptsToday = if ($stRoll.stale_macro_date -eq $todayStr) {{ [int]$stRoll.stale_macro_attempts }} else {{ 0 }}
  $successesToday = if ($stRoll.stale_macro_date -eq $todayStr) {{ [int]$stRoll.stale_macro_successes }} else {{ 0 }}
  # Extract exact failure-branch update from scripts/auto_sync_and_publish_ready.ps1!
  if ($src -notmatch '\\$st\\.stale_macro_successes\\s*=\\s*\\$successesToday') {{ throw "Missing rollover reset of stale_macro_successes in failure branch" }}
  $stRoll.stale_macro_date = $todayStr; $stRoll.stale_macro_attempts = $attemptsToday + 1; $stRoll.stale_macro_successes = $successesToday; $stRoll.stale_macro_last_failed = $true
  if ($stRoll.stale_macro_successes -ne 0) {{ throw "Expected rollover stale_macro_successes=0 after prev=$prevSucc" }}
  # Next cycle (09:30): today's 1st success (still stale) -> $successesToday is 0, $effStaleSuccesses is 1 < 2 -> MUST BLOCK!
  $script:mockStillStale = $true; $Force = $false; $isStaleOpening = $true; $minsSinceStale = 15
  $attemptsToday = [int]$stRoll.stale_macro_attempts; $successesToday = [int]$stRoll.stale_macro_successes
  $staleLastFailedToday = $false; $needPromoteBriefing = $false; $needCloseRefresh = $false
  $needUsDailyRefresh = $false; $needUsPromoteBriefing = $false; $usRefreshSucceeded = $false
  $usLockedWait = $false; $readyValid = $false; $needClosePublish = $false; $needUnpushedPush = $false
  $needUsContentPublish = $true; $fp = ""; $usActiveRunId = 15
  $st = [pscustomobject]@{{ published_fingerprint = ""; us_published_run_id = 15; publish_pending = $false }}
  $refreshSucceeded = $true; $krMacroRefreshed = $true
  . $evalBlock
  if (-not $needStaleMacroRefresh) {{ throw "Case B2 (prev=$prevSucc): expected retry to be allowed" }}
  if (-not $krBlocked -or $shouldPublishNow) {{ throw "Case B2 (prev=$prevSucc): expected deploy blocked after rollover fail+success" }}
}}

# Case C (Positive control — MUST allow deploy!): Healthy snapshot + failed prior publish OR unpublished US run 14
$script:mockStillStale = $false
$Force = $false; $isStaleOpening = $false; $attemptsToday = 0; $successesToday = 0; $minsSinceStale = 999
$staleLastFailedToday = $false; $needPromoteBriefing = $false; $needCloseRefresh = $false
$needUsDailyRefresh = $false; $needUsPromoteBriefing = $false; $usRefreshSucceeded = $false
$usLockedWait = $false; $readyValid = $false; $needClosePublish = $false; $needUnpushedPush = $false
$needUsContentPublish = $false; $fp = ""; $usActiveRunId = 13
$st = [pscustomobject]@{{ published_fingerprint = ""; us_published_run_id = 0; publish_pending = $true }}
$refreshSucceeded = $false; $krMacroRefreshed = $false
. $evalBlock
if ($krBlocked) {{ throw "Case C: expected krBlocked=False on healthy snapshot" }}
if (-not $needUsRunPublish) {{ throw "Case C: expected needUsRunPublish=True" }}
if (-not $needRetryPublish) {{ throw "Case C: expected needRetryPublish=True" }}
if (-not $shouldPublishNow) {{ throw "Case C: expected shouldPublishNow=True on healthy retry" }}
Write-Output 'PS1_REAL_OK'
"""
    pr = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=20)
    assert pr.returncode == 0 and "PS1_REAL_OK" in pr.stdout, f"PS1 check failed: {pr.stdout} {pr.stderr}"


def test_us_r5_deep_boundaries_and_real_execution(tmp_path):
    """P1-N: Directly execute real production branches for P0-D/E/G/H and P1-E/G/H (no bypassed branches!)."""
    import subprocess
    from unittest.mock import patch
    from us_desk import analyzer as us_analyzer  # noqa: E402
    from us_desk import collector as us_collector  # noqa: E402
    from us_desk import run_daily as us_run_daily  # noqa: E402
    from webapp import app as webapp_mod  # noqa: E402
    UC = webapp_mod.UC

    # 1. P0-D: Verify .uncommitted ALREADY exists BEFORE analyzer writes snapshot.json!
    marker_seen_during_analysis = {"exists": False}
    tdb_d = tmp_path / "premarker.db"
    us_db.init_db(tdb_d)
    rel_root = tmp_path / "releases"
    def _spy_analyze(*args, **kwargs):
        out_dir = kwargs.get("output_dir")
        assert out_dir is not None
        marker_seen_during_analysis["exists"] = (out_dir / ".uncommitted").is_file() and not (out_dir / "snapshot.json").exists()
        raise RuntimeError("stop_after_check")
    with (
        patch.object(us_run_daily, "DATA_DIR", tmp_path),
        patch.object(us_run_daily, "RELEASES_DIR", rel_root),
        patch.object(us_run_daily, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_run_daily, "LOCK_PATH", tmp_path / ".pipeline.lock"),
        patch.object(us_collector, "fetch_us_macro_and_sentiment", return_value={"indices": [], "breadth": {}, "fear_greed": {}}),
        patch.object(us_analyzer, "run_full_analysis", side_effect=_spy_analyze),
    ):
        try:
            us_run_daily.run_pipeline(fast=True, db_path=tdb_d, allow_small_universe=True)
        except RuntimeError as exc:
            assert "stop_after_check" in str(exc)
    assert marker_seen_during_analysis["exists"], "Expected .uncommitted BEFORE snapshot.json write!"

    # 2. P0-E: Failed OHLCV coverage (AMEX=0) MUST NOT write new last_seen_date to symbols,
    #    AND _promote_us_release MUST reject stale-only AMEX via fresh_market_counts!
    tdb_e = tmp_path / "ohlcv_cov.db"
    us_db.init_db(tdb_e)
    old_syms = (
        [{"code": f"N{i}", "market": "NASDAQ", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-19"} for i in range(120)]
        + [{"code": f"Y{i}", "market": "NYSE", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-19"} for i in range(120)]
        + [{"code": f"A{i}", "market": "AMEX", "close": 50.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-19"} for i in range(30)]
        + [{"code": f"E{i}", "market": "ETF", "close": 50.0, "change_pct": 1.0, "is_etf": True, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-19"} for i in range(30)]
    )
    us_db.upsert_symbols(old_syms, db_path=tdb_e)
    new_u = (
        [{"code": f"N{i}", "market": "NASDAQ", "close": 51.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(250)]
        + [{"code": f"Y{i}", "market": "NYSE", "close": 51.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(250)]
        + [{"code": f"A{i}", "market": "AMEX", "close": 51.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(30)]
        + [{"code": f"E{i}", "market": "ETF", "close": 51.0, "change_pct": 1.0, "is_etf": True, "updated_at": "2026-12-21T16:00:00", "last_seen_date": "2026-12-21"} for i in range(30)]
    )
    no_amex_ok = {u["code"] for u in new_u if u["market"] != "AMEX"}
    with (
        patch.object(us_run_daily, "DATA_DIR", tmp_path),
        patch.object(us_run_daily, "RELEASES_DIR", rel_root),
        patch.object(us_run_daily, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_run_daily, "LOCK_PATH", tmp_path / ".pipeline.lock"),
        patch.object(us_collector, "collect_universe", return_value=new_u),
        patch.object(us_collector, "collect_ohlcv_incremental", return_value={"succeeded": len(no_amex_ok), "failed": 30, "rows": 1000, "succeeded_codes": no_amex_ok}),
    ):
        try:
            us_run_daily.run_pipeline(fast=False, db_path=tdb_e, allow_small_universe=False)
            assert False, "Expected OHLCV AMEX coverage guard failure"
        except RuntimeError as exc:
            assert "OHLCV 거래소별" in str(exc)
    with us_db.get_conn(tdb_e) as conn:
        assert conn.execute("SELECT MAX(last_seen_date) FROM symbols").fetchone()[0] == "2026-12-19"

    # Also test _promote_us_release rejecting stale-AMEX (market_counts AMEX=30, fresh_market_counts AMEX=0)!
    st_p = rel_root / "run_99_20261221_120000"
    (st_p / "details").mkdir(parents=True, exist_ok=True)
    for b_i in range(64):
        us_db.atomic_write_json(st_p / "details" / f"{b_i:02d}.json", {})
    sample_det = {"code": "AAPL", "close": 100.0, "chart": [{"d": "2026-12-18", "o": 99.0, "h": 101.0, "l": 98.0, "c": 100.0, "v": 100}]}
    bk = us_analyzer.detail_bucket("AAPL")
    us_db.atomic_write_json(st_p / "details" / f"{bk}.json", {"AAPL": sample_det})
    us_db.atomic_write_json(st_p / "featured_details.json", {"AAPL": sample_det})
    us_db.atomic_write_json(st_p / "stocks_index.json", {"as_of_date": "2026-12-18", "count": 1, "items": [{"code": "AAPL", "close": 100.0}]})
    us_db.atomic_write_json(st_p / "briefing.json", {"date": "2026-12-21", "hot_topics": [], "news": [], "youtube": []})
    bad_snap = {
        "meta": {
            "run_id": 99, "as_of_date": "2026-12-18", "analyzed_count": 560, "release_tag": "run99_20261221120000",
            "market_counts": {"NASDAQ": 250, "NYSE": 250, "AMEX": 30, "ETF": 30},
            "fresh_market_counts": {"NASDAQ": 250, "NYSE": 250, "AMEX": 0, "ETF": 30},
        },
        "macro": {"indices": [], "breadth": {}, "fear_greed": {}}, "sectors": [],
        "tabs": {"top30": [], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
    }
    us_db.atomic_write_json(st_p / "snapshot.json", bad_snap)
    # Use 560 items check? analyzed_count=1 would trip analyzed_cnt<500 first; test with 560 real items?
    # Simpler: set analyzed_count=1 only trips analyzed_cnt<500; verify both total<500 and fresh AMEX=0 with a tiny 560-stock shard check!
    items_560 = []
    shards_560 = {f"{i:02d}": {} for i in range(64)}
    for k in range(560):
        tk = f"T{k:03d}"
        det = {"code": tk, "release_tag": "run99_20261221120000", "close": 10.0, "chart": [{"d": "2026-12-18", "o": 10.0, "h": 10.5, "l": 9.5, "c": 10.0, "v": 100}]}
        items_560.append({"code": tk, "close": 10.0})
        shards_560[us_analyzer.detail_bucket(tk)][tk] = det
    for b_k, pl in shards_560.items():
        us_db.atomic_write_json(st_p / "details" / f"{b_k}.json", pl)
    us_db.atomic_write_json(st_p / "featured_details.json", {"T000": shards_560[us_analyzer.detail_bucket("T000")]["T000"]})
    us_db.atomic_write_json(st_p / "stocks_index.json", {"as_of_date": "2026-12-18", "release_tag": "run99_20261221120000", "count": 560, "items": items_560})
    bad_snap["meta"]["analyzed_count"] = 560
    us_db.atomic_write_json(st_p / "snapshot.json", bad_snap)
    try:
        us_run_daily._promote_us_release(st_p, tmp_path / "latest_p", 99, "2026-12-18", bad_snap, db_path=tdb_e, allow_small_universe=False)
        assert False, "Expected stale-only AMEX fresh_market_counts to be rejected!"
    except RuntimeError as exc:
        assert "스테일 제외 최신 거래소 커버리지 부족" in str(exc)
    # Also verify missing/None fresh_market_counts is strictly rejected AND strict ceil(1991*0.70)=1394 rejects 1393/1991 (69.96%)!
    bad_snap_missing = dict(bad_snap)
    bad_snap_missing["meta"] = {k: v for k, v in bad_snap["meta"].items() if k != "fresh_market_counts"}
    us_db.atomic_write_json(st_p / "snapshot.json", bad_snap_missing)
    try:
        us_run_daily._promote_us_release(st_p, tmp_path / "latest_p", 99, "2026-12-18", bad_snap_missing, db_path=tdb_e, allow_small_universe=False)
        assert False, "Expected missing fresh_market_counts to be rejected!"
    except RuntimeError as exc:
        assert "fresh_market_counts 누락" in str(exc)
    u_1991 = (
        [{"code": f"QN{i}", "market": "NASDAQ", "close": 50.0, "change_pct": 1.0, "is_etf": False} for i in range(900)]
        + [{"code": f"NY{i}", "market": "NYSE", "close": 50.0, "change_pct": 1.0, "is_etf": False} for i in range(900)]
        + [{"code": f"AM{i}", "market": "AMEX", "close": 50.0, "change_pct": 1.0, "is_etf": False} for i in range(120)]
        + [{"code": f"EF{i}", "market": "ETF", "close": 50.0, "change_pct": 1.0, "is_etf": True} for i in range(71)]
    )
    ok_1393 = {u["code"] for u in (u_1991[:600] + u_1991[900:1502] + u_1991[1800:])}
    assert len(u_1991) == 1991 and len(ok_1393) == 1393
    with (
        patch.object(us_run_daily, "DATA_DIR", tmp_path),
        patch.object(us_run_daily, "RELEASES_DIR", rel_root),
        patch.object(us_run_daily, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_run_daily, "LOCK_PATH", tmp_path / ".pipeline.lock"),
        patch.object(us_collector, "collect_universe", return_value=u_1991),
        patch.object(us_collector, "collect_ohlcv_incremental", return_value={"succeeded": 1393, "failed": 598, "rows": 1000, "succeeded_codes": ok_1393}),
    ):
        try:
            us_run_daily.run_pipeline(fast=False, db_path=tdb_e, allow_small_universe=False)
            assert False, "Expected 1393/1991 (69.96%) to be rejected by strict ceil 70% floor!"
        except RuntimeError as exc:
            assert "OHLCV 거래소별" in str(exc)

    # 3. P0-H: (a) Real incremental overlap branch (230 bars -> days_back < 500) detects 2-bar split overlap!
    #          (b) Real WWB 24-bar entry to 25 bars rejects 3-bar truncated split response (preserves 24 bars)!
    from datetime import date, timedelta
    tdb_h = tmp_path / "ohlcv_inc_split.db"
    us_db.init_db(tdb_h)
    base_d = date(2026, 12, 18)
    dates_230 = [(base_d - timedelta(days=230 - i)).isoformat() for i in range(230)]
    us_db.upsert_ohlcv_batch([("ZS", d, 260.0, 266.0, 258.0, 262.15, 1_000_000) for d in dates_230], db_path=tdb_h)
    split_inc = [
        ("ZS", dates_230[-2], 130.0, 136.0, 129.0, 134.455, 2_000_000),
        ("ZS", dates_230[-1], 135.0, 143.0, 134.0, 142.225, 2_000_000),
        ("ZS", "2026-12-21", 142.0, 145.0, 140.0, 144.000, 2_000_000),
    ]
    full_231 = [("ZS", d, 130.0, 133.0, 129.0, 131.075, 2_000_000) for d in dates_230[:-2]] + split_inc
    zs_calls = []
    def _fake_zs(code, rc, days_back=1900):
        zs_calls.append(days_back)
        return full_231 if days_back >= 1000 else split_inc
    with patch.object(us_collector, "fetch_naver_us_ohlcv", side_effect=_fake_zs):
        st_zs = us_collector.collect_ohlcv_incremental([{"code": "ZS", "reuters_code": "ZS.O"}], workers=1, db_path=tdb_h)
    assert st_zs["succeeded"] == 1
    assert len(zs_calls) == 2 and zs_calls[0] < 500 and zs_calls[1] >= 1000, f"Incremental overlap path did NOT execute: {zs_calls}"
    with us_db.get_conn(tdb_h) as conn:
        zs_closes = [float(r[0]) for r in conn.execute("SELECT close FROM daily_ohlcv WHERE code='ZS'").fetchall()]
    assert max(zs_closes) < 150.0

    # (b) WWB 24 existing bars receiving only 3 split-adjusted rows -> MUST reject truncation & preserve 24 original bars!
    dates_24 = dates_230[-24:]
    us_db.upsert_ohlcv_batch([("WWB", d, 29.0, 30.0, 28.0, 29.0, 100_000) for d in dates_24], db_path=tdb_h)
    wwb_trunc = [
        ("WWB", dates_24[-2], 19.0, 20.0, 18.5, 19.33, 150_000),
        ("WWB", dates_24[-1], 19.2, 20.2, 18.8, 19.50, 150_000),
        ("WWB", "2026-12-21", 19.5, 20.5, 19.0, 20.00, 150_000),
    ]
    with (
        patch.object(us_collector, "fetch_naver_us_ohlcv", return_value=wwb_trunc),
        patch.object(us_collector, "fetch_yahoo_us_ohlcv", return_value=[]),
    ):
        st_wwb = us_collector.collect_ohlcv_incremental([{"code": "WWB", "reuters_code": "WWB.O"}], workers=1, db_path=tdb_h)
    assert st_wwb["succeeded"] == 0 and st_wwb["failed"] == 1
    with us_db.get_conn(tdb_h) as conn:
        wwb_rows = conn.execute("SELECT close FROM daily_ohlcv WHERE code='WWB'").fetchall()
    assert len(wwb_rows) == 24 and all(abs(float(r[0]) - 29.0) < 1e-6 for r in wwb_rows)

    # 4. P0-G: Mid-request pointer swap on /us/ home MUST NOT mix run 11 snapshot with run 12 briefing!
    r11 = rel_root / "run_11_20261221_100000"
    r12 = rel_root / "run_12_20261221_100500"
    for rdir, tag, mline in ((r11, "run11_20261221100000", "LINE_R11"), (r12, "run12_20261221100500", "LINE_R12")):
        rdir.mkdir(parents=True, exist_ok=True)
        us_db.atomic_write_json(rdir / "snapshot.json", {
            "meta": {"market_desk": "us", "currency": "USD", "run_id": 11 if rdir == r11 else 12, "release_tag": tag, "as_of_date": "2026-12-18", "generated_at": "2026-12-21 10:00 KST", "analyzed_count": 1, "market_counts": {"NASDAQ": 1}, "confirmed_5_5_count": 0, "fin_and_rebound_count": 0, "surge_warn_count": 0},
            "macro": {"updated_at": "", "indices": [], "breadth": {}, "fear_greed": {}}, "sectors": [], "tabs": {"top30": [], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
        })
        us_db.atomic_write_json(rdir / "release.json", {"run_id": 11 if rdir == r11 else 12, "release_dir": rdir.name, "as_of_date": "2026-12-18", "analyzed_count": 1})
        us_db.atomic_write_json(rdir / "briefing.json", {"date": "2026-12-21", "generated_at": "2026-12-21 10:00 KST", "market_line": mline, "hot_topics": [{"topic": mline, "headline": mline, "summary": mline, "credibility": "높음"}], "news": [], "youtube": []})
    active_state = {"cur": r11}
    orig_load_snap = UC.load_snapshot
    def _swap_during_snap(*args, **kwargs):
        res = orig_load_snap(*args, **kwargs)
        active_state["cur"] = r12  # Simulate pointer swap right after snapshot read!
        return res
    with (
        patch.object(UC, "RELEASES_DIR", rel_root),
        patch.object(UC, "COMICS_DIR", tmp_path / "comics_empty"),
        patch.object(UC, "DATA_DIR", tmp_path),
        patch.object(UC, "LATEST_DIR", tmp_path / "latest"),
        patch.object(us_db, "resolve_active_release_dir", side_effect=lambda *a, **kw: active_state["cur"]),
        patch.object(UC, "load_snapshot", side_effect=_swap_during_snap),
    ):
        resp_h = webapp_mod.app.test_client().get("/us/")
        assert resp_h.status_code == 200
        body_h = resp_h.get_data(as_text=True)
        assert "LINE_R11" in body_h and "LINE_R12" not in body_h

    # 4b. P0-G: During promotion window (current_release.json -> r12 with r12/.uncommitted still present),
    #     resolve_active_release_dir MUST return immutable r11 (NEVER mutable latest/) and ?r=run11 MUST return r11!
    prom_dir = tmp_path / "prom_race"
    prom_rels = prom_dir / "releases"
    pr11 = prom_rels / "run_11_20261221_100000"
    pr12 = prom_rels / "run_12_20261221_100500"
    pr_lat = prom_dir / "latest"
    for d_p, rid_p, tag_p in ((pr11, 11, "run11_20261221100000"), (pr12, 12, "run12_20261221100500"), (pr_lat, 11, "run11_20261221100000")):
        d_p.mkdir(parents=True, exist_ok=True)
        us_db.atomic_write_json(d_p / "snapshot.json", {"meta": {"run_id": rid_p, "release_tag": tag_p, "as_of_date": "2026-12-18"}, "macro": {"indices": [], "breadth": {}, "fear_greed": {}}, "sectors": [], "tabs": {}})
        us_db.atomic_write_json(d_p / "release.json", {"run_id": rid_p, "release_dir": f"run_{rid_p}_20261221_{'100000' if rid_p == 11 else '100500'}", "as_of_date": "2026-12-18", "analyzed_count": 1})
    (pr12 / ".uncommitted").write_text("12\n", encoding="utf-8")
    us_db.atomic_write_json(prom_dir / "current_release.json", {"run_id": 12, "release_dir": pr12.name, "as_of_date": "2026-12-18", "analyzed_count": 1})
    resolved_during_race = us_db.resolve_active_release_dir(prom_dir, pr_lat)
    assert resolved_during_race == pr11, f"Expected immutable pr11 during promotion window, got {resolved_during_race}"
    # Also verify numeric run_id sort (run_13 > run_9) when latest/release.json is absent!
    pr9 = prom_rels / "run_9_20261221_090000"
    pr9.mkdir(parents=True, exist_ok=True)
    us_db.atomic_write_json(pr9 / "release.json", {"run_id": 9, "release_dir": pr9.name, "as_of_date": "2026-12-18", "analyzed_count": 1})
    (pr_lat / "release.json").unlink()
    assert us_db.resolve_active_release_dir(prom_dir, pr_lat) == pr11, "Numeric run_id fallback must pick run_11 over run_9!"
    with patch.object(UC, "RELEASES_DIR", prom_rels), patch.object(UC, "DATA_DIR", prom_dir), patch.object(UC, "LATEST_DIR", pr_lat):
        assert UC.resolve_release_dir_for_tag("run11_20261221100000") == pr11
        assert UC.resolve_release_dir_for_tag("run12_20261221100500") is None

    # 5. P1-E: Strict >= 25.0% breadth floor (449/1798 = 24.97% rejected; AND ALL-dates <25% [338,337,337,337,449] -> empty breadth!)
    bdb_pct = tmp_path / "breadth_25pct.db"
    us_db.init_db(bdb_pct)
    rows_25 = (
        [{"code": f"O{i}", "market": "NASDAQ", "close": 10.0, "change_pct": 1.0, "is_etf": False, "updated_at": "2026-12-18T16:00:00", "last_seen_date": "2026-12-21"} for i in range(1349)]
        + [{"code": f"N{i}", "market": "NASDAQ", "close": 10.0, "change_pct": -1.0, "is_etf": False, "updated_at": "2026-12-20T12:00:00", "last_seen_date": "2026-12-21"} for i in range(449)]
    )
    us_db.upsert_symbols(rows_25, db_path=bdb_pct)
    br_25 = us_collector.compute_us_breadth_from_db(db_path=bdb_pct)
    assert br_25["IXIC"]["total"] == 1349, f"Expected 24.97% (449/1798) date to be rejected, got {br_25}"

    bdb_frag = tmp_path / "breadth_frag.db"
    us_db.init_db(bdb_frag)
    frag_rows = []
    for dt_s, cnt_s in (("2026-12-14", 338), ("2026-12-15", 337), ("2026-12-16", 337), ("2026-12-17", 337), ("2026-12-18", 449)):
        for i in range(cnt_s):
            frag_rows.append({"code": f"{dt_s[-2:]}_{i}", "market": "NASDAQ", "close": 10.0, "change_pct": 1.0, "is_etf": False, "updated_at": f"{dt_s}T16:00:00", "last_seen_date": "2026-12-21"})
    us_db.upsert_symbols(frag_rows, db_path=bdb_frag)
    assert us_collector.compute_us_breadth_from_db(db_path=bdb_frag) == {}

    # 6. P1-G: Precision + ECMA-262 Math.round parity with functions/api/us/live-macro.js ([4.00, 4.125, null] -> 4.13/0.13/3.13)!
    edge_src = (ROOT / "functions" / "api" / "us" / "live-macro.js").read_text(encoding="utf-8")
    assert "Math.round(price * 100) / 100" in edge_src
    assert "Math.round(((price - prev) / prev) * 10000) / 100" in edge_src
    for closes_in, live_px, exp_close, exp_chg, exp_pct in (
        ([4.00, 4.125, None], None, 4.13, 0.13, 3.13),
        ([4000.0, 4009.0, None], None, 4009.0, 9.0, 0.23),
        ([800.0, 829.0, None], None, 829.0, 29.0, 3.63),
        ([1749.82, 1749.907491, None], None, 1749.91, 0.09, 0.0),
        ([3187.14, 3187.299357, None], None, 3187.3, 0.16, 0.0),
        ([4.974, 4.971, None], None, 4.97, 0.0, -0.06),
        ([4.96, 4.974, None], 4.973, 4.97, 0.0, -0.02),
    ):
        meta_y = {"chartPreviousClose": 4.9, "marketState": "CLOSED", "gmtoffset": -18000}
        if live_px is not None:
            meta_y["regularMarketPrice"] = live_px
        fy = {"chart": {"result": [{"meta": meta_y, "timestamp": [1734359400, 1734445800, 1734532200], "indicators": {"quote": [{"open": closes_in, "high": closes_in, "low": closes_in, "close": closes_in}]}}]}}
        class _R2:
            status_code = 200
            def json(self, _d=fy): return _d
        class _S2:
            def get(self, url, timeout=10, _r=_R2()): return _r
        with patch.object(us_collector, "_session", return_value=_S2()):
            it = us_collector._fetch_yahoo_macro_item("US10Y", "^TNX", "미 10년 국채", "%")
        assert it is not None
        assert it["close"] == exp_close and it["change"] == exp_chg and it["change_pct"] == exp_pct, f"Expected ({exp_close},{exp_chg},{exp_pct}), got {it}"

    # 7. P1-H: Verify DOM contract (every mini-card emits span.mm-sess[data-live-sess], hidden when empty) + JS restore block!
    import shutil
    app_js = (ROOT / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    app_css = (ROOT / "webapp" / "static" / "css" / "app.css").read_text(encoding="utf-8")
    assert "msEl.hidden = !String(idx.session).trim();" in app_js
    assert "sEl.hidden = !String(idx.session).trim();" in app_js
    assert "moEl.hidden = !String(idx.observed_at).trim();" in app_js
    assert ".mm-sess[hidden]" in app_css
    assert "base.indexOf(\"r=\") < 0" in app_js
    # Render /us/ with a synthetic mini-card having session="" and verify <span class="mm-sess" data-live-sess hidden> is emitted!
    r_empty_sess = rel_root / "run_15_20261221_120000"
    r_empty_sess.mkdir(parents=True, exist_ok=True)
    us_db.atomic_write_json(r_empty_sess / "snapshot.json", {
        "meta": {"market_desk": "us", "currency": "USD", "run_id": 15, "release_tag": "run15_20261221120000", "as_of_date": "2026-12-18", "generated_at": "2026-12-21 12:00 KST", "analyzed_count": 1, "market_counts": {"NASDAQ": 1}, "confirmed_5_5_count": 0, "fin_and_rebound_count": 0, "surge_warn_count": 0},
        "macro": {"updated_at": "", "indices": [{"id": "VIX", "name": "VIX 변동성", "unit": "pt", "close": 17.39, "change_pct": -14.67, "session": "", "observed_at": ""}], "breadth": {}, "fear_greed": {}},
        "sectors": [], "tabs": {"top30": [], "weekly_surge": [], "weekly_changes": [], "top100": [], "watch_candidates": [], "etf_rebound": []},
    })
    us_db.atomic_write_json(r_empty_sess / "briefing.json", {"date": "2026-12-21", "generated_at": "2026-12-21 12:00 KST", "market_line": "", "hot_topics": [], "news": [], "youtube": []})
    with UC.pin_release_dir(r_empty_sess):
        h_empty = webapp_mod.app.test_client().get("/us/").get_data(as_text=True)
    assert '<span class="mm-sess" data-live-sess hidden></span>' in h_empty
    assert '<div class="mm-obs mono" data-live-obs hidden></div>' in h_empty
    node_bin = shutil.which("node")
    if node_bin:
        # Execute REAL applyLiveMacroDom snippet extracted from webapp/static/js/app.js (not a hand-written mock!)
        start_m = app_js.index("var mini = document.querySelector('[data-live-mini=\"'")
        end_m = app_js.index("var sumEl = document.querySelector", start_m)
        real_mini_js = app_js[start_m:end_m]
        node_code = (
            "const msEl = { textContent: '', hidden: true }; const moEl = { textContent: '', hidden: true };"
            "const mcEl = { textContent: '' }; const mchEl = { textContent: '' };"
            "const miniNode = { querySelector: (s) => s.includes('close') ? mcEl : (s.includes('chg') ? mchEl : (s.includes('sess') ? msEl : moEl)) };"
            "global.document = { querySelector: () => miniNode };"
            "function applyDirectionClass() {}"
            "const miniValStr = '17.39', chgStr = '-14.67%';"
            f"function runReal(idx) {{ {real_mini_js} }}"
            "runReal({ id: 'VIX', change_pct: -14.67, session: '마감', observed_at: '12-21 06:00 KST' });"
            "if (msEl.hidden !== false || msEl.textContent !== '마감' || moEl.hidden !== false) process.exit(1);"
            "runReal({ id: 'VIX', change_pct: -14.67, session: '', observed_at: '' });"
            "if (msEl.hidden !== true || msEl.textContent !== '' || moEl.hidden !== true) process.exit(2);"
        )
        nr = subprocess.run([node_bin, "-e", node_code], capture_output=True, text=True, encoding="utf-8", timeout=10)
        assert nr.returncode == 0
