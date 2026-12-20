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


def test_codex_review_p0_p1_backend_regressions(tmp_path):
    """Codex CLI P0/P1 회귀: URL 정규화, KIND 독립 캐시 시각, 부분 재무 병합, 빈 연간 평가제외, 61번째 급등 유동성 포함, 반올림 전 임계."""
    import json
    from krx_desk import collector, db
    from krx_desk.analyzer import get_stock_detail_from_db, run_full_analysis

    # 1) Homepage URL normalization (두산에너빌리티 중복 스킴 등)
    assert collector.normalize_homepage_url("http://https://www.doosanenerbility.com/kr") == "https://www.doosanenerbility.com/kr"
    assert collector.normalize_homepage_url("www.ahnlab.com") == "https://www.ahnlab.com"
    assert collector.normalize_homepage_url("http://bad host.com") == ""
    assert collector.normalize_homepage_url("http://") == ""

    # 2) KIND refresh must NOT poison overview_updated_at / val_updated_at freshness
    db_file = tmp_path / "codex_reg.db"
    db.init_db(db_file)
    db.upsert_company_profiles([{
        "code": "053800",
        "products": "구제품",
        "overview": ["기존 개요"],
        "live_val": {"per": "10배"},
        "overview_updated_at": "2000-01-01T00:00:00",
        "val_updated_at": "2000-01-01T00:00:00",
    }], db_path=db_file)
    assert "053800" not in db.get_fresh_profile_codes(max_age_days=30, val_max_age_days=1, db_path=db_file)
    # KIND-only update bumps updated_at but NOT overview_updated_at/val_updated_at
    db.upsert_company_profiles([{"code": "053800", "products": "바이러스백신 프로그램"}], db_path=db_file)
    assert "053800" not in db.get_fresh_profile_codes(max_age_days=30, val_max_age_days=1, db_path=db_file)

    # 3) Partial financial update preserves existing quarter block & same-period fields without leaking across periods
    full_stmt = {
        "annual": {"cols": [{"key": "202512", "title": "2025.12", "est": False}], "rows": {"매출액": [100]}},
        "quarter": {"cols": [{"key": "202609", "title": "2026.09", "est": False}], "rows": {"매출액": [30]}},
    }
    db.upsert_financials([{
        "code": "053800", "per": 12.3, "roe": 14.7, "op_income": 333, "net_income": 515,
        "fin_period": "2025.12", "fin_basis": "확정", "statement_json": json.dumps(full_stmt, ensure_ascii=False),
    }], db_path=db_file)
    # Quarter fails -> incoming statement has only annual, per=None on same period
    ann_only = {"annual": {"cols": [{"key": "202512", "title": "2025.12", "est": False}], "rows": {"매출액": [101]}}}
    db.upsert_financials([{
        "code": "053800", "per": None, "roe": 14.7, "op_income": 333, "net_income": 515,
        "fin_period": "2025.12", "fin_basis": "확정", "statement_json": json.dumps(ann_only, ensure_ascii=False),
    }], db_path=db_file)
    with db.get_conn(db_file) as conn:
        row = dict(conn.execute("SELECT * FROM financials WHERE code='053800'").fetchone())
    merged_st = json.loads(row["statement_json"])
    assert "quarter" in merged_st and merged_st["annual"]["rows"]["매출액"] == [101]
    assert row["per"] == 12.3  # preserved on same fiscal period

    # 4) Empty annual row (all metrics None) must stay uncollected, NOT bogus 0/4 collected
    dates, o, h, l, c, v = _synthetic_rebound_series()
    with db.get_conn(db_file) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?)",
            ("0220W0", "빈재무홀딩스", "KOSPI", "금융·증권·지주", 200_000_000_000, 0, "2026-12-16T09:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("0220W0", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))],
        )
    db.upsert_financials([{"code": "0220W0", "fin_period": "2027.12", "fin_basis": "추정"}], db_path=db_file)
    det_empty = get_stock_detail_from_db("0220W0", db_path=db_file)
    assert det_empty is not None and det_empty["fin_status"] == "uncollected"

    # 5) Raw unrounded ret_1w (+9.989%) must NOT pass >= 10.0% fallback threshold, AND 65-item surge pool keeps liquidity leader #65!
    with db.get_conn(db_file) as conn:
        # Insert 64 surging stocks (+20%..+50%) with normal volume + 1 stock at +16% with huge volume (rank #65 by ret_1w, #1 by tval)
        for idx in range(65):
            code = f"90{idx:04d}"
            mult = 1.16 if idx == 64 else (1.20 + idx * 0.005)
            vscale = 50.0 if idx == 64 else 2.0
            c2 = c.copy()
            c2[-5:] = c2[-6] * np.linspace(1.0 + (mult - 1.0) * 0.2, mult, 5)
            conn.execute(
                "INSERT INTO symbols(code, name, market, sector, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?)",
                (code, f"급등주{idx}", "KOSDAQ", "소프트웨어·AI", 300_000_000_000, 0, "2026-12-16T09:00:00"),
            )
            conn.executemany(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                [(code, dates[i], float(c2[i] * 0.995), float(c2[i] * 1.01), float(c2[i] * 0.99), float(c2[i]), int(v[i] * vscale)) for i in range(len(dates))],
            )
        # Also insert +9.989% stock (rounds to 10.0, must NOT pass 15% or 10% raw!)
        c_edge = c.copy()
        c_edge[-6] = 9110.0
        c_edge[-5:] = np.linspace(9300.0, 10020.0, 5)  # +9.98902%
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?)",
            ("999999", "경계주", "KOSDAQ", "소프트웨어·AI", 200_000_000_000, 0, "2026-12-16T09:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("999999", dates[i], float(c_edge[i]), float(c_edge[i]), float(c_edge[i]), float(c_edge[i]), 500_000) for i in range(len(dates))],
        )
    snap2 = run_full_analysis(db_path=db_file, write_outputs=False, commit_rankings=False)
    ws_codes = [x["code"] for x in snap2["tabs"]["weekly_surge"]]
    assert "900064" in ws_codes  # 65th by ret_1w, #1 by liquidity MUST be preserved!
    assert "999999" not in ws_codes
    assert len(ws_codes) == snap2["meta"]["weekly_surge_count"] == 65


def test_codex63_p0_p1_regressions(tmp_path):
    """gpt-6.3-astra P0-A/B/C 및 P1 회귀: KRX 공식 등락률 정합·±35% 급변동 차단·구일자 종목 제외·확정/추정 분리·자본잠식 경고·0% 보존."""
    from krx_desk import db
    from krx_desk.analyzer import get_stock_detail_from_db, run_full_analysis

    # P1: 음수 부채비율(자본잠식, EDGC -295.39%)은 안정·밸류 및 ROE(자본잠식 착시) 모두 불합격
    sc_imp, chks_imp = score_financials(
        {"op_income": 10, "op_income_prev": 5, "net_income": 10, "revenue_yoy": 10.0, "roe": 12.0, "debt_ratio": -295.39, "per": 0.61, "pbr": 1.2},
        is_etf=False,
    )
    health_imp = [c for c in chks_imp if c["key"] == "health"][0]
    roe_imp = [c for c in chks_imp if c["key"] == "roe"][0]
    assert health_imp["passed"] is False
    assert roe_imp["passed"] is False
    assert "자본잠식" in health_imp["detail"]
    assert sc_imp == 2

    db_file = tmp_path / "codex63.db"
    db.init_db(db_file)
    dates, o, h, l, c, v = _synthetic_rebound_series()

    # P0-C: 2025.12 추정 PER/ROE가 적자 전환된 2025.12 확정 행으로 절대 승격되지 않아야 함
    db.upsert_financials([{
        "code": "111111", "per": 12.3, "pbr": 1.5, "roe": 11.5, "debt_ratio": 80.0,
        "op_income": 50, "net_income": 40, "fin_period": "2025.12", "fin_basis": "추정",
    }], db_path=db_file)
    db.upsert_financials([{
        "code": "111111", "per": None, "pbr": 1.4, "roe": None, "debt_ratio": 120.0,
        "op_income": -120, "net_income": -150, "div_yield": 0.0, "fin_period": "2025.12", "fin_basis": "확정",
    }], db_path=db_file)
    with db.get_conn(db_file) as conn:
        frow = dict(conn.execute("SELECT * FROM financials WHERE code='111111'").fetchone())
    assert frow["fin_basis"] == "확정"
    assert frow["per"] is None
    assert frow["roe"] is None
    assert frow["div_yield"] == 0.0
    sc_loss, _ = score_financials(frow, is_etf=False)
    assert sc_loss == 1  # only debt_ratio/pbr passes; NEVER promoted PER/ROE!

    with db.get_conn(db_file) as conn:
        # 1) RFHIC case: continuous price history where fchart prev close higher than today (-1.13%), but official KRX change_pct is +0.25%
        c_rf = c * (79700.0 / float(c[-2]))
        c_rf[-2] = 79700.0
        c_rf[-1] = 78800.0
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("218410", "RFHIC", "KOSDAQ", "통신·미디어·엔터", 78800, 0.25, 2_000_000_000_000, 0, f"{dates[-1]}T10:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("218410", dates[i], float(c_rf[i]), float(c_rf[i] * 1.01), float(c_rf[i] * 0.99), float(c_rf[i]), 500_000) for i in range(len(dates))],
        )

        # 2) 루멘스바이오스 case: unadjusted +683.8% single-day jump in recent 5 bars -> excluded from weekly_surge, ret_1w held
        c_jump = c.copy()
        c_jump[-2] = 600.0
        c_jump[-1] = 4700.0  # +683.33% unadjusted jump
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("038060", "루멘스바이오스", "KOSDAQ", "반도체", 4700, 29.88, 150_000_000_000, 0, f"{dates[-1]}T10:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("038060", dates[i], float(c_jump[i]), float(c_jump[i] * 1.01), float(c_jump[i] * 0.99), float(c_jump[i]), 500_000) for i in range(len(dates))],
        )

        # 3) 티엘엔지니어링 case: stale last OHLCV date (lags latest_trade_date) with +200% surge -> excluded from weekly_surge/top100, flagged is_stale
        stale_n = len(dates) - 8
        c_stale = c[:stale_n].copy()
        c_stale[-5:] = c_stale[-6] * np.linspace(1.4, 3.0, 5)
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("413300", "티엘엔지니어링", "KOSDAQ", "기계·전력장비", int(c_stale[-1]), 0.0, 100_000_000_000, 0, "2026-12-16T10:00:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("413300", dates[i], float(c_stale[i]), float(c_stale[i] * 1.01), float(c_stale[i] * 0.99), float(c_stale[i]), 500_000) for i in range(stale_n)],
        )

    out_dir = tmp_path / "out"
    snap = run_full_analysis(db_path=db_file, write_outputs=True, output_dir=out_dir, commit_rankings=False)
    ws_codes = {x["code"] for x in snap["tabs"]["weekly_surge"]}
    assert "038060" not in ws_codes  # price discontinuity excluded from weekly_surge
    assert "413300" not in ws_codes  # stale stock excluded from weekly_surge
    assert "413300" not in {x["code"] for x in snap["tabs"]["top100"]}

    import json
    idx_items = {x["code"]: x for x in json.loads((out_dir / "stocks_index.json").read_text(encoding="utf-8"))["items"]}
    assert idx_items["218410"]["change_1d"] == 0.25
    assert idx_items["038060"]["change_1d"] == 29.88
    # Codex 6.3 R2 P0-2: Price-discontinuity stocks hold period returns/RSI/rebound score cleanly (None / 0)
    assert idx_items["038060"]["ret_1w"] is None
    assert idx_items["038060"]["has_price_discontinuity"] is True
    assert idx_items["038060"]["rebound_score"] == 0
    assert idx_items["038060"]["rsi14"] is None
    assert "038060" not in {x["code"] for x in snap["tabs"]["top100"]}
    assert idx_items["413300"]["is_stale"] is True
    assert idx_items["218410"]["is_stale"] is False

    det_rf = get_stock_detail_from_db("218410", db_path=db_file)
    assert det_rf is not None and det_rf["change_1d"] == 0.25
    # P0-1: Reconciled official daily % embedded on latest chart bar so chart readout matches header
    assert det_rf["chart"][-1]["chg"] == 0.25
    # Chart embedded full-history Wilder RSI(14) must match diagnosis rsi14 identically
    assert det_rf["chart"][-1]["r"] == det_rf["rsi14"]
    det_jump = get_stock_detail_from_db("038060", db_path=db_file)
    assert det_jump is not None and det_jump["ret_1w"] is None and det_jump["ret_3d"] is None
    assert det_jump["has_price_discontinuity"] is True and det_jump["rebound_score"] == 0
    assert det_jump["chart"][-1]["chg"] == 29.88
    assert all(chk["passed"] is None for chk in det_jump["rebound_checks"])


def test_codex63_rss_boundary_rebase_and_clean_migration(tmp_path, monkeypatch):
    """gpt-6.3-astra 잔여 P0/P1 회귀: RSS 자회사 차단 · 수정주가 리베이스 5년 재수집 · 레거시 마이그레이션 오염 차단."""
    import sqlite3
    from krx_desk import collector, db

    # 1) RSS subsidiary filter blocks SK하이닉스/LG에너지솔루션/한화오션 while allowing parent + particles
    assert collector.rss_title_matches_stock("SK, 자사주 소각 결정", "SK") is True
    assert collector.rss_title_matches_stock("SK는 지주사 할인 축소 기대", "SK") is True
    assert collector.rss_title_matches_stock("SK하이닉스 HBM4 수주 급증", "SK") is False
    assert collector.rss_title_matches_stock("LG에너지솔루션 배터리 출하 확대", "LG") is False
    assert collector.rss_title_matches_stock("LG가 신성장 투자 확대", "LG") is True
    assert collector.rss_title_matches_stock("한화오션 특수선 계약", "한화") is False
    assert collector.rss_title_matches_stock("한화, 방산 부문 실적 호조", "한화") is True

    # 2) Legacy DB migration must leave overview_updated_at/val_updated_at blank instead of copying KIND updated_at
    legacy_db = tmp_path / "legacy.db"
    with sqlite3.connect(legacy_db) as conn:
        conn.execute(
            "CREATE TABLE company_profiles (code TEXT PRIMARY KEY, raw_industry TEXT, products TEXT, "
            "listing_date TEXT, ceo TEXT, homepage TEXT, region TEXT, overview_json TEXT, live_val_json TEXT, updated_at TEXT)"
        )
        conn.execute(
            "INSERT INTO company_profiles VALUES ('005930','','반도체','','','','','[\"삼성전자 개요\"]','{\"per\":\"10배\"}','2026-12-16T09:00:00')"
        )
    db.init_db(legacy_db)
    with db.get_conn(legacy_db) as conn:
        prow = dict(conn.execute("SELECT overview_updated_at, val_updated_at FROM company_profiles WHERE code='005930'").fetchone())
    assert prow["overview_updated_at"] == "" and prow["val_updated_at"] == ""

    # 3) Corporate-action rebase (>=12% shift) triggers validated 5-year refetch; dates anchored relative to today (P2-3)
    from datetime import date, timedelta
    re_db = tmp_path / "rebase.db"
    db.init_db(re_db)
    end_d = date.today() - timedelta(days=2)
    base_d = end_d - timedelta(days=219)
    old_rows = []
    for i in range(220):
        d_s = (base_d + timedelta(days=i)).strftime("%Y-%m-%d")
        old_rows.append(("123456", d_s, 50000, 50500, 49500, 50000, 100000))
    db.upsert_ohlcv_batch(old_rows, db_path=re_db)

    # 3a) P0-3 Failure path: partial 20-bar response on full refetch MUST preserve existing 220 bars & record failed=1!
    def _fake_partial(code, count=1260):
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in old_rows[-20:]]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_partial)
    res_part = collector.collect_ohlcv_incremental(["123456"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert res_part["succeeded"] == 0 and res_part["failed"] == 1 and "123456" in res_part["rebase_failed"]
    with db.get_conn(re_db) as conn:
        cnt_after_part, min_c_part = conn.execute("SELECT COUNT(*), MIN(close) FROM daily_ohlcv WHERE code='123456'").fetchone()
    assert cnt_after_part == 220 and min_c_part == 50000  # Existing 220-bar history untouched!

    # 3b) P0-3 Failure path: empty response on full refetch preserves history & records failed=1
    def _fake_empty_full(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in old_rows[-20:]]
        return []

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_empty_full)
    res_emp = collector.collect_ohlcv_incremental(["123456"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert res_emp["succeeded"] == 0 and res_emp["failed"] == 1

    # 3c) Happy path: full 220-bar adjusted response replaces atomically and counts succeeded=1, failed=0
    fetch_calls = []

    def _fake_fchart(code, count=1260):
        fetch_calls.append((code, count))
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in old_rows[-20:]]
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in old_rows]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_fchart)
    res_ok = collector.collect_ohlcv_incremental(["123456"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert res_ok["succeeded"] == 1 and res_ok["failed"] == 0 and res_ok["rebase_failed"] == []
    assert ("123456", 20) in fetch_calls and ("123456", 1260) in fetch_calls
    with db.get_conn(re_db) as conn:
        earliest_close = conn.execute("SELECT close FROM daily_ohlcv WHERE code='123456' ORDER BY trade_date ASC LIMIT 1").fetchone()[0]
    assert earliest_close == 10000  # Entire 5-year history atomically rebased to post-split price!


def test_codex63_r2_official_r4_zero_vol_stx_roe_and_first_rsi(tmp_path):
    """gpt-6.3-astra R2 회귀: 공식 등락률 r4 반영 · 거래량 0주 TOP100 제외 · 자본잠식 적자 ROE 착시 차단 · 첫 RSI[14] 계산 · 시장별 업종."""
    from krx_desk import db
    from krx_desk.analyzer import _rsi, run_full_analysis

    # P1-9: _rsi(closes, 14)[14] must compute actual initial Wilder RSI (not hardcoded 50.0)
    down_arr = np.linspace(10000.0, 8500.0, 20)
    r_arr = _rsi(down_arr, 14)
    assert r_arr[14] < 10.0  # pure downtrend -> ~0.0, NEVER 50.0!

    # P1-4: STX negative-equity + net-loss illusory positive ROE (+549%) must FAIL both ROE & health!
    sc_stx, chks_stx = score_financials(
        {"op_income": -619, "op_income_prev": -100, "net_income": -1664, "revenue_yoy": -10.0, "roe": 549.24, "debt_ratio": -1032.6, "per": None, "pbr": None},
        is_etf=False,
    )
    roe_chk = [c for c in chks_stx if c["key"] == "roe"][0]
    hlth_chk = [c for c in chks_stx if c["key"] == "health"][0]
    assert roe_chk["passed"] is False and "자본잠식" in roe_chk["detail"]
    assert hlth_chk["passed"] is False and "자본잠식" in hlth_chk["detail"]
    assert sc_stx == 0

    # P1-B: Normal loss-making company (positive debt_ratio 178.5%, ROE -77.5%) must NOT trigger capital impairment warning!
    _, chks_norm_loss = score_financials(
        {"op_income": -40, "op_income_prev": -20, "net_income": -50, "revenue_yoy": -5.0, "roe": -77.5, "debt_ratio": 178.5, "per": None, "pbr": 2.1},
        is_etf=False,
    )
    roe_norm = [c for c in chks_norm_loss if c["key"] == "roe"][0]
    assert roe_norm["passed"] is False and "당기순손실" in roe_norm["detail"] and "자본잠식" not in roe_norm["detail"]

    # P0-1: Official KRX chg_1d (+0.45%) drives r4 even when raw fchart bar is -0.56% and ret_1w < 0
    dates, o, h, l, c, v = _synthetic_rebound_series()
    c_itc = c.copy()
    c_itc[-6] = 25000.0
    c_itc[-2] = 24200.0
    c_itc[-1] = 24065.0  # raw fchart chg = -0.56%, ret_1w < 0
    res_raw = analyze_ohlcv_series(dates, o, h, l, c_itc, v, official_chg_1d=None)
    res_off = analyze_ohlcv_series(dates, o, h, l, c_itc, v, official_chg_1d=0.45)
    assert [x for x in res_raw["rebound_checks"] if x["key"] == "vol"][0]["passed"] is False
    assert [x for x in res_off["rebound_checks"] if x["key"] == "vol"][0]["passed"] is True
    assert res_off["chart"][-1]["chg"] == 0.45

    # P1-3 & P1-5: Zero-volume today (비츠로시스) excluded from top100; ETF sectors preserved in sectors_by_market
    db_file = tmp_path / "r2.db"
    db.init_db(db_file)
    v_zero = v.copy()
    v_zero[-1] = 0.0
    with db.get_conn(db_file) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("054220", "비츠로시스", "KOSDAQ", "기계·전력장비", int(c[-1]), 0.0, 50_000_000_000, 0, "2026-12-16T09:27:47"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("054220", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v_zero[i])) for i in range(len(dates))],
        )
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("069500", "KODEX 200", "ETF", "ETF·국내지수", int(c[-1]), 1.2, 5_000_000_000_000, 1, "2026-12-16T09:27:47"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("069500", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))],
        )
    snap = run_full_analysis(db_path=db_file, write_outputs=False, commit_rankings=False)
    assert "054220" not in {x["code"] for x in snap["tabs"]["top100"]}
    assert "ETF·국내지수" in snap["meta"]["sectors_by_market"]["ETF"]
    assert snap["meta"]["quotes_updated_at"] == "2026-12-16 09:27"


