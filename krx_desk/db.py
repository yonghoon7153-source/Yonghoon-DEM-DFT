"""db.py — 3,000+ 종목 시세(5년치 일봉), 재무, 스냅샷 이력을 관리하는 로컬 SQLite 저장소."""
from __future__ import annotations

import ctypes
import json
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable

from .config import DATA_DIR, DB_PATH

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA temp_store = MEMORY;

CREATE TABLE IF NOT EXISTS symbols (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    market TEXT NOT NULL,            -- KOSPI, KOSDAQ, KONEX, ETF
    sector TEXT DEFAULT '',
    close INTEGER DEFAULT 0,
    change_pct REAL DEFAULT 0.0,
    market_cap INTEGER DEFAULT 0,    -- KRW
    volume INTEGER DEFAULT 0,
    trading_value INTEGER DEFAULT 0, -- KRW
    is_etf INTEGER DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_ohlcv (
    code TEXT NOT NULL,
    trade_date TEXT NOT NULL,        -- YYYY-MM-DD
    open INTEGER NOT NULL,
    high INTEGER NOT NULL,
    low INTEGER NOT NULL,
    close INTEGER NOT NULL,
    volume INTEGER NOT NULL,
    PRIMARY KEY (code, trade_date)
);

CREATE INDEX IF NOT EXISTS idx_ohlcv_code_date ON daily_ohlcv (code, trade_date);

CREATE TABLE IF NOT EXISTS financials (
    code TEXT PRIMARY KEY,
    sector TEXT DEFAULT '',
    per REAL,
    pbr REAL,
    roe REAL,
    debt_ratio REAL,
    revenue_yoy REAL,                -- %
    op_income INTEGER,               -- 억원
    op_income_prev INTEGER,          -- 억원
    net_income INTEGER,              -- 억원
    div_yield REAL,                  -- %
    fin_period TEXT DEFAULT '',      -- 예: 2025.12
    fin_basis TEXT DEFAULT '확정',    -- 확정 / 추정
    source TEXT DEFAULT 'naver',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_rankings (
    as_of_date TEXT NOT NULL,        -- YYYY-MM-DD
    code TEXT NOT NULL,
    rank_pos INTEGER NOT NULL,
    tab TEXT NOT NULL,               -- top30, top100
    fin_score INTEGER NOT NULL,
    rebound_score INTEGER NOT NULL,
    close INTEGER NOT NULL,
    name TEXT DEFAULT '',
    market TEXT DEFAULT '',
    sector TEXT DEFAULT '',
    PRIMARY KEY (as_of_date, tab, code)
);

CREATE TABLE IF NOT EXISTS ranking_versions (
    run_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,        -- YYYY-MM-DD
    tab TEXT NOT NULL,               -- top30, top100
    code TEXT NOT NULL,
    rank_pos INTEGER NOT NULL,
    fin_score INTEGER NOT NULL,
    rebound_score INTEGER NOT NULL,
    close INTEGER NOT NULL,
    name TEXT DEFAULT '',
    market TEXT DEFAULT '',
    sector TEXT DEFAULT '',
    PRIMARY KEY (run_id, tab, code)
);

CREATE INDEX IF NOT EXISTS idx_ranking_versions_date_tab ON ranking_versions (as_of_date, tab, run_id);

CREATE TABLE IF NOT EXISTS active_releases (
    as_of_date TEXT PRIMARY KEY,
    run_id INTEGER NOT NULL,
    release_dir TEXT NOT NULL DEFAULT '',
    promoted_at TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS run_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL,            -- running, ok, error
    symbols_count INTEGER DEFAULT 0,
    analyzed_count INTEGER DEFAULT 0,
    message TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS faq_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL DEFAULT 'question',
    screen TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT '',
    is_admin INTEGER NOT NULL DEFAULT 0,
    body TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    resolved_at INTEGER
);

CREATE TABLE IF NOT EXISTS faq_replies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    note_id INTEGER NOT NULL,
    author TEXT NOT NULL DEFAULT '',
    is_admin INTEGER NOT NULL DEFAULT 0,
    body TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (note_id) REFERENCES faq_notes(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_faq_replies_note ON faq_replies (note_id, id);
"""


def init_db(db_path: Path = DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        # Safe additive migrations for existing SQLite databases
        fin_cols = {r[1] for r in conn.execute("PRAGMA table_info(financials)").fetchall()}
        if "fin_period" not in fin_cols:
            conn.execute("ALTER TABLE financials ADD COLUMN fin_period TEXT DEFAULT ''")
        if "fin_basis" not in fin_cols:
            conn.execute("ALTER TABLE financials ADD COLUMN fin_basis TEXT DEFAULT '기간 미확인'")
        # P1-7: Never claim '확정' on legacy rows whose fin_period is blank
        conn.execute(
            "UPDATE financials SET fin_basis = '기간 미확인' WHERE TRIM(COALESCE(fin_period, '')) = '' AND fin_basis = '확정'"
        )
        rank_cols = {r[1] for r in conn.execute("PRAGMA table_info(daily_rankings)").fetchall()}
        if "name" not in rank_cols:
            conn.execute("ALTER TABLE daily_rankings ADD COLUMN name TEXT DEFAULT ''")
        if "market" not in rank_cols:
            conn.execute("ALTER TABLE daily_rankings ADD COLUMN market TEXT DEFAULT ''")
        if "sector" not in rank_cols:
            conn.execute("ALTER TABLE daily_rankings ADD COLUMN sector TEXT DEFAULT ''")
        conn.commit()


@contextmanager
def get_conn(db_path: Path = DB_PATH):
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def upsert_symbols(rows: Iterable[dict[str, Any]], db_path: Path = DB_PATH) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    payload = [
        (
            r["code"],
            r["name"],
            r["market"],
            r.get("sector", ""),
            int(r.get("close", 0) or 0),
            float(r.get("change_pct", 0.0) or 0.0),
            int(r.get("market_cap", 0) or 0),
            int(r.get("volume", 0) or 0),
            int(r.get("trading_value", 0) or 0),
            1 if r.get("is_etf") or r["market"] == "ETF" else 0,
            now,
        )
        for r in rows
    ]
    if not payload:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO symbols (
                code, name, market, sector, close, change_pct,
                market_cap, volume, trading_value, is_etf, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                name = excluded.name,
                market = excluded.market,
                sector = CASE WHEN excluded.sector != '' THEN excluded.sector ELSE symbols.sector END,
                close = excluded.close,
                change_pct = excluded.change_pct,
                market_cap = CASE WHEN excluded.market_cap > 0 THEN excluded.market_cap ELSE symbols.market_cap END,
                volume = excluded.volume,
                trading_value = excluded.trading_value,
                is_etf = excluded.is_etf,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    return len(payload)


def upsert_ohlcv_batch(rows: Iterable[tuple[str, str, int, int, int, int, int]], db_path: Path = DB_PATH) -> int:
    data = list(rows)
    if not data:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO daily_ohlcv
            (code, trade_date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            data,
        )
    return len(data)


def upsert_financials(rows: Iterable[dict[str, Any]], db_path: Path = DB_PATH) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    payload = [
        (
            r["code"],
            r.get("sector", ""),
            r.get("per"),
            r.get("pbr"),
            r.get("roe"),
            r.get("debt_ratio"),
            r.get("revenue_yoy"),
            r.get("op_income"),
            r.get("op_income_prev"),
            r.get("net_income"),
            r.get("div_yield"),
            r.get("fin_period", ""),
            r.get("fin_basis", "확정"),
            r.get("source", "naver"),
            now,
        )
        for r in rows
    ]
    if not payload:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO financials (
                code, sector, per, pbr, roe, debt_ratio, revenue_yoy,
                op_income, op_income_prev, net_income, div_yield,
                fin_period, fin_basis, source, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            payload,
        )
        # Also mirror discovered sector back to symbols table
        sector_pairs = [(r["sector"], r["code"]) for r in rows if r.get("sector")]
        if sector_pairs:
            conn.executemany(
                "UPDATE symbols SET sector = ? WHERE code = ?",
                sector_pairs,
            )
    return len(payload)


def get_ohlcv_counts(db_path: Path = DB_PATH) -> dict[str, tuple[int, str]]:
    """Return {code: (row_count, max_trade_date)} for incremental fetching."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "SELECT code, COUNT(*) AS cnt, MAX(trade_date) AS max_d FROM daily_ohlcv GROUP BY code"
        )
        return {row["code"]: (int(row["cnt"]), str(row["max_d"] or "")) for row in cur.fetchall()}


def get_fresh_financial_codes(max_age_days: int = 14, db_path: Path = DB_PATH) -> set[str]:
    """결산기(fin_period)가 정상 기록된 최신 재무 캐시 종목만 스킵 대상으로 반환."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            SELECT code FROM financials
            WHERE julianday('now') - julianday(updated_at) <= ?
              AND TRIM(COALESCE(fin_period, '')) != ''
            """,
            (max_age_days,),
        )
        return {row["code"] for row in cur.fetchall()}


def _ranking_rows_payload(as_of_date: str, tab: str, items: list[dict[str, Any]]) -> list[tuple[Any, ...]]:
    return [
        (
            as_of_date,
            item["code"],
            int(item["rank"]),
            tab,
            int(item["fin_score"]),
            int(item["rebound_score"]),
            int(item["close"]),
            str(item.get("name", "")),
            str(item.get("market", "")),
            str(item.get("sector", "")),
        )
        for item in items
    ]


def save_rankings(as_of_date: str, tab: str, items: list[dict[str, Any]], db_path: Path = DB_PATH) -> None:
    payload = _ranking_rows_payload(as_of_date, tab, items)
    with get_conn(db_path) as conn:
        conn.execute(
            "DELETE FROM daily_rankings WHERE as_of_date = ? AND tab = ?",
            (as_of_date, tab),
        )
        if payload:
            conn.executemany(
                """
                INSERT INTO daily_rankings
                (as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                payload,
            )


def save_rankings_bundle(
    as_of_date: str,
    tab_items: dict[str, list[dict[str, Any]]],
    run_id: int | None = None,
    release_dir: str = "",
    promoted_at: str = "",
    db_path: Path = DB_PATH,
) -> None:
    """P0-3: top30·top100 등 여러 탭 랭킹을 단일 SQLite 트랜잭션으로 원자 저장합니다."""
    with get_conn(db_path) as conn:
        for tab, items in tab_items.items():
            payload = _ranking_rows_payload(as_of_date, tab, items)
            conn.execute(
                "DELETE FROM daily_rankings WHERE as_of_date = ? AND tab = ?",
                (as_of_date, tab),
            )
            if payload:
                conn.executemany(
                    """
                    INSERT INTO daily_rankings
                    (as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    payload,
                )
        if run_id is not None and int(run_id) > 0:
            conn.execute("DELETE FROM ranking_versions WHERE run_id = ?", (int(run_id),))
            for tab, items in tab_items.items():
                v_payload = [
                    (
                        int(run_id),
                        as_of_date,
                        tab,
                        item["code"],
                        int(item["rank"]),
                        int(item["fin_score"]),
                        int(item["rebound_score"]),
                        int(item["close"]),
                        str(item.get("name", "")),
                        str(item.get("market", "")),
                        str(item.get("sector", "")),
                    )
                    for item in items
                ]
                if v_payload:
                    conn.executemany(
                        """
                        INSERT INTO ranking_versions
                        (run_id, as_of_date, tab, code, rank_pos, fin_score, rebound_score, close, name, market, sector)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        v_payload,
                    )
            conn.execute(
                """
                INSERT INTO active_releases (as_of_date, run_id, release_dir, promoted_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(as_of_date) DO UPDATE SET
                    run_id = excluded.run_id,
                    release_dir = excluded.release_dir,
                    promoted_at = excluded.promoted_at
                """,
                (as_of_date, int(run_id), release_dir, promoted_at),
            )


def stage_release_rankings(
    run_id: int,
    as_of_date: str,
    tab_items: dict[str, list[dict[str, Any]]],
    db_path: Path = DB_PATH,
) -> None:
    """P0-3 Phase 1: 라이브 daily_rankings를 건드리지 않고 run_id별 ranking_versions에 단일 트랜잭션으로 준비합니다."""
    if int(run_id) <= 0:
        raise ValueError(f"유효하지 않은 run_id: {run_id}")
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM ranking_versions WHERE run_id = ?", (int(run_id),))
        for tab, items in tab_items.items():
            v_payload = [
                (
                    int(run_id),
                    as_of_date,
                    tab,
                    item["code"],
                    int(item["rank"]),
                    int(item["fin_score"]),
                    int(item["rebound_score"]),
                    int(item["close"]),
                    str(item.get("name", "")),
                    str(item.get("market", "")),
                    str(item.get("sector", "")),
                )
                for item in items
            ]
            if v_payload:
                conn.executemany(
                    """
                    INSERT INTO ranking_versions
                    (run_id, as_of_date, tab, code, rank_pos, fin_score, rebound_score, close, name, market, sector)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    v_payload,
                )


def delete_staged_release_rankings(run_id: int, db_path: Path = DB_PATH) -> None:
    """미승격(롤백된) run_id의 스테이징 랭킹을 정리합니다."""
    try:
        with get_conn(db_path) as conn:
            conn.execute("DELETE FROM ranking_versions WHERE run_id = ?", (int(run_id),))
    except Exception:
        pass


def commit_release_rankings(
    run_id: int,
    as_of_date: str,
    release_dir: str = "",
    promoted_at: str = "",
    db_path: Path = DB_PATH,
) -> None:
    """P0-3 Phase 3: 외부 활성 포인터 교체 직후, 스테이징된 ranking_versions(run_id)를
    단일 SQLite 트랜잭션으로 daily_rankings 및 active_releases에 확정 반영합니다."""
    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector
            FROM ranking_versions
            WHERE run_id = ?
            ORDER BY tab, rank_pos
            """,
            (int(run_id),),
        ).fetchall()
        tabs_seen = sorted({str(r["tab"]) for r in rows})
        for tab in tabs_seen:
            conn.execute(
                "DELETE FROM daily_rankings WHERE as_of_date = ? AND tab = ?",
                (as_of_date, tab),
            )
        if rows:
            conn.executemany(
                """
                INSERT INTO daily_rankings
                (as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        as_of_date,
                        r["code"],
                        int(r["rank_pos"]),
                        r["tab"],
                        int(r["fin_score"]),
                        int(r["rebound_score"]),
                        int(r["close"]),
                        str(r["name"] or ""),
                        str(r["market"] or ""),
                        str(r["sector"] or ""),
                    )
                    for r in rows
                ],
            )
        conn.execute(
            """
            INSERT INTO active_releases (as_of_date, run_id, release_dir, promoted_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(as_of_date) DO UPDATE SET
                run_id = excluded.run_id,
                release_dir = excluded.release_dir,
                promoted_at = excluded.promoted_at
            """,
            (as_of_date, int(run_id), release_dir, promoted_at),
        )


def _read_external_release_pointer(db_path: Path, data_dir: Path | None = None) -> dict[str, Any] | None:
    base_dir = data_dir if data_dir is not None else db_path.parent
    ptr_path = base_dir / "current_release.json"
    if not ptr_path.exists():
        return None
    try:
        data = json.loads(ptr_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    try:
        rid = int(data.get("run_id") or 0)
    except (TypeError, ValueError):
        rid = 0
    as_of = str(data.get("as_of_date") or "").strip()
    if rid <= 0 or not as_of:
        return None
    return {
        "run_id": rid,
        "as_of_date": as_of,
        "release_dir": str(data.get("release_dir") or "").strip(),
        "promoted_at": str(data.get("promoted_at") or "").strip(),
    }


def reconcile_active_release(db_path: Path = DB_PATH, data_dir: Path | None = None) -> int | None:
    """재시작·장애 복구 시 외부 활성 포인터(current_release.json)의 run_id를 기준으로
    SQLite active_releases 및 daily_rankings를 단일 트랜잭션으로 수렴시킵니다."""
    ptr = _read_external_release_pointer(db_path, data_dir=data_dir)
    if not ptr:
        return None
    rid = ptr["run_id"]
    as_of = ptr["as_of_date"]
    try:
        with get_conn(db_path) as conn:
            has_staged = conn.execute(
                "SELECT 1 FROM ranking_versions WHERE run_id = ? LIMIT 1",
                (rid,),
            ).fetchone()
            if not has_staged:
                return None
            cur_act = conn.execute(
                "SELECT run_id FROM active_releases WHERE as_of_date = ?",
                (as_of,),
            ).fetchone()
            if cur_act and int(cur_act["run_id"]) == rid:
                return rid
        commit_release_rankings(
            rid,
            as_of,
            release_dir=ptr["release_dir"],
            promoted_at=ptr["promoted_at"],
            db_path=db_path,
        )
        return rid
    except Exception:
        return None


def get_active_rankings(
    as_of_date: str,
    tab: str,
    db_path: Path = DB_PATH,
    data_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """특정 기준일·탭의 활성 판본 랭킹을 조회합니다 (current_release.json과 동일한 run_id 보장)."""
    reconcile_active_release(db_path=db_path, data_dir=data_dir)
    with get_conn(db_path) as conn:
        act = conn.execute(
            "SELECT run_id FROM active_releases WHERE as_of_date = ?",
            (as_of_date,),
        ).fetchone()
        rows = []
        if act:
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM ranking_versions WHERE run_id = ? AND tab = ?
                ORDER BY rank_pos
                """,
                (int(act["run_id"]), tab),
            ).fetchall()
        if not rows:
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM daily_rankings WHERE tab = ? AND as_of_date = ?
                ORDER BY rank_pos
                """,
                (tab, as_of_date),
            ).fetchall()
        return {
            row["code"]: {
                "rank": int(row["rank_pos"]),
                "fin_score": int(row["fin_score"]),
                "rebound_score": int(row["rebound_score"]),
                "close": int(row["close"]),
                "name": str(row["name"] or ""),
                "market": str(row["market"] or ""),
                "sector": str(row["sector"] or ""),
            }
            for row in rows
        }


def get_previous_rankings(
    as_of_date: str,
    tab: str,
    target_trading_days: int = 5,
    max_calendar_days: int = 16,
    db_path: Path = DB_PATH,
    data_dir: Path | None = None,
) -> tuple[str | None, dict[str, dict[str, Any]], int]:
    """P0-4: 같은 탭에서 `as_of_date` 기준 정확히 `target_trading_days`(기본 5거래일) 전 확정 스냅샷 조회.

    결측일이 껴 있을 때 한 달 전 명단을 '5거래일 전'으로 오표시하지 않도록:
    1) daily_ohlcv의 실제 시장 거래일 달력이 있으면 정확한 거래일 간격을 계산하고,
    2) 달력 기준 최대 `max_calendar_days`(기본 16일, 연휴 감안)를 초과한 오래된 스냅샷은 절대 채택하지 않습니다.
    3) 외부 활성 포인터(current_release.json)와 active_releases/ranking_versions를 대조해 웹과 동일한 확정 판본만 읽습니다.
    """
    try:
        ref_dt = date.fromisoformat(as_of_date)
    except ValueError:
        return None, {}, 0

    reconcile_active_release(db_path=db_path, data_dir=data_dir)

    with get_conn(db_path) as conn:
        # Actual KRX market trading dates from daily_ohlcv up to as_of_date
        cal_rows = conn.execute(
            """
            SELECT DISTINCT trade_date FROM daily_ohlcv
            WHERE trade_date <= ?
            ORDER BY trade_date DESC
            LIMIT 40
            """,
            (as_of_date,),
        ).fetchall()
        market_dates = [r["trade_date"] for r in cal_rows]

        cur = conn.execute(
            """
            SELECT DISTINCT d FROM (
                SELECT as_of_date AS d FROM daily_rankings WHERE tab = ? AND as_of_date < ?
                UNION
                SELECT ar.as_of_date AS d
                FROM active_releases ar
                JOIN ranking_versions rv ON rv.run_id = ar.run_id AND rv.tab = ?
                WHERE ar.as_of_date < ?
            )
            ORDER BY d DESC
            LIMIT 25
            """,
            (tab, as_of_date, tab, as_of_date),
        )
        ranking_dates = [row["d"] for row in cur.fetchall()]
        if not ranking_dates:
            return None, {}, 0

        target_date: str | None = None
        actual_days_back = 0

        if market_dates:
            # Real KRX trading calendar exists in daily_ohlcv -> STRICTLY prove exact target_trading_days elapsed!
            if len(market_dates) > target_trading_days and market_dates[0] == as_of_date:
                exact_anchor = market_dates[target_trading_days]
                if exact_anchor in ranking_dates:
                    try:
                        cal_gap = (ref_dt - date.fromisoformat(exact_anchor)).days
                    except ValueError:
                        cal_gap = 999
                    if cal_gap <= max_calendar_days:
                        target_date = exact_anchor
                        actual_days_back = target_trading_days
        else:
            # Isolated DB without daily_ohlcv table populated (unit tests):
            # Require at least `target_trading_days` snapshots strictly within `max_calendar_days`
            recent_valid = []
            for d_str in ranking_dates:
                try:
                    gap = (ref_dt - date.fromisoformat(d_str)).days
                except ValueError:
                    continue
                if 1 <= gap <= max_calendar_days:
                    recent_valid.append(d_str)
            if len(recent_valid) >= target_trading_days:
                target_date = recent_valid[target_trading_days - 1]
                actual_days_back = target_trading_days

        if not target_date:
            return None, {}, 0

        act = conn.execute(
            "SELECT run_id FROM active_releases WHERE as_of_date = ?",
            (target_date,),
        ).fetchone()
        rows = []
        if act:
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM ranking_versions WHERE run_id = ? AND tab = ?
                ORDER BY rank_pos
                """,
                (int(act["run_id"]), tab),
            ).fetchall()
        if not rows:
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM daily_rankings WHERE tab = ? AND as_of_date = ?
                ORDER BY rank_pos
                """,
                (tab, target_date),
            ).fetchall()
        out = {
            row["code"]: {
                "rank": int(row["rank_pos"]),
                "fin_score": int(row["fin_score"]),
                "rebound_score": int(row["rebound_score"]),
                "close": int(row["close"]),
                "name": str(row["name"] or ""),
                "market": str(row["market"] or ""),
                "sector": str(row["sector"] or ""),
            }
            for row in rows
        }
        return target_date, out, actual_days_back


class BatchLock:
    """P0-8: PID 생존 검사 + 소유자 토큰 기반 교차 프로세스 배치 락 (os.PathLike 호환)."""

    def __init__(self, path: Path, token: str):
        self.path = path
        self.token = token

    def __fspath__(self) -> str:
        return str(self.path)

    def exists(self) -> bool:
        return self.path.exists()

    def heartbeat(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("token") == self.token:
                os.utime(self.path, None)
        except Exception:
            pass


def _is_pid_alive(pid: int) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        try:
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            STILL_ACTIVE = 259
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
            if not handle:
                return False
            try:
                code = ctypes.c_ulong()
                if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                    return code.value == STILL_ACTIVE
                return False
            finally:
                kernel32.CloseHandle(handle)
        except Exception:
            return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


def acquire_batch_lock(lock_path: Path | None = None, ttl_sec: int = 1800) -> BatchLock | None:
    """P0-8: 프로세스 간 중복 배치 실행을 방지하는 PID+토큰 소유권 락.

    살아 있는 PID가 보유 중인 락은 TTL이 지나도 절대 강탈하지 않으며,
    소유자 토큰이 일치할 때만 release_batch_lock()에서 해제합니다.
    """
    lp = lock_path or (DATA_DIR / "run_daily.lock")
    lp.parent.mkdir(parents=True, exist_ok=True)
    if lp.exists():
        try:
            age = time.time() - lp.stat().st_mtime
            holder_pid = None
            try:
                meta = json.loads(lp.read_text(encoding="utf-8"))
                holder_pid = int(meta.get("pid") or 0)
            except Exception:
                holder_pid = None
            # Alive holder process NEVER loses its lock even past ttl_sec
            if holder_pid and _is_pid_alive(holder_pid):
                return None
            if age < ttl_sec and holder_pid is None:
                return None
            # Stale lock whose owner PID is dead -> safe to reclaim
            lp.unlink(missing_ok=True)
        except OSError:
            return None
    token = uuid.uuid4().hex
    try:
        fd = os.open(str(lp), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(
                json.dumps(
                    {
                        "pid": os.getpid(),
                        "token": token,
                        "acquired_at": datetime.now().isoformat(timespec="seconds"),
                    }
                )
            )
        return BatchLock(lp, token)
    except FileExistsError:
        return None


def release_batch_lock(lock_obj: BatchLock | Path | None) -> None:
    if lock_obj is None:
        return
    lp = lock_obj.path if isinstance(lock_obj, BatchLock) else Path(lock_obj)
    expected_token = lock_obj.token if isinstance(lock_obj, BatchLock) else None
    if not lp.exists():
        return
    try:
        if expected_token is not None:
            meta = json.loads(lp.read_text(encoding="utf-8"))
            if meta.get("token") != expected_token:
                # Another process owns the lock now — NEVER delete it!
                return
        lp.unlink(missing_ok=True)
    except Exception:
        pass


def log_run_start(db_path: Path = DB_PATH) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO run_logs (started_at, status) VALUES (?, 'running')",
            (now,),
        )
        return int(cur.lastrowid)


def log_run_finish(
    run_id: int,
    status: str,
    symbols_count: int = 0,
    analyzed_count: int = 0,
    message: str = "",
    db_path: Path = DB_PATH,
) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        conn.execute(
            """
            UPDATE run_logs
            SET finished_at = ?, status = ?, symbols_count = ?, analyzed_count = ?, message = ?
            WHERE id = ?
            """,
            (now, status, symbols_count, analyzed_count, message, run_id),
        )


def get_recent_runs(limit: int = 10, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "SELECT * FROM run_logs ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]


def _ensure_faq_tables(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS faq_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL DEFAULT 'question',
            screen TEXT NOT NULL DEFAULT '',
            author TEXT NOT NULL DEFAULT '',
            is_admin INTEGER NOT NULL DEFAULT 0,
            body TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL,
            resolved_at INTEGER
        );
        CREATE TABLE IF NOT EXISTS faq_replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER NOT NULL,
            author TEXT NOT NULL DEFAULT '',
            is_admin INTEGER NOT NULL DEFAULT 0,
            body TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            FOREIGN KEY (note_id) REFERENCES faq_notes(id) ON DELETE CASCADE
        );
        """
    )


def list_faq_notes(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        notes = [
            dict(r)
            for r in conn.execute(
                """
                SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
                FROM faq_notes
                ORDER BY (resolved_at IS NOT NULL) ASC, created_at DESC
                LIMIT 200
                """
            ).fetchall()
        ]
        if not notes:
            return []
        note_ids = [n["id"] for n in notes]
        placeholders = ",".join("?" for _ in note_ids)
        reply_rows = conn.execute(
            f"""
            SELECT id, note_id, author, is_admin, body, created_at
            FROM faq_replies
            WHERE note_id IN ({placeholders})
            ORDER BY id ASC
            """,
            note_ids,
        ).fetchall()
        by_note: dict[int, list[dict[str, Any]]] = {nid: [] for nid in note_ids}
        for rr in reply_rows:
            d = dict(rr)
            nid = d.pop("note_id")
            d["is_admin"] = bool(d["is_admin"])
            by_note.setdefault(nid, []).append(d)
        for n in notes:
            n["is_admin"] = bool(n["is_admin"])
            n["replies"] = by_note.get(n["id"], [])
        return notes


def create_faq_note(
    kind: str,
    screen: str,
    author: str,
    body: str,
    is_admin: bool = False,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    now_ms = int(time.time() * 1000)
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        cur = conn.execute(
            """
            INSERT INTO faq_notes (kind, screen, author, is_admin, body, created_at, updated_at, resolved_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL)
            """,
            (kind, screen, author, 1 if is_admin else 0, body, now_ms, now_ms),
        )
        nid = int(cur.lastrowid)
        return {
            "id": nid,
            "kind": kind,
            "screen": screen,
            "author": author,
            "is_admin": bool(is_admin),
            "body": body,
            "created_at": now_ms,
            "updated_at": now_ms,
            "resolved_at": None,
            "replies": [],
        }


def add_faq_reply(
    note_id: int,
    author: str,
    body: str,
    is_admin: bool = False,
    db_path: Path = DB_PATH,
) -> dict[str, Any] | None:
    now_ms = int(time.time() * 1000)
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        row = conn.execute("SELECT id FROM faq_notes WHERE id = ?", (note_id,)).fetchone()
        if not row:
            return None
        cur = conn.execute(
            """
            INSERT INTO faq_replies (note_id, author, is_admin, body, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (note_id, author, 1 if is_admin else 0, body, now_ms),
        )
        conn.execute("UPDATE faq_notes SET updated_at = ? WHERE id = ?", (now_ms, note_id))
        return {
            "id": int(cur.lastrowid),
            "created_at": now_ms,
            "author": author,
            "is_admin": bool(is_admin),
            "body": body,
        }


def set_faq_resolved(note_id: int, resolved: bool, db_path: Path = DB_PATH) -> dict[str, Any] | None:
    now_ms = int(time.time() * 1000)
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        row = conn.execute("SELECT id, resolved_at FROM faq_notes WHERE id = ?", (note_id,)).fetchone()
        if not row:
            return None
        res_val = (row["resolved_at"] or now_ms) if resolved else None
        conn.execute(
            "UPDATE faq_notes SET resolved_at = ?, updated_at = ? WHERE id = ?",
            (res_val, now_ms, note_id),
        )
    for n in list_faq_notes(db_path=db_path):
        if n["id"] == note_id:
            return n
    return None


def delete_faq_item(note_id: int, reply_id: int | None = None, db_path: Path = DB_PATH) -> bool:
    now_ms = int(time.time() * 1000)
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        if reply_id and reply_id > 0:
            cur = conn.execute(
                "DELETE FROM faq_replies WHERE id = ? AND note_id = ?",
                (reply_id, note_id),
            )
            if cur.rowcount > 0:
                conn.execute("UPDATE faq_notes SET updated_at = ? WHERE id = ?", (now_ms, note_id))
                return True
            return False
        conn.execute("DELETE FROM faq_replies WHERE note_id = ?", (note_id,))
        cur = conn.execute("DELETE FROM faq_notes WHERE id = ?", (note_id,))
        return cur.rowcount > 0
