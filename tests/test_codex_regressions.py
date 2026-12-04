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

    # 3) Matching nested source_md5 + revision 4 + valid ready_for_codex SHA-256 -> ACCEPTED
    (d / "codex_review_2026-12-03.json").write_text(
        json.dumps({"reviewed_revision": 4, "verdict": "PASS", "source_md5": {"comic": s_md5, "briefing": b_md5}}),
        encoding="utf-8",
    )
    b3 = C.load_briefing("2026-12-03")
    assert b3 is not None and b3["codex_review"] is not None and b3["codex_review"]["verdict"] == "PASS"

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

    def _build_stage(name: str, code: str, tabs: dict):
        st = tmp_path / "releases" / name
        st.mkdir(parents=True, exist_ok=True)
        (st / "details").mkdir(exist_ok=True)
        bkt = analyzer.detail_bucket(code)
        for i in range(64):
            bkey = f"{i:02d}"
            (st / "details" / f"{bkey}.json").write_text(
                json.dumps({code: {"code": code}} if bkey == bkt else {}),
                encoding="utf-8",
            )
        snap = {"meta": {"analyzed_count": 1, "as_of_date": "2026-12-04"}, "tabs": tabs}
        (st / "snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
        (st / "stocks_index.json").write_text(json.dumps({"items": [{"code": code}]}), encoding="utf-8")
        (st / "featured_details.json").write_text(json.dumps({code: {"code": code}}), encoding="utf-8")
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
    st1, snap1 = _build_stage("run_1", "005930", {"top30": old_top, "top100": old_top})
    run_daily._promote_release(st1, latest, run_id=1, as_of_date="2026-12-04", snapshot=snap1, db_path=tdb)
    assert _read_all_observers() == ("005930", "005930", ["005930"], ["005930"], ["005930"], ["005930"])

    # Fault 1: Crash mid-TOP100 inside staging transaction (invalid rank on top100 after valid top30!)
    bad_top100 = [{"code": "000660", "rank": "NOT_AN_INT", "fin_score": 4, "rebound_score": 5, "close": 200000}]
    st2, snap2_bad = _build_stage("run_2_bad100", "000660", {"top30": new_top, "top100": bad_top100})
    with pytest.raises(ValueError):
        run_daily._promote_release(st2, latest, run_id=2, as_of_date="2026-12-04", snapshot=snap2_bad, db_path=tdb)
    # EVERY observer (Web, latest/, DB TOP30, DB TOP100, active_rankings) MUST remain 005930!
    assert _read_all_observers() == ("005930", "005930", ["005930"], ["005930"], ["005930"], ["005930"])
    with db.get_conn(tdb) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ranking_versions WHERE run_id = 2").fetchone()[0] == 0

    # Fault 2: Fail final external pointer replace (tmp_ptr.replace(ext_pointer_path))
    st3, snap3 = _build_stage("run_3_failptr", "000660", {"top30": new_top, "top100": new_top})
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
    st4, snap4 = _build_stage("run_4_crash_post_ptr", "000660", {"top30": new_top, "top100": new_top})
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
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True)
        return r.stdout.strip()

    _git("init", "-b", "todaykospi")
    _git("config", "user.email", "test@local")
    _git("config", "user.name", "Test")
    (repo / "seed.txt").write_text("base\n", encoding="utf-8")
    _git("add", "-A")
    _git("commit", "-m", "base")

    push_log = repo / "push_count.txt"
    (repo / "scripts" / "run_daily.ps1").write_text("param([switch]$Fast)\nexit 0\n", encoding="utf-8")
    # Mock publish script commits a new file and records pre-push state snapshot to prove pre-push atomic save!
    (repo / "scripts" / "publish_todaykospi.ps1").write_text(
        f"""
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Copy-Item (Join-Path $root 'data\\sensor_state.json') (Join-Path $root 'state_during_publish.json') -Force
Add-Content (Join-Path $root 'push_count.txt') 'push'
Set-Content (Join-Path $root 'deploy_marker.txt') ([guid]::NewGuid().ToString())
git -C $root add deploy_marker.txt | Out-Null
git -C $root commit -m 'mock deploy' | Out-Null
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
        probe = subprocess.run(["wsl", "-e", "bash", "-lc", "which node"], capture_output=True, text=True, check=False)
        if probe.returncode != 0:
            pytest.skip("Node.js runtime unavailable")
        cmd = ["wsl", "-e", "bash", "-lc", f"node '{wsl_path}'"]
    else:
        pytest.skip("Node.js runtime unavailable")

    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    assert res.returncode == 0, f"FAQ KV harness failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    assert "ALL_FAQ_KV_HARNESS_TESTS_PASSED" in res.stdout


def test_p2_breadth_bar_title_synced_on_live_update():
    """P2: 시장 폭 실시간 갱신 시 barWrap.title 동기화 및 결측 시 title 속성 제거 확인."""
    js_src = (ROOT / "webapp" / "static" / "js" / "app.js").read_text(encoding="utf-8")
    html_src = (ROOT / "webapp" / "templates" / "home.html").read_text(encoding="utf-8")
    assert 'barWrap.removeAttribute("title")' in js_src
    assert 'barWrap.title = "상승 " + fmtInt(upN)' in js_src
    assert "{% if raw_tot <= 0 %} hidden{% else %} title=" in html_src