def test_codex63_r3_strict_rebase_60bar_hold_etn_and_boundary_precision(tmp_path, monkeypatch):
    """gpt-6.3-astra R3 회귀: 1,008봉·구가격 리베이스 차단, 90일 공백 리베이스 감지, 60봉 불연속 격리, ETN 분리, r4 경계 4자리."""
    from datetime import date, timedelta
    from krx_desk import collector, db
    from krx_desk.analyzer import run_full_analysis

    # 1) P0-A: Rebase rejects 1,008-bar stale-latest response AND 1,260-bar stale-old-price response
    re_db = tmp_path / "r3_rebase.db"
    db.init_db(re_db)
    end_d = date.today() - timedelta(days=2)
    base_d = end_d - timedelta(days=1259)
    hist_1260 = [
        ("218410", (base_d + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(1260)
    ]
    db.upsert_ohlcv_batch(hist_1260, db_path=re_db)

    # 1a) 1,008-bar truncated response (latest date lags by ~252 days) MUST be rejected
    def _fake_1008_stale(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[-20:]]
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[:1008]]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_1008_stale)
    r_1008 = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_1008["succeeded"] == 0 and r_1008["failed"] == 1 and "218410" in r_1008["rebase_failed"]
    with db.get_conn(re_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MAX(trade_date) FROM daily_ohlcv WHERE code='218410'").fetchone()) == (1260, hist_1260[-1][1])

    # 1b) 1,260-bar response with OLD unadjusted prices (50,000 instead of 10,000) MUST be rejected
    def _fake_old_price_full(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[-20:]]
        return hist_1260

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_old_price_full)
    r_old = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_old["succeeded"] == 0 and r_old["failed"] == 1 and "218410" in r_old["rebase_failed"]

    # 2) P0-B: 90-day trading halt gap (>50d window) MUST still trigger rebase detection & full refetch
    gap_db = tmp_path / "r3_gap.db"
    db.init_db(gap_db)
    gap_end = date.today() - timedelta(days=95)
    gap_start = gap_end - timedelta(days=219)
    old_gap_rows = [
        ("333333", (gap_start + timedelta(days=i)).strftime("%Y-%m-%d"), 10000, 10100, 9900, 10000, 50000)
        for i in range(220)
    ]
    db.upsert_ohlcv_batch(old_gap_rows, db_path=gap_db)
    new_tail = [
        ("333333", (date.today() - timedelta(days=21 - i)).strftime("%Y-%m-%d"), 2000, 2050, 1950, 2000, 100000)
        for i in range(20)
    ]
    new_full = [(r[0], r[1], 2000, 2050, 1950, 2000, 100000) for r in old_gap_rows] + new_tail
    gap_calls = []

    def _fake_gap(code, count=1260):
        gap_calls.append(count)
        return new_tail if count < 500 else new_full

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_gap)
    r_gap = collector.collect_ohlcv_incremental(["333333"], workers=1, full_count=1260, inc_count=20, db_path=gap_db)
    assert r_gap["succeeded"] == 1 and r_gap["failed"] == 0 and 1260 in gap_calls
    with db.get_conn(gap_db) as conn:
        assert tuple(conn.execute("SELECT MIN(close), MAX(close), COUNT(*) FROM daily_ohlcv WHERE code='333333'").fetchone()) == (2000, 2000, 240)

    # 3) P0-C: 60-bar discontinuity window keeps hold even after 10 flat sessions & omits chart MA/RSI
    dates, o, h, l, c, v = _synthetic_rebound_series()
    c_flat10 = c.copy()
    c_flat10[-11] = 600.0
    c_flat10[-10:] = 4695.0  # +682.5% jump 10 bars ago, then 10 completely flat bars
    res_hold = analyze_ohlcv_series(dates, c_flat10, c_flat10, c_flat10, c_flat10, v, official_chg_1d=0.0)
    assert res_hold is not None and res_hold["has_price_discontinuity"] is True
    assert res_hold["rebound_score"] == 0 and res_hold["rsi14"] is None and res_hold["ret_1w"] is None
    assert "r" not in res_hold["chart"][-1] and "m20" not in res_hold["chart"][-1]
    assert res_hold["chart"][-1]["chg"] == 0.0

    # 4) P2-1: Boundary volume ratio 1.0499x displays 4 decimals + explicit fail note
    v_bnd = v.copy()
    v_bnd[-20:] = 98_360.0
    v_bnd[-5:] = 104_990.0  # avg20 = (15*98360 + 5*104990)/20 = 100017.5 -> ratio = 1.049716
    res_bnd = analyze_ohlcv_series(dates, o, h, l, c, v_bnd)
    vol_chk = [x for x in res_bnd["rebound_checks"] if x["key"] == "vol"][0]
    assert vol_chk["passed"] is False and "1.0500 미만" in vol_chk["detail"]

    # 5) P1-C & P1-D & P1-F: ETN separated from ETF, Home confirmed_5_5_count matches is_corp_eligible, intraday flag set
    etn_db = tmp_path / "r3_etn.db"
    db.init_db(etn_db)
    with db.get_conn(etn_db) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("580040", "KB 레버리지 은 선물 ETN(H)", "ETF", "ETF·국내테마", int(c[-1]), 2.5, 500_000_000_000, 1, f"{dates[-1]}T09:27:47"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("580040", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))],
        )
    out_d = tmp_path / "etn_out"
    snap_etn = run_full_analysis(db_path=etn_db, write_outputs=True, output_dir=out_d, commit_rankings=False)
    assert snap_etn["tabs"]["etf_rebound"] == []  # ETN excluded from ETF rebound tab!
    assert "ETN" in snap_etn["meta"]["sectors_by_market"]
    assert snap_etn["meta"]["is_intraday_snapshot"] is True
    import json
    idx_etn = json.loads((out_d / "stocks_index.json").read_text(encoding="utf-8"))["items"][0]
    assert idx_etn["market"] == "ETN" and idx_etn["is_etn"] is True and idx_etn["is_etf"] is False
    assert idx_etn["change_source"] == "official" and idx_etn["is_corp_eligible"] is False


def test_codex63_r4_future_bar_isolation_composite_rebase_and_post60_rsi(tmp_path, monkeypatch):
    """gpt-6.3-astra R4 회귀: 미래 날짜 1건 전멸 방어 · 복합 리베이스 장애 4종 차단 · 혼합 정지 감지 · 순이익 0 구분 · 60봉 이후 RSI 재시드."""
    from datetime import date, timedelta
    from krx_desk import collector, db
    from krx_desk.analyzer import run_full_analysis

    # 1) P0-4: 1 rogue symbol with future date must NOT hijack as_of_date or wipe out normal corp_stocks
    fut_db = tmp_path / "r4_future.db"
    db.init_db(fut_db)
    dates, o, h, l, c, v = _synthetic_rebound_series()
    future_td = (date.today() + timedelta(days=2)).strftime("%Y-%m-%d")
    with db.get_conn(fut_db) as conn:
        for i_s in range(5):
            code = f"10000{i_s}"
            conn.execute(
                "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (code, f"정상법인{i_s}", "KOSPI", "반도체", int(c[-1]), 1.5, 500_000_000_000, 0, f"{dates[-1]}T15:40:00"),
            )
            conn.executemany(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                [(code, dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))],
            )
        # Inject 1 rogue ETF with a future bar (+2 days)
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("476760", "ACE 미래오염ETF", "ETF", "ETF·채권/금리", int(c[-1]), 0.1, 300_000_000_000, 1, f"{dates[-1]}T15:40:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("476760", dates[i], float(o[i]), float(h[i]), float(l[i]), float(c[i]), int(v[i])) for i in range(len(dates))]
            + [("476760", future_td, float(o[-1]), float(h[-1]), float(l[-1]), float(c[-1]), int(v[-1]))],
        )
    snap_f = run_full_analysis(db_path=fut_db, write_outputs=False, commit_rankings=False)
    assert snap_f["meta"]["as_of_date"] == dates[-1]
    assert snap_f["meta"]["corp_liquid_count"] == 5
    assert len(snap_f["tabs"]["top30"]) == 5

    # 2) P0-1: Composite rebase faults (both inc+full lag 10d, 5 middle bars dropped, 2-bar-only spoofed ratio) all REJECTED
    re_db = tmp_path / "r4_rebase.db"
    db.init_db(re_db)
    end_d = date.today() - timedelta(days=2)
    base_d = end_d - timedelta(days=1259)
    hist_1260 = [
        ("218410", (base_d + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(1260)
    ]
    db.upsert_ohlcv_batch(hist_1260, db_path=re_db)

    # 2a) Both inc and full lag by 10 days -> MUST fail & keep latest 10 days
    def _fake_both_lag10(code, count=1260):
        base_seg = hist_1260[:-10]
        seg = base_seg[-20:] if count < 500 else base_seg
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in seg]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_both_lag10)
    r_lag = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_lag["succeeded"] == 0 and r_lag["failed"] == 1

    # 2b) Middle 5 bars dropped (1,255 bars) -> MUST fail & keep all 1,260
    def _fake_drop5_mid(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[-20:]]
        dropped = hist_1260[:500] + hist_1260[505:]
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in dropped]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_drop5_mid)
    r_mid = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_mid["succeeded"] == 0 and r_mid["failed"] == 1

    # 2c) Only verify points adjusted (1,258 historical bars still old 50,000) -> MUST fail ratio consistency check!
    def _fake_2bar_spoof(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[-20:]]
        spoof = list(hist_1260)
        for idx_s in range(len(spoof) - 20, len(spoof)):
            r = spoof[idx_s]
            spoof[idx_s] = (code, r[1], 10000, 10100, 9900, 10000, 500000)
        return spoof

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_2bar_spoof)
    r_sp = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_sp["succeeded"] == 0 and r_sp["failed"] == 1
    with db.get_conn(re_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MAX(trade_date), MIN(close) FROM daily_ohlcv WHERE code='218410'").fetchone()) == (1260, hist_1260[-1][1], 50000)

    # 3) P1-3: Mixed 19 pre-halt bars (10,000) + 1 post-halt bar (2,000) triggers full 1260 refetch
    mix_db = tmp_path / "r4_mix.db"
    db.init_db(mix_db)
    halt_end = date.today() - timedelta(days=95)
    halt_start = halt_end - timedelta(days=219)
    pre_halt = [("444444", (halt_start + timedelta(days=i)).strftime("%Y-%m-%d"), 10000, 10100, 9900, 10000, 50000) for i in range(220)]
    db.upsert_ohlcv_batch(pre_halt, db_path=mix_db)
    resume_td = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    mix_calls = []

    def _fake_mixed_halt(code, count=1260):
        mix_calls.append(count)
        if count < 500:
            return pre_halt[-19:] + [("444444", resume_td, 2000, 2050, 1950, 2000, 90000)]
        return [(code, r[1], 2000, 2050, 1950, 2000, 50000) for r in pre_halt] + [("444444", resume_td, 2000, 2050, 1950, 2000, 90000)]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_mixed_halt)
    r_mix = collector.collect_ohlcv_incremental(["444444"], workers=1, full_count=1260, inc_count=20, db_path=mix_db)
    assert r_mix["succeeded"] == 1 and 1260 in mix_calls

    # 4) P1-4: net_income == 0 displays "순이익 0억·비흑자로 제외" (NOT "당기순손실")
    _, chks_zero = score_financials(
        {"op_income": 5, "op_income_prev": 3, "net_income": 0, "revenue_yoy": 10.0, "roe": 0.2, "debt_ratio": 80.0, "per": None, "pbr": 1.2},
        is_etf=False,
    )
    roe_zero = [c for c in chks_zero if c["key"] == "roe"][0]
    assert roe_zero["passed"] is False and "순이익 0억" in roe_zero["detail"] and "당기순손실" not in roe_zero["detail"]

    # 5) P1-8: Adding 60 completely flat bars after a +683% jump cleanly re-seeds RSI to 50.0 (NEVER 97.7!)
    n_p = 150
    d_p = [(date(2026, 1, 1) + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n_p)]
    c_p = np.concatenate([np.full(89, 599.0), np.full(61, 4695.0)])
    v_p = np.full(n_p, 200_000.0)
    res_p60 = analyze_ohlcv_series(d_p, c_p, c_p, c_p, c_p, v_p, official_chg_1d=0.0)
    assert res_p60 is not None and res_p60["has_price_discontinuity"] is False
    assert res_p60["rsi14"] == 50.0  # Re-seeded cleanly post-jump!

    # 6) P1-1: upsert_symbols preserves change_pct=None instead of fabricating 0.00%
    db.upsert_symbols([{
        "code": "888888", "name": "등락누락주", "market": "KOSDAQ", "sector": "기타",
        "close": 10100, "change_pct": None, "market_cap": 100_000_000_000, "volume": 1000, "trading_value": 10_000_000, "is_etf": False,
    }], db_path=fut_db)
    with db.get_conn(fut_db) as conn:
        assert conn.execute("SELECT change_pct FROM symbols WHERE code='888888'").fetchone()[0] is None


