"""test_codex_regressions.py — Codex 최종 재감사 지적 P0/P1 전수 회귀 테스트."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "webapp"))

from krx_desk import analyzer, collector, db, run_daily  # noqa: E402
import app as web_app  # noqa: E402
import content as C  # noqa: E402


def test_p0_2_intraday_zero_pct_preserved_and_null_atomic_fallback(monkeypatch):
    """P0-2: 정상 장중 0.0%는 절대 과거 봉(+8%)으로 덮어쓰지 않고, None일 때만 일봉으로 전체 메타 일괄 교체."""
    class _FakeResp:
        def __init__(self, data):
            self._data = data
        def json(self):
            return self._data

    class _FakeSess:
        def __init__(self, pct_val):
            self.pct_val = pct_val
        def get(self, url, timeout=10):
            if "chart/foreign/index" in url:
                return _FakeResp({
                    "priceInfos": [
                        {"localDate": "20261201", "closePrice": 100.0},
                        {"localDate": "20261202", "closePrice": 108.0},
                    ]
                })
            return _FakeResp({
                "closePrice": "110.00",
                "compareToPreviousClosePrice": "0.00" if self.pct_val == "0.00" else None,
                "fluctuationsRatio": self.pct_val,
                "localTradedAt": "2026-12-03T12:30:00-05:00",
                "marketStatus": "OPEN",
            })

    monkeypatch.setattr(
        collector,
        "MACRO_TARGETS",
        [{"id": "IXIC", "name": "나스닥", "kind": "world_index", "symbol": ".IXIC", "unit": "pt"}],
    )

    # Case 1: Genuine 0.0% flat intraday -> MUST stay 110.0 / 0.0% / 장중!
    monkeypatch.setattr(collector, "_session", lambda: _FakeSess("0.00"))
    out_zero = collector.fetch_macro_and_breadth()["indices"][0]
    assert out_zero["close"] == 110.0
    assert out_zero["change_pct"] == 0.0
    assert out_zero["session"] == "장중"
    assert out_zero["trade_date"] == "2026-12-03"

    # Case 2: Missing change_pct (None) -> atomic fallback to daily candle with 전일마감 + candle date!
    monkeypatch.setattr(collector, "_session", lambda: _FakeSess(None))
    out_null = collector.fetch_macro_and_breadth()["indices"][0]
    assert out_null["close"] == 108.0
    assert out_null["change_pct"] == 8.0
    assert out_null["trade_date"] == "2026-12-02"
    assert out_null["session"] == "전일마감"
    assert out_null["observed_at"] == "12-02 마감"


def test_p0_3_atomic_promote_rejects_missing_shard_and_rolls_back(tmp_path, monkeypatch):
    """P0-3: 샤드 1개 누락 시 승격 거부 + 2번째 rename 실패 시 기존 latest_dir 자동 롤백."""
    stage = tmp_path / "releases" / "run_2"
    latest = tmp_path / "latest"
    latest.mkdir(parents=True)
    (latest / "marker.txt").write_text("OLD_GEN", encoding="utf-8")

    # Build valid stage EXCEPT shard 63.json is missing
    stage.mkdir(parents=True)
    (stage / "details").mkdir()
    code = "005930"
    bkt = analyzer.detail_bucket(code)
    for i in range(63):  # intentionally missing 63.json
        bname = f"{i:02d}.json"
        content = {code: {"code": code}} if f"{i:02d}" == bkt else {}
        (stage / "details" / bname).write_text(json.dumps(content), encoding="utf-8")
    (stage / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": 1}}), encoding="utf-8")
    (stage / "stocks_index.json").write_text(json.dumps({"items": [{"code": code}]}), encoding="utf-8")
    (stage / "featured_details.json").write_text(json.dumps({code: {"code": code}}), encoding="utf-8")
    (stage / "briefing.json").write_text(json.dumps({"date": "2026-12-03"}), encoding="utf-8")

    with pytest.raises(RuntimeError, match="details/63.json"):
        run_daily._promote_release(stage, latest, run_id=2, as_of_date="2026-12-03")
    assert (latest / "marker.txt").read_text(encoding="utf-8") == "OLD_GEN"

    # Now add 63.json so stage is valid, but fail the 2nd rename (mirror -> latest) and confirm rollback!
    (stage / "details" / "63.json").write_text(json.dumps({code: {"code": code}} if bkt == "63" else {}), encoding="utf-8")
    orig_rename = run_daily._rename_retry
    calls = {"n": 0}

    def _flaky_rename(src: Path, dst: Path):
        calls["n"] += 1
        if calls["n"] == 2:
            raise PermissionError("Simulated Defender lock on 2nd rename")
        return orig_rename(src, dst)

    monkeypatch.setattr(run_daily, "_rename_retry", _flaky_rename)
    with pytest.raises(PermissionError):
        run_daily._promote_release(stage, latest, run_id=2, as_of_date="2026-12-03")
    # Rollback MUST have restored OLD_GEN cleanly!
    assert latest.exists()
    assert (latest / "marker.txt").read_text(encoding="utf-8") == "OLD_GEN"


def test_p0_4_previous_rankings_rejects_stale_month_old_history(tmp_path):
    """P0-4: 결측일이 낀 11/04 명단을 12/04 기준 '5거래일 전'으로 오표시하지 않아야 한다."""
    tdb = tmp_path / "rank_test.db"
    db.init_db(tdb)
    dummy = [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]

    # Sparse dates spanning a whole month -> must NOT match as 5 trading days ago
    for d in ("2026-11-04", "2026-11-13", "2026-11-20", "2026-11-27", "2026-12-03"):
        db.save_rankings(d, "top30", dummy, db_path=tdb)
    prev_d, prev_map, back = db.get_previous_rankings("2026-12-04", "top30", target_trading_days=5, db_path=tdb)
    assert prev_d is None and prev_map == {} and back == 0

    # Real 5 consecutive trading days within 16 calendar days -> MUST match exact 5th prior day
    tdb2 = tmp_path / "rank_ok.db"
    db.init_db(tdb2)
    for d in ("2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"):
        db.save_rankings(d, "top30", dummy, db_path=tdb2)
    prev_d2, prev_map2, back2 = db.get_previous_rankings("2026-12-04", "top30", target_trading_days=5, db_path=tdb2)
    assert prev_d2 == "2026-11-27" and "005930" in prev_map2 and back2 == 5


def test_p0_6_missing_archive_date_returns_404_and_public_briefing_allowlist():
    """P0-6: 없는 날짜 아카이브는 404 반환 + 공개 브리핑 JSON에 generator/revision/codex_review 노출 0건."""
    client = web_app.app.test_client()
    assert client.get("/comic/2026-12-01/").status_code == 404
    assert client.get("/api/briefing/2026-12-01.json").status_code == 404

    # Under STATIC_FREEZE, public briefing JSON must strip archive[*].generator / revision / codex_review
    web_app.app.config["STATIC_FREEZE"] = True
    try:
        r = client.get("/api/briefing/2026-12-03.json")
        assert r.status_code == 200
        raw = r.get_data(as_text=True)
        assert '"generator"' not in raw
        assert '"revision"' not in raw
        assert '"codex_review"' not in raw
        assert "nano_banana" not in raw
    finally:
        web_app.app.config["STATIC_FREEZE"] = False


def test_p0_8_lock_owner_token_and_alive_pid_and_refresh_origin(tmp_path):
    """P0-8: 살아 있는 PID 락은 TTL 지나도 강탈 불가 + 다른 토큰으로 해제 불가 + Origin 누락 /api/refresh 403."""
    lp = tmp_path / "batch.lock"
    lk1 = db.acquire_batch_lock(lock_path=lp, ttl_sec=1)
    assert lk1 is not None
    # Backdate lock mtime past TTL while current PID is STILL ALIVE
    old = time.time() - 3600
    os.utime(lp, (old, old))
    # Another acquire MUST fail because owner PID is alive!
    assert db.acquire_batch_lock(lock_path=lp, ttl_sec=1) is None
    # Releasing with a wrong token MUST NOT delete the live lock!
    db.release_batch_lock(db.BatchLock(lp, "wrong-token"))
    assert lp.exists()
    # Releasing with the genuine owner token succeeds
    db.release_batch_lock(lk1)
    assert not lp.exists()

    # /api/refresh without Origin/Referer and without token -> 403
    client = web_app.app.test_client()
    r_no_origin = client.post("/api/refresh", json={"fast": True})
    assert r_no_origin.status_code == 403


def test_p0_9_negative_revenue_not_labeled_revenue_growth():
    """P0-9 & P1-7: 매출 감소 + 영업이익 감소 기업(예: 애경케미칼 -11.56%)에 '매출 증가' 경고 미표시 + 기간 공란은 '기간 미확인'."""
    fin_aekyung = {
        "op_income": -102,
        "op_income_prev": 155,
        "net_income": -80,
        "revenue_yoy": -11.56,
        "roe": -2.0,
        "debt_ratio": 110.0,
        "per": None,
        "pbr": 0.6,
        "fin_period": "",
        "fin_basis": "확정",
    }
    score, checks = analyzer.score_financials(fin_aekyung, is_etf=False)
    growth_chk = [c for c in checks if c["key"] == "growth"][0]
    assert "매출 증가" not in growth_chk["detail"]
    profit_chk = [c for c in checks if c["key"] == "profit"][0]
    assert "확정" not in profit_chk["detail"]
    assert "기간 미확인" in profit_chk["detail"]
