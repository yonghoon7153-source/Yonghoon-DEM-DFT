"""db.py — 3,000+ 종목 시세(5년치 일봉), 재무, 스냅샷 이력을 관리하는 로컬 SQLite 저장소."""
from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime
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
            conn.execute("ALTER TABLE financials ADD COLUMN fin_basis TEXT DEFAULT '확정'")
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
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            SELECT code FROM financials
            WHERE julianday('now') - julianday(updated_at) <= ?
            """,
            (max_age_days,),
        )
        return {row["code"] for row in cur.fetchall()}


def save_rankings(as_of_date: str, tab: str, items: list[dict[str, Any]], db_path: Path = DB_PATH) -> None:
    payload = [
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


def get_previous_rankings(
    as_of_date: str,
    tab: str,
    target_trading_days: int = 5,
    db_path: Path = DB_PATH,
) -> tuple[str | None, dict[str, dict[str, Any]], int]:
    """P0-4: 같은 탭에서 `as_of_date` 이전 확정 스냅샷 조회 (기본 5거래일 전, 없으면 None).

    Returns:
      (prev_date, {code: {rank, name, market, sector, fin_score, rebound_score, close}}, trading_days_back)
    """
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            SELECT DISTINCT as_of_date FROM daily_rankings
            WHERE tab = ? AND as_of_date < ?
            ORDER BY as_of_date DESC
            LIMIT 20
            """,
            (tab, as_of_date),
        )
        dates = [row["as_of_date"] for row in cur.fetchall()]
        if not dates:
            return None, {}, 0
        # Select exactly the 5th prior trading-day snapshot if available; otherwise the earliest prior snapshot
        idx = min(len(dates) - 1, max(0, target_trading_days - 1))
        target_date = dates[idx]
        cur2 = conn.execute(
            """
            SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
            FROM daily_rankings WHERE tab = ? AND as_of_date = ?
            """,
            (tab, target_date),
        )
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
            for row in cur2.fetchall()
        }
        return target_date, out, idx + 1


def acquire_batch_lock(lock_path: Path | None = None, ttl_sec: int = 1800) -> Path | None:
    """P0-8: 프로세스 간 중복 배치 실행을 방지하는 파일 기반 리스 락."""
    lp = lock_path or (DATA_DIR / "run_daily.lock")
    lp.parent.mkdir(parents=True, exist_ok=True)
    if lp.exists():
        try:
            age = time.time() - lp.stat().st_mtime
            if age < ttl_sec:
                return None
            lp.unlink(missing_ok=True)
        except OSError:
            return None
    try:
        fd = os.open(str(lp), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps({"pid": os.getpid(), "acquired_at": datetime.now().isoformat(timespec="seconds")}))
        return lp
    except FileExistsError:
        return None


def release_batch_lock(lock_path: Path | None) -> None:
    if lock_path and lock_path.exists():
        try:
            lock_path.unlink(missing_ok=True)
        except OSError:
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