def test_codex63_r5_partial_rebase_held_1d_etf_null_majority_asof_and_promote_guard(tmp_path, monkeypatch):
    """gpt-6.3-astra R5 회귀: 부분 리베이스·장기정지 혼합 차단(P0-A), 급변동 1일 보류(P0-B),
    법인 과반 기준일·승격 급감 차단(P0-D), ETF 누락 None 보존(P1-A), 평일 갭·가격변동 공식값 재사용 차단(P1-B)."""
    import json
    from datetime import date, datetime, timedelta
    from krx_desk import collector, db, run_daily
    from krx_desk.analyzer import _resolve_official_chg_1d, run_full_analysis

    # 1) P0-A: 760 adjusted + 500 unadjusted middle bars AND 1,240 old + 20 new halt-mixed MUST both be REJECTED
    re_db = tmp_path / "r5_rebase.db"
    db.init_db(re_db)
    end_d = date.today() - timedelta(days=2)
    base_d = end_d - timedelta(days=1259)
    hist_1260 = [
        ("218410", (base_d + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(1260)
    ]
    db.upsert_ohlcv_batch(hist_1260, db_path=re_db)

    # 1a) Middle 500 bars unadjusted (bars 0..259 & 760..1259 adjusted to 10,000, bars 260..759 still 50,000)
    def _fake_mid500_old(code, count=1260):
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_1260[-20:]]
        mixed = []
        for idx_r, r in enumerate(hist_1260):
            if 260 <= idx_r < 760:
                mixed.append(r)  # unadjusted 50,000!
            else:
                mixed.append((code, r[1], 10000, 10100, 9900, 10000, 500000))
        return mixed

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_mid500_old)
    r_mid500 = collector.collect_ohlcv_incremental(["218410"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert r_mid500["succeeded"] == 0 and r_mid500["failed"] == 1

    # 1b) Long-halt mixed response: 1,240 old (50,000) + 20 new (10,000) -> internal -80% jump MUST be rejected!
    halt_db = tmp_path / "r5_halt.db"
    db.init_db(halt_db)
    halt_end = date.today() - timedelta(days=95)
    halt_base = halt_end - timedelta(days=1239)
    pre_1240 = [
        ("555555", (halt_base + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(1240)
    ]
    db.upsert_ohlcv_batch(pre_1240, db_path=halt_db)
    post_20 = [
        ("555555", (date.today() - timedelta(days=21 - i)).strftime("%Y-%m-%d"), 10000, 10100, 9900, 10000, 500000)
        for i in range(20)
    ]

    def _fake_halt_unadjusted(code, count=1260):
        if count < 500:
            return pre_1240[-10:] + post_20[:10]
        return pre_1240 + post_20  # unadjusted old 1,240 + new 20!

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_halt_unadjusted)
    r_halt = collector.collect_ohlcv_incremental(["555555"], workers=1, full_count=1260, inc_count=20, db_path=halt_db)
    assert r_halt["succeeded"] == 0 and r_halt["failed"] == 1
    with db.get_conn(halt_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MIN(close) FROM daily_ohlcv WHERE code='555555'").fetchone()) == (1240, 50000)

    # 2) P0-B: Unadjusted +683% daily jump without official_chg_1d MUST return change_1d=None, change_source="held"
    dates, o, h, l, c, v = _synthetic_rebound_series()
    c_jump = c.copy()
    c_jump[-2] = 599.0
    c_jump[-1] = 4695.0  # +683.81%
    res_held = analyze_ohlcv_series(dates, c_jump, c_jump, c_jump, c_jump, v, official_chg_1d=None)
    assert res_held is not None and res_held["change_1d"] is None and res_held["change_source"] == "held"
    res_off_ok = analyze_ohlcv_series(dates, c_jump, c_jump, c_jump, c_jump, v, official_chg_1d=29.88)
    assert res_off_ok is not None and res_off_ok["change_1d"] == 29.88 and res_off_ok["change_source"] == "official"

    # 3) P0-D: 40 ETFs + 1 corporate stock on "next day" must NOT hijack as_of_date from 10 corporate stocks on "today"
    maj_db = tmp_path / "r5_majority.db"
    db.init_db(maj_db)
    next_td = (datetime.strptime(dates[-1], "%Y-%m-%d").date() + timedelta(days=1)).strftime("%Y-%m-%d")
    with db.get_conn(maj_db) as conn:
        for i_c in range(10):
            cd = f"2000{i_c:02d}"
            conn.execute(
                "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (cd, f"법인{i_c}", "KOSPI", "반도체", int(c[-1]), 1.0, 500_000_000_000, 0, f"{dates[-1]}T15:40:00"),
            )
            conn.executemany(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                [(cd, dates[k], float(o[k]), float(h[k]), float(l[k]), float(c[k]), int(v[k])) for k in range(len(dates))],
            )
        # 1 corporate stock + 40 ETFs with next_td bar (ETFs outnumber corporates 40:10, yet corp majority is dates[-1]!)
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("299999", "선행법인1", "KOSPI", "반도체", int(c[-1]), 1.0, 500_000_000_000, 0, f"{next_td}T15:40:00"),
        )
        conn.executemany(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            [("299999", dates[k], float(o[k]), float(h[k]), float(l[k]), float(c[k]), int(v[k])) for k in range(len(dates))]
            + [("299999", next_td, float(o[-1]), float(h[-1]), float(l[-1]), float(c[-1]), int(v[-1]))],
        )
        for i_e in range(40):
            ec = f"4000{i_e:02d}"
            conn.execute(
                "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (ec, f"KODEX 테스트{i_e}", "ETF", "ETF·국내지수", int(c[-1]), 0.5, 300_000_000_000, 1, f"{next_td}T15:40:00"),
            )
            conn.executemany(
                "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
                [(ec, dates[k], float(o[k]), float(h[k]), float(l[k]), float(c[k]), int(v[k])) for k in range(len(dates))]
                + [(ec, next_td, float(o[-1]), float(h[-1]), float(l[-1]), float(c[-1]), int(v[-1]))],
            )
    snap_maj = run_full_analysis(db_path=maj_db, write_outputs=False, commit_rankings=False, run_id=100)
    assert snap_maj["meta"]["as_of_date"] == dates[-1]
    assert snap_maj["meta"]["corp_liquid_count"] == 10
    assert snap_maj["meta"]["release_tag"].startswith("run100_")

    # 3b) P0-D: _promote_release() MUST block promotion when full run collapses to corp_liquid=1, top30=1, top100=1
    st_dir = tmp_path / "stage_bad"
    st_dir.mkdir()
    bad_snap = {
        "meta": {"run_id": 101, "release_tag": "run101_20261217090000", "as_of_date": "2026-12-17", "analyzed_count": 4418, "corp_liquid_count": 1, "market_counts": {}},
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": [{"code": "005930"}], "top100": [{"code": "005930"}], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
    }
    (st_dir / "snapshot.json").write_text(json.dumps(bad_snap), encoding="utf-8")
    (st_dir / "stocks_index.json").write_text(json.dumps({"items": []}), encoding="utf-8")
    (st_dir / "featured_details.json").write_text('{"005930":{"code":"005930"}}', encoding="utf-8")
    (st_dir / "briefing.json").write_text(json.dumps({"date": "2026-12-17"}), encoding="utf-8")
    try:
        run_daily._promote_release(st_dir, tmp_path / "latest_bad", run_id=101, as_of_date="2026-12-17", snapshot=bad_snap, db_path=maj_db)
        assert False, "Expected RuntimeError on collapsed corporate population!"
    except RuntimeError as exc:
        assert "모집단/순위 급감" in str(exc)

    # 4) P1-A: fetch_etf_codes preserves None when changeRate is missing (NEVER fabricates 0.0!)
    class _FakeResp:
        def raise_for_status(self):
            return None
        def json(self):
            return {"result": {"etfItemList": [
                {"itemcode": "069500", "itemname": "KODEX 200", "nowVal": 35000, "changeRate": None, "marketSum": 50000, "quant": 1000, "amonut": 35}
            ]}}

    class _FakeSess:
        def get(self, *a, **kw):
            return _FakeResp()

    monkeypatch.setattr(collector, "_session", lambda: _FakeSess())
    etf_map = collector.fetch_etf_codes()
    assert "069500" in etf_map and etf_map["069500"]["change_pct"] is None

    # 5) P1-B: _resolve_official_chg_1d rejects weekday 1-day gap (Tue->Wed) & moved close (8785->8700), allows weekend gap (Fri->Sat)
    sym_wed = {"close": 8785, "change_pct": 0.75, "volume": 1000, "updated_at": "2026-12-16T09:27:00"}
    assert _resolve_official_chg_1d(sym_wed, 8785.0, bar_date="2026-12-15") is None  # Tue bar + Wed quote rejected!
    assert _resolve_official_chg_1d(sym_wed, 8700.0, bar_date="2026-12-16") is None  # Moved live price 8785->8700 rejected!
    assert _resolve_official_chg_1d(sym_wed, 8785.0, bar_date="2026-12-16") == 0.75  # Exact date & close accepted!
    sym_sat = {"close": 8785, "change_pct": 0.75, "volume": 1000, "updated_at": "2026-12-19T10:00:00"}
    assert _resolve_official_chg_1d(sym_sat, 8785.0, bar_date="2026-12-18") == 0.75  # Fri bar + Sat weekend allowed!


def test_codex63_r6_short_history_rebase_tagless_promotion_499_guard_and_ma_seed(tmp_path, monkeypatch):
    """gpt-6.3-astra R6 회귀: 199/200봉 경계 부분 리베이스 차단(P0-1), 무태그 세대 승격 차단(P0-2),
    499종목 급감 승격 차단(P0-3), ±35.0049% 반올림 전 보류(P1-1), 불연속 이후 MA5/20/60 격리(P1-2)."""
    import json
    from datetime import date, timedelta
    from krx_desk import collector, db, run_daily
    from krx_desk.analyzer import detail_bucket

    # 1) P0-1: 199-bar existing history (req_count == full_count) MUST reject partial middle-100 unadjusted pollution
    #    AND accept legitimate full adjustment; 200-bar boundary also rejects partial pollution.
    sh_db = tmp_path / "r6_short.db"
    db.init_db(sh_db)
    end_d = date.today() - timedelta(days=2)
    base_199 = end_d - timedelta(days=198)
    hist_199 = [
        ("279570", (base_199 + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(199)
    ]
    base_200 = end_d - timedelta(days=199)
    hist_200 = [
        ("279571", (base_200 + timedelta(days=i)).strftime("%Y-%m-%d"), 50000, 50500, 49500, 50000, 100000)
        for i in range(200)
    ]
    db.upsert_ohlcv_batch(hist_199 + hist_200, db_path=sh_db)

    def _fake_short_mixed(code, count=1260):
        src = hist_199 if code == "279570" else hist_200
        if count < 500:
            return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in src[-20:]]
        out = []
        for idx_r, r in enumerate(src):
            if 50 <= idx_r < 150:
                out.append(r)  # middle 100 bars unadjusted 50,000!
            else:
                out.append((code, r[1], 10000, 10100, 9900, 10000, 500000))
        return out

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_short_mixed)
    r_mix = collector.collect_ohlcv_incremental(["279570", "279571"], workers=1, full_count=1260, inc_count=20, db_path=sh_db)
    assert r_mix["succeeded"] == 0 and r_mix["failed"] == 2
    assert set(r_mix["rebase_failed"]) == {"279570", "279571"}
    with db.get_conn(sh_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MIN(close), MAX(close) FROM daily_ohlcv WHERE code='279570'").fetchone()) == (199, 50000, 50000)
        assert tuple(conn.execute("SELECT COUNT(*), MIN(close), MAX(close) FROM daily_ohlcv WHERE code='279571'").fetchone()) == (200, 50000, 50000)

    # 1b) Legitimate full adjustment on 199-bar stock MUST succeed cleanly
    new_bar_td = (end_d + timedelta(days=1)).strftime("%Y-%m-%d")

    def _fake_short_clean(code, count=1260):
        return [(code, r[1], 10000, 10100, 9900, 10000, 500000) for r in hist_199] + [
            (code, new_bar_td, 10000, 10100, 9900, 10000, 500000)
        ]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_short_clean)
    r_ok = collector.collect_ohlcv_incremental(["279570"], workers=1, full_count=1260, inc_count=20, db_path=sh_db)
    assert r_ok["succeeded"] == 1 and r_ok["failed"] == 0
    with db.get_conn(sh_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MIN(close), MAX(close) FROM daily_ohlcv WHERE code='279570'").fetchone()) == (200, 10000, 10000)

    # 2) P0-3: 499-stock collapse MUST be blocked when previous release was full-market (4,418 stocks)
    latest_dir = tmp_path / "data_p03" / "latest"
    latest_dir.mkdir(parents=True)
    (latest_dir / "snapshot.json").write_text(
        json.dumps({"meta": {"analyzed_count": 4418, "corp_liquid_count": 1731}}),
        encoding="utf-8",
    )
    st_499 = tmp_path / "data_p03" / "stage_499"
    st_499.mkdir(parents=True)
    snap_499 = {
        "meta": {"run_id": 102, "as_of_date": "2026-12-17", "release_tag": "run102_20261217090000", "analyzed_count": 499, "corp_liquid_count": 1, "market_counts": {}},
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": [{"code": "005930"}], "top100": [{"code": "005930"}], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
    }
    (st_499 / "snapshot.json").write_text(json.dumps(snap_499), encoding="utf-8")
    (st_499 / "stocks_index.json").write_text(json.dumps({"release_tag": "run102_20261217090000", "items": [{"code": "005930"}]}), encoding="utf-8")
    (st_499 / "featured_details.json").write_text(json.dumps({"005930": {"code": "005930", "release_tag": "run102_20261217090000"}}), encoding="utf-8")
    (st_499 / "briefing.json").write_text(json.dumps({"date": "2026-12-17"}), encoding="utf-8")
    try:
        run_daily._promote_release(st_499, latest_dir, run_id=102, as_of_date="2026-12-17", snapshot=snap_499, db_path=sh_db)
        assert False, "Expected RuntimeError blocking 499-stock collapse!"
    except RuntimeError as exc:
        assert "모집단/순위 급감" in str(exc)

    # 3) P0-2: Tagless old-gen stocks_index / featured_details / detail shard MUST be rejected by _promote_release
    def _build_tagged_stage(sdir, *, idx_tag, feat_tag, shard_tag):
        sdir.mkdir(parents=True, exist_ok=True)
        det_dir = sdir / "details"
        det_dir.mkdir(exist_ok=True)
        bkt = detail_bucket("005930")
        snap_ok = {
            "meta": {"run_id": 101, "as_of_date": "2026-12-16", "release_tag": "run101_t", "analyzed_count": 1, "corp_liquid_count": 1, "market_counts": {}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {"top30": [], "top100": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap_ok), encoding="utf-8")
        idx_obj = {"as_of_date": "2026-12-16", "items": [{"code": "005930"}]}
        if idx_tag is not None:
            idx_obj["release_tag"] = idx_tag
        (sdir / "stocks_index.json").write_text(json.dumps(idx_obj), encoding="utf-8")
        feat_item = {"code": "005930"}
        if feat_tag is not None:
            feat_item["release_tag"] = feat_tag
        (sdir / "featured_details.json").write_text(json.dumps({"005930": feat_item}), encoding="utf-8")
        (sdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16"}), encoding="utf-8")
        for bi in range(64):
            bk = f"{bi:02d}"
            if bk == bkt:
                sh_item = {"code": "005930"}
                if shard_tag is not None:
                    sh_item["release_tag"] = shard_tag
                (det_dir / f"{bk}.json").write_text(json.dumps({"005930": sh_item}), encoding="utf-8")
            else:
                (det_dir / f"{bk}.json").write_text("{}", encoding="utf-8")
        return snap_ok

    for label, kw in (
        ("idx_missing", {"idx_tag": None, "feat_tag": "run101_t", "shard_tag": "run101_t"}),
        ("feat_missing", {"idx_tag": "run101_t", "feat_tag": None, "shard_tag": "run101_t"}),
        ("shard_missing", {"idx_tag": "run101_t", "feat_tag": "run101_t", "shard_tag": None}),
    ):
        s_bad = tmp_path / f"st_{label}"
        sn_b = _build_tagged_stage(s_bad, **kw)
        try:
            run_daily._promote_release(s_bad, tmp_path / f"lat_{label}" / "latest", run_id=101, as_of_date="2026-12-16", snapshot=sn_b, db_path=sh_db)
            assert False, f"Expected tag mismatch RuntimeError for {label}"
        except RuntimeError as exc:
            assert "세대 태그" in str(exc)

    # 4) P1-1: Exact unrounded ±35.004916% MUST be held, while exact +35.000000% remains valid
    dates, o, h, l, c, v = _synthetic_rebound_series()
    for p0, p1, exp_src in ((10170.0, 13730.0, "held"), (10170.0, 6610.0, "held"), (10000.0, 13500.0, "ohlcv")):
        c_t = c.copy()
        c_t[-2] = p0
        c_t[-1] = p1
        res_t = analyze_ohlcv_series(dates, c_t, c_t, c_t, c_t, v, official_chg_1d=None)
        assert res_t is not None and res_t["change_source"] == exp_src
        if exp_src == "held":
            assert res_t["change_1d"] is None
        else:
            assert res_t["change_1d"] == 35.0

    # 5) P1-2: Zero cross-discontinuity MA5/MA20/MA60 in BOTH analyze_ohlcv_series AND collector._with_ma
    n_ma = 150
    d_ma = [(date(2026, 1, 1) + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n_ma)]
    # Jump at index 80 (70 clean bars 80..149 -> last 60 chart bars are 90..149)
    c_ma = np.concatenate([np.full(80, 599.0), np.full(70, 4695.0)])
    v_ma = np.full(n_ma, 200_000.0)
    res_ma = analyze_ohlcv_series(d_ma, c_ma, c_ma, c_ma, c_ma, v_ma, official_chg_1d=0.0)
    assert res_ma is not None and res_ma["has_price_discontinuity"] is False
    for idx_rel, pt in enumerate(res_ma["chart"]):
        abs_i = (n_ma - len(res_ma["chart"])) + idx_rel
        if abs_i < 80 + 59:
            assert "m60" not in pt, f"Unexpected cross-jump m60 at abs_i={abs_i}: {pt.get('m60')}"
        else:
            assert pt["m60"] == 4695.0
        if "m20" in pt:
            assert pt["m20"] == 4695.0
        if "m5" in pt:
            assert pt["m5"] == 4695.0

    bars_75 = [{"d": d_ma[i], "o": int(c_ma[i]), "h": int(c_ma[i]), "l": int(c_ma[i]), "c": int(c_ma[i]), "v": 1000} for i in range(66, 141)]
    # Jump inside bars_75 is at local index 14 (80 - 66 = 14)
    wma = collector._with_ma(bars_75, seed_start=14)
    for j_w, bw in enumerate(wma):
        if j_w < 14 + 4:
            assert "m5" not in bw
        else:
            assert bw["m5"] == 4695.0
        if j_w < 14 + 19:
            assert "m20" not in bw
        else:
            assert bw["m20"] == 4695.0
        if j_w < 14 + 59:
            assert "m60" not in bw
        else:
            assert bw["m60"] == 4695.0


def test_codex63_r7_09x_partial_rebase_and_top_level_ma_null(tmp_path, monkeypatch):
    """gpt-6.3-astra R7 회귀: 0.9배·0.95배 중간 100봉 부분 조정 차단(P0-1), 정상 전체 0.9배 조정 승인(IPO 급등 이력 포함),
    상세 최상위 ma5/ma20/ma60 경계 혼합 null 처리(P2-2)."""
    from datetime import date, timedelta
    from krx_desk import collector, db

    re_db = tmp_path / "r7_09x.db"
    db.init_db(re_db)
    end_d = date.today() - timedelta(days=2)
    base_199 = end_d - timedelta(days=198)
    # Include a pre-existing legitimate IPO debut +60% jump on bar 1 so normal 0.9x full adjustment MUST still succeed!
    hist_199 = []
    for i in range(199):
        px = 30000 if i == 0 else 50000
        hist_199.append(("0193M0", (base_199 + timedelta(days=i)).strftime("%Y-%m-%d"), px, px + 500, px - 500, px, 100000))
    db.upsert_ohlcv_batch(hist_199, db_path=re_db)

    # 1) 0.9x and 0.95x mixed middle-100 unadjusted responses MUST both be rejected & preserve DB 100%
    for mult in (0.9, 0.95):
        def _fake_mixed(code, count=1260, _m=mult):
            out = []
            for idx_r, r in enumerate(hist_199):
                if 50 <= idx_r < 150:
                    out.append(r)  # unadjusted middle 100 bars!
                else:
                    sc = int(round(r[5] * _m))
                    out.append((code, r[1], sc, sc + 200, max(1, sc - 200), sc, r[6]))
            return out

        monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_mixed)
        res_m = collector.collect_ohlcv_incremental(["0193M0"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
        assert res_m["succeeded"] == 0 and res_m["failed"] == 1 and "0193M0" in res_m["rebase_failed"]
        with db.get_conn(re_db) as conn:
            assert tuple(conn.execute("SELECT COUNT(*), MAX(close) FROM daily_ohlcv WHERE code='0193M0'").fetchone()) == (199, 50000)

    # 2) Clean full 0.9x adjustment (even with pre-existing +60% bar-1 jump!) MUST succeed cleanly
    next_td = (end_d + timedelta(days=1)).strftime("%Y-%m-%d")

    def _fake_clean_09(code, count=1260):
        out = []
        for r in hist_199:
            sc = int(round(r[5] * 0.9))
            out.append((code, r[1], sc, sc + 200, max(1, sc - 200), sc, r[6]))
        out.append((code, next_td, 45000, 45200, 44800, 45000, 100000))
        return out

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_clean_09)
    res_ok = collector.collect_ohlcv_incremental(["0193M0"], workers=1, full_count=1260, inc_count=20, db_path=re_db)
    assert res_ok["succeeded"] == 1 and res_ok["failed"] == 0
    with db.get_conn(re_db) as conn:
        assert tuple(conn.execute("SELECT COUNT(*), MIN(close), MAX(close) FROM daily_ohlcv WHERE code='0193M0'").fetchone()) == (200, 27000, 45000)

    # 3) P2-2: Top-level scalar ma5/ma20/ma60 MUST be None whenever their rolling window crosses a discontinuity
    dates, o, h, l, c, v = _synthetic_rebound_series()
    c_d = c.copy()
    c_d[-3] = 599.0
    c_d[-2:] = 4695.0  # 2 bars post-jump (<5, <20, <60) -> all three scalar MAs None!
    res_2 = analyze_ohlcv_series(dates, c_d, c_d, c_d, c_d, v, official_chg_1d=0.0)
    assert res_2["ma5"] is None and res_2["ma20"] is None and res_2["ma60"] is None
    c_d10 = c.copy()
    c_d10[-11] = 599.0
    c_d10[-10:] = 4695.0  # 10 bars post-jump (>=5, <20, <60) -> ma5 valid 4695.0, ma20/ma60 None!
    res_10 = analyze_ohlcv_series(dates, c_d10, c_d10, c_d10, c_d10, v, official_chg_1d=0.0)
    assert res_10["ma5"] == 4695.0 and res_10["ma20"] is None and res_10["ma60"] is None


def test_codex63_r8_single_unadjusted_bar_penny_rounding_int32_vol_and_short_ma60(tmp_path, monkeypatch):
    """gpt-6.3-astra R8 회귀: 단일 구가격 봉 차단(P0-1), 극저가 5~8원 정상 0.9배 승인(P2-1),
    증분 경로 기존 급변 스킵(P0-3), fchart int32 거래량 상한 보정(P1-2), 60봉 미만 ma60=None(P2-2)."""
    from datetime import date, timedelta
    from krx_desk import collector, db

    # 1) P0-1: Even ONE single unadjusted old-price bar in a 150-bar 0.9x/0.95x adjustment MUST be rejected!
    r8_db = tmp_path / "r8.db"
    db.init_db(r8_db)
    end_d = date.today() - timedelta(days=2)
    base_150 = end_d - timedelta(days=149)
    hist_150 = [
        ("0039P0", (base_150 + timedelta(days=i)).strftime("%Y-%m-%d"), 10780, 10850, 10700, 10780, 50000)
        for i in range(150)
    ]
    db.upsert_ohlcv_batch(hist_150, db_path=r8_db)

    for mult in (0.9, 0.95):
        def _fake_one_old(code, count=1260, _m=mult):
            out = []
            for idx_r, r in enumerate(hist_150):
                if idx_r == 144:  # SINGLE unadjusted bar 5 days ago!
                    out.append(r)
                else:
                    sc = int(round(r[5] * _m))
                    out.append((code, r[1], sc, sc + 50, max(1, sc - 50), sc, r[6]))
            return out

        monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_one_old)
        res_1 = collector.collect_ohlcv_incremental(["0039P0"], workers=1, full_count=1260, inc_count=20, db_path=r8_db)
        assert res_1["succeeded"] == 0 and res_1["failed"] == 1
        with db.get_conn(r8_db) as conn:
            assert tuple(conn.execute("SELECT COUNT(*), MIN(close), MAX(close) FROM daily_ohlcv WHERE code='0039P0'").fetchone()) == (150, 10780, 10780)

    # 2) P2-1: Ultra-cheap penny stock (5~8원 -> 4~7원 under 0.9x) clean full adjustment MUST succeed!
    base_200 = end_d - timedelta(days=199)
    hist_penny = [
        ("238500", (base_200 + timedelta(days=i)).strftime("%Y-%m-%d"), 5 + abs((i % 6) - 3), 6 + abs((i % 6) - 3), 4 + abs((i % 6) - 3), 5 + abs((i % 6) - 3), 100000)
        for i in range(200)
    ]
    db.upsert_ohlcv_batch(hist_penny, db_path=r8_db)

    def _fake_penny_09(code, count=1260):
        src = hist_penny[-20:] if count < 500 else hist_penny
        return [
            (code, r[1], max(1, int(round(r[2] * 0.9))), max(1, int(round(r[3] * 0.9))), max(1, int(round(r[4] * 0.9))), max(1, int(round(r[5] * 0.9))), r[6])
            for r in src
        ]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_penny_09)
    res_p = collector.collect_ohlcv_incremental(["238500"], workers=1, full_count=1260, inc_count=20, db_path=r8_db)
    assert res_p["succeeded"] == 1 and res_p["failed"] == 0

    # 3) P0-3: 20-bar incremental update on a 250-bar stock with an ALREADY-STORED historical >35% jump MUST update today's closing bar cleanly!
    today_str = date.today().strftime("%Y-%m-%d")
    base_250 = date.today() - timedelta(days=250)
    hist_250 = []
    for i in range(250):
        px = 5000 if i < 240 else 7200  # +44% jump already stored 10 bars ago!
        hist_250.append(("009140", (base_250 + timedelta(days=i)).strftime("%Y-%m-%d"), px, px + 100, px - 100, px, 10000))
    db.upsert_ohlcv_batch(hist_250, db_path=r8_db)

    def _fake_inc_with_existing_jump(code, count=1260):
        assert count < 500, "Must NOT trigger spurious full rebase refetch for already-stored historical jump!"
        return hist_250[-19:] + [("009140", today_str, 7200, 7350, 7150, 7290, 5501)]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_inc_with_existing_jump)
    res_inc = collector.collect_ohlcv_incremental(["009140"], workers=1, full_count=1260, inc_count=20, db_path=r8_db)
    assert res_inc["succeeded"] == 1 and res_inc["failed"] == 0
    with db.get_conn(r8_db) as conn:
        assert tuple(conn.execute("SELECT close, volume FROM daily_ohlcv WHERE code='009140' AND trade_date=?", (today_str,)).fetchone()) == (7290, 5501)

    # 4) P1-2: reconcile_int32_capped_volumes corrects 2,147,483,647 cap to verified 64-bit symbols.volume
    with db.get_conn(r8_db) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("252670", "KODEX 200선물인버스2X", "ETF", "ETF·국내지수", 115, -1.0, 500_000_000_000, 8_230_202_536, 984_704_000_000, 1, f"{today_str}T15:46:26"),
        )
        conn.execute(
            "INSERT OR REPLACE INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            ("252670", today_str, 118, 126, 114, 115, 2_147_483_647),
        )
    fixed_v = collector.reconcile_int32_capped_volumes(db_path=r8_db)
    assert fixed_v == 1
    with db.get_conn(r8_db) as conn:
        assert conn.execute("SELECT volume FROM daily_ohlcv WHERE code='252670' AND trade_date=?", (today_str,)).fetchone()[0] == 8_230_202_536

    # 5) P2-2: <60 bars MUST return ma60=None (NEVER fallback copy of ma20!)
    dates, o, h, l, c, v = _synthetic_rebound_series()
    res_57 = analyze_ohlcv_series(dates[:57], o[:57], h[:57], l[:57], c[:57], v[:57], official_chg_1d=0.5)
    assert res_57 is not None and res_57["ma20"] is not None and res_57["ma60"] is None


def _seed_ohlcv_from_stage(db_path, sdir):
    """Seed daily_ohlcv rows matching every detail chart bar in a synthetic test stage."""
    import json
    from krx_desk import db
    rows = []
    for bi in range(64):
        sp = sdir / "details" / f"{bi:02d}.json"
        if not sp.exists():
            continue
        mp = json.loads(sp.read_text(encoding="utf-8"))
        for cd, dobj in mp.items():
            for b in dobj.get("chart") or []:
                rows.append((cd, b["d"], b["o"], b["h"], b["l"], b["c"], b["v"]))
    with db.get_conn(db_path) as conn:
        conn.executemany(
            "INSERT OR REPLACE INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            rows,
        )


def test_codex63_r9_fail_closed_closing_promotion_guards(tmp_path):
    """gpt-6.3-astra R9 P0-B: 마감 승격 검증에서 DB 조회 실패·15:35+ 관측 부재·전일 후퇴·int32 거래량 상한을 모두 fail-closed 차단."""
    import json
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    # Update R9 fixture with strict meta.run_id + quotes_updated_at matching production contract
    def _make_full_closing_stage(sdir, *, chart_v=150_000, last_vol=150_000, as_of_override=None):
        sdir.mkdir(parents=True, exist_ok=True)
        ddir = sdir / "details"
        ddir.mkdir(exist_ok=True)
        tag = "run105_20261216163000"
        codes = [f"{100000 + i:06d}" for i in range(505)]
        corp_cnt = len(codes) - (1 if as_of_override else 0)
        snap = {
            "meta": {
                "run_id": 105,
                "as_of_date": "2026-12-16",
                "quotes_updated_at": "2026-12-16 15:46",
                "release_tag": tag,
                "analyzed_count": len(codes),
                "corp_liquid_count": corp_cnt,
                "market_counts": {"KOSPI": len(codes)},
                "is_intraday_snapshot": False,
                "weekly_surge_threshold": 10.0,
                "weekly_surge_count": 0,
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:30])],
                "top100": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:100])],
                "weekly_surge": [],
                "weekly_changes": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (sdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": len(codes), "items": [{"code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "as_of": as_of_override if (i == 200 and as_of_override) else "2026-12-16", "close": 10000, "change_1d": 2.0 if (i == 200 and as_of_override) else 1.0, "change_source": "ohlcv" if (i == 200 and as_of_override) else "official", "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "is_corp_eligible": not (i == 200 and bool(as_of_override)), "is_low_liquidity": False, "is_stale": (i == 200 and bool(as_of_override)), "has_price_discontinuity": False, "is_etf": False, "is_etn": False} for i, c in enumerate(codes)]}),
            encoding="utf-8",
        )
        (sdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16"}), encoding="utf-8")
        shards = {f"{bi:02d}": {} for bi in range(64)}
        for idx_c, c in enumerate(codes):
            ao = as_of_override if (idx_c == 200 and as_of_override) else "2026-12-16"
            lv = last_vol if idx_c == 0 else 150_000
            cv = chart_v if idx_c == 0 else 150_000
            prev_c = round(10000 / 1.02, 4)
            is_stale_c = (ao != "2026-12-16")
            chg_src_c = "ohlcv" if is_stale_c else "official"
            chg_val_c = 2.0 if is_stale_c else 1.0
            ch25 = [
                {"d": f"2026-11-{1 + k:02d}", "o": prev_c, "h": prev_c, "l": prev_c, "c": prev_c, "v": 150_000}
                for k in range(24)
            ] + [{"d": ao, "o": 10000, "h": 10100, "l": 9900, "c": 10000, "v": cv, "chg": chg_val_c}]
            shards[detail_bucket(c)][c] = {
                "code": c, "name": f"종목{idx_c}", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": ao, "close": 10000, "change_1d": chg_val_c, "change_source": chg_src_c, "ret_1w": 2.0, "ret_1w_raw": round(((10000 - prev_c) / prev_c) * 100.0, 6), "last_vol": lv, "fin_score": 4, "rebound_score": 5, "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False,
                "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": is_stale_c, "is_low_liquidity": False, "has_price_discontinuity": False,
                "chart": ch25,
            }
        (sdir / "featured_details.json").write_text(
            json.dumps({codes[0]: shards[detail_bucket(codes[0])][codes[0]]}),
            encoding="utf-8",
        )
        for bk, mp in shards.items():
            (ddir / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap, codes

    # 1) Missing DB -> MUST fail closed (NOT skip closing verification!)
    s1 = tmp_path / "st_nodb"
    sn1, codes = _make_full_closing_stage(s1)
    try:
        run_daily._promote_release(s1, tmp_path / "l1" / "latest", run_id=105, as_of_date="2026-12-16", snapshot=sn1, db_path=tmp_path / "nonexistent.db")
        assert False, "Expected RuntimeError when closing DB is missing!"
    except RuntimeError as exc:
        assert "SQLite DB 부재" in str(exc)

    # 2) DB with 0 post-15:35 closing observations -> MUST fail closed!
    empty_db = tmp_path / "empty_syms.db"
    db.init_db(empty_db)
    try:
        run_daily._promote_release(s1, tmp_path / "l2" / "latest", run_id=105, as_of_date="2026-12-16", snapshot=sn1, db_path=empty_db)
        assert False, "Expected RuntimeError when <500 closing observations exist!"
    except RuntimeError as exc:
        assert "관측 시세 부족" in str(exc)

    # Populate 505 valid 15:46 closing symbols + 25-bar daily_ohlcv in full_db
    full_db = tmp_path / "full_syms.db"
    db.init_db(full_db)
    with db.get_conn(full_db) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )
    _seed_ohlcv_from_stage(full_db, s1)

    # 3) Regressed prior-day bar on a symbol with valid 15:46 closing observation -> MUST block!
    import shutil as _sh_r9
    s3 = tmp_path / "st_stale_date"
    sn3, _ = _make_full_closing_stage(s3, as_of_override="2026-12-15")
    stale_db = tmp_path / "stale_syms.db"
    _sh_r9.copy2(full_db, stale_db)
    with db.get_conn(stale_db) as conn:
        conn.execute("DELETE FROM daily_ohlcv WHERE code = ?", (codes[200],))
    _seed_ohlcv_from_stage(stale_db, s3)
    try:
        run_daily._promote_release(s3, tmp_path / "l3" / "latest", run_id=105, as_of_date="2026-12-16", snapshot=sn3, db_path=stale_db)
        assert False, "Expected RuntimeError on regressed prior-day bar!"
    except RuntimeError as exc:
        assert "stale_date" in str(exc)

    # 4) Chart-only int32 cap (2,147,483,647) -> MUST block!
    s4 = tmp_path / "st_chart_int32"
    sn4, _ = _make_full_closing_stage(s4, chart_v=2_147_483_647, last_vol=150_000)
    try:
        run_daily._promote_release(s4, tmp_path / "l4" / "latest", run_id=105, as_of_date="2026-12-16", snapshot=sn4, db_path=full_db)
        assert False, "Expected RuntimeError on chart-only int32 volume cap!"
    except RuntimeError as exc:
        assert "unresolved_int32_vol" in str(exc)

    # 5) Both symbols & detail at int32 cap -> MUST block!
    with db.get_conn(full_db) as conn:
        conn.execute("UPDATE symbols SET volume = 2147483647 WHERE code = ?", (codes[0],))
    try:
        run_daily._promote_release(s1, tmp_path / "l5" / "latest", run_id=105, as_of_date="2026-12-16", snapshot=sn1, db_path=full_db)
        assert False, "Expected RuntimeError on symbols int32 cap!"
    except RuntimeError as exc:
        assert "symbols_int32_cap" in str(exc)


def test_codex63_r10_closing_flag_type_intersection_chart_and_unlisted_int32(tmp_path):
    """gpt-6.3-astra R10 P0-B & P1-B: 문자열 'false' 마감 검증 우회 차단, 분석 교집합 <500 차단,
    차트 최신봉 날짜/거래량 불일치 차단, 분석 대상 밖 종목(0091L0) INT32_MAX 차단."""
    import json
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    codes = [f"{200000 + i:06d}" for i in range(505)]

    def _build_stage(sdir, *, intraday_flag=False, chart_d_override=None, chart_v_override=None, last_vol_override=None):
        sdir.mkdir(parents=True, exist_ok=True)
        ddir = sdir / "details"
        ddir.mkdir(exist_ok=True)
        tag = "run106_20261216164500"
        snap = {
            "meta": {
                "run_id": 106,
                "as_of_date": "2026-12-16",
                "release_tag": tag,
                "analyzed_count": len(codes),
                "corp_liquid_count": len(codes),
                "market_counts": {"KOSPI": len(codes)},
                "is_intraday_snapshot": intraday_flag,
                "weekly_surge_threshold": 10.0,
                "weekly_surge_count": 0,
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:30])],
                "top100": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:100])],
                "weekly_surge": [],
                "weekly_changes": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (sdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": len(codes), "items": [{"code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "as_of": "2026-12-16", "close": 10000, "change_1d": 1.0, "change_source": "official", "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "is_corp_eligible": True, "is_low_liquidity": False, "is_stale": False, "has_price_discontinuity": False, "is_etf": False, "is_etn": False} for i, c in enumerate(codes)]}),
            encoding="utf-8",
        )
        (sdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16"}), encoding="utf-8")
        shards = {f"{bi:02d}": {} for bi in range(64)}
        for idx_c, c in enumerate(codes):
            cd = chart_d_override if (idx_c == 0 and chart_d_override) else "2026-12-16"
            lv = last_vol_override if (idx_c == 0 and last_vol_override is not None) else 150_000
            cv = chart_v_override if (idx_c == 0 and chart_v_override is not None) else 150_000
            prev_c = round(10000 / 1.02, 4)
            ch25 = [
                {"d": f"2026-11-{1 + k:02d}", "o": prev_c, "h": prev_c, "l": prev_c, "c": prev_c, "v": 150_000}
                for k in range(24)
            ] + [{"d": cd, "o": 10000, "h": 10100, "l": 9900, "c": 10000, "v": cv, "chg": 1.0}]
            shards[detail_bucket(c)][c] = {
                "code": c, "name": f"종목{idx_c}", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": "2026-12-16", "close": 10000, "change_1d": 1.0, "change_source": "official", "ret_1w": 2.0, "ret_1w_raw": round(((10000 - prev_c) / prev_c) * 100.0, 6), "last_vol": lv, "fin_score": 4, "rebound_score": 5, "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False,
                "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": False, "is_low_liquidity": False, "has_price_discontinuity": False,
                "chart": ch25,
            }
        (sdir / "featured_details.json").write_text(
            json.dumps({codes[0]: shards[detail_bucket(codes[0])][codes[0]]}),
            encoding="utf-8",
        )
        for bk, mp in shards.items():
            (ddir / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap

    valid_db = tmp_path / "r10_valid.db"
    db.init_db(valid_db)
    with db.get_conn(valid_db) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )

    # 1) P0-B: Non-boolean is_intraday_snapshot ("false", None, 0, 1) MUST be blocked!
    for bad_flag in ("false", "true", None, 0, 1):
        s_flag = tmp_path / f"st_flag_{type(bad_flag).__name__}_{bad_flag}"
        sn_flag = _build_stage(s_flag, intraday_flag=bad_flag)
        try:
            run_daily._promote_release(s_flag, tmp_path / f"l_flag_{bad_flag}" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_flag, db_path=valid_db)
            assert False, f"Expected RuntimeError for non-boolean is_intraday_snapshot={bad_flag!r}"
        except RuntimeError as exc:
            assert "불리언 타입 오류" in str(exc)

    # 2) P1-B(a): 505 closing symbols with 0 analyzed intersection -> MUST block!
    disjoint_db = tmp_path / "r10_disjoint.db"
    db.init_db(disjoint_db)
    with db.get_conn(disjoint_db) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(f"{900000 + i:06d}", f"가상{i}", "KOSPI", "기타", 10000, 0.0, 100_000_000_000, 1500, 15_000_000, 0, "2026-12-16T15:46:00") for i in range(505)],
        )
    s_ok = tmp_path / "st_ok_base"
    sn_ok = _build_stage(s_ok)
    _seed_ohlcv_from_stage(valid_db, s_ok)
    try:
        run_daily._promote_release(s_ok, tmp_path / "l_disjoint" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_ok, db_path=disjoint_db)
        assert False, "Expected RuntimeError for 0 analyzed intersection!"
    except RuntimeError as exc:
        assert "분석 대조 가능 마감 관측 부족" in str(exc)

    # 3) P1-B(b): 500 closing observations with only 499 analyzed intersection -> MUST block!
    partial_db = tmp_path / "r10_499.db"
    db.init_db(partial_db)
    with db.get_conn(partial_db) as conn:
        rows_499 = [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 1500, 15_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes[:499])]
        rows_499.append(("0091L0", "신규상장", "KOSDAQ", "기타", 10000, 1.0, 100_000_000_000, 1500, 15_000_000, 0, "2026-12-16T15:46:00"))
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            rows_499,
        )
    try:
        run_daily._promote_release(s_ok, tmp_path / "l_499" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_ok, db_path=partial_db)
        assert False, "Expected RuntimeError for 499 analyzed intersection!"
    except RuntimeError as exc:
        assert "분석 대조 가능 마감 관측 부족" in str(exc)

    # 4) P1-B(c): Detail as_of=2026-12-16 while chart[-1].d=2026-12-15 -> MUST block!
    s_chd = tmp_path / "st_ch_date"
    sn_chd = _build_stage(s_chd, chart_d_override="2026-12-15")
    try:
        run_daily._promote_release(s_chd, tmp_path / "l_chd" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_chd, db_path=valid_db)
        assert False, "Expected RuntimeError on chart[-1].d mismatch!"
    except RuntimeError as exc:
        assert "chart_date_mismatch" in str(exc)

    # 5) P1-B(d): Detail last_vol=1500 while chart[-1].v=1 -> MUST block!
    s_chv = tmp_path / "st_ch_vol"
    sn_chv = _build_stage(s_chv, last_vol_override=1500, chart_v_override=1)
    try:
        run_daily._promote_release(s_chv, tmp_path / "l_chv" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_chv, db_path=valid_db)
        assert False, "Expected RuntimeError on chart[-1].v != last_vol!"
    except RuntimeError as exc:
        assert "chart_vol_mismatch" in str(exc)

    # 6) P1-B(e): Out-of-analysis symbol (0091L0) with symbols.volume == INT32_MAX -> MUST block!
    with db.get_conn(valid_db) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("0091L0", "신규상장", "KOSDAQ", "기타", 10000, 1.0, 100_000_000_000, 2_147_483_647, 15_000_000, 0, "2026-12-16T15:46:00"),
        )
    try:
        run_daily._promote_release(s_ok, tmp_path / "l_unlisted_i32" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_ok, db_path=valid_db)
        assert False, "Expected RuntimeError for out-of-analysis symbol INT32_MAX!"
    except RuntimeError as exc:
        assert "0091L0(symbols_int32_cap" in str(exc)

    # 7) Control: Clean valid_db (remove 0091L0 cap) -> MUST promote cleanly!
    with db.get_conn(valid_db) as conn:
        conn.execute("DELETE FROM symbols WHERE code = '0091L0'")
    manifest_ok = run_daily._promote_release(s_ok, tmp_path / "l_clean_ok" / "latest", run_id=106, as_of_date="2026-12-16", snapshot=sn_ok, db_path=valid_db)
    assert manifest_ok["run_id"] == 106 and manifest_ok["analyzed_count"] == 505


