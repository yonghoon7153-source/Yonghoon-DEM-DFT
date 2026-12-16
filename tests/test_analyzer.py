"""test_analyzer.py — 낙폭 계산, 재무 4/4, 반등 5/5, 급등 주의(🔥) 단위 테스트."""
from __future__ import annotations

import numpy as np

from krx_desk.analyzer import analyze_ohlcv_series, score_financials


def _synthetic_rebound_series():
    """60거래일 하락 후 최근 15거래일 저점 높이기 + 거래량 동반 반등 시계열."""
    n = 130
    dates = [f"2026-{(i // 22) + 1:02d}-{(i % 22) + 1:02d}" for i in range(n)]
    # Start high at 50,000 -> drop to 20,000 -> bounce cleanly to 24,500
    closes = np.concatenate([
        np.linspace(50000, 35000, 50),
        np.linspace(35000, 20000, 60),
        np.linspace(20200, 24200, 20),
    ])
    # Slightly higher lows in last 10 days vs prior 20
    opens = closes * 0.995
    highs = closes * 1.015
    lows = closes * 0.985
    volumes = np.concatenate([
        np.full(110, 100_000.0),
        np.full(15, 120_000.0),
        np.full(5, 220_000.0),
    ])
    return dates, opens, highs, lows, closes, volumes


def test_rebound_5_of_5_and_drawdowns():
    dates, o, h, l, c, v = _synthetic_rebound_series()
    res = analyze_ohlcv_series(dates, o, h, l, c, v)
    assert res is not None
    # Monotonic drawdown ordering: 5Y <= 1Y <= 6M <= 3M <= 1M <= 0
    assert res["dd_5y"] <= res["dd_1y"] <= res["dd_6m"] <= res["dd_3m"] <= res["dd_1m"] <= 0.0
    assert res["dd_1y"] < -40.0
    assert res["dd_1m"] >= -2.0
    assert res["rebound_score"] >= 4
    assert len(res["rebound_checks"]) == 5
    assert len(res["chart"]) == 60


def test_surge_warning_flag():
    dates, o, h, l, c, v = _synthetic_rebound_series()
    # Jump +30% in last 5 days
    c[-5:] = c[-6] * np.array([1.05, 1.12, 1.18, 1.24, 1.30])
    h[-5:] = c[-5:] * 1.02
    l[-5:] = c[-5:] * 0.98
    o[-5:] = c[-5:] * 0.99
    res = analyze_ohlcv_series(dates, o, h, l, c, v)
    assert res is not None
    assert res["ret_1w"] >= 25.0
    assert res["is_surge"] is True


def test_financial_scoring_4_of_4():
    fin = {
        "op_income": 1200,
        "op_income_prev": 900,
        "net_income": 950,
        "revenue_yoy": 18.5,
        "roe": 14.2,
        "debt_ratio": 65.0,
        "per": 12.4,
        "pbr": 1.6,
    }
    score, checks = score_financials(fin, is_etf=False)
    assert score == 4
    assert len(checks) == 4
    assert all(c["passed"] is True for c in checks)


def test_financial_scoring_etf_and_missing():
    score_etf, checks_etf = score_financials(None, is_etf=True)
    assert score_etf == 0
    assert checks_etf[0]["key"] == "etf"

    score_none, checks_none = score_financials(None, is_etf=False)
    assert score_none == 0
    assert len(checks_none) == 4
    assert all(c["passed"] is None for c in checks_none)


def test_market_cap_parser_100eok_boundary():
    """P0-1: marketValueRaw < 100억 원 소형주에 절대 1억을 다시 곱하지 않아야 한다."""
    from krx_desk.collector import parse_market_cap_krw

    # Vitzrosys real case: 93억 1,705만원 (must stay ~9.3B, NOT 931 quadrillion!)
    vitz = {"marketValueRaw": "9317055840", "marketValue": "93"}
    assert parse_market_cap_krw(vitz) == 9_317_055_840

    # Just above 100억 boundary
    above = {"marketValueRaw": "10500000000", "marketValue": "105"}
    assert parse_market_cap_krw(above) == 10_500_000_000

    # Fallback when only marketValue (억원) is present
    eok_only = {"marketValue": "124"}
    assert parse_market_cap_krw(eok_only) == 12_400_000_000


