"""test_codex_regressions.py — Codex 최종 재감사 지적 P0/P1 전수 회귀 테스트."""
from __future__ import annotations

import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import time
import uuid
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

    def _make_stage(name: str, rid: int = 2, code: str = "000660", bad_briefing: bool = False, wrong_bucket: bool = False, miss_63: bool = False):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        tag = f"run{rid}_20261204090000"
        real_bkt = analyzer.detail_bucket(code)
        place_bkt = ("00" if real_bkt != "00" else "01") if wrong_bucket else real_bkt
        limit = 63 if miss_63 else 64
        for i in range(limit):
            bkey = f"{i:02d}"
            body = {code: {"code": code, "release_tag": tag}} if bkey == place_bkt else {}
            (st / "details" / f"{bkey}.json").write_text(json.dumps(body), encoding="utf-8")
        (st / "snapshot.json").write_text(
            json.dumps({
                "meta": {"run_id": rid, "release_tag": tag, "analyzed_count": 1, "as_of_date": "2026-12-04", "market_counts": {}},
                "macro": {"updated_at": "", "indices": [], "breadth": {}},
                "sectors": [],
                "tabs": {"top30": [], "top100": [], "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
            }),
            encoding="utf-8",
        )
        (st / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "count": 1, "items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code, "release_tag": tag}}), encoding="utf-8")
        if bad_briefing:
            (st / "briefing.json").write_text("{broken json payload longer than ten bytes", encoding="utf-8")
        else:
            (st / "briefing.json").write_text(json.dumps({"date": "2026-12-04", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        return st

    # 1) Missing 63.json -> rejected
    with pytest.raises(RuntimeError, match="details/63.json"):
        run_daily._promote_release(_make_stage("r_miss", rid=2, miss_63=True), latest, run_id=2, as_of_date="2026-12-04", db_path=tdb)

    # 2) Broken briefing JSON (>10 bytes) -> rejected
    with pytest.raises(RuntimeError, match="JSON 문법 오류"):
        run_daily._promote_release(_make_stage("r_badjson", rid=3, bad_briefing=True), latest, run_id=3, as_of_date="2026-12-04", db_path=tdb)

    # 3) Misplaced shard (code placed in wrong bucket while union set stays equal) -> rejected
    with pytest.raises(RuntimeError, match="샤드 버킷 불일치"):
        run_daily._promote_release(_make_stage("r_wrongbkt", rid=4, wrong_bucket=True), latest, run_id=4, as_of_date="2026-12-04", db_path=tdb)

    # 4) Simulated 2nd rename failure -> BOTH files AND SQLite daily_rankings MUST stay on OLD_GEN (005930)!
    st_ok = _make_stage("r_fail_rename", rid=5)
    snap_ok_tabs = {
        "meta": {"run_id": 5, "release_tag": "run5_20261204090000", "analyzed_count": 1, "as_of_date": "2026-12-04", "market_counts": {}},
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": new_top, "top100": new_top, "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
    }
    (st_ok / "snapshot.json").write_text(json.dumps(snap_ok_tabs), encoding="utf-8")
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
            snapshot=snap_ok_tabs,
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
    """P0-6 & P2: 해시 없는 PASS, 중첩 source_md5 불일치, ready_for_codex 누락·오래된 SHA-256 모두 미검수 처리."""
    cdir = tmp_path / "comics"
    d = cdir / "2026-12-03"
    d.mkdir(parents=True)
    (d / "sheet.jpg").write_bytes(b"NEW_COMIC_BYTES")
    (d / "briefing_2026-12-03.json").write_text(json.dumps({"date": "2026-12-03", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps({"date": "2026-12-03", "title": "t", "sheet_image": "/comics/2026-12-03/sheet.jpg"}), encoding="utf-8")

    s_sha, s_md5 = C._file_hashes(d / "sheet.jpg")
    b_sha, b_md5 = C._file_hashes(d / "briefing_2026-12-03.json")
    ready_ok = {
        "date": "2026-12-03",
        "revision": 4,
        "comic_sha256": s_sha,
        "briefing_sha256": b_sha,
        "comic_md5": s_md5,
        "briefing_md5": b_md5,
    }
    (d / "ready_for_codex.json").write_text(json.dumps(ready_ok), encoding="utf-8")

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

    # 3) Matching nested source_md5 + revision 4 + valid ready_for_codex SHA-256 + matching date -> ACCEPTED
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"date": "2026-12-03", "reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": s_md5, "briefing": b_md5}}),
        encoding="utf-8",
    )
    b3 = C.load_briefing("2026-12-03")
    assert b3 is not None and b3["codex_review"] is not None and b3["codex_review"]["verdict"] == "PASS"

    # 3b) P2: Mismatched codex_review.date even when hashes + revision + ready_for_codex ALL match -> MUST be rejected!
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"date": "2026-12-02", "reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": s_md5, "briefing": b_md5}}),
        encoding="utf-8",
    )
    b3_bad_date = C.load_briefing("2026-12-03")
    assert b3_bad_date is not None and b3_bad_date["codex_review"] is None
    # Restore valid date before testing stale/missing ready_for_codex
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"date": "2026-12-03", "reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": s_md5, "briefing": b_md5}}),
        encoding="utf-8",
    )

    # 4) Stale ready_for_codex SHA-256 even when codex_review matches disk -> MUST be rejected
    (d / "ready_for_codex.json").write_text(
        json.dumps({**ready_ok, "comic_sha256": "0" * 64}),
        encoding="utf-8",
    )
    b4 = C.load_briefing("2026-12-03")
    assert b4 is not None and b4["codex_review"] is None

    # 5) Deleted ready_for_codex.json even when codex_review matches disk -> MUST be rejected
    (d / "ready_for_codex.json").unlink()
    b5 = C.load_briefing("2026-12-03")
    assert b5 is not None and b5["codex_review"] is None

    # 6) Archive briefing with internal date mismatch -> MUST return None (404)
    (d / "briefing_2026-12-03.json").write_text(json.dumps({"date": "2026-12-99", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
    assert C.load_briefing("2026-12-03") is None


def test_p0_3_single_transaction_rankings_and_pointer_failure_zero_split_brain(tmp_path, monkeypatch):
    """P0-3: TOP100 저장 실패·외부 활성 포인터 교체 실패·포인터 교체 직후 재시작 모두에서 웹·latest·DB TOP30·TOP100 세대 완전 일치."""
    tdb = tmp_path / "krx_desk.db"
    db.init_db(tdb)
    latest = tmp_path / "latest"

    old_top = [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]
    new_top = [{"code": "000660", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 200000, "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체"}]

    def _build_stage(name: str, code: str, tabs: dict, rid: int = 1):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        bkt = analyzer.detail_bucket(code)
        tag = f"run{rid}_20261204090000"
        for i in range(64):
            bkey = f"{i:02d}"
            (st / "details" / f"{bkey}.json").write_text(
                json.dumps({code: {"code": code, "release_tag": tag}} if bkey == bkt else {}),
                encoding="utf-8",
            )
        full_tabs = {"weekly_changes": [], "watch_candidates": [], "etf_rebound": [], **tabs}
        snap = {
            "meta": {"run_id": rid, "release_tag": tag, "analyzed_count": 1, "as_of_date": "2026-12-04", "market_counts": {}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": full_tabs,
        }
        (st / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (st / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "count": 1, "items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code, "release_tag": tag}}), encoding="utf-8")
        (st / "briefing.json").write_text(json.dumps({"date": "2026-12-04", "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        return st, snap

    def _read_all_observers():
        monkeypatch.setattr(C, "DATA_DIR", tmp_path)
        monkeypatch.setattr(C, "LATEST_DIR", latest)
        web_snap = C.load_snapshot()
        web_top30 = web_snap["tabs"]["top30"][0]["code"]
        latest_snap = json.loads((latest / "snapshot.json").read_text(encoding="utf-8"))
        latest_top30 = latest_snap["tabs"]["top30"][0]["code"]
        with db.get_conn(tdb) as conn:
            db_t30 = [r["code"] for r in conn.execute("SELECT code FROM daily_rankings WHERE as_of_date='2026-12-04' AND tab='top30' ORDER BY rank_pos").fetchall()]
            db_t100 = [r["code"] for r in conn.execute("SELECT code FROM daily_rankings WHERE as_of_date='2026-12-04' AND tab='top100' ORDER BY rank_pos").fetchall()]
        act_t30 = list(db.get_active_rankings("2026-12-04", "top30", db_path=tdb, data_dir=tmp_path).keys())
        act_t100 = list(db.get_active_rankings("2026-12-04", "top100", db_path=tdb, data_dir=tmp_path).keys())
        return web_top30, latest_top30, db_t30, db_t100, act_t30, act_t100

    # Promote baseline run_id=1 (005930)
    st1, snap1 = _build_stage("run_1", "005930", {"top30": old_top, "top100": old_top}, rid=1)
    run_daily._promote_release(st1, latest, run_id=1, as_of_date="2026-12-04", snapshot=snap1, db_path=tdb)
    assert _read_all_observers() == ("005930", "005930", ["005930"], ["005930"], ["005930"], ["005930"])

    # Fault 1: Crash mid-TOP100 inside staging transaction (invalid rank on top100 after valid top30!)
    bad_top100 = [{"code": "000660", "rank": "NOT_AN_INT", "fin_score": 4, "rebound_score": 5, "close": 200000}]
    st2, snap2_bad = _build_stage("run_2_bad100", "000660", {"top30": new_top, "top100": bad_top100}, rid=2)
    with pytest.raises(ValueError):
        run_daily._promote_release(st2, latest, run_id=2, as_of_date="2026-12-04", snapshot=snap2_bad, db_path=tdb)
    # EVERY observer (Web, latest/, DB TOP30, DB TOP100, active_rankings) MUST remain 005930!
    assert _read_all_observers() == ("005930", "005930", ["005930"], ["005930"], ["005930"], ["005930"])
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 2").fetchone()[0] == 0

    # Fault 2: Fail final external pointer replace (tmp_ptr.replace(ext_pointer_path))
    st3, snap3 = _build_stage("run_3_failptr", "000660", {"top30": new_top, "top100": new_top}, rid=3)
    orig_replace = Path.replace

    def _fail_ext_ptr(self: Path, target: Path):
        if Path(target).name == "current_release.json":
            raise PermissionError("Simulated pointer replace failure")
        return orig_replace(self, target)

    monkeypatch.setattr(Path, "replace", _fail_ext_ptr)
    with pytest.raises(PermissionError):
        run_daily._promote_release(st3, latest, run_id=3, as_of_date="2026-12-04", snapshot=snap3, db_path=tdb)
    monkeypatch.setattr(Path, "replace", orig_replace)
    # EVERY observer MUST have rolled back cleanly to 005930 (including latest/ and both DB tabs!)
    assert _read_all_observers() == ("005930", "005930", ["005930"], ["005930"], ["005930"], ["005930"])

    # Fault 3: Simulated crash AFTER pointer flip BEFORE commit_release_rankings runs -> restart auto-converges!
    st4, snap4 = _build_stage("run_4_crash_post_ptr", "000660", {"top30": new_top, "top100": new_top}, rid=4)
    orig_commit = db.commit_release_rankings

    def _crash_after_ptr(*args, **kwargs):
        raise RuntimeError("Simulated hard crash right after pointer flip")

    monkeypatch.setattr(db, "commit_release_rankings", _crash_after_ptr)
    with pytest.raises(RuntimeError):
        run_daily._promote_release(st4, latest, run_id=4, as_of_date="2026-12-04", snapshot=snap4, db_path=tdb)
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)

    # Simulate fresh process restart: calling get_active_rankings / reconcile_active_release MUST converge ALL to 000660!
    assert db.reconcile_active_release(db_path=tdb, data_dir=tmp_path) == 4
    assert _read_all_observers() == ("000660", "000660", ["000660"], ["000660"], ["000660"], ["000660"])


def test_p1_watcher_recovery_missing_run_id_and_commit_ancestry_superseded(tmp_path):
    """P1: 워처 기대 run_id=0 push 차단, push 전 예산·pending 원자 예약, 후속 판본 커밋 조상 검증 기반 superseded 전환."""
    if os.name != "nt":
        pytest.skip("Windows PowerShell watcher test")

    # Build isolated temp git repo with copied watcher + mock run_daily/publish scripts
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "data" / "latest").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "watch_refresh_sensor.ps1", repo / "scripts" / "watch_refresh_sensor.ps1")

    def _git(*args):
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
        return r.stdout.strip()

    _git("init", "-b", "todaykospi")
    _git("config", "user.email", "test@local")
    _git("config", "user.name", "Test")
    (repo / "seed.txt").write_text("base\n", encoding="utf-8")
    _git("add", "-A")
    _git("commit", "-m", "base")

    push_log = repo / "push_count.txt"
    (repo / "scripts" / "run_daily.ps1").write_text("param([switch]$Fast)\nexit 0\n", encoding="utf-8")
    # Mock publish script commits a new file using passed -Message provenance tag and records pre-push state snapshot!
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        f"""
param([string]$Message = 'mock deploy')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Copy-Item (Join-Path $root 'data\\sensor_state.json') (Join-Path $root 'state_during_publish.json') -Force
Add-Content (Join-Path $root 'push_count.txt') 'push'
Set-Content (Join-Path $root 'deploy_marker.txt') ([guid]::NewGuid().ToString())
git -C $root add deploy_marker.txt | Out-Null
git -C $root commit -m $Message | Out-Null
exit 0
""",
        encoding="utf-8",
    )

    mock_state = {
        "signal": {"enabled": True, "requested_at": 1796400100},
        "release": {"run_id": 22},
        "signal_hits": 0,
    }

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            if self.path.startswith("/api/refresh-signal"):
                mock_state["signal_hits"] += 1
                body = json.dumps(mock_state["signal"]).encode("utf-8")
            elif self.path.startswith("/api/release.json"):
                body = json.dumps(mock_state["release"]).encode("utf-8")
            else:
                self.send_response(404)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    mutex_name = f"Local\\KRXWatcherTest_{uuid.uuid4().hex}"

    def _run_once():
        return subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                "-SignalUrl",
                f"http://127.0.0.1:{port}/api/refresh-signal",
                "-ReleaseUrl",
                f"http://127.0.0.1:{port}/api/release.json",
                "-PollSeconds",
                "1",
                "-ConfirmAttempts",
                "1",
                "-ConfirmIntervalSeconds",
                "0",
                "-MaxMismatchChecks",
                "3",
                "-MutexName",
                mutex_name,
                "-AllowOffHours",
                "-Once",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )

    def _read_state():
        return json.loads((repo / "data" / "sensor_state.json").read_text(encoding="utf-8-sig"))

    try:
        # Case 1: Missing/zero expected run_id -> MUST refuse to push (0 pushes!)
        (repo / "data" / "latest" / "release.json").write_text(json.dumps({"run_id": 0}), encoding="utf-8")
        r1 = _run_once()
        assert r1.returncode == 0
        assert not push_log.exists(), "Watcher pushed despite expected run_id == 0!"
        assert _read_state()["last_resolution"] == "missing_expected_run_id"

        # Case 2: Valid run_id=23 while remote stays 22 -> pushes ONCE, persists pending & budget BEFORE push!
        (repo / "data" / "current_release.json").write_text(json.dumps({"run_id": 23}), encoding="utf-8")
        r2 = _run_once()
        assert r2.returncode == 0
        assert len(push_log.read_text(encoding="utf-8").splitlines()) == 1
        # Verify state saved on disk DURING publish ALREADY recorded pending & budget=1!
        st_during = json.loads((repo / "state_during_publish.json").read_text(encoding="utf-8-sig"))
        assert st_during["day_publishes"] == 1
        assert st_during["pending_run_id"] == 23
        assert st_during["pending_req"] == 1796400100
        assert st_during["pending_status"] == "pushing"

        st_after = _read_state()
        c23 = st_after["pending_commit"]
        assert len(c23) == 40
        assert st_after["pending_status"] == "verifying"
        assert st_after["last_handled_req"] == 0

        # Case 3: Public jumps to run_id=24 WITHOUT commit ancestry proof -> MUST NOT mark completed!
        mock_state["release"] = {"run_id": 24}
        hits_before = mock_state["signal_hits"]
        r3 = _run_once()
        assert r3.returncode == 0
        st3 = _read_state()
        assert st3["last_handled_req"] == 0, "Must NOT mark complete solely because 24 > 23!"
        assert st3["pending_mismatch_checks"] == 1
        assert len(push_log.read_text(encoding="utf-8").splitlines()) == 1

        # Case 4: Create descendant commit C24 on top of C23 and publish run_id=24 with base_commit=C23 -> superseded + immediate signal poll!
        (repo / "next_release.txt").write_text("run24\n", encoding="utf-8")
        _git("add", "next_release.txt")
        _git("commit", "-m", "run 24")
        c24 = _git("rev-parse", "HEAD")
        mock_state["release"] = {"run_id": 24, "base_commit": c23, "commit": c24}
        hits_before_sup = mock_state["signal_hits"]
        r4 = _run_once()
        assert r4.returncode == 0
        st4 = _read_state()
        assert st4["last_handled_req"] == 1796400100
        assert st4["last_resolution"] == "superseded"
        assert st4["superseded_by_run_id"] == 24
        assert st4["pending_run_id"] == 0
        assert mock_state["signal_hits"] > hits_before_sup, "Watcher must immediately resume polling signals after superseded!"
        assert len(push_log.read_text(encoding="utf-8").splitlines()) == 1
    finally:
        srv.shutdown()
        srv.server_close()


def test_p1_faq_kv_concurrency_legacy_delete_and_1001_scale():
    """P1: functions/api/faq.js 실동작 검증 (초당 1회 키 제한 동시 답글 201/201, 구형 글 삭제 비부활, 201·1,001건 페이지네이션)."""
    harness = ROOT / "tests" / "faq_kv_harness.mjs"
    if shutil.which("node"):
        cmd = ["node", str(harness)]
    elif os.name == "nt" and shutil.which("wsl"):
        wsl_path = "/mnt/" + harness.drive[0].lower() + harness.as_posix()[2:]
        probe = subprocess.run(["wsl", "-e", "bash", "-lc", "which node"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if probe.returncode != 0:
            pytest.skip("Node.js runtime unavailable")
        cmd = ["wsl", "-e", "bash", "-lc", f"node '{wsl_path}'"]
    else:
        pytest.skip("Node.js runtime unavailable")

    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, check=False)
    assert res.returncode == 0, f"FAQ KV harness failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    assert "ALL_FAQ_KV_HARNESS_TESTS_PASSED" in res.stdout


def test_p2_breadth_bar_title_synced_on_live_update():
    """P2: 시장 폭 실시간 갱신 시 barWrap.title 동기화 및 결측 시 title 속성 제거 확인."""
    js_src = (ROOT / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    html_src = (ROOT / "webapp" / "templates" / "home.html").read_text(encoding="utf-8")
    assert 'barWrap.removeAttribute("title")' in js_src
    assert 'barWrap.title = "상승 " + fmtInt(upN)' in js_src
    assert "{% if raw_tot <= 0 %} hidden{% else %} title=" in html_src


def test_p0_empty_rankings_committed_as_authoritative_zero_rows(tmp_path, monkeypatch):
    """P0: 신규 릴리스의 TOP30(또는 양 탭 모두)이 0건일 때 웹·DB·활성 조회·5거래일 이력 모두 과거 종목 없이 빈 목록을 반환."""
    tdb = tmp_path / "empty_rank.db"
    db.init_db(tdb)
    latest = tmp_path / "latest"

    old_top = [{"code": "005930", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]
    new_100 = [{"code": "000660", "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 200000, "name": "SK하이닉스", "market": "KOSPI", "sector": "반도체"}]

    # Populate 6 consecutive trading dates in daily_ohlcv so 5-trading-day history resolves 2026-11-27 for 2026-12-04
    cal_dates = ("2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04")
    with db.get_conn(tdb) as conn:
        for d in cal_dates:
            conn.execute("INSERT INTO daily_ohlcv VALUES ('005930', ?, 1, 1, 1, 1, 1)", (d,))

    def _stage(name: str, code: str, tabs: dict, run_id: int = 1, as_of: str = "2026-11-27"):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        tag = f"run{run_id}_20261127100000"
        bkt = analyzer.detail_bucket(code)
        for i in range(64):
            bkey = f"{i:02d}"
            (st / "details" / f"{bkey}.json").write_text(
                json.dumps({code: {"code": code, "release_tag": tag}} if bkey == bkt else {}),
                encoding="utf-8",
            )
        full_tabs = {"weekly_changes": [], "watch_candidates": [], "etf_rebound": [], **tabs}
        snap = {
            "meta": {"run_id": run_id, "release_tag": tag, "analyzed_count": 1, "as_of_date": as_of, "market_counts": {}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": full_tabs,
        }
        (st / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (st / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "count": 1, "items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code, "release_tag": tag}}), encoding="utf-8")
        (st / "briefing.json").write_text(json.dumps({"date": as_of, "hot_topics": [], "news": [], "youtube": []}), encoding="utf-8")
        return st, snap

    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", latest)

    # 1) Baseline run 1 on 2026-11-27 with 005930 in both tabs
    st1, snap1 = _stage("r1", "005930", {"top30": old_top, "top100": old_top}, run_id=1)
    run_daily._promote_release(st1, latest, run_id=1, as_of_date="2026-11-27", snapshot=snap1, db_path=tdb)
    assert list(db.get_active_rankings("2026-11-27", "top30", db_path=tdb, data_dir=tmp_path).keys()) == ["005930"]

    # 2) Normal publish run 2 on 2026-11-27 with EMPTY top30=[] and top100=[000660]
    st2, snap2 = _stage("r2_empty30", "000660", {"top30": [], "top100": new_100}, run_id=2)
    run_daily._promote_release(st2, latest, run_id=2, as_of_date="2026-11-27", snapshot=snap2, db_path=tdb)
    assert C.load_snapshot()["tabs"]["top30"] == []
    assert db.get_active_rankings("2026-11-27", "top30", db_path=tdb, data_dir=tmp_path) == {}
    assert list(db.get_active_rankings("2026-11-27", "top100", db_path=tdb, data_dir=tmp_path).keys()) == ["000660"]
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM daily_rankings WHERE as_of_date='2026-11-27' AND tab='top30'").fetchone()[0] == 0
        assert [r["code"] for r in conn.execute("SELECT code FROM daily_rankings WHERE as_of_date='2026-11-27' AND tab='top100'").fetchall()] == ["000660"]

    # 5-trading-day history lookup from 2026-12-04 MUST return exact date '2026-11-27' with EMPTY dict {} (NOT stale 005930!)
    prev_d, prev_map, back = db.get_previous_rankings("2026-12-04", "top30", target_trading_days=5, db_path=tdb, data_dir=tmp_path)
    assert prev_d == "2026-11-27" and prev_map == {} and back == 5

    # 3) Normal publish run 3 with BOTH tabs empty [] + simulated crash before commit -> reconcile MUST clear both tabs!
    st3, snap3 = _stage("r3_both_empty", "000660", {"top30": [], "top100": []}, run_id=3)
    orig_commit = db.commit_release_rankings
    monkeypatch.setattr(db, "commit_release_rankings", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("crash")))
    with pytest.raises(RuntimeError):
        run_daily._promote_release(st3, latest, run_id=3, as_of_date="2026-11-27", snapshot=snap3, db_path=tdb)
    monkeypatch.setattr(db, "commit_release_rankings", orig_commit)

    db.reconcile_runtime_state(db_path=tdb, data_dir=tmp_path, latest_dir=latest, hold_lock=True)
    assert db.get_active_rankings("2026-11-27", "top30", db_path=tdb, data_dir=tmp_path) == {}
    assert db.get_active_rankings("2026-11-27", "top100", db_path=tdb, data_dir=tmp_path) == {}
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM daily_rankings WHERE as_of_date='2026-11-27'").fetchone()[0] == 0


def test_p0_mirror_recovery_between_renames_and_before_pointer_flip(tmp_path, monkeypatch):
    """P0: 두 rename 사이 종료(latest 부재) 및 포인터 직전 종료(latest=신세대, 포인터=구세대) 후 재시작 시 미러·만화 입력 모두 활성 판본으로 복구."""
    from krx_desk import comic_pipeline as CP

    tdb = tmp_path / "mirror.db"
    db.init_db(tdb)
    latest = tmp_path / "latest"

    def _stage(name: str, run_id: int, market_line: str):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        code = "005930"
        tag = f"run{run_id}_20261204100000"
        bkt = analyzer.detail_bucket(code)
        for i in range(64):
            (st / "details" / f"{i:02d}.json").write_text(
                json.dumps({code: {"code": code, "release_tag": tag}} if f"{i:02d}" == bkt else {}),
                encoding="utf-8",
            )
        top = [{"code": code, "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]
        snap = {
            "meta": {"run_id": run_id, "release_tag": tag, "analyzed_count": 1, "as_of_date": "2026-12-04", "market_counts": {}},
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {"top30": top, "top100": top, "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
        }
        (st / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (st / "stocks_index.json").write_text(json.dumps({"release_tag": tag, "count": 1, "items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code, "release_tag": tag}}), encoding="utf-8")
        (st / "briefing.json").write_text(
            json.dumps({"date": "2026-12-04", "market_line": market_line, "hot_topics": [], "news": [], "youtube": []}),
            encoding="utf-8",
        )
        return st, snap

    # Promote run 23 baseline
    st23, snap23 = _stage("run_23", 23, "RUN_23_BRIEFING")
    run_daily._promote_release(st23, latest, run_id=23, as_of_date="2026-12-04", snapshot=snap23, db_path=tdb)

    # Crash Case A: killed between 1st & 2nd rename -> latest/ is completely gone, only backup dir exists
    shutil.move(str(latest), str(tmp_path / ".latest_backup_24"))
    assert not latest.exists()
    # Even BEFORE mirror repair, comic_pipeline follows active pointer -> RUN_23_BRIEFING!
    assert CP.load_active_briefing(data_dir=tmp_path, latest_dir=latest)["market_line"] == "RUN_23_BRIEFING"
    # Restart reconcile repairs latest/ AND cleans orphan backup dir
    res_a = db.reconcile_runtime_state(db_path=tdb, data_dir=tmp_path, latest_dir=latest, hold_lock=True)
    assert res_a["mirror_repaired"] is True
    assert (latest / "release.json").exists()
    assert json.loads((latest / "release.json").read_text(encoding="utf-8"))["run_id"] == 23
    assert json.loads((latest / "briefing.json").read_text(encoding="utf-8"))["market_line"] == "RUN_23_BRIEFING"

    # Crash Case B: killed AFTER mirror swap to run 24, BEFORE current_release.json flipped (pointer still 23, latest=24)
    st24, _ = _stage("run_24", 24, "RUN_24_UNCOMMITTED")
    (st24 / "release.json").write_text(json.dumps({"run_id": 24, "as_of_date": "2026-12-04"}), encoding="utf-8")
    (st24 / "current.json").write_text(json.dumps({"run_id": 24, "release_dir": "run_24"}), encoding="utf-8")
    shutil.rmtree(latest)
    shutil.copytree(st24, latest)
    assert json.loads((latest / "release.json").read_text(encoding="utf-8"))["run_id"] == 24
    # Active briefing reader STILL sees RUN_23_BRIEFING, and restart reconcile rolls latest/ back to run 23!
    assert CP.load_active_briefing(data_dir=tmp_path, latest_dir=latest)["market_line"] == "RUN_23_BRIEFING"
    res_b = db.reconcile_runtime_state(db_path=tdb, data_dir=tmp_path, latest_dir=latest, hold_lock=True)
    assert res_b["mirror_repaired"] is True
    assert json.loads((latest / "release.json").read_text(encoding="utf-8"))["run_id"] == 23
    assert json.loads((latest / "briefing.json").read_text(encoding="utf-8"))["market_line"] == "RUN_23_BRIEFING"


def test_p1_watcher_reservation_lock_unrelated_head_and_31min_delay(tmp_path):
    """P1: 워처 상태 저장 실패 시 push 0회, 무관한 HEAD 오인 차단, 31분 지연 시 동일 요청 재발행 0회."""
    if os.name != "nt":
        pytest.skip("Windows PowerShell watcher test")

    repo = tmp_path / "repo_edge"
    (repo / "scripts").mkdir(parents=True)
    (repo / "data" / "latest").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "watch_refresh_sensor.ps1", repo / "scripts" / "watch_refresh_sensor.ps1")

    def _git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip()

    _git("init", "-b", "todaykospi")
    _git("config", "user.email", "test@local")
    _git("config", "user.name", "Test")
    (repo / "seed.txt").write_text("base\n", encoding="utf-8")
    _git("add", "-A")
    _git("commit", "-m", "base")
    c_base = _git("rev-parse", "HEAD")

    push_log = repo / "push_count.txt"
    (repo / "scripts" / "run_daily.ps1").write_text("param([switch]$Fast)\nexit 0\n", encoding="utf-8")
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        "param([string]$Message='')\n$root = Split-Path -Parent $PSScriptRoot\nAdd-Content (Join-Path $root 'push_count.txt') 'push'\nexit 0\n",
        encoding="utf-8",
    )
    (repo / "data" / "current_release.json").write_text(json.dumps({"run_id": 23}), encoding="utf-8")

    mock_state = {"signal": {"enabled": True, "requested_at": 1796400200}, "release": {"run_id": 22}}

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            payload = mock_state["signal"] if self.path.startswith("/api/refresh-signal") else mock_state["release"]
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mutex_name = f"Local\\KRXWatcherEdge_{uuid.uuid4().hex}"

    def _run_once():
        return subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                "-SignalUrl", f"http://127.0.0.1:{port}/api/refresh-signal",
                "-ReleaseUrl", f"http://127.0.0.1:{port}/api/release.json",
                "-PollSeconds", "1", "-ConfirmAttempts", "1", "-ConfirmIntervalSeconds", "0",
                "-MaxMismatchChecks", "3", "-MutexName", mutex_name, "-AllowOffHours", "-Once",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, check=False,
        )

    state_file = repo / "data" / "sensor_state.json"
    try:
        # Case 1: Lock sensor_state.json as a directory so atomic Move-Item fails -> MUST abort BEFORE publisher (0 pushes)!
        state_file.mkdir(parents=True)
        r_lock = _run_once()
        assert r_lock.returncode != 0
        assert not push_log.exists(), "Publisher was called despite state reservation save failure!"
        state_file.rmdir()

        # Case 2: Crash during 'pushing' BEFORE deploy commit + unrelated commit advances HEAD -> MUST NOT attribute unrelated commit!
        (repo / "unrelated.txt").write_text("docs only\n", encoding="utf-8")
        _git("add", "unrelated.txt")
        _git("commit", "-m", "unrelated docs change")
        c_unrelated = _git("rev-parse", "HEAD")
        now_ep = int(time.time())
        state_file.write_text(
            json.dumps({
                "last_handled_req": 0,
                "last_pushed_req": 1796400200,
                "last_pushed_run_id": 23,
                "last_pushed_commit": "",
                "last_publish_epoch": now_ep - 60,
                "pending_req": 1796400200,
                "pending_run_id": 23,
                "pending_base_commit": c_base,
                "pending_commit": "",
                "pending_status": "pushing",
                "pending_started_epoch": now_ep - 60,
                "pending_mismatch_checks": 0,
                "budget_month": time.strftime("%Y-%m"),
                "month_publishes": 1,
                "budget_day": time.strftime("%Y-%m-%d"),
                "day_publishes": 1,
            }),
            encoding="utf-8",
        )
        mock_state["release"] = {"run_id": 24, "commit": c_unrelated}
        r_unrel = _run_once()
        assert r_unrel.returncode == 0
        st_unrel = json.loads(state_file.read_text(encoding="utf-8-sig"))
        assert st_unrel["last_handled_req"] == 0, "Unrelated HEAD commit was falsely treated as completed!"
        assert st_unrel["pending_commit"] == ""
        assert not push_log.exists()

        # Case 3: 31-minute delayed rollout for the SAME request -> MUST NOT trigger a 2nd push; only checks remote release!
        mock_state["release"] = {"run_id": 22}
        state_file.write_text(
            json.dumps({
                "last_handled_req": 0,
                "last_pushed_req": 1796400200,
                "last_pushed_run_id": 23,
                "last_pushed_commit": c_base,
                "last_publish_epoch": now_ep - 31 * 60,
                "pending_req": 1796400200,
                "pending_run_id": 23,
                "pending_base_commit": c_base,
                "pending_commit": c_base,
                "pending_status": "verifying",
                "pending_started_epoch": now_ep - 31 * 60,
                "pending_mismatch_checks": 0,
                "budget_month": time.strftime("%Y-%m"),
                "month_publishes": 1,
                "budget_day": time.strftime("%Y-%m-%d"),
                "day_publishes": 1,
            }),
            encoding="utf-8",
        )
        # First poll hits 31m timeout -> clears pending loop guard, falls through to signal check -> 0 pushes!
        assert _run_once().returncode == 0
        # Second poll while remote is STILL 22 -> STILL 0 pushes!
        assert _run_once().returncode == 0
        assert not push_log.exists(), "Duplicate push triggered for same request after 31m delay!"
        # Third poll when remote finally reaches 23 -> marks last_handled_req=1796400200 with 0 pushes!
        mock_state["release"] = {"run_id": 23}
        assert _run_once().returncode == 0
        st_done = json.loads(state_file.read_text(encoding="utf-8-sig"))
        assert st_done["last_handled_req"] == 1796400200
        assert not push_log.exists()
    finally:
        srv.shutdown()
        srv.server_close()


def test_p1_local_flask_faq_idempotency_and_201_sql_lookup(tmp_path, monkeypatch):
    """P1: 로컬 Flask FAQ 동일 request_id 재시도 중복 0건 + 201건(미해결 200 + 최신 해결 1) 단건 200·총수 201 확인."""
    tdb = tmp_path / "faq_local.db"
    db.init_db(tdb)
    monkeypatch.setattr(web_app, "DB_PATH", tdb)

    client = web_app.app.test_client()
    hdrs = {"Origin": "http://localhost"}

    # 1) Same request_id sequential retry on note -> 201 then 200 idempotent, ONLY 1 row stored!
    r1 = client.post("/api/faq", json={"kind": "question", "body": "로컬 멱등 원글", "request_id": "local_note_req_1"}, headers=hdrs)
    r2 = client.post("/api/faq", json={"kind": "question", "body": "로컬 멱등 원글", "request_id": "local_note_req_1"}, headers=hdrs)
    assert r1.status_code == 201 and r2.status_code == 200
    assert r2.get_json()["idempotent"] is True
    nid = r1.get_json()["note"]["id"]
    assert r2.get_json()["note"]["id"] == nid

    # Same request_id sequential retry on reply -> 201 then 200 idempotent, ONLY 1 reply stored!
    rr1 = client.post("/api/faq", json={"action": "reply", "note_id": nid, "body": "로컬 멱등 답글", "request_id": "local_rep_req_1"}, headers=hdrs)
    rr2 = client.post("/api/faq", json={"action": "reply", "note_id": nid, "body": "로컬 멱등 답글", "request_id": "local_rep_req_1"}, headers=hdrs)
    assert rr1.status_code == 201 and rr2.status_code == 200
    assert rr2.get_json()["idempotent"] is True
    assert len(client.get(f"/api/faq?id={nid}").get_json()["note"]["replies"]) == 1

    # 2) Seed 199 more open notes (=200 open) + 1 newest resolved note (=201 total)
    for i in range(199):
        db.create_faq_note("question", "home", "u", f"open {i}", db_path=tdb)
    n201 = db.create_faq_note("idea", "home", "u", "201번째 최신 해결 글", db_path=tdb)
    n201_id = n201["id"]
    r_patch = client.patch("/api/faq", json={"id": n201_id, "resolved": True}, headers=hdrs)
    assert r_patch.status_code == 200

    # List, meta, AND single-item lookup for #201 MUST all succeed with total_count=201!
    g_list = client.get("/api/faq").get_json()
    assert g_list["total_count"] == 201
    assert g_list["open_count"] == 200
    assert g_list["resolved_count"] == 1
    assert any(x["id"] == n201_id for x in g_list["items"])

    g_meta = client.get("/api/faq?meta=1").get_json()
    assert g_meta["total_count"] == 201 and g_meta["open_count"] == 200 and g_meta["resolved_count"] == 1

    g_single = client.get(f"/api/faq?id={n201_id}")
    assert g_single.status_code == 200
    assert g_single.get_json()["note"]["id"] == n201_id


def test_p1_watcher_continuous_reservation_exit_and_same_run_other_request_rejection(tmp_path):
    """P1: 상시 모드(-Once 없음) 예약 실패 시 2차 배치 0회·push 0회·자연 exit 1 + 타 요청(777)+maintenance 커밋 오인 차단."""
    if os.name != "nt":
        pytest.skip("Windows PowerShell watcher test")

    repo = tmp_path / "repo_cont"
    (repo / "scripts").mkdir(parents=True)
    (repo / "data" / "latest").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "watch_refresh_sensor.ps1", repo / "scripts" / "watch_refresh_sensor.ps1")

    def _git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip()

    _git("init", "-b", "todaykospi")
    _git("config", "user.email", "test@local")
    _git("config", "user.name", "Test")
    (repo / "seed.txt").write_text("base\n", encoding="utf-8")
    _git("add", "-A")
    _git("commit", "-m", "base")
    c_base = _git("rev-parse", "HEAD")

    batch_log = repo / "batch_count.txt"
    push_log = repo / "push_count.txt"
    (repo / "scripts" / "run_daily.ps1").write_text(
        "param([switch]$Fast)\n$root = Split-Path -Parent $PSScriptRoot\nAdd-Content (Join-Path $root 'batch_count.txt') 'batch'\nexit 0\n",
        encoding="utf-8",
    )
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        "param([string]$Message='')\n$root = Split-Path -Parent $PSScriptRoot\nAdd-Content (Join-Path $root 'push_count.txt') 'push'\nexit 0\n",
        encoding="utf-8",
    )
    (repo / "data" / "current_release.json").write_text(json.dumps({"run_id": 23}), encoding="utf-8")

    mock_state = {"signal": {"enabled": True, "requested_at": 1796400200}, "release": {"run_id": 22}}

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            payload = mock_state["signal"] if self.path.startswith("/api/refresh-signal") else mock_state["release"]
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mutex_name = f"Local\\KRXWatcherCont_{uuid.uuid4().hex}"

    state_file = repo / "data" / "sensor_state.json"
    try:
        # 1) Continuous mode (NO -Once!) with unwritable sensor_state.json -> MUST exit 1 naturally, 1st batch only, 0 pushes!
        state_file.mkdir(parents=True)
        r_cont = subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                "-SignalUrl", f"http://127.0.0.1:{port}/api/refresh-signal",
                "-ReleaseUrl", f"http://127.0.0.1:{port}/api/release.json",
                "-PollSeconds", "1", "-ConfirmAttempts", "1", "-ConfirmIntervalSeconds", "0",
                "-MutexName", mutex_name, "-AllowOffHours",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15, check=False,
        )
        assert r_cont.returncode == 1, f"Expected natural exit 1 in continuous mode, got {r_cont.returncode}"
        assert len(batch_log.read_text(encoding="utf-8").splitlines()) == 1, "Continuous mode must NOT enter a 2nd batch!"
        assert not push_log.exists(), "Publisher must NOT be called when reservation save fails!"
        state_file.rmdir()

        # 2) Another request (req=777) commits same run_id=23, followed by maintenance.txt-only commit -> req=200 MUST NOT be marked superseded/confirmed!
        (repo / "data" / "latest" / "release.json").write_text(json.dumps({"run_id": 23}), encoding="utf-8")
        _git("add", "data/latest/release.json")
        _git("commit", "-m", "deploy(todaykospi): visitor refresh [run_id=23 req=777]")
        (repo / "maintenance.txt").write_text("ops note\n", encoding="utf-8")
        _git("add", "maintenance.txt")
        _git("commit", "-m", "chore: update maintenance.txt")
        c_maint = _git("rev-parse", "HEAD")

        now_ep = int(time.time())
        state_file.write_text(
            json.dumps({
                "last_handled_req": 0,
                "last_pushed_req": 200,
                "last_pushed_run_id": 23,
                "last_pushed_commit": "",
                "last_publish_epoch": now_ep - 60,
                "pending_req": 200,
                "pending_run_id": 23,
                "pending_base_commit": c_base,
                "pending_commit": "",
                "pending_status": "pushing",
                "pending_started_epoch": now_ep - 60,
                "pending_mismatch_checks": 0,
                "budget_month": time.strftime("%Y-%m"),
                "month_publishes": 1,
                "budget_day": time.strftime("%Y-%m-%d"),
                "day_publishes": 1,
            }),
            encoding="utf-8",
        )
        mock_state["signal"] = {"enabled": True, "requested_at": 200}
        mock_state["release"] = {"run_id": 24, "base_commit": c_maint, "commit": c_maint}

        for _ in range(4):
            r_chk = subprocess.run(
                [
                    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                    "-SignalUrl", f"http://127.0.0.1:{port}/api/refresh-signal",
                    "-ReleaseUrl", f"http://127.0.0.1:{port}/api/release.json",
                    "-PollSeconds", "1", "-ConfirmAttempts", "1", "-ConfirmIntervalSeconds", "0",
                    "-MaxMismatchChecks", "3", "-MutexName", mutex_name, "-AllowOffHours", "-Once",
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15, check=False,
            )
            assert r_chk.returncode == 0
        st_final = json.loads(state_file.read_text(encoding="utf-8-sig"))
        assert st_final["last_handled_req"] == 0, "Request 200 was falsely completed via req=777/maintenance commit!"
        assert st_final["pending_commit"] == ""
        assert st_final["last_resolution"] == "external_run_observed"
        assert not push_log.exists()
    finally:
        srv.shutdown()
        srv.server_close()


def test_p0_comic_registration_preserves_published_release_checksums_and_displays_comic(tmp_path, monkeypatch):
    """P0: 만화 등록(register_comic_images)이 이미 발행된 릴리스와 미러의 4대 JSON 해시를 절대 변경하지 않으면서 화면에 정상 결합."""
    from krx_desk import comic_pipeline as CP

    tdb = tmp_path / "comic_imm.db"
    db.init_db(tdb)
    latest = tmp_path / "latest"
    comics_dir = tmp_path / "comics"
    comics_dir.mkdir(parents=True)

    code = "005930"
    bkt = analyzer.detail_bucket(code)
    st = tmp_path / "releases" / "run_26"
    st.mkdir(parents=True)
    (st / "details").mkdir()
    tag26 = "run26_20261204100000"
    for i in range(64):
        (st / "details" / f"{i:02d}.json").write_text(
            json.dumps({code: {"code": code, "release_tag": tag26}} if f"{i:02d}" == bkt else {}),
            encoding="utf-8",
        )
    top = [{"code": code, "rank": 1, "fin_score": 4, "rebound_score": 5, "close": 100000, "name": "삼성전자", "market": "KOSPI", "sector": "반도체"}]
    snap = {
        "meta": {"run_id": 26, "release_tag": tag26, "analyzed_count": 1, "as_of_date": "2026-12-04", "market_counts": {}},
        "macro": {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": [],
        "tabs": {"top30": top, "top100": top, "weekly_changes": [], "watch_candidates": [], "etf_rebound": []},
    }
    (st / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
    (st / "stocks_index.json").write_text(json.dumps({"release_tag": tag26, "count": 1, "items": [{"code": code}]}), encoding="utf-8")
    (st / "featured_details.json").write_text(json.dumps({code: {"code": code, "release_tag": tag26}}), encoding="utf-8")
    (st / "briefing.json").write_text(
        json.dumps({"date": "2026-12-04", "market_line": "코스피 5,650", "hot_topics": [], "news": [], "youtube": [], "comic": None}),
        encoding="utf-8",
    )

    manifest_rel = run_daily._promote_release(st, latest, run_id=26, as_of_date="2026-12-04", snapshot=snap, db_path=tdb)
    before_hashes = {
        fname: run_daily._sha256_file(st / fname)
        for fname in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
    }
    assert before_hashes == manifest_rel["checksums"]

    # Register a new comic sheet image via comic_pipeline.register_comic_images
    monkeypatch.setattr(CP, "DATA_DIR", tmp_path)
    monkeypatch.setattr(CP, "LATEST_DIR", latest)
    monkeypatch.setattr(CP, "COMICS_DIR", comics_dir)
    monkeypatch.setattr(C, "DATA_DIR", tmp_path)
    monkeypatch.setattr(C, "LATEST_DIR", latest)
    monkeypatch.setattr(C, "COMICS_DIR", comics_dir)

    src_sheet = tmp_path / "new_sheet.jpg"
    src_sheet.write_bytes(b"\xff\xd8\xff\xe0MOCK_JPEG_BYTES_20261204")
    CP.register_comic_images("2026-12-04", [], sheet_image=src_sheet, generator="nano_banana_6cut")

    # ALL 4 core JSON checksums in BOTH immutable release AND latest mirror MUST remain 100% unchanged!
    for base_d in (st, latest):
        for fname, exp_sha in before_hashes.items():
            assert run_daily._sha256_file(base_d / fname) == exp_sha, f"{base_d / fname} hash mutated!"

    # And webapp/content.py dynamically binds the newly registered comic on BOTH default & date-specific loads!
    b_latest = C.load_briefing()
    assert b_latest is not None and b_latest["comic"]["sheet_image"] == "/comics/2026-12-04/sheet.jpg"
    b_dated = C.load_briefing("2026-12-04")
    assert b_dated is not None and b_dated["comic"]["sheet_image"] == "/comics/2026-12-04/sheet.jpg"


def test_p1_watcher_noop_publisher_after_external_commit_marks_external_run_observed(tmp_path):
    """P1: 계속 실행 중인 워처에서 타 요청(777)+문서 커밋 선반영 후 publisher가 변경 없이 exit 0 종료해도
    문서 커밋을 자기 배포로 오인·완료하지 않고 external_run_observed와 기존 last_handled_req를 유지."""
    if os.name != "nt":
        pytest.skip("Windows PowerShell watcher test")

    repo = tmp_path / "repo_noop"
    (repo / "scripts").mkdir(parents=True)
    (repo / "data" / "latest").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "watch_refresh_sensor.ps1", repo / "scripts" / "watch_refresh_sensor.ps1")

    def _git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout.strip()

    _git("init", "-b", "todaykospi")
    _git("config", "user.email", "test@local")
    _git("config", "user.name", "Test")
    (repo / "seed.txt").write_text("base\n", encoding="utf-8")
    _git("add", "-A")
    _git("commit", "-m", "base")

    (repo / "data" / "current_release.json").write_text(json.dumps({"run_id": 28}), encoding="utf-8")
    (repo / "scripts" / "run_daily.ps1").write_text("param([switch]$Fast)\nexit 0\n", encoding="utf-8")
    # Simulate race during publish_todaykospi: another request (req=777) commits run 28 + docs commit lands,
    # then request 200's publisher sees clean tree ("변경 사항이 없습니다") and exits 0 with 0 commits of its own!
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        """
param([string]$Message = '')
$root = Split-Path -Parent $PSScriptRoot
Set-Content (Join-Path $root 'data\\latest\\release.json') '{"run_id": 28}' -Encoding UTF8
git -C $root add data/latest/release.json | Out-Null
git -C $root commit -m 'deploy(todaykospi): visitor refresh [run_id=28 req=777]' | Out-Null
Set-Content (Join-Path $root 'docs_note.txt') 'external docs update' -Encoding UTF8
git -C $root add docs_note.txt | Out-Null
git -C $root commit -m 'docs: update maintenance note' | Out-Null
Write-Host '변경 사항이 없습니다 (이미 최신 상태).'
exit 0
""",
        encoding="utf-8",
    )

    state_file = repo / "data" / "sensor_state.json"
    state_file.write_text(
        json.dumps({
            "last_handled_req": 100,
            "last_pushed_req": 100,
            "last_pushed_run_id": 27,
            "last_pushed_commit": "",
            "last_publish_epoch": 0,
            "budget_month": time.strftime("%Y-%m"),
            "month_publishes": 0,
            "budget_day": time.strftime("%Y-%m-%d"),
            "day_publishes": 0,
        }),
        encoding="utf-8",
    )

    mock_state = {
        "signal": {"enabled": True, "requested_at": 200},
        "release": {"run_id": 28},
    }

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            payload = mock_state["signal"] if self.path.startswith("/api/refresh-signal") else mock_state["release"]
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mutex_name = f"Local\\KRXWatcherNoop_{uuid.uuid4().hex}"

    try:
        r = subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                "-SignalUrl", f"http://127.0.0.1:{port}/api/refresh-signal",
                "-ReleaseUrl", f"http://127.0.0.1:{port}/api/release.json",
                "-PollSeconds", "1", "-ConfirmAttempts", "1", "-ConfirmIntervalSeconds", "0",
                "-MutexName", mutex_name, "-AllowOffHours", "-Once",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, check=False,
        )
        assert r.returncode == 0
        st = json.loads(state_file.read_text(encoding="utf-8-sig"))
        assert st["last_handled_req"] == 100, f"Must NOT advance last_handled_req to 200! Got {st['last_handled_req']}"
        assert st["last_resolution"] == "external_run_observed", f"Got {st['last_resolution']}"
        assert st["last_pushed_commit"] == "", f"Must NOT attribute docs commit SHA: {st['last_pushed_commit']}"
        assert st["pending_commit"] == ""
    finally:
        srv.shutdown()
        srv.server_close()


def test_r21_p1_05_watcher_dryrun_truly_no_side_effects(tmp_path):
    """Codex 6.3 R21 P1-05: watch_refresh_sensor.ps1 -Once -DryRun은 유효한 갱신 신호가 도착해도
    sensor_state.json 저장 0회, run_daily.ps1 호출 0회, publish_todaykospi.ps1 호출 0회를 보장해야 합니다."""
    if os.name != "nt":
        pytest.skip("Windows PowerShell watcher test")

    repo = tmp_path / "repo_dryrun"
    (repo / "scripts").mkdir(parents=True)
    (repo / "data" / "latest").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts" / "watch_refresh_sensor.ps1", repo / "scripts" / "watch_refresh_sensor.ps1")

    run_flag = repo / "run_daily_called.txt"
    pub_flag = repo / "publish_called.txt"
    (repo / "scripts" / "run_daily.ps1").write_text(
        f"Set-Content '{run_flag}' 'called' -Encoding UTF8\nexit 0\n",
        encoding="utf-8",
    )
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        f"Set-Content '{pub_flag}' 'called' -Encoding UTF8\nexit 0\n",
        encoding="utf-8",
    )
    state_file = repo / "data" / "sensor_state.json"

    class _DryHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            payload = {"enabled": True, "requested_at": 999999} if self.path.startswith("/api/refresh-signal") else {"run_id": 116}
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = socketserver.TCPServer(("127.0.0.1", 0), _DryHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mutex_name = f"Local\\KRXWatcherDryRun_{uuid.uuid4().hex}"
    try:
        r = subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(repo / "scripts" / "watch_refresh_sensor.ps1"),
                "-SignalUrl", f"http://127.0.0.1:{port}/api/refresh-signal",
                "-ReleaseUrl", f"http://127.0.0.1:{port}/api/release.json",
                "-PollSeconds", "1", "-ConfirmAttempts", "1", "-ConfirmIntervalSeconds", "0",
                "-MutexName", mutex_name, "-AllowOffHours", "-Once", "-DryRun",
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, check=False,
        )
        assert r.returncode == 0, f"stdout={r.stdout}\nstderr={r.stderr}"
        assert "[DryRun]" in r.stdout
        assert not state_file.exists(), "DryRun MUST NOT write sensor_state.json!"
        assert not run_flag.exists(), "DryRun MUST NOT invoke run_daily.ps1!"
        assert not pub_flag.exists(), "DryRun MUST NOT invoke publish_todaykospi.ps1!"
    finally:
        srv.shutdown()
        srv.server_close()