def test_codex63_r11_promote_strict_types_intraday_contradiction_and_snapshot_arg_match(tmp_path):
    """gpt-6.3-astra R11 P1-1, P1-2, P1-3: 승격 단계 엄격 타입/고유성(run_id 누락·null, float/str analyzed_count, 중복 색인, str count),
    장중 플래그와 마감 관측 시각/DB 모순 차단, snapshot 인자↔스테이징 파일 불일치 차단."""
    import copy
    import json
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    codes = [f"{300000 + i:06d}" for i in range(505)]

    def _mk_stage(
        sdir,
        *,
        as_of="2026-12-16",
        run_id=107,
        include_run_id=True,
        meta_run_id=107,
        analyzed_val=None,
        intraday_flag=False,
        quotes_updated_at="2026-12-16 15:46",
        idx_count_override=None,
        add_dup_item=False,
    ):
        sdir.mkdir(parents=True, exist_ok=True)
        ddir = sdir / "details"
        ddir.mkdir(exist_ok=True)
        tag = f"run{run_id}_20261216170000"
        meta = {
            "as_of_date": as_of,
            "quotes_updated_at": quotes_updated_at,
            "release_tag": tag,
            "analyzed_count": len(codes) if analyzed_val is None else analyzed_val,
            "corp_liquid_count": len(codes),
            "is_intraday_snapshot": intraday_flag,
            "weekly_surge_threshold": 10.0,
            "weekly_surge_count": 0,
        }
        if include_run_id:
            meta["run_id"] = meta_run_id
        chg_src_11 = "official" if as_of == "2026-12-16" else "ohlcv"
        chg_val_11 = 1.0 if as_of == "2026-12-16" else 2.0
        snap = {
            "meta": meta,
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": chg_val_11, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:30])],
                "top100": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": chg_val_11, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:100])],
                "weekly_surge": [],
                "weekly_changes": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        items = [{"code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "as_of": as_of, "close": 10000, "change_1d": chg_val_11, "change_source": chg_src_11, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "is_corp_eligible": True, "is_low_liquidity": False, "is_stale": False, "has_price_discontinuity": False, "is_etf": False, "is_etn": False} for i, c in enumerate(codes)]
        if add_dup_item:
            items.append({"code": codes[0], "name": "종목0", "market": "KOSPI", "sector": "반도체", "as_of": as_of, "close": 10000, "change_1d": chg_val_11, "change_source": chg_src_11, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "is_corp_eligible": True, "is_low_liquidity": False, "is_stale": False, "has_price_discontinuity": False, "is_etf": False, "is_etn": False})
        idx_cnt = len(items) if idx_count_override is None else idx_count_override
        (sdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": as_of, "release_tag": tag, "count": idx_cnt, "items": items}),
            encoding="utf-8",
        )
        (sdir / "briefing.json").write_text(json.dumps({"date": as_of}), encoding="utf-8")
        shards = {f"{bi:02d}": {} for bi in range(64)}
        prev_c = round(10000 / 1.02, 4)
        ret_raw_ok = round(((10000 - prev_c) / prev_c) * 100.0, 6)
        ch25_r11 = [
            {"d": f"2026-11-{1 + k:02d}", "o": prev_c, "h": prev_c, "l": prev_c, "c": prev_c, "v": 150_000}
            for k in range(24)
        ] + [{"d": as_of, "o": 10000, "h": 10100, "l": 9900, "c": 10000, "v": 150_000, "chg": chg_val_11}]
        for idx_c, c in enumerate(codes):
            shards[detail_bucket(c)][c] = {
                "code": c, "name": f"종목{idx_c}", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": as_of, "close": 10000, "change_1d": chg_val_11, "change_source": chg_src_11, "ret_1w": 2.0, "ret_1w_raw": ret_raw_ok, "last_vol": 150_000, "fin_score": 4, "rebound_score": 5, "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False,
                "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": False, "is_low_liquidity": False, "has_price_discontinuity": False,
                "chart": ch25_r11,
            }
        (sdir / "featured_details.json").write_text(
            json.dumps({codes[0]: shards[detail_bucket(codes[0])][codes[0]]}),
            encoding="utf-8",
        )
        for bk, mp in shards.items():
            (ddir / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap

    tdb = tmp_path / "r11.db"
    db.init_db(tdb)
    with db.get_conn(tdb) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )

    # P1-1: All 6 promotion-vs-consumer mismatches MUST fail promotion!
    p1_1_cases = [
        ("missing_run_id", {"include_run_id": False}),
        ("null_run_id", {"meta_run_id": None}),
        ("float_analyzed", {"analyzed_val": 505.5}),
        ("str_analyzed", {"analyzed_val": "505"}),
        ("dup_index_row", {"add_dup_item": True}),
        ("str_idx_count", {"idx_count_override": "505"}),
    ]
    for cname, kw in p1_1_cases:
        sd = tmp_path / f"st_{cname}"
        sn = _mk_stage(sd, **kw)
        try:
            run_daily._promote_release(sd, tmp_path / f"lat_{cname}" / "latest", run_id=107, as_of_date="2026-12-16", snapshot=sn, db_path=tdb)
            assert False, f"Expected RuntimeError for P1-1 case {cname}"
        except RuntimeError:
            pass

    # P1-2: Contradictory intraday=True when quotes_updated_at is 15:46 OR when forged to 10:00 while DB has >=500 post-15:35 rows -> MUST block!
    for cname, q_upd in (("post_close_ts", "2026-12-16 15:46"), ("forged_morning_ts_vs_db", "2026-12-16 10:00")):
        sd = tmp_path / f"st_contra_{cname}"
        sn = _mk_stage(sd, intraday_flag=True, quotes_updated_at=q_upd)
        try:
            run_daily._promote_release(sd, tmp_path / f"lat_contra_{cname}" / "latest", run_id=107, as_of_date="2026-12-16", snapshot=sn, db_path=tdb)
            assert False, f"Expected RuntimeError for P1-2 case {cname}"
        except RuntimeError:
            pass

    # Legitimate morning intraday on next day (0 post-15:35 rows for 2026-12-17) -> MUST succeed!
    import shutil as _sh_r11
    sd_intra = tmp_path / "st_legit_intra"
    sn_intra = _mk_stage(sd_intra, as_of="2026-12-17", intraday_flag=True, quotes_updated_at="2026-12-17 09:05")
    tdb_intra = tmp_path / "r11_intra.db"
    db.init_db(tdb_intra)
    with db.get_conn(tdb_intra) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )
    _seed_ohlcv_from_stage(tdb_intra, sd_intra)
    m_intra = run_daily._promote_release(sd_intra, tmp_path / "lat_intra" / "latest", run_id=107, as_of_date="2026-12-17", snapshot=sn_intra, db_path=tdb_intra)
    assert m_intra["run_id"] == 107

    # P1-3: Divergent caller snapshot arg vs staged snapshot.json MUST be blocked both ways!
    sd_p13 = tmp_path / "st_p13"
    sn_p13 = _mk_stage(sd_p13)
    _seed_ohlcv_from_stage(tdb, sd_p13)
    sn_arg_mut = copy.deepcopy(sn_p13)
    sn_arg_mut["tabs"]["top30"][0]["close"] = 1234567
    try:
        run_daily._promote_release(sd_p13, tmp_path / "lat_p13_a" / "latest", run_id=107, as_of_date="2026-12-16", snapshot=sn_arg_mut, db_path=tdb)
        assert False, "Expected RuntimeError when caller snapshot arg diverges from staged snapshot.json!"
    except RuntimeError as exc:
        assert "불일치" in str(exc)

    # Also verify snapshot=None still commits verified staged snap_tabs cleanly!
    m_none = run_daily._promote_release(sd_p13, tmp_path / "lat_p13_none" / "latest", run_id=107, as_of_date="2026-12-16", snapshot=None, db_path=tdb)
    assert m_none["run_id"] == 107
    with db.get_conn(tdb) as conn:
        top_close = conn.execute("SELECT close FROM daily_rankings WHERE as_of_date='2026-12-16' AND tab='top30' AND code=?", (codes[0],)).fetchone()[0]
    assert top_close == 10000


def test_codex63_r12_cross_artifact_price_volume_consistency_guard(tmp_path):
    """gpt-6.3-astra R12 P1-1: 동일 세대 스테이징 내부 스냅샷↔색인↔featured↔상세↔차트 가격·거래량 불일치 전면 차단."""
    import json
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    codes = [f"{400000 + i:06d}" for i in range(505)]
    tdb = tmp_path / "r12.db"
    db.init_db(tdb)
    with db.get_conn(tdb) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 10000, 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )

    def _mk_r12_stage(sdir, *, tab_close=10000, idx_close=10000, feat_close=10000, detail_close=10000, drop_idx_close=False, strip_feat=False):
        sdir.mkdir(parents=True, exist_ok=True)
        ddir = sdir / "details"
        ddir.mkdir(exist_ok=True)
        tag = "run108_20261216174000"
        snap = {
            "meta": {
                "run_id": 108, "as_of_date": "2026-12-16", "quotes_updated_at": "2026-12-16 15:46",
                "release_tag": tag, "analyzed_count": len(codes), "corp_liquid_count": len(codes),
                "market_counts": {"KOSPI": len(codes)},
                "is_intraday_snapshot": False,
                "weekly_surge_threshold": 10.0,
                "weekly_surge_count": 0,
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": tab_close if i == 0 else 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:30])],
                "top100": [{"code": c, "rank": i + 1, "fin_score": 4, "rebound_score": 5, "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체"} for i, c in enumerate(codes[:100])],
                "weekly_surge": [],
                "weekly_changes": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        idx_items = [{"code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "as_of": "2026-12-16", "close": idx_close if i == 0 else 10000, "change_1d": 1.0, "change_source": "official", "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5, "is_corp_eligible": True, "is_low_liquidity": False, "is_stale": False, "has_price_discontinuity": False, "is_etf": False, "is_etn": False} for i, c in enumerate(codes)]
        if drop_idx_close:
            del idx_items[0]["close"]
        (sdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": len(codes), "items": idx_items}),
            encoding="utf-8",
        )
        prev_c12 = round(10000 / 1.02, 4)
        ret_raw12 = round(((10000 - prev_c12) / prev_c12) * 100.0, 6)
        ch25_r12 = [
            {"d": f"2026-11-{1 + k:02d}", "o": prev_c12, "h": prev_c12, "l": prev_c12, "c": prev_c12, "v": 150_000}
            for k in range(24)
        ] + [{"d": "2026-12-16", "o": 10000, "h": 10100, "l": 9900, "c": 10000, "v": 150_000, "chg": 1.0}]
        feat_d = {"code": codes[0], "release_tag": tag} if strip_feat else {"code": codes[0], "name": "종목0", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": "2026-12-16", "close": feat_close, "change_1d": 1.0, "change_source": "official", "ret_1w": 2.0, "ret_1w_raw": ret_raw12, "last_vol": 150_000, "fin_score": 4, "rebound_score": 5, "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False, "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": False, "is_low_liquidity": False, "has_price_discontinuity": False, "chart": ch25_r12}
        (sdir / "featured_details.json").write_text(json.dumps({codes[0]: feat_d}), encoding="utf-8")
        (sdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16"}), encoding="utf-8")
        shards = {f"{bi:02d}": {} for bi in range(64)}
        for i, c in enumerate(codes):
            dc = detail_close if i == 0 else 10000
            shards[detail_bucket(c)][c] = {
                "code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "release_tag": tag, "as_of": "2026-12-16", "close": dc, "change_1d": 1.0, "change_source": "official", "ret_1w": 2.0, "ret_1w_raw": ret_raw12, "last_vol": 150_000, "fin_score": 4, "rebound_score": 5, "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False,
                "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": False, "is_low_liquidity": False, "has_price_discontinuity": False,
                "chart": ch25_r12,
            }
        for bk, mp in shards.items():
            (ddir / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap

    # Seed matching 25-bar daily_ohlcv ledger for R12
    s_seed12 = tmp_path / "st_r12_seed"
    _mk_r12_stage(s_seed12)
    _seed_ohlcv_from_stage(tdb, s_seed12)

    # 1) Stage top30 mutated with snapshot=None -> BLOCKED!
    s1 = tmp_path / "st_tab_none"
    _mk_r12_stage(s1, tab_close=1234567)
    try:
        run_daily._promote_release(s1, tmp_path / "l1" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=None, db_path=tdb)
        assert False, "Expected RuntimeError on staged top30 close mismatch!"
    except RuntimeError as exc:
        assert "스냅샷(top30)↔상세 close 불일치" in str(exc)

    # 2) Both arg AND stage top30 mutated identically -> BLOCKED!
    s2 = tmp_path / "st_tab_both"
    sn2 = _mk_r12_stage(s2, tab_close=1234567)
    try:
        run_daily._promote_release(s2, tmp_path / "l2" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn2, db_path=tdb)
        assert False, "Expected RuntimeError when both arg & stage top30 close diverge from detail!"
    except RuntimeError as exc:
        assert "스냅샷(top30)↔상세 close 불일치" in str(exc)

    # 3) Index-only close mutated -> BLOCKED!
    s3 = tmp_path / "st_idx_mut"
    sn3 = _mk_r12_stage(s3, idx_close=1234567)
    try:
        run_daily._promote_release(s3, tmp_path / "l3" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn3, db_path=tdb)
        assert False, "Expected RuntimeError on stocks_index close mismatch!"
    except RuntimeError as exc:
        assert "색인↔상세 close 불일치" in str(exc)

    # 4) Featured-only close mutated -> BLOCKED!
    s4 = tmp_path / "st_feat_mut"
    sn4 = _mk_r12_stage(s4, feat_close=1234567)
    try:
        run_daily._promote_release(s4, tmp_path / "l4" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn4, db_path=tdb)
        assert False, "Expected RuntimeError on featured_details close mismatch!"
    except RuntimeError as exc:
        assert "featured↔상세" in str(exc) and "close" in str(exc)

    # 4b) R13 P1-1: Missing close in stocks_index -> BLOCKED!
    s4b = tmp_path / "st_idx_drop_close"
    sn4b = _mk_r12_stage(s4b, drop_idx_close=True)
    try:
        run_daily._promote_release(s4b, tmp_path / "l4b" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn4b, db_path=tdb)
        assert False, "Expected RuntimeError when close is deleted from stocks_index!"
    except RuntimeError as exc:
        assert "색인 필수 필드 누락" in str(exc)

    # 4c) R13 P1-1: Stripped featured_details (only code + release_tag) -> BLOCKED!
    s4c = tmp_path / "st_feat_strip"
    sn4c = _mk_r12_stage(s4c, strip_feat=True)
    try:
        run_daily._promote_release(s4c, tmp_path / "l4c" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn4c, db_path=tdb)
        assert False, "Expected RuntimeError when featured_details is stripped!"
    except RuntimeError as exc:
        assert "featured↔상세 불일치" in str(exc)

    # 5) Clean consistent stage -> PROMOTES CLEANLY!
    s5 = tmp_path / "st_clean"
    sn5 = _mk_r12_stage(s5)
    man = run_daily._promote_release(s5, tmp_path / "l5" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn5, db_path=tdb)
    assert man["run_id"] == 108

    # 6) R13 P0-1: When external pointer is absent and latest/current.json is stale (run_103) while latest/release.json & DB are run_108,
    # a 2nd-rename failure during promotion MUST NOT create current_release.json pointing to run_103!
    import shutil
    p01_root = tmp_path / "r13_p01"
    p01_rel = p01_root / "releases"
    r103_dir = p01_rel / "run_103_20261216_154800"
    r108_dir = p01_rel / "run_108_20261216_174000"
    shutil.copytree(s5, r108_dir)
    shutil.copytree(s5, r103_dir)
    (r103_dir / "current.json").write_text(json.dumps({"run_id": 103, "release_dir": r103_dir.name, "as_of_date": "2026-12-16", "analyzed_count": len(codes)}), encoding="utf-8")
    p01_latest = p01_root / "latest"
    shutil.copytree(tmp_path / "l5" / "latest", p01_latest)
    # Tamper ONLY latest/current.json to stale run_103 while external current_release.json is absent and DB active_releases is 108!
    (p01_latest / "current.json").write_text(json.dumps({"run_id": 103, "release_dir": r103_dir.name, "as_of_date": "2026-12-16", "analyzed_count": len(codes)}), encoding="utf-8")
    assert not (p01_root / "current_release.json").exists()

    s_109 = p01_rel / "run_109_20261216_180000"
    sn_109 = _mk_r12_stage(s_109)
    # Update tag/run_id to 109
    sn_109["meta"]["run_id"] = 109
    sn_109["meta"]["release_tag"] = "run109_20261216180000"
    (s_109 / "snapshot.json").write_text(json.dumps(sn_109), encoding="utf-8")
    for fn in ("stocks_index.json", "featured_details.json"):
        (s_109 / fn).write_text((s_109 / fn).read_text(encoding="utf-8").replace("run108_20261216174000", "run109_20261216180000"), encoding="utf-8")
    for bi in range(64):
        sp = s_109 / "details" / f"{bi:02d}.json"
        sp.write_text(sp.read_text(encoding="utf-8").replace("run108_20261216174000", "run109_20261216180000"), encoding="utf-8")

    orig_rn = run_daily._rename_retry
    rn_cnt = {"n": 0}
    def _fail_2nd(src, dst):
        rn_cnt["n"] += 1
        if rn_cnt["n"] == 2:
            raise PermissionError("Simulated 2nd rename fail")
        return orig_rn(src, dst)
    run_daily._rename_retry = _fail_2nd
    try:
        try:
            run_daily._promote_release(s_109, p01_latest, run_id=109, as_of_date="2026-12-16", snapshot=sn_109, db_path=tdb)
            assert False, "Expected PermissionError on 2nd rename!"
        except PermissionError:
            pass
    finally:
        run_daily._rename_retry = orig_rn
    # External pointer MUST remain ABSENT (NEVER re-activated to stale run_103!)
    assert not (p01_root / "current_release.json").exists()

    # 7) R14/R15 P1-1 & P1-2: Empty/padded/duplicate codes (incl. weekly_changes), non-contiguous TOP ranks,
    # and weekly_surge ret_1w mismatch / below-threshold / unsorted MUST ALL be blocked!
    for label, mutate_fn in (
        ("top30_empty_code", lambda sn: sn["tabs"]["top30"][0].__setitem__("code", "")),
        ("top30_padded_code", lambda sn: sn["tabs"]["top30"][0].__setitem__("code", f" {codes[0]} ")),
        ("top30_dup_code", lambda sn: sn["tabs"]["top30"][1].__setitem__("code", sn["tabs"]["top30"][0]["code"])),
        ("top30_dup_rank", lambda sn: sn["tabs"]["top30"][1].__setitem__("rank", 1)),
        ("weekly_changes_dup", lambda sn: sn["tabs"].__setitem__("weekly_changes", [
            {"code": codes[0], "name": "종목0", "close": 10000},
            {"code": codes[0], "name": "종목0", "close": 10000},
        ])),
        ("surge_missing_code", lambda sn: sn["tabs"].__setitem__("weekly_surge", [{"name": "테스트", "market": "KOSPI", "close": 10000, "ret_1w": 20.0, "fin_score": 4, "rebound_score": 5}])),
        ("surge_empty_dict", lambda sn: sn["tabs"].__setitem__("weekly_surge", [{}])),
        ("surge_ret_neg99", lambda sn: sn["tabs"].__setitem__("weekly_surge", [{"code": codes[0], "name": "종목0", "market": "KOSPI", "close": 10000, "ret_1w": -99.9, "fin_score": 4, "rebound_score": 5}])),
        ("surge_ret_mismatch", lambda sn: sn["tabs"].__setitem__("weekly_surge", [{"code": codes[0], "name": "종목0", "market": "KOSPI", "close": 10000, "ret_1w": 30.0, "fin_score": 4, "rebound_score": 5}])),
        ("surge_unsorted", lambda sn: sn["tabs"].__setitem__("weekly_surge", [
            {"code": codes[0], "name": "종목0", "market": "KOSPI", "close": 10000, "ret_1w": 20.0, "fin_score": 4, "rebound_score": 5},
            {"code": codes[1], "name": "종목1", "market": "KOSPI", "close": 10000, "ret_1w": 25.0, "fin_score": 4, "rebound_score": 5},
        ])),
        ("top30_non_dict", lambda sn: sn["tabs"]["top30"].__setitem__(0, "not_a_dict")),
    ):
        s_bad_tab = tmp_path / f"st_r14_{label}"
        sn_bt = _mk_r12_stage(s_bad_tab)
        if label in ("surge_ret_neg99", "surge_ret_mismatch", "surge_unsorted"):
            # Populate detail ret_1w=20.0 for codes[0] and 25.0 for codes[1] so mismatch & ordering are tested independently
            for ci, rv_d in ((0, 20.0), (1, 25.0)):
                bp = s_bad_tab / "details" / f"{detail_bucket(codes[ci])}.json"
                mp = json.loads(bp.read_text(encoding="utf-8"))
                mp[codes[ci]]["ret_1w"] = rv_d
                bp.write_text(json.dumps(mp), encoding="utf-8")
        mutate_fn(sn_bt)
        (s_bad_tab / "snapshot.json").write_text(json.dumps(sn_bt), encoding="utf-8")
        try:
            run_daily._promote_release(s_bad_tab, tmp_path / f"l_r14_{label}" / "latest", run_id=108, as_of_date="2026-12-16", snapshot=sn_bt, db_path=tdb)
            assert False, f"Expected RuntimeError for R14/R15 case {label}!"
        except RuntimeError:
            pass


def test_codex63_r16_p1_1_p1_2_p1_3_db_rank_types_index_ws_featured_and_surge_guards(tmp_path):
    """gpt-6.3-astra R16 P1-1/P1-2/P1-3:
    - DB stage_release_rankings() 엄격 int rank(True/1.9/'1' 거부) & stocks_index 공백 코드 거부
    - 샤드 ret_1w 삭제, featured_details 단독 ret_1w 변조, weekly_surge change_1d 삭제 차단
    - weekly_surge_threshold(-100) 조작, ret_1w_raw<임계치 변조, 중복 rank, 급등주 마지막 행 누락 차단."""
    import json
    from krx_desk import db, run_daily
    from krx_desk.analyzer import detail_bucket

    codes = [f"{500000 + i:06d}" for i in range(505)]
    tdb = tmp_path / "r16.db"
    db.init_db(tdb)
    with db.get_conn(tdb) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            [(c, f"종목{i}", "KOSPI", "반도체", 12000 if i < 12 else 10000, 0.0 if i == 13 else 1.0, 100_000_000_000, 150_000, 1_500_000_000, 0, "2026-12-16T15:46:00") for i, c in enumerate(codes)],
        )

    # P1-1(a): Direct db.stage_release_rankings() MUST reject bool/float/str rank!
    for bad_rk in (True, 1.9, "1"):
        try:
            db.stage_release_rankings(
                112,
                "2026-12-16",
                {
                    "top30": [{"code": codes[0], "rank": bad_rk, "fin_score": 4, "rebound_score": 5, "close": 12000}],
                    "top100": [{"code": codes[0], "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 12000}],
                },
                db_path=tdb,
            )
            assert False, f"Expected ValueError for non-int DB rank={bad_rk!r}"
        except ValueError:
            pass
    # Also reject non-int rank on top100 and bool run_id
    for bad_call in (
        lambda: db.stage_release_rankings(112, "2026-12-16", {"top30": [{"code": codes[0], "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 12000}], "top100": [{"code": codes[0], "rank": True, "fin_score": 4, "rebound_score": 5, "close": 12000}]}, db_path=tdb),
        lambda: db.stage_release_rankings(True, "2026-12-16", {"top30": [], "top100": []}, db_path=tdb),
    ):
        try:
            bad_call()
            assert False, "Expected ValueError"
        except ValueError:
            pass
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 112").fetchone()[0] == 0

    def _mk_r16_stage(sdir):
        """Valid full-market stage with 12 eligible weekly_surge stocks (ret_1w >= 15%, threshold=15.0) and 60-bar liquid charts."""
        sdir.mkdir(parents=True, exist_ok=True)
        ddir = sdir / "details"
        ddir.mkdir(exist_ok=True)
        tag = "run112_20261216190000"
        shards = {f"{bi:02d}": {} for bi in range(64)}
        idx_items = []
        surge_rows = []
        for i, c in enumerate(codes):
            is_s = i < 12
            target_ret = (35.0 - i * 1.5) if is_s else (-20.3 if i == 12 else (1.0 if i == 14 else 2.0))
            close_px = 12000 if is_s else 10000
            chg_1d = 0.0 if i == 13 else 1.0
            prev5_px = round(close_px / (1.0 + target_ret / 100.0), 4)
            ret_raw = ((close_px - prev5_px) / prev5_px) * 100.0
            ret_1w = round(ret_raw, 1)
            vol_bar = 150_000
            # Build 60-bar chart with strictly ascending dates so 61st-bar DB discontinuity checks are exercised too!
            from datetime import date as _dt_date, timedelta as _dt_td
            base_d = _dt_date(2026, 12, 16)
            chart = [
                {"d": (base_d - _dt_td(days=60 - k)).isoformat(), "o": prev5_px, "h": prev5_px, "l": prev5_px, "c": prev5_px, "v": vol_bar}
                for k in range(59)
            ] + [{"d": "2026-12-16", "o": close_px, "h": close_px, "l": close_px, "c": close_px, "v": vol_bar, "chg": chg_1d}]
            tvals = [float(b["c"]) * float(b["v"]) for b in chart[-20:]]
            avg20 = sum(tvals) / len(tvals)
            st_tv = sorted(tvals)
            med20 = (st_tv[9] + st_tv[10]) / 2.0
            det = {
                "code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체",
                "release_tag": tag, "as_of": "2026-12-16",
                "close": close_px, "change_1d": chg_1d, "change_source": "official",
                "ret_1w": ret_1w, "ret_1w_raw": ret_raw,
                "last_vol": vol_bar, "avg_tval20": int(avg20), "median_tval20": int(med20), "zero_vol_days_20d": 0,
                "dd_1y": -20.0, "dd_5y": -30.0, "is_surge": False,
                "is_etf": False, "is_etn": False, "is_spac": False, "is_stale": False,
                "is_low_liquidity": False, "has_price_discontinuity": False,
                "fin_score": 4, "rebound_score": 5, "chart": chart,
            }
            shards[detail_bucket(c)][c] = det
            idx_items.append({
                "code": c, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체", "as_of": "2026-12-16", "close": close_px,
                "change_1d": chg_1d, "ret_1w": ret_1w, "fin_score": 4, "rebound_score": 5,
                "is_corp_eligible": True, "is_low_liquidity": False, "is_stale": False,
                "has_price_discontinuity": False, "is_etf": False, "is_etn": False,
            })
            if is_s:
                surge_rows.append({
                    "code": c, "rank": i + 1, "name": f"종목{i}", "market": "KOSPI", "sector": "반도체",
                    "close": close_px, "change_1d": chg_1d, "ret_1w": ret_1w, "fin_score": 4, "rebound_score": 5,
                })
        top30_order = sorted(
            range(len(codes)),
            key=lambda idx_k: (
                4,
                5,
                1,
                100_000_000_000,
                shards[detail_bucket(codes[idx_k])][codes[idx_k]]["avg_tval20"],
            ),
            reverse=True,
        )
        snap = {
            "meta": {
                "run_id": 112, "as_of_date": "2026-12-16", "quotes_updated_at": "2026-12-16 15:46",
                "release_tag": tag, "analyzed_count": len(codes), "corp_liquid_count": len(codes),
                "market_counts": {"KOSPI": len(codes)},
                "is_intraday_snapshot": False,
                "weekly_surge_threshold": 15.0, "weekly_surge_count": len(surge_rows),
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [{"code": codes[idx_k], "rank": rk + 1, "name": f"종목{idx_k}", "market": "KOSPI", "sector": "반도체", "close": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["close"], "change_1d": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["change_1d"], "ret_1w": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["ret_1w"], "fin_score": 4, "rebound_score": 5} for rk, idx_k in enumerate(top30_order[:30])],
                "top100": [{"code": codes[idx_k], "rank": rk + 1, "name": f"종목{idx_k}", "market": "KOSPI", "sector": "반도체", "close": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["close"], "change_1d": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["change_1d"], "ret_1w": shards[detail_bucket(codes[idx_k])][codes[idx_k]]["ret_1w"], "fin_score": 4, "rebound_score": 5} for rk, idx_k in enumerate(top30_order[:100])],
                "weekly_surge": surge_rows,
                "weekly_changes": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        }
        (sdir / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (sdir / "stocks_index.json").write_text(
            json.dumps({"as_of_date": "2026-12-16", "release_tag": tag, "count": len(codes), "items": idx_items}),
            encoding="utf-8",
        )
        (sdir / "featured_details.json").write_text(
            json.dumps({
                codes[0]: shards[detail_bucket(codes[0])][codes[0]],
                codes[13]: shards[detail_bucket(codes[13])][codes[13]],
            }),
            encoding="utf-8",
        )
        (sdir / "briefing.json").write_text(json.dumps({"date": "2026-12-16"}), encoding="utf-8")
        for bk, mp in shards.items():
            (ddir / f"{bk}.json").write_text(json.dumps(mp), encoding="utf-8")
        return snap

    # Clean control promotes cleanly (seed full 60-bar daily_ohlcv ledger for all 505 stocks)!
    s_ctrl = tmp_path / "st_ctrl"
    sn_ctrl = _mk_r16_stage(s_ctrl)
    _seed_ohlcv_from_stage(tdb, s_ctrl)
    man = run_daily._promote_release(s_ctrl, tmp_path / "l_ctrl" / "latest", run_id=112, as_of_date="2026-12-16", snapshot=sn_ctrl, db_path=tdb)
    assert man["run_id"] == 112

    # All R16 / R17 / R18 adversarial corruptions MUST be blocked WITH THE EXACT EXPECTED REASON!
    def _corrupt_and_assert_blocked(name: str, mutator, expected_reason: str, use_db=tdb):
        sd = tmp_path / f"st_r16_{name}"
        sn = _mk_r16_stage(sd)
        mutator(sd, sn)
        (sd / "snapshot.json").write_text(json.dumps(sn), encoding="utf-8")
        try:
            run_daily._promote_release(sd, tmp_path / f"l_r16_{name}" / "latest", run_id=112, as_of_date="2026-12-16", snapshot=sn, db_path=use_db)
            assert False, f"Expected RuntimeError for corruption {name}!"
        except RuntimeError as exc:
            assert expected_reason in str(exc), f"[{name}] expected {expected_reason!r} in {str(exc)!r}"

    def _m_idx_padded(sd, sn):
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][0]["code"] = f" {codes[0]} "
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")

    def _m_shard_del_ret1w(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        del mp[codes[0]]["ret_1w"]
        sp.write_text(json.dumps(mp), encoding="utf-8")
        sn["tabs"]["weekly_surge"][0]["ret_1w"] = 99.9

    def _m_feat_only_ret1w(sd, sn):
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["ret_1w"] = -99.9
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    def _m_surge_del_chg1d(sd, sn):
        del sn["tabs"]["weekly_surge"][0]["change_1d"]

    def _m_thr_neg100(sd, sn):
        sn["meta"]["weekly_surge_threshold"] = -100.0
        sn["tabs"]["weekly_surge"].append({
            "code": codes[12], "rank": 13, "name": "종목12", "market": "KOSPI", "sector": "반도체",
            "close": 10000, "change_1d": 1.0, "ret_1w": -20.3, "fin_score": 4, "rebound_score": 5,
        })
        sn["meta"]["weekly_surge_count"] = 13

    def _m_ret_raw_1499(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["ret_1w_raw"] = 14.99
        mp[codes[11]]["ret_1w"] = 15.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        sn["tabs"]["weekly_surge"][11]["ret_1w"] = 15.0

    def _m_surge_dup_rank(sd, sn):
        sn["tabs"]["weekly_surge"][1]["rank"] = 1

    def _m_surge_drop_last(sd, sn):
        sn["tabs"]["weekly_surge"].pop()

    # R17 P1-1, P1-2, P1-3 additional adversarial corruptions!
    def _m_r17_idx_bool_ret1w(sd, sn):
        # codes[14] has ret_1w == 1.0 -> True == 1.0 in Python, MUST still be blocked!
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][14]["ret_1w"] = True
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")

    def _m_r17_feat_bool_chg1d(sd, sn):
        # codes[13] has change_1d == 0.0 -> False == 0.0 in Python, MUST still be blocked!
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[13]]["change_1d"] = False
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    def _m_r17_chart_boundary_149888(sd, sn):
        # Chart return = 14.9888% (< 15.0%) while ret_1w_raw = 15.0 -> MUST be blocked!
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        d11 = mp[codes[11]]
        d11["chart"][-6]["c"] = round(12000 / 1.14988814, 4)
        d11["chart"][-6]["h"] = max(d11["chart"][-6]["h"], d11["chart"][-6]["c"])
        d11["chart"][-6]["l"] = min(d11["chart"][-6]["l"], d11["chart"][-6]["c"])
        d11["ret_1w_raw"] = 15.0
        d11["ret_1w"] = 15.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        sn["tabs"]["weekly_surge"][11]["ret_1w"] = 15.0

    def _m_r17_chart_del_c_minus6(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        del mp[codes[0]]["chart"][-6]["c"]
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        del ft[codes[0]]["chart"][-6]["c"]
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    def _m_r17_chart_last_chg_tamper(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[0]]["chart"][-1]["chg"] = 0.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["chart"][-1]["chg"] = 0.0
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    def _m_r17_fake_low_liquidity_drop_surge(sd, sn):
        # Flip is_low_liquidity=True on actually liquid codes[11] and drop it from weekly_surge + decrement count!
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["is_low_liquidity"] = True
        sp.write_text(json.dumps(mp), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][11]["is_low_liquidity"] = True
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        sn["tabs"]["weekly_surge"].pop()
        sn["meta"]["weekly_surge_count"] = len(sn["tabs"]["weekly_surge"])

    # R18 P1-1: Fully synchronized fake price discontinuity (ALL artifacts aligned!) MUST hit false_price_discontinuity_flag!
    def _m_r18_fake_disc_synced_all(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["has_price_discontinuity"] = True
        mp[codes[11]]["ret_1w"] = None
        mp[codes[11]]["ret_1w_raw"] = None
        sp.write_text(json.dumps(mp), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][11]["has_price_discontinuity"] = True
        idx["items"][11]["ret_1w"] = None
        idx["items"][11]["is_corp_eligible"] = False
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        for tk in ("top30", "top100"):
            for r in sn["tabs"][tk]:
                if r["code"] == codes[11]:
                    r["ret_1w"] = None
        sn["tabs"]["weekly_surge"].pop()
        sn["meta"]["weekly_surge_count"] = len(sn["tabs"]["weekly_surge"])
        sn["meta"]["corp_liquid_count"] = len(codes) - 1

    # R18 P1-2: corp_liquid_count=9999 AND stocks_index.is_corp_eligible=False
    def _m_r18_corp_liquid_9999(sd, sn):
        sn["meta"]["corp_liquid_count"] = 9999

    def _m_r18_idx_corp_elig_false(sd, sn):
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][11]["is_corp_eligible"] = False
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")

    # R18 P1-3: Simultaneous change_1d=0.0 across ALL 5 files vs symbols.change_pct=1.0, AND impossible high=1
    def _m_r18_official_chg_synced_zero(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[0]]["change_1d"] = 0.0
        mp[codes[0]]["chart"][-1]["chg"] = 0.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["change_1d"] = 0.0
        ft[codes[0]]["chart"][-1]["chg"] = 0.0
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][0]["change_1d"] = 0.0
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        for tk in ("top30", "top100", "weekly_surge"):
            sn["tabs"][tk][0]["change_1d"] = 0.0

    def _m_r18_chart_ohlc_high_1(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[0]]["chart"][10]["h"] = 1
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["chart"][10]["h"] = 1
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    # R18 P1-4: Padded release_tag in snapshot & stocks_index MUST be rejected!
    def _m_r18_padded_snap_tag(sd, sn):
        sn["meta"]["release_tag"] = " run112_20261216190000 "

    def _m_r18_padded_idx_tag(sd, sn):
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["release_tag"] = " run112_20261216190000 "
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")

    # R19 P1-2: Deleting change_source OR forging change_source='held' to mask official change_1d=0.0 MUST block!
    def _m_r19_del_change_source_zero(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        del mp[codes[0]]["change_source"]
        mp[codes[0]]["change_1d"] = 0.0
        mp[codes[0]]["chart"][-1]["chg"] = 0.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        del ft[codes[0]]["change_source"]
        ft[codes[0]]["change_1d"] = 0.0
        ft[codes[0]]["chart"][-1]["chg"] = 0.0
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][0]["change_1d"] = 0.0
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        for tk in ("top30", "top100", "weekly_surge"):
            sn["tabs"][tk][0]["change_1d"] = 0.0

    def _m_r19_fake_change_source_held_zero(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[0]]["change_source"] = "held"
        mp[codes[0]]["change_1d"] = 0.0
        mp[codes[0]]["chart"][-1]["chg"] = 0.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["change_source"] = "held"
        ft[codes[0]]["change_1d"] = 0.0
        ft[codes[0]]["chart"][-1]["chg"] = 0.0
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][0]["change_1d"] = 0.0
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        for tk in ("top30", "top100", "weekly_surge"):
            sn["tabs"][tk][0]["change_1d"] = 0.0

    def _m_r19_fake_change_source_held_none(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[0])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[0]]["change_source"] = "held"
        mp[codes[0]]["change_1d"] = None
        mp[codes[0]]["chart"][-1].pop("chg", None)
        sp.write_text(json.dumps(mp), encoding="utf-8")
        ft = json.loads((sd / "featured_details.json").read_text(encoding="utf-8"))
        ft[codes[0]]["change_source"] = "held"
        ft[codes[0]]["change_1d"] = None
        ft[codes[0]]["chart"][-1].pop("chg", None)
        (sd / "featured_details.json").write_text(json.dumps(ft), encoding="utf-8")

    # R19 P1-4(idx): Deleting is_etf from stocks_index MUST also be blocked!
    def _m_r19_idx_del_is_etf(sd, sn):
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        del idx["items"][0]["is_etf"]
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")

    # Populate valid preceding 61st-bar daily_ohlcv for codes[11] so fake-discontinuity SQL actually executes!
    with db.get_conn(tdb) as conn:
        conn.execute(
            "INSERT INTO daily_ohlcv(code, trade_date, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?)",
            (codes[11], "2026-10-01", 10100, 10200, 10000, 10100, 150_000),
        )

    for cname, mfn, reason in (
        ("idx_padded_code", _m_idx_padded, "stocks_index 항목 code 형식/공백 오류"),
        ("shard_del_ret1w", _m_shard_del_ret1w, "상세 수익률/출처 필드 누락"),
        ("feat_only_ret1w", _m_feat_only_ret1w, "featured↔상세 불일치"),
        ("surge_del_chg1d", _m_surge_del_chg1d, "필수 필드 누락"),
        ("thr_neg100_loser", _m_thr_neg100, "weekly_surge_threshold 변조/불일치"),
        ("ret_raw_1499", _m_ret_raw_1499, "chart_ret_1w_mismatch"),
        ("surge_dup_rank", _m_surge_dup_rank, "rank 연속성/유일성 오류"),
        ("surge_drop_last", _m_surge_drop_last, "weekly_surge_count 불일치"),
        ("r17_idx_bool_ret1w", _m_r17_idx_bool_ret1w, "색인 ret_1w 유한 숫자 타입 오류"),
        ("r17_feat_bool_chg1d", _m_r17_feat_bool_chg1d, "featured↔상세 불일치"),
        ("r17_chart_boundary_149888", _m_r17_chart_boundary_149888, "chart_ret_1w_mismatch"),
        ("r17_chart_del_c_minus6", _m_r17_chart_del_c_minus6, "chart_bar_c"),
        ("r17_chart_last_chg_tamper", _m_r17_chart_last_chg_tamper, "chart_chg_mismatch"),
        ("r17_fake_low_liq_drop_surge", _m_r17_fake_low_liquidity_drop_surge, "is_low_liquidity_mismatch"),
        ("r18_fake_disc_synced_all", _m_r18_fake_disc_synced_all, "false_price_discontinuity_flag"),
        ("r18_corp_liquid_9999", _m_r18_corp_liquid_9999, "corp_liquid_count 독립 재계산 불일치"),
        ("r18_idx_corp_elig_false", _m_r18_idx_corp_elig_false, "색인 is_corp_eligible 불일치"),
        ("r18_official_chg_synced_zero", _m_r18_official_chg_synced_zero, "official_change_1d_mismatch"),
        ("r18_chart_ohlc_high_1", _m_r18_chart_ohlc_high_1, "chart_ohlc_range"),
        ("r18_padded_snap_tag", _m_r18_padded_snap_tag, "snapshot.meta.release_tag 형식/공백 오류"),
        ("r18_padded_idx_tag", _m_r18_padded_idx_tag, "stocks_index 세대 태그 불일치/누락/공백"),
        ("r19_del_change_source_zero", _m_r19_del_change_source_zero, "상세 수익률/출처 필드 누락"),
        ("r19_fake_change_source_held_zero", _m_r19_fake_change_source_held_zero, "change_source='held'에 비null change_1d"),
        ("r19_fake_change_source_held_none", _m_r19_fake_change_source_held_none, "change_source_mismatch"),
        ("r19_idx_del_is_etf", _m_r19_idx_del_is_etf, "색인↔상세 is_etf 누락/불일치"),
    ):
        _corrupt_and_assert_blocked(cname, mfn, reason)

    # R18/R19 P1-1 & P2-1 reverse direction: exact 61st-bar +87.5% jump in daily_ohlcv while has_price_discontinuity=False -> MUST block!
    import shutil
    edge_db = tmp_path / "r18_edge61.db"
    shutil.copy2(tdb, edge_db)
    # codes[11] first chart bar close = round(12000 / 1.185, 4) = 10126.5823 -> exact +87.5% jump from round(c0 / 1.875, 4)!
    c11_first = round(12000 / (1.0 + (35.0 - 11 * 1.5) / 100.0), 4)
    c11_prev61 = round(c11_first / 1.875, 4)
    assert abs(((c11_first - c11_prev61) / c11_prev61) * 100.0 - 87.5) < 1e-3
    with db.get_conn(edge_db) as conn:
        conn.execute(
            "UPDATE daily_ohlcv SET close = ? WHERE code = ? AND trade_date = '2026-10-01'",
            (c11_prev61, codes[11]),
        )
    _corrupt_and_assert_blocked("r18_missed_edge61_disc", lambda sd, sn: None, "edge61=True", use_db=edge_db)

    # R19 P1-3: Full 61-bar daily_ohlcv for codes[11] (with exact +87.5% jump on bar 61):
    # deleting 1 middle bar from detail["chart"] (59 bars), swapping a chart date, OR altering chart[0].c MUST be blocked!
    full61_db = tmp_path / "r19_full61.db"
    shutil.copy2(edge_db, full61_db)

    def _m_r19_drop_middle_bar_59(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        del mp[codes[11]]["chart"][10]
        sp.write_text(json.dumps(mp), encoding="utf-8")

    def _m_r19_tamper_chart_date_60(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["chart"][0]["d"] = "2026-10-02"
        sp.write_text(json.dumps(mp), encoding="utf-8")

    def _m_r20_tamper_first_bar_close(sd, sn):
        # R20 P1-3(b): Lowering chart[0].c to mask +87.5% edge61 jump MUST hit chart_ohlc_ledger_mismatch!
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["chart"][0]["o"] = 6000.0
        mp[codes[11]]["chart"][0]["h"] = 6000.0
        mp[codes[11]]["chart"][0]["l"] = 6000.0
        mp[codes[11]]["chart"][0]["c"] = 6000.0
        sp.write_text(json.dumps(mp), encoding="utf-8")

    _corrupt_and_assert_blocked("r19_drop_middle_bar_59", _m_r19_drop_middle_bar_59, "chart_len_mismatch", use_db=full61_db)
    _corrupt_and_assert_blocked("r19_tamper_chart_date_60", _m_r19_tamper_chart_date_60, "chart_dates_mismatch", use_db=full61_db)
    _corrupt_and_assert_blocked("r20_tamper_first_bar_close", _m_r20_tamper_first_bar_close, "chart_ohlc_ledger_mismatch", use_db=full61_db)

    # R20 P1-3(a): Partial DB (<25 rows, e.g. 24 rows) + 59-bar chart MUST block with ohlcv_ledger_lt_25!
    partial24_db = tmp_path / "r20_partial24.db"
    shutil.copy2(tdb, partial24_db)
    with db.get_conn(partial24_db) as conn:
        conn.execute(
            "DELETE FROM daily_ohlcv WHERE code = ? AND trade_date NOT IN (SELECT trade_date FROM daily_ohlcv WHERE code = ? ORDER BY trade_date DESC LIMIT 24)",
            (codes[11], codes[11]),
        )
    _corrupt_and_assert_blocked("r20_partial24_db", _m_r19_drop_middle_bar_59, "ohlcv_ledger_lt_25", use_db=partial24_db)

    # R19/R20 P1-4: Real ETF smuggling via missing/False is_etf OR deleting symbols ledger row MUST block!
    etf_db = tmp_path / "r19_etf.db"
    shutil.copy2(tdb, etf_db)
    with db.get_conn(etf_db) as conn:
        conn.execute("UPDATE symbols SET name = 'TIGER 200', market = 'ETF', is_etf = 1 WHERE code = ?", (codes[15],))

    def _m_r19_etf_del_is_etf(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[15])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        del mp[codes[15]]["is_etf"]
        sp.write_text(json.dumps(mp), encoding="utf-8")

    def _m_r19_etf_false_smuggle(sd, sn):
        # Leave is_etf=False, is_corp_eligible=True, corp_liquid_count=505 while DB says codes[15] is ETF!
        pass

    _corrupt_and_assert_blocked("r19_etf_del_is_etf", _m_r19_etf_del_is_etf, "상세 분류/적격 필드 누락/불리언 오류", use_db=etf_db)
    _corrupt_and_assert_blocked("r19_etf_false_smuggle", _m_r19_etf_false_smuggle, "is_etf_mismatch", use_db=etf_db)

    missing_sym_db = tmp_path / "r20_missing_sym.db"
    shutil.copy2(etf_db, missing_sym_db)
    with db.get_conn(missing_sym_db) as conn:
        conn.execute("DELETE FROM symbols WHERE code = ?", (codes[15],))
    _corrupt_and_assert_blocked("r20_missing_symbol_ledger", _m_r19_etf_false_smuggle, "missing_symbol_ledger", use_db=missing_sym_db)

    # R20 P1-2(b): OHLCV change_1d tampered via chart[-2].c while DB daily_ohlcv holds original close -> MUST block!
    ohlcv_db = tmp_path / "r20_ohlcv_chg.db"
    shutil.copy2(tdb, ohlcv_db)
    with db.get_conn(ohlcv_db) as conn:
        # Remove official quote date match on codes[16] so change_source == 'ohlcv'
        conn.execute("UPDATE symbols SET updated_at = '2026-12-15T15:46:00' WHERE code = ?", (codes[16],))

    def _m_r20_ohlcv_prev_close_tamper(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[16])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        d16 = mp[codes[16]]
        d16["change_source"] = "ohlcv"
        d16["chart"][-2]["o"] = 8000.0
        d16["chart"][-2]["h"] = 8000.0
        d16["chart"][-2]["l"] = 8000.0
        d16["chart"][-2]["c"] = 8000.0
        d16["change_1d"] = 25.0
        d16["chart"][-1].pop("chg", None)
        tv16 = [float(b["c"]) * float(b["v"]) for b in d16["chart"][-20:]]
        d16["avg_tval20"] = sum(tv16) / len(tv16)
        st16 = sorted(tv16)
        d16["median_tval20"] = (st16[9] + st16[10]) / 2.0
        sp.write_text(json.dumps(mp), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][16]["change_1d"] = 25.0
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        for tk in ("top30", "top100"):
            for r in sn["tabs"][tk]:
                if r["code"] == codes[16]:
                    r["change_1d"] = 25.0

    _corrupt_and_assert_blocked("r20_ohlcv_prev_close_tamper", _m_r20_ohlcv_prev_close_tamper, "chart_ohlc_ledger_mismatch", use_db=ohlcv_db)

    # R20 P1-2(a): Legitimate change_source='held' + change_1d=None (no official quote + >35% jump on latest bar) MUST PROMOTE CLEANLY!
    held_db = tmp_path / "r20_legit_held.db"
    shutil.copy2(tdb, held_db)
    s_held = tmp_path / "st_r20_legit_held"
    sn_held = _mk_r16_stage(s_held)
    top100_set_h = {r["code"] for r in sn_held["tabs"]["top100"]}
    c_held = next(c for c in codes[20:] if c not in top100_set_h)
    idx_held = codes.index(c_held)
    sp_h = s_held / "details" / f"{detail_bucket(c_held)}.json"
    mp_h = json.loads(sp_h.read_text(encoding="utf-8"))
    dh = mp_h[c_held]
    dh["chart"][-2]["o"] = 6200.0
    dh["chart"][-2]["h"] = 6200.0
    dh["chart"][-2]["l"] = 6200.0
    dh["chart"][-2]["c"] = 6200.0
    dh["chart"][-1]["o"] = 10000.0
    dh["chart"][-1]["h"] = 10000.0
    dh["chart"][-1]["l"] = 10000.0
    dh["chart"][-1]["c"] = 10000.0
    dh["chart"][-1].pop("chg", None)
    dh["change_source"] = "held"
    dh["change_1d"] = None
    dh["has_price_discontinuity"] = True
    dh["ret_1w"] = None
    dh["ret_1w_raw"] = None
    # Recompute avg/median tval20 after bar change
    tv_h = [float(b["c"]) * float(b["v"]) for b in dh["chart"][-20:]]
    dh["avg_tval20"] = sum(tv_h) / len(tv_h)
    st_h = sorted(tv_h)
    dh["median_tval20"] = (st_h[9] + st_h[10]) / 2.0
    sp_h.write_text(json.dumps(mp_h), encoding="utf-8")
    idx_h = json.loads((s_held / "stocks_index.json").read_text(encoding="utf-8"))
    idx_h["items"][idx_held]["change_1d"] = None
    idx_h["items"][idx_held]["change_source"] = "held"
    idx_h["items"][idx_held]["has_price_discontinuity"] = True
    idx_h["items"][idx_held]["ret_1w"] = None
    idx_h["items"][idx_held]["is_corp_eligible"] = False
    (s_held / "stocks_index.json").write_text(json.dumps(idx_h), encoding="utf-8")
    sn_held["meta"]["corp_liquid_count"] = len(codes) - 1
    (s_held / "snapshot.json").write_text(json.dumps(sn_held), encoding="utf-8")
    with db.get_conn(held_db) as conn:
        conn.execute("UPDATE symbols SET updated_at = '2026-12-15T15:46:00' WHERE code = ?", (c_held,))
        conn.execute("UPDATE daily_ohlcv SET open=6200, high=6200, low=6200, close=6200 WHERE code = ? AND trade_date = ?", (c_held, dh["chart"][-2]["d"]))
    man_held = run_daily._promote_release(s_held, tmp_path / "l_r20_held" / "latest", run_id=112, as_of_date="2026-12-16", snapshot=sn_held, db_path=held_db)
    assert man_held["run_id"] == 112 and man_held["analyzed_count"] == len(codes)

    # R21 P2-01: Fractional volume (150000.5) MUST be rejected strictly (NO int() truncation)!
    def _m_r21_fractional_vol(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[11])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[11]]["chart"][0]["v"] = 150000.5
        sp.write_text(json.dumps(mp), encoding="utf-8")

    _corrupt_and_assert_blocked("r21_fractional_vol", _m_r21_fractional_vol, "chart_bar_v", use_db=tdb)

    # R21 P1-03: Ineligible ETF (is_etf=True, is_corp_eligible=False) inserted into TOP30 MUST be blocked!
    def _m_r21_etf_in_top30(sd, sn):
        sp = sd / "details" / f"{detail_bucket(codes[15])}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[codes[15]]["is_etf"] = True
        mp[codes[15]]["name"] = "TIGER 200"
        mp[codes[15]]["market"] = "ETF"
        sp.write_text(json.dumps(mp), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][15]["is_etf"] = True
        idx["items"][15]["is_corp_eligible"] = False
        idx["items"][15]["name"] = "TIGER 200"
        idx["items"][15]["market"] = "ETF"
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        sn["meta"]["corp_liquid_count"] = len(codes) - 1
        # Replace top30[0] with the ETF codes[15]!
        sn["tabs"]["top30"][0] = {
            "code": codes[15], "rank": 1, "name": "TIGER 200", "market": "ETF", "sector": "반도체",
            "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 5,
        }
        # Ensure codes[15] isn't duplicated later in top30
        for j in range(1, len(sn["tabs"]["top30"])):
            if sn["tabs"]["top30"][j]["code"] == codes[15]:
                sn["tabs"]["top30"][j]["code"] = codes[40]
                sn["tabs"]["top30"][j]["name"] = "종목40"

    _corrupt_and_assert_blocked("r21_etf_in_top30", _m_r21_etf_in_top30, "부적격 종목 편입", use_db=etf_db)

    # R22 P0-02: Promotion MUST block briefing.hot_topics=[null] and snapshot.macro=null!
    def _m_r22_null_topic(sd, sn):
        (sd / "briefing.json").write_text(json.dumps({"date": "2026-12-16", "hot_topics": [None]}), encoding="utf-8")

    def _m_r22_null_macro(sd, sn):
        sn["macro"] = None

    _corrupt_and_assert_blocked("r22_null_topic", _m_r22_null_topic, "briefing.json 구조 오류", use_db=tdb)
    _corrupt_and_assert_blocked("r22_null_macro", _m_r22_null_macro, "snapshot.json 구조 오류", use_db=tdb)

    # R22 P1-03: Forged stock name in TOP30 MUST be blocked before promotion!
    def _m_r22_forged_name_top30(sd, sn):
        sn["tabs"]["top30"][0]["name"] = "삼성전자_위조"

    _corrupt_and_assert_blocked("r22_forged_name_top30", _m_r22_forged_name_top30, "스냅샷(top30)↔상세 name 불일치", use_db=tdb)

    # R22 P1-04: Tab criteria & row-count verification (low-rebound corp in TOP30, high-rebound in watch_candidates, shrunk TOP30/TOP100)!
    def _m_r22_low_rebound_in_top30(sd, sn):
        c_low = codes[250]
        sp = sd / "details" / f"{detail_bucket(c_low)}.json"
        mp = json.loads(sp.read_text(encoding="utf-8"))
        mp[c_low]["rebound_score"] = 1
        sp.write_text(json.dumps(mp), encoding="utf-8")
        idx = json.loads((sd / "stocks_index.json").read_text(encoding="utf-8"))
        idx["items"][250]["rebound_score"] = 1
        (sd / "stocks_index.json").write_text(json.dumps(idx), encoding="utf-8")
        sn["tabs"]["top30"][0] = {
            "code": c_low, "rank": 1, "name": "종목250", "market": "KOSPI", "sector": "반도체",
            "close": 10000, "change_1d": 1.0, "ret_1w": 2.0, "fin_score": 4, "rebound_score": 1,
        }

    def _m_r22_high_rebound_in_watch(sd, sn):
        sn["tabs"]["watch_candidates"] = [{
            "code": codes[0], "rank": 1, "name": "종목0", "market": "KOSPI", "sector": "반도체",
            "close": 12000, "change_1d": 1.0, "ret_1w": sn["tabs"]["weekly_surge"][0]["ret_1w"],
            "fin_score": 4, "rebound_score": 5,
        }]

    def _m_r22_shrunk_top30(sd, sn):
        sn["tabs"]["top30"] = sn["tabs"]["top30"][:10]

    def _m_r22_shrunk_top100(sd, sn):
        sn["tabs"]["top100"] = sn["tabs"]["top100"][:30]

    _corrupt_and_assert_blocked("r22_low_reb_top30", _m_r22_low_rebound_in_top30, "top30 탭 선정 기준 위반", use_db=tdb)
    _corrupt_and_assert_blocked("r22_high_reb_watch", _m_r22_high_rebound_in_watch, "watch_candidates 기대 행 수 불일치", use_db=tdb)
    _corrupt_and_assert_blocked("r22_shrunk_top30", _m_r22_shrunk_top30, "top30 기대 행 수 불일치", use_db=tdb)
    _corrupt_and_assert_blocked("r22_shrunk_top100", _m_r22_shrunk_top100, "top100 기대 행 수 불일치", use_db=tdb)

    # R21 P1-01: Normal promotion path MUST reject tampered staging row (+1 won close) BEFORE pointer flip & inside commit!
    s_p101 = tmp_path / "st_r21_p101"
    sn_p101 = _mk_r16_stage(s_p101)
    p101_db = tmp_path / "r21_p101.db"
    shutil.copy2(tdb, p101_db)
    orig_stage_fn = db.stage_release_rankings

    def _tampering_stage(rid, aod, bundle, db_path=p101_db):
        orig_stage_fn(rid, aod, bundle, db_path=db_path)
        with db.get_conn(db_path) as c_t:
            c_t.execute("UPDATE ranking_versions SET close = close + 1 WHERE run_id = ? AND tab = 'top30' AND rank_pos = 1", (rid,))

    db.stage_release_rankings = _tampering_stage
    try:
        try:
            run_daily._promote_release(s_p101, tmp_path / "l_r21_p101" / "latest", run_id=112, as_of_date="2026-12-16", snapshot=sn_p101, db_path=p101_db)
            assert False, "Expected RuntimeError when staged ranking row close is tampered by +1!"
        except RuntimeError as exc:
            assert "사전 대조 불일치" in str(exc)
    finally:
        db.stage_release_rankings = orig_stage_fn
    assert not (tmp_path / "l_r21_p101" / "current_release.json").exists()


def test_real_world_nxt_single_bar_delayed_rebase_and_opposing_split_heal(tmp_path, monkeypatch):
    """2026-12-17 실운영 장애 회귀:
    1) 002710형: NXT 애프터마켓으로 직전 최신 1일(old_max_d)만 +14.3% 정산 변동하고 과거봉 전부 무변동 -> 리베이스 오탐 없이 정상 증분 갱신.
    2) 038060형: 어제 거래재개일(599->4695)이 이미 DB에 기록된 뒤 오늘 과거봉(<=12-15)이 6.035x 뒤늦게 조정 -> 12-15 경계까지 검증해 정상 리베이스.
    3) 021045형: 과거 DB에 2024년 1:2 분할 미조정 단절(7580->3785)이 있던 종목이 2026년 2:1 병합(2.0x)으로 단절 해소(7580->7570) -> 정상 리베이스.
    4) 보안 불변식: 기존 DB에 단절이 없는 평탄한 종목의 중간 미조정(부분 리베이스)은 여전히 100% 차단!"""
    from datetime import date, timedelta
    from krx_desk import collector, db

    tdb = tmp_path / "nxt_rebase.db"
    db.init_db(tdb)
    today_d = date.today()
    yest_d = today_d - timedelta(days=1)
    # Build 260 consecutive calendar days ending yesterday (old_max_d = yest_d)
    hist_dates = [(yest_d - timedelta(days=259 - i)).isoformat() for i in range(260)]
    today_s = today_d.isoformat()

    # 1) 002710: All 260 bars at 10,000, yesterday stored as 10,280; live fchart updates ONLY yesterday to 11,750 (+14.3%) + adds today 10,780
    rows_nxt = [("002710", d, 10000, 10100, 9900, 10280 if d == hist_dates[-1] else 10000, 100000) for d in hist_dates]
    # 2) 038060: 259 bars at 599, yesterday resumption day already 4695 (+683% jump in DB!)
    rows_del = [("038060", d, 599, 599, 599, 4695 if d == hist_dates[-1] else 599, 100000) for d in hist_dates]
    # 3) 021045: First 130 bars at 7580, next 130 bars at 3785 (-50% historical split jump in DB!)
    rows_opp = [
        ("021045", d, 7580 if i < 130 else 3785, 7580 if i < 130 else 3785, 7580 if i < 130 else 3785, 7580 if i < 130 else 3785, 1000)
        for i, d in enumerate(hist_dates)
    ]
    # 4) 999999: Flat 50,000 DB (NO pre-existing jump) -> partial unadjusted feed MUST STILL BE REJECTED!
    rows_flat = [("999999", d, 50000, 50000, 50000, 50000, 1000) for d in hist_dates]
    db.upsert_ohlcv_batch(rows_nxt + rows_del + rows_opp + rows_flat, db_path=tdb)

    def _fake_fc(code, count=1260):
        if code == "002710":
            full = [("002710", d, 10000, 11870 if d == hist_dates[-1] else 10100, 9900, 11750 if d == hist_dates[-1] else 10000, 979695 if d == hist_dates[-1] else 100000) for d in hist_dates]
            full.append(("002710", today_s, 10650, 10780, 10280, 10780, 322691))
            return full[-count:]
        if code == "038060":
            full = [("038060", d, 3615 if d != hist_dates[-1] else 4695, 3615 if d != hist_dates[-1] else 4695, 3615 if d != hist_dates[-1] else 4695, 4695 if d == hist_dates[-1] else 3615, 100000) for d in hist_dates]
            full.append(("038060", today_s, 4500, 4500, 3800, 3880, 543157))
            return full[-count:]
        if code == "021045":
            full = [("021045", d, 7580 if i < 130 else 7570, 7580 if i < 130 else 7570, 7580 if i < 130 else 7570, 7580 if i < 130 else 7570, 1000) for i, d in enumerate(hist_dates)]
            full.append(("021045", today_s, 7570, 9840, 7570, 9840, 10521))
            return full[-count:]
        if code == "999999":
            # Malicious partial-adjust feed: recent 130 bars scaled to 10,000 (0.2x) while older 130 stay unadjusted 50,000!
            full = [("999999", d, 50000 if i < 130 else 10000, 50000 if i < 130 else 10000, 50000 if i < 130 else 10000, 50000 if i < 130 else 10000, 1000) for i, d in enumerate(hist_dates)]
            full.append(("999999", today_s, 10000, 10000, 10000, 10000, 1000))
            return full[-count:]
        return []

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_fc)
    res = collector.collect_ohlcv_incremental(["002710", "038060", "021045", "999999"], workers=1, full_count=1260, inc_count=20, db_path=tdb)
    assert res["succeeded"] == 3 and res["failed"] == 1
    assert res["rebase_failed"] == ["999999"]
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='002710' AND trade_date=?", (today_s,)).fetchone()[0] == 10780
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='002710' AND trade_date=?", (hist_dates[-1],)).fetchone()[0] == 11750
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='038060' AND trade_date=?", (today_s,)).fetchone()[0] == 3880
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='038060' AND trade_date=?", (hist_dates[0],)).fetchone()[0] == 3615
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='021045' AND trade_date=?", (today_s,)).fetchone()[0] == 9840
        assert conn.execute("SELECT close FROM daily_ohlcv WHERE code='021045' AND trade_date=?", (hist_dates[130],)).fetchone()[0] == 7570
        # 999999 MUST retain original uncorrupted 50,000 history and NOT accept partial adjust!
        assert conn.execute("SELECT MAX(trade_date), MIN(close) FROM daily_ohlcv WHERE code='999999'").fetchone()[:2] == (hist_dates[-1], 50000)


def test_weekend_int32_volume_preservation_reconcile_and_closing_promote(tmp_path):
    """2026-12-19/20 주말 실운영 장애 회귀:
    1) is_quote_date_compatible_for_bar / is_closing_quote_for_bar: 당일·주말(토/일)·익영업일 09:00 미만 허용, 평일 09:00 이후 차단.
    2) upsert_ohlcv_batch: 이미 보정된 64비트 거래량(>INT32_MAX)을 동일 종가 INT32_MAX(2,147,483,647)로 덮어쓰지 않음.
    3) reconcile_int32_capped_volumes: 주말(일 09:03)·월 장전(05:45) symbols로 금요일 252670 보정, 월 09:03 장중에는 보정 차단.
    4) 주말 symbols(2026-12-20T09:03:07) + 금요일 일봉(2026-12-18) 505종목 전체 분석·승격(is_intraday_snapshot=False) 성공."""
    from datetime import date, timedelta
    from krx_desk import analyzer, collector, db, run_daily

    # 1) Date compatibility helper matrix
    assert db.is_quote_date_compatible_for_bar("2026-12-18", "2026-12-18T09:03:00") is True
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-18T09:03:00") is False
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-18T15:46:00") is True
    assert db.is_quote_date_compatible_for_bar("2026-12-18", "2026-12-19T09:03:00") is True
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-19T09:03:00") is True
    assert db.is_quote_date_compatible_for_bar("2026-12-18", "2026-12-20T09:03:07") is True
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-20T09:03:07") is True
    assert db.is_quote_date_compatible_for_bar("2026-12-18", "2026-12-21T05:45:00") is True
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-21T05:45:00") is True
    assert db.is_quote_date_compatible_for_bar("2026-12-18", "2026-12-21T09:03:00") is False
    assert db.is_closing_quote_for_bar("2026-12-18", "2026-12-21T09:03:00") is False
    assert db.is_quote_date_compatible_for_bar("2026-12-15", "2026-12-16T08:30:00") is True
    assert db.is_quote_date_compatible_for_bar("2026-12-15", "2026-12-16T09:27:00") is False

    # 2) upsert_ohlcv_batch must NOT clobber reconciled 64-bit volume back to INT32_MAX on same close
    wdb = tmp_path / "weekend_int32.db"
    db.init_db(wdb)
    db.upsert_ohlcv_batch([("252670", "2026-12-18", 110, 112, 105, 110, 6_228_183_117)], db_path=wdb)
    db.upsert_ohlcv_batch([("252670", "2026-12-18", 110, 112, 105, 110, 2_147_483_647)], db_path=wdb)
    with db.get_conn(wdb) as conn:
        assert conn.execute("SELECT volume FROM daily_ohlcv WHERE code='252670' AND trade_date='2026-12-18'").fetchone()[0] == 6_228_183_117

    # 3) reconcile_int32_capped_volumes: blocks post-09:00 Monday, fixes Sunday & pre-09:00 Monday
    with db.get_conn(wdb) as conn:
        conn.execute("UPDATE daily_ohlcv SET volume = 2147483647 WHERE code='252670' AND trade_date='2026-12-18'")
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("252670", "KODEX 200선물인버스2X", "ETF", "ETF·국내지수", 110, 0.0, 500_000_000_000, 6_228_183_117, 679_444_000_000, 1, "2026-12-21T09:03:00"),
        )
    assert collector.reconcile_int32_capped_volumes(db_path=wdb) == 0

    with db.get_conn(wdb) as conn:
        conn.execute("UPDATE symbols SET updated_at = '2026-12-20T09:03:07' WHERE code='252670'")
    assert collector.reconcile_int32_capped_volumes(db_path=wdb) == 1
    with db.get_conn(wdb) as conn:
        assert conn.execute("SELECT volume FROM daily_ohlcv WHERE code='252670' AND trade_date='2026-12-18'").fetchone()[0] == 6_228_183_117

    # 4) Full 505-symbol weekend analysis + _promote_release with Sunday updated_at & Friday as_of_date
    promo_db = tmp_path / "weekend_promo.db"
    db.init_db(promo_db)
    # 30 consecutive trading dates ending Friday 2026-12-18
    tdates = []
    cur = date(2026, 12, 18)
    while len(tdates) < 30:
        if cur.weekday() < 5:
            tdates.append(cur.isoformat())
        cur -= timedelta(days=1)
    tdates.reverse()

    codes = ["252670"] + [f"{500000 + i:06d}" for i in range(504)]
    sym_payload = []
    ohlcv_payload = []
    fin_payload = []
    # 30-bar realistic rebound curve: 13000 peak -> dip to 8800 -> higher low 9100 -> bounce to 10000
    rebound_closes = (
        [13000, 12800, 12500, 12200, 11800, 11400, 11000, 10600, 10200, 9800]
        + [9500, 9200, 9000, 8800, 8950, 9100, 9250, 9150, 9100, 9200]
        + [9300, 9400, 9500, 9600, 9700, 9750, 9800, 9850, 9920, 10000]
    )
    for idx, c in enumerate(codes):
        is_etf = 1 if c == "252670" else 0
        cl = 110 if is_etf else 10000
        vol = 6_228_183_117 if is_etf else 150_000
        tval = 679_444_000_000 if is_etf else 1_500_000_000
        sym_payload.append((c, "KODEX 200선물인버스2X" if is_etf else f"주말종목{idx}", "ETF" if is_etf else "KOSPI", "ETF·국내지수" if is_etf else "반도체", cl, 0.81 if not is_etf and idx <= 40 else 0.5, 500_000_000_000, vol, tval, is_etf, "2026-12-20T09:03:07"))
        if not is_etf and idx <= 40:
            fin_payload.append((c, "반도체", 12.0, 1.1, 15.0, 60.0, 10.0, 500, 400, 350, 1.5, "2025.12", "확정", "", "naver", "2026-12-18T15:46:00"))
        for k_d, d in enumerate(tdates):
            if not is_etf and idx <= 40:
                rc = rebound_closes[k_d]
                rv = 260_000 if k_d >= 27 else 150_000
                ohlcv_payload.append((c, d, rc - 50, rc + 100, rc - 100, rc, rv))
            else:
                ohlcv_payload.append((c, d, cl, cl + 2 if is_etf else cl + 100, cl - 5 if is_etf else cl - 100, cl, vol))
    with db.get_conn(promo_db) as conn:
        conn.executemany(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            sym_payload,
        )
        conn.executemany(
            "INSERT INTO financials(code, sector, per, pbr, roe, debt_ratio, revenue_yoy, op_income, op_income_prev, net_income, div_yield, fin_period, fin_basis, statement_json, source, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            fin_payload,
        )
    db.upsert_ohlcv_batch(ohlcv_payload, db_path=promo_db)

    st_dir = tmp_path / "releases" / "run_200_20261220_090300"
    st_dir.mkdir(parents=True, exist_ok=True)
    snap = analyzer.run_full_analysis(
        macro_data={"updated_at": "2026-12-20 09:03", "indices": [], "breadth": {}},
        db_path=promo_db,
        write_outputs=True,
        output_dir=st_dir,
        commit_rankings=False,
        run_id=200,
    )
    assert snap["meta"]["as_of_date"] == "2026-12-18"
    assert snap["meta"]["is_intraday_snapshot"] is False
    (st_dir / "briefing.json").write_text('{"date": "2026-12-20", "hot_topics": []}', encoding="utf-8")
    manifest = run_daily._promote_release(
        st_dir,
        tmp_path / "latest",
        run_id=200,
        as_of_date="2026-12-18",
        snapshot=snap,
        db_path=promo_db,
    )
    assert manifest["run_id"] == 200
    assert manifest["analyzed_count"] == 505


def test_nxt_aftermarket_lag_catchup_today_only(tmp_path, monkeypatch):
    """15:35~20:00 NXT 애프터마켓 지연 일봉 보완이 당일 봉만 안전하게 따라잡고 과거 봉(리베이스 영역)은 절대 건드리지 않음을 검증."""
    from krx_desk import collector, db

    cdb = tmp_path / "nxt_catchup.db"
    db.init_db(cdb)
    with db.get_conn(cdb) as conn:
        conn.execute(
            "INSERT INTO symbols(code, name, market, sector, close, change_pct, market_cap, volume, trading_value, is_etf, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("005930", "삼성전자", "KOSPI", "반도체", 70100, 1.0, 400_000_000_000_000, 100_500, 7_045_050_000, 0, "2026-12-17T19:14:00"),
        )
    db.upsert_ohlcv_batch(
        [
            ("005930", "2026-12-16", 69000, 69500, 68800, 69400, 90_000),
            ("005930", "2026-12-17", 69500, 70200, 69400, 70000, 100_100),
        ],
        db_path=cdb,
    )

    def _fake_fc(code, count=5):
        assert code == "005930"
        return [
            # Attempt to alter prior day 2026-12-16 MUST be ignored by catchup_lagging_closing_ohlcv!
            ("005930", "2026-12-16", 1000, 1000, 1000, 1000, 1),
            ("005930", "2026-12-17", 69500, 70200, 69400, 70100, 100_600),
        ]

    monkeypatch.setattr(collector, "fetch_fchart_ohlcv", _fake_fc)
    stats = collector.catchup_lagging_closing_ohlcv(db_path=cdb, today_iso="2026-12-17", wait_sec=0.0, workers=1)
    assert stats == {"checked": 1, "caught_up": 1, "remaining": 0, "passes": 1}
    with db.get_conn(cdb) as conn:
        assert tuple(conn.execute("SELECT close, volume FROM daily_ohlcv WHERE code='005930' AND trade_date='2026-12-17'").fetchone()) == (70100, 100_600)
        assert tuple(conn.execute("SELECT close, volume FROM daily_ohlcv WHERE code='005930' AND trade_date='2026-12-16'").fetchone()) == (69400, 90_000)