def test_volume_ratio_compares_before_rounding():
    """P1-7: 거래량 비율 1.046배는 반올림하면 1.05지만 원값 < 1.05이므로 불합격이어야 한다."""
    dates, o, h, l, c, v = _synthetic_rebound_series()
    # Set 20d avg = 100,000 and last 5d avg = 104,600 (ratio = 1.046 -> rounds to 1.05)
    v[-20:] = 98_466.6667
    v[-5:] = 104_600.0
    res = analyze_ohlcv_series(dates, o, h, l, c, v)
    assert res is not None
    vol_chk = [chk for chk in res["rebound_checks"] if chk["key"] == "vol"][0]
    assert res["vol_ratio"] == 1.05
    assert vol_chk["passed"] is False


def test_op_profit_decline_flagged_explicitly():
    """P1-7: 매출 증가·영업이익 감소 괴리(데브시스터즈 사례)는 체크 상세에 경고 문구가 남아야 한다."""
    fin = {
        "op_income": 64,
        "op_income_prev": 272,
        "net_income": 50,
        "revenue_yoy": 25.15,
        "roe": 10.0,
        "debt_ratio": 40.0,
        "per": 15.0,
        "pbr": 1.8,
    }
    score, checks = score_financials(fin, is_etf=False)
    growth_chk = [c for c in checks if c["key"] == "growth"][0]
    assert score == 4
    assert "영업이익 감소" in growth_chk["detail"]


def test_honest_weekly_rankings_day1_vs_day6(tmp_path):
    """P0-4: 첫 기준일에는 비교 대기(None), 과거 동일 탭 확정 이력이 있을 때만 IN/OUT 계산."""
    from krx_desk import db

    db_file = tmp_path / "test.db"
    db.init_db(db_file)
    # Day 1 -> no prior history
    prev_d, prev_map, back = db.get_previous_rankings("2026-12-03", "top30", db_path=db_file)
    assert prev_d is None and prev_map == {} and back == 0

    # Save only 1 prior day -> still < 5 trading days, must remain honest waiting (None)
    db.save_rankings(
        "2026-12-03",
        "top30",
        [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 200000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}],
        db_path=db_file,
    )
    prev_d2, prev_map2, back2 = db.get_previous_rankings("2026-12-04", "top30", db_path=db_file)
    assert prev_d2 is None and prev_map2 == {} and back2 == 0

    # Save 5 consecutive prior trading days -> Day 6 compares against exact 5 trading days ago
    for d in ("2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02"):
        db.save_rankings(
            d,
            "top30",
            [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 200000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}],
            db_path=db_file,
        )
    prev_d6, prev_map6, back6 = db.get_previous_rankings("2026-12-04", "top30", db_path=db_file)
    assert prev_d6 == "2026-11-27"
    assert back6 == 5
    assert prev_map6["005930"]["name"] == "삼성전자"


def test_weekly_surge_tab_and_sectors(tmp_path):
    """tabs.weekly_surge 는 유동성 통과 법인주 중 1주 +15%↑(미달 시 10%↑)를 수익률순 정렬하고 주도 업종을 집계한다."""
    from krx_desk import db
    from krx_desk.analyzer import run_full_analysis

    db_file = tmp_path / "surge.db"
    db.init_db(db_file)
    dates, o, h, l, c, v = _synthetic_rebound_series()

    def _insert(code: str, name: str, sector: str, mult_last5: float, vol_scale: float = 1.0, is_etf: int = 0):
        c2 = c.copy()
        c2[-5:] = c2[-6] * np.linspace(1.0 + (mult_last5 - 1.0) * 0.25, mult_last5, 5)
        o2 = c2 * 0.995
        h2 = c2 * 1.015
        l2 = c2 * 0.985
        v2 = v * vol_scale
        with db.get_conn(db_file) as conn:
            conn.execute(
                "INSERT INTO symbols(code, name, market, sector, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?)",
                (code, name, "ETF" if is_etf else "KOSDAQ", sector, 500_000_000_000, is_etf, "2026-12-16T09:00:00"),
            )
            conn.executemany(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                [(code, dates[i], float(o2[i]), float(h2[i]), float(l2[i]), float(c2[i]), int(v2[i])) for i in range(len(dates))],
            )

    _insert("053800", "안랩", "소프트웨어·AI", 1.49, vol_scale=4.0)
    _insert("000001", "에이아이원", "소프트웨어·AI", 1.28, vol_scale=2.0)
    _insert("000002", "보합주", "소프트웨어·AI", 1.03, vol_scale=2.0)  # < 10%, excluded
    _insert("000003", "저유동급등", "기타", 1.40, vol_scale=0.001)  # low liquidity, excluded
    _insert("069500", "KODEX 200", "ETF", 1.35, vol_scale=5.0, is_etf=1)  # ETF, excluded from corp weekly_surge

    snap = run_full_analysis(db_path=db_file, write_outputs=False, commit_rankings=False)
    surge = snap["tabs"]["weekly_surge"]
    codes = [x["code"] for x in surge]
    assert codes == ["053800", "000001"]
    assert surge[0]["rank"] == 1
    assert surge[0]["ret_1w"] > surge[1]["ret_1w"]
    assert surge[0]["median_tval20_eok"] > 0
    assert surge[0]["ma20_gap_pct"] > 0
    assert snap["meta"]["weekly_surge_count"] == 2
    assert snap["meta"]["weekly_surge_threshold"] == 10.0  # < 10 names -> 10% fallback
    assert snap["meta"]["surge_sectors"][0]["sector"] == "소프트웨어·AI"
    assert snap["meta"]["surge_sectors"][0]["count"] == 2
    assert snap["meta"]["surge_sectors"][0]["leader_code"] == "053800"


