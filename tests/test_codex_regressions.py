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

    # Case 3: Fallback daily candle WITHOUT localDate -> MUST clear intraday trade_date (never mix 12/03!)
    class _FakeSessNoDate(_FakeSess):
        def get(self, url, timeout=10):
            if "chart/foreign/index" in url:
                return _FakeResp({"priceInfos": [{"closePrice": 100.0}, {"closePrice": 108.0}]})
            return super().get(url, timeout)

    monkeypatch.setattr(collector, "_session", lambda: _FakeSessNoDate(None))
    out_nodate = collector.fetch_macro_and_breadth()["indices"][0]
    assert out_nodate["close"] == 108.0
    assert out_nodate["trade_date"] == ""
    assert "날짜 미확인" in out_nodate["observed_at"]


def test_p0_3_atomic_promote_rejects_broken_json_misplaced_shard_and_preserves_db_on_rollback(tmp_path, monkeypatch):
    """P0-3: 깨진 briefing JSON 거부, 잘못된 샤드 버킷 거부, 2차 rename 실패 시 파일+DB 랭킹+외부 포인터 전원 롤백."""
    tdb = tmp_path / "promo.db"
    db.init_db(tdb)
    old_top = [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]
    new_top = [{"code": "000660", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 200000, "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체"}]
    db.save_rankings("2026-12-04", "top30", old_top, db_path=tdb)
    db.save_rankings("2026-12-04", "top100", old_top, db_path=tdb)

    latest = tmp_path / "latest"
    latest.mkdir(parents=True)
    (latest / "marker.txt").write_text("OLD_GEN", encoding="utf-8")
    (latest / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": 1}}), encoding="utf-8")

    def _make_stage(name: str, code: str = "000660", bad_briefing: bool = False, wrong_bucket: bool = False, miss_63: bool = False):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        real_bkt = analyzer.detail_bucket(code)
        place_bkt = ("00" if real_bkt != "00" else "01") if wrong_bucket else real_bkt
        limit = 63 if miss_63 else 64
        for i in range(limit):
            bkey = f"{i:02d}"
            body = {code: {"code": code}} if bkey == place_bkt else {}
            (st / "details" / f"{bkey}.json").write_text(json.dumps(body), encoding="utf-8")
        (st / "snapshot.json").write_text(json.dumps({"meta": {"analyzed_count": 1, "as_of_date": "2026-12-04"}}), encoding="utf-8")
        (st / "stocks_index.json").write_text(json.dumps({"items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code}}), encoding="utf-8")
        if bad_briefing:
            (st / "briefing.json").write_text("{broken json payload longer than ten bytes", encoding="utf-8")
        else:
            (st / "briefing.json").write_text(json.dumps({"date": "2026-12-04", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        return st

    # 1) Missing 63.json -> rejected
    with pytest.raises(RuntimeError, match="details/63.json"):
        run_daily._promote_release(_make_stage("r_miss", miss_63=True), latest, run_id=2, as_of_date="2026-12-04", db_path=tdb)

    # 2) Broken briefing JSON (>10 bytes) -> rejected
    with pytest.raises(RuntimeError, match="JSON 문법 오류"):
        run_daily._promote_release(_make_stage("r_badjson", bad_briefing=True), latest, run_id=3, as_of_date="2026-12-04", db_path=tdb)

    # 3) Misplaced shard (code placed in wrong bucket while union set stays equal) -> rejected
    with pytest.raises(RuntimeError, match="샤드 버킷 불일치"):
        run_daily._promote_release(_make_stage("r_wrongbkt", wrong_bucket=True), latest, run_id=4, as_of_date="2026-12-04", db_path=tdb)

    # 4) Simulated 2nd rename failure -> BOTH files AND SQLite daily_rankings MUST stay on OLD_GEN (005930)!
    st_ok = _make_stage("r_fail_rename")
    orig_rename = run_daily._rename_retry
    calls = {"n": 0}

    def _flaky_rename(src: Path, dst: Path):
        calls["n"] += 1
        if calls["n"] == 2:
            raise PermissionError("Simulated Defender lock on 2nd rename")
        return orig_rename(src, dst)

    monkeypatch.setattr(run_daily, "_rename_retry", _flaky_rename)
    with pytest.raises(PermissionError):
        run_daily._promote_release(
            st_ok, latest, run_id=5, as_of_date="2026-12-04",
            snapshot={"tabs": {"top30": new_top, "top100": new_top}},
            db_path=tdb,
        )
    assert latest.exists() and (latest / "marker.txt").read_text(encoding="utf-8") == "OLD_GEN"
    # Verify DB rankings STILL hold 005930 (NOT 000660!)
    with db.get_conn(tdb) as conn:
        codes_top30 = [r["code"] for r in conn.execute("SELECT code FROM daily_rankings WHERE as_of_date='2026-12-04' AND tab='top30'").fetchall()]
    assert codes_top30 == ["005930"]
    # External pointer points to immutable prev guard (never missing during rename!)
    assert (tmp_path / "current_release.json").exists()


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

    # Incomplete OHLCV calendar (only 2 dates in daily_ohlcv) MUST return waiting even with 5 ranking rows!
    with db.get_conn(tdb2) as conn:
        conn.execute("INSERT INTO daily_ohlcv VALUES ('005930','2026-12-03',1,1,1,1,1),('005930','2026-12-04',1,1,1,1,1)")
    prev_d3, prev_map3, back3 = db.get_previous_rankings("2026-12-04", "top30", target_trading_days=5, db_path=tdb2)
    assert prev_d3 is None and prev_map3 == {} and back3 == 0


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

    # Stale fiscal period (e.g. 2020.12) must show '과거 결산기 주의'
    fin_stale = dict(fin_aekyung, fin_period="2020.12", fin_basis="확정", op_income=10, net_income=10)
    _, checks_stale = analyzer.score_financials(fin_stale, is_etf=False)
    assert "과거 결산기 주의" in [c for c in checks_stale if c["key"] == "profit"][0]["detail"]


def test_p0_6_review_requires_matching_hashes_and_rejects_hashless_or_mismatched_nested_md5(tmp_path, monkeypatch):
    """P0-6: 해시 없는 PASS 및 중첩 source_md5 불일치 리뷰는 같은 revision이라도 연결 금지."""
    cdir = tmp_path / "comics"
    d = cdir / "2026-12-03"
    d.mkdir(parents=True)
    (d / "sheet.jpg").write_bytes(b"NEW_COMIC_BYTES")
    (d / "briefing_2026-12-03.json").write_text(json.dumps({"date": "2026-12-03", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps({"date": "2026-12-03", "title": "t", "sheet_image": "/comics/2026-12-03/sheet.jpg"}), encoding="utf-8")
    (d / "ready_for_codex.json").write_text(json.dumps({"date": "2026-12-03", "revision": 4}), encoding="utf-8")

    monkeypatch.setattr(C, "COMICS_DIR", cdir)
    monkeypatch.setattr(C.comic_pipeline, "COMICS_DIR", cdir)

    # 1) Hashless review with matching revision 4 -> MUST be rejected (codex_review is None)
    (d / "codex_review_2026-12-03.json").write_text(json.dumps({"reviewed_revision": 4, "verdict": "PASS"}), encoding="utf-8")
    b1 = C.load_briefing("2026-12-03")
    assert b1 is not None and b1["codex_review"] is None

    # 2) Nested source_md5 mismatch with matching revision 4 -> MUST be rejected
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": "deadbeef", "briefing": "deadbeef"}}),
        encoding="utf-8",
    )
    b2 = C.load_briefing("2026-12-03")
    assert b2 is not None and b2["codex_review"] is None

    # 3) Matching nested source_md5 + revision 4 -> ACCEPTED
    _, s_md5 = C._file_hashes(d / "sheet.jpg")
    _, b_md5 = C._file_hashes(d / "briefing_2026-12-03.json")
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": s_md5, "briefing": b_md5}}),
        encoding="utf-8",
    )
    b3 = C.load_briefing("2026-12-03")
    assert b3 is not None and b3["codex_review"] is not None and b3["codex_review"]["verdict"] == "PASS"

    # 4) Archive briefing with internal date mismatch -> MUST return None (404)
    (d / "briefing_2026-12-03.json").write_text(json.dumps({"date": "2026-12-99", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    assert C.load_briefing("2026-12-03") is None