def test_company_profile_and_financial_statement_wired(tmp_path):
    """기업개요(KRX 주요제품·WiseReport)와 연간/분기 요약재무제표가 상세 샤드에 탑재되고 PBR 0.00 오표기를 차단한다."""
    import json
    from krx_desk import db
    from krx_desk.analyzer import get_stock_detail_from_db, run_full_analysis

    db_file = tmp_path / "prof.db"
    db.init_db(db_file)
    dates, o, h, l, c, v = _synthetic_rebound_series()
    with db.get_conn(db_file) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?)",
            ("420610", "인텔리빅스", "KOSDAQ", "소프트웨어·AI", 150_000_000_000, 0, "2026-12-16T09:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("420610", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))],
        )

    stmt = {
        "annual": {
            "cols": [{"key": "202412", "title": "2024.12", "est": False}, {"key": "202512", "title": "2025.12", "est": False}],
            "rows": {"매출액": [340, 466], "영업이익": [23, 49], "당기순이익": [28, 54], "ROE": [24.67, 28.8]},
        },
        "quarter": {
            "cols": [{"key": "202609", "title": "2026.09", "est": False}],
            "rows": {"매출액": [130], "영업이익": [15]},
        },
    }
    db.upsert_financials([{
        "code": "420610",
        "per": None,
        "pbr": 0.0,  # pre-IPO 0.00 must NOT render as "PBR 0.00x"
        "roe": 28.8,
        "debt_ratio": 59.4,
        "revenue_yoy": 37.1,
        "op_income": 49,
        "op_income_prev": 23,
        "net_income": 54,
        "fin_period": "2025.12",
        "fin_basis": "확정",
        "statement_json": json.dumps(stmt, ensure_ascii=False),
    }], db_path=db_file)
    db.upsert_company_profiles([{
        "code": "420610",
        "raw_industry": "소프트웨어 개발 및 공급업",
        "products": "AI 관제 인프라, AI 관제 플랫폼 등",
        "listing_date": "2026-10-30",
        "ceo": "장정훈",
        "homepage": "http://www.intellivix.ai",
        "region": "서울특별시",
        "overview": ["안전 AI 딥테크 기업으로 AI 안전관제 인프라를 제공함."],
        "live_val": {"per": "19.39배", "pbr": "3.85배"},
    }], db_path=db_file)

    det = get_stock_detail_from_db("420610", db_path=db_file)
    assert det is not None
    assert det["products"] == "AI 관제 인프라, AI 관제 플랫폼 등"
    assert det["profile"]["ceo"] == "장정훈"
    assert det["profile"]["live_val"]["pbr"] == "3.85배"
    assert det["fin_statement"]["annual"]["rows"]["매출액"] == [340, 466]
    assert det["fin_statement"]["quarter"]["rows"]["영업이익"] == [15]
    assert det["fin_metrics"]["pbr"] is None
    health_chk = [chk for chk in det["fin_checks"] if chk["key"] == "health"][0]
    assert "0.00x" not in health_chk["detail"]

    snap = run_full_analysis(db_path=db_file, write_outputs=False, commit_rankings=False)
    assert snap["tabs"]["top100"][0]["products"] == "AI 관제 인프라, AI 관제 플랫폼 등"
    assert "fin_statement" not in snap["tabs"]["top100"][0]  # keep snapshot.json lean
