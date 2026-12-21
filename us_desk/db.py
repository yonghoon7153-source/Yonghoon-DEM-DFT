"""db.py — 미장 전종목(NYSE·NASDAQ·AMEX·US ETF) 5년치 일봉, 재무, 랭킹 이력 SQLite 저장소 (stdlib only)."""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

from .config import DATA_DIR, DB_PATH, LATEST_DIR

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA temp_store = MEMORY;

CREATE TABLE IF NOT EXISTS symbols (
    code TEXT PRIMARY KEY,
    reuters_code TEXT DEFAULT '',
    name TEXT NOT NULL,
    name_en TEXT DEFAULT '',
    market TEXT NOT NULL,            -- NASDAQ, NYSE, AMEX, ETF
    sector TEXT DEFAULT '',
    industry_raw TEXT DEFAULT '',
    close REAL DEFAULT 0.0,
    change_pct REAL DEFAULT 0.0,
    market_cap REAL DEFAULT 0.0,     -- USD
    volume INTEGER DEFAULT 0,
    trading_value REAL DEFAULT 0.0,  -- USD
    is_etf INTEGER DEFAULT 0,
    cik TEXT DEFAULT '',
    dividend_yield REAL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_ohlcv (
    code TEXT NOT NULL,
    trade_date TEXT NOT NULL,        -- YYYY-MM-DD (US ET market date)
    open REAL NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    close REAL NOT NULL,
    volume INTEGER NOT NULL,
    PRIMARY KEY (code, trade_date)
);

CREATE INDEX IF NOT EXISTS idx_us_ohlcv_code_date ON daily_ohlcv (code, trade_date);

CREATE TABLE IF NOT EXISTS financials (
    code TEXT PRIMARY KEY,
    sector TEXT DEFAULT '',
    per REAL,
    pbr REAL,
    roe REAL,
    roa REAL,
    debt_ratio REAL,
    revenue_yoy REAL,                -- %
    op_income REAL,                  -- USD Millions
    op_income_prev REAL,             -- USD Millions
    net_income REAL,                 -- USD Millions
    div_yield REAL,                  -- %
    fin_period TEXT DEFAULT '',
    fin_basis TEXT DEFAULT '확정',
    statement_json TEXT DEFAULT '',
    consensus_json TEXT DEFAULT '',
    source TEXT DEFAULT 'naver_sec',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS company_profiles (
    code TEXT PRIMARY KEY,
    raw_industry TEXT DEFAULT '',
    products TEXT DEFAULT '',
    listing_date TEXT DEFAULT '',
    ceo TEXT DEFAULT '',
    homepage TEXT DEFAULT '',
    region TEXT DEFAULT '',
    overview_json TEXT DEFAULT '[]',
    live_val_json TEXT DEFAULT '{}',
    consensus_json TEXT DEFAULT '{}',
    cik TEXT DEFAULT '',
    overview_updated_at TEXT DEFAULT '',
    val_updated_at TEXT DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_rankings (
    as_of_date TEXT NOT NULL,
    code TEXT NOT NULL,
    rank_pos INTEGER NOT NULL,
    tab TEXT NOT NULL,
    fin_score INTEGER NOT NULL,
    rebound_score INTEGER NOT NULL,
    close REAL NOT NULL,
    name TEXT DEFAULT '',
    market TEXT DEFAULT '',
    sector TEXT DEFAULT '',
    PRIMARY KEY (as_of_date, tab, code)
);

CREATE TABLE IF NOT EXISTS ranking_versions (
    run_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,
    tab TEXT NOT NULL,
    code TEXT NOT NULL,
    rank_pos INTEGER NOT NULL,
    fin_score INTEGER NOT NULL,
    rebound_score INTEGER NOT NULL,
    close REAL NOT NULL,
    name TEXT DEFAULT '',
    market TEXT DEFAULT '',
    sector TEXT DEFAULT '',
    PRIMARY KEY (run_id, tab, code)
);

CREATE INDEX IF NOT EXISTS idx_us_ranking_versions_date_tab ON ranking_versions (as_of_date, tab, run_id);

CREATE TABLE IF NOT EXISTS ranking_version_tabs (
    run_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,
    tab TEXT NOT NULL,
    row_count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (run_id, tab)
);

CREATE TABLE IF NOT EXISTS active_releases (
    as_of_date TEXT PRIMARY KEY,
    run_id INTEGER NOT NULL,
    release_dir TEXT NOT NULL DEFAULT '',
    promoted_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS run_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL,
    symbols_count INTEGER DEFAULT 0,
    analyzed_count INTEGER DEFAULT 0,
    message TEXT DEFAULT ''
);
"""


@contextmanager
def get_conn(db_path: Path = DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA busy_timeout = 30000;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        # Safe online migration for P1-06 active universe tracking
        cols = {str(r[1]) for r in conn.execute("PRAGMA table_info(symbols)").fetchall()}
        if "last_seen_date" not in cols:
            conn.execute("ALTER TABLE symbols ADD COLUMN last_seen_date TEXT DEFAULT ''")


def is_us_quote_date_compatible(bar_date: str, updated_at: str) -> bool:
    """미국장 거래일(ET) 기준 시세 관측일 정합성 검증 (주말·시차 KST+14h 고려 최대 +3일 휴장 구간 허용)."""
    b_str = str(bar_date or "").strip()[:10]
    u_str = str(updated_at or "").strip().replace("T", " ")
    u_date = u_str[:10]
    if len(b_str) != 10 or len(u_date) != 10:
        return False
    try:
        d_bar = datetime.strptime(b_str, "%Y-%m-%d").date()
        d_sym = datetime.strptime(u_date, "%Y-%m-%d").date()
    except ValueError:
        return False
    gap = (d_sym - d_bar).days
    if 0 <= gap <= 1:
        # KST 06:00~22:30은 전일 US ET 마감 시세를 그대로 관측(+1 calendar day 정상!)
        return True
    if 2 <= gap <= 3 and all((d_bar + timedelta(days=k)).weekday() >= 5 for k in range(1, min(gap, 3))):
        return True
    return False


def upsert_symbols(rows: Iterable[dict[str, Any]], db_path: Path = DB_PATH) -> int:
    now_dt = datetime.now()
    now_iso = now_dt.isoformat(timespec="seconds")
    today_iso = now_dt.strftime("%Y-%m-%d")
    payload = []
    for r in rows:
        raw_chg = r.get("change_pct")
        chg_val = float(raw_chg) if raw_chg is not None else None
        payload.append((
            str(r["code"]).strip().upper(),
            str(r.get("reuters_code") or "").strip(),
            str(r.get("name") or r["code"]).strip(),
            str(r.get("name_en") or "").strip(),
            str(r.get("market") or "NASDAQ").strip(),
            str(r.get("sector") or "기타").strip(),
            str(r.get("industry_raw") or "").strip(),
            float(r.get("close") or 0.0),
            chg_val,
            float(r.get("market_cap") or 0.0),
            int(r.get("volume") or 0),
            float(r.get("trading_value") or 0.0),
            1 if r.get("is_etf") else 0,
            str(r.get("cik") or "").strip(),
            (float(r["dividend_yield"]) if r.get("dividend_yield") is not None else None),
            (str(r["updated_at"]) if ("updated_at" in r and r["updated_at"] is not None) else now_iso),
            str(r.get("last_seen_date") or today_iso),
        ))
    if not payload:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO symbols (
                code, reuters_code, name, name_en, market, sector, industry_raw,
                close, change_pct, market_cap, volume, trading_value, is_etf,
                cik, dividend_yield, updated_at, last_seen_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                reuters_code = CASE WHEN excluded.reuters_code != '' THEN excluded.reuters_code ELSE symbols.reuters_code END,
                name = excluded.name,
                name_en = CASE WHEN excluded.name_en != '' THEN excluded.name_en ELSE symbols.name_en END,
                market = excluded.market,
                sector = CASE WHEN excluded.sector != '' AND excluded.sector != '기타' THEN excluded.sector ELSE symbols.sector END,
                industry_raw = CASE WHEN excluded.industry_raw != '' THEN excluded.industry_raw ELSE symbols.industry_raw END,
                close = excluded.close,
                change_pct = excluded.change_pct,
                market_cap = CASE WHEN excluded.market_cap > 0 THEN excluded.market_cap ELSE symbols.market_cap END,
                volume = excluded.volume,
                trading_value = excluded.trading_value,
                is_etf = excluded.is_etf,
                cik = CASE WHEN excluded.cik != '' THEN excluded.cik ELSE symbols.cik END,
                dividend_yield = COALESCE(excluded.dividend_yield, symbols.dividend_yield),
                updated_at = excluded.updated_at,
                last_seen_date = excluded.last_seen_date
            """,
            payload,
        )
    return len(payload)


def upsert_ohlcv_batch(rows: Iterable[tuple[str, str, float, float, float, float, int]], db_path: Path = DB_PATH) -> int:
    data = list(rows)
    if not data:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO daily_ohlcv (code, trade_date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code, trade_date) DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                volume = excluded.volume
            """,
            data,
        )
    return len(data)


def replace_ohlcv_for_code(
    code: str,
    rows: Iterable[tuple[str, str, float, float, float, float, int]],
    db_path: Path = DB_PATH,
    min_rows: int = 25,
    min_max_date: str = "",
) -> int:
    dedup: dict[str, tuple[str, str, float, float, float, float, int]] = {}
    for row in rows:
        if not row or len(row) < 7:
            continue
        td = str(row[1]).strip()
        cl = float(row[5] or 0.0)
        if not td or cl <= 0:
            continue
        dedup[td] = (str(code), td, float(row[2]), float(row[3]), float(row[4]), cl, int(row[6] or 0))
    clean = [dedup[k] for k in sorted(dedup.keys())]
    if len(clean) < min_rows:
        raise RuntimeError(f"US OHLCV 교체 거부({code}): {len(clean)}봉 < 최소 {min_rows}봉")
    if min_max_date and clean[-1][1] < min_max_date:
        raise RuntimeError(f"US OHLCV 교체 거부({code}): 최신일 {clean[-1][1]} < 기존 {min_max_date}")
    with get_conn(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM daily_ohlcv WHERE code = ?", (code,))
        conn.executemany(
            "INSERT INTO daily_ohlcv (code, trade_date, open, high, low, close, volume) VALUES (?, ?, ?, ?, ?, ?, ?)",
            clean,
        )
    return len(clean)


def upsert_financial(code: str, fin: dict[str, Any], db_path: Path = DB_PATH) -> None:
    """재무 레코드 업서트 (P0-A: 동일 회계월 재수집 포함, 완전한 기간 스냅샷 저장 시 과거 COALESCE 잔존 전면 차단)."""
    now_iso = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO financials (
                code, sector, per, pbr, roe, roa, debt_ratio, revenue_yoy,
                op_income, op_income_prev, net_income, div_yield,
                fin_period, fin_basis, statement_json, consensus_json, source, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                sector = CASE WHEN excluded.sector != '' THEN excluded.sector ELSE financials.sector END,
                per = CASE WHEN excluded.fin_period != '' THEN excluded.per ELSE COALESCE(excluded.per, financials.per) END,
                pbr = CASE WHEN excluded.fin_period != '' THEN excluded.pbr ELSE COALESCE(excluded.pbr, financials.pbr) END,
                roe = CASE WHEN excluded.fin_period != '' THEN excluded.roe ELSE COALESCE(excluded.roe, financials.roe) END,
                roa = CASE WHEN excluded.fin_period != '' THEN excluded.roa ELSE COALESCE(excluded.roa, financials.roa) END,
                debt_ratio = CASE WHEN excluded.fin_period != '' THEN excluded.debt_ratio ELSE COALESCE(excluded.debt_ratio, financials.debt_ratio) END,
                revenue_yoy = CASE WHEN excluded.fin_period != '' THEN excluded.revenue_yoy ELSE COALESCE(excluded.revenue_yoy, financials.revenue_yoy) END,
                op_income = CASE WHEN excluded.fin_period != '' THEN excluded.op_income ELSE COALESCE(excluded.op_income, financials.op_income) END,
                op_income_prev = CASE WHEN excluded.fin_period != '' THEN excluded.op_income_prev ELSE COALESCE(excluded.op_income_prev, financials.op_income_prev) END,
                net_income = CASE WHEN excluded.fin_period != '' THEN excluded.net_income ELSE COALESCE(excluded.net_income, financials.net_income) END,
                div_yield = CASE WHEN excluded.fin_period != '' THEN excluded.div_yield ELSE COALESCE(excluded.div_yield, financials.div_yield) END,
                fin_period = CASE WHEN excluded.fin_period != '' THEN excluded.fin_period ELSE financials.fin_period END,
                fin_basis = CASE WHEN excluded.fin_period != '' THEN excluded.fin_basis ELSE financials.fin_basis END,
                statement_json = CASE WHEN excluded.fin_period != '' THEN excluded.statement_json WHEN excluded.statement_json != '' THEN excluded.statement_json ELSE financials.statement_json END,
                consensus_json = CASE WHEN excluded.consensus_json != '' THEN excluded.consensus_json ELSE financials.consensus_json END,
                source = excluded.source,
                updated_at = excluded.updated_at
            """,
            (
                code,
                fin.get("sector", ""),
                fin.get("per"),
                fin.get("pbr"),
                fin.get("roe"),
                fin.get("roa"),
                fin.get("debt_ratio"),
                fin.get("revenue_yoy"),
                fin.get("op_income"),
                fin.get("op_income_prev"),
                fin.get("net_income"),
                fin.get("div_yield"),
                fin.get("fin_period", ""),
                fin.get("fin_basis", "확정"),
                fin.get("statement_json", ""),
                fin.get("consensus_json", ""),
                fin.get("source", "naver_sec"),
                now_iso,
            ),
        )


def upsert_company_profile(code: str, prof: dict[str, Any], db_path: Path = DB_PATH) -> None:
    now_iso = datetime.now().isoformat(timespec="seconds")
    ov_json = str(prof.get("overview_json") or "").strip()
    lv_json = str(prof.get("live_val_json") or "").strip()
    cs_json = str(prof.get("consensus_json") or "").strip()
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO company_profiles (
                code, raw_industry, products, listing_date, ceo, homepage, region,
                overview_json, live_val_json, consensus_json, cik,
                overview_updated_at, val_updated_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                raw_industry = CASE WHEN excluded.raw_industry != '' THEN excluded.raw_industry ELSE company_profiles.raw_industry END,
                products = CASE WHEN excluded.products != '' THEN excluded.products ELSE company_profiles.products END,
                listing_date = CASE WHEN excluded.listing_date != '' THEN excluded.listing_date ELSE company_profiles.listing_date END,
                ceo = CASE WHEN excluded.ceo != '' THEN excluded.ceo ELSE company_profiles.ceo END,
                homepage = CASE WHEN excluded.homepage != '' THEN excluded.homepage ELSE company_profiles.homepage END,
                region = CASE WHEN excluded.region != '' THEN excluded.region ELSE company_profiles.region END,
                overview_json = CASE WHEN excluded.overview_json NOT IN ('', '[]') THEN excluded.overview_json ELSE company_profiles.overview_json END,
                live_val_json = CASE WHEN excluded.live_val_json NOT IN ('', '{}') THEN excluded.live_val_json ELSE company_profiles.live_val_json END,
                consensus_json = CASE WHEN excluded.consensus_json NOT IN ('', '{}') THEN excluded.consensus_json ELSE company_profiles.consensus_json END,
                cik = CASE WHEN excluded.cik != '' THEN excluded.cik ELSE company_profiles.cik END,
                overview_updated_at = CASE WHEN excluded.overview_updated_at != '' THEN excluded.overview_updated_at ELSE company_profiles.overview_updated_at END,
                val_updated_at = CASE WHEN excluded.val_updated_at != '' THEN excluded.val_updated_at ELSE company_profiles.val_updated_at END,
                updated_at = excluded.updated_at
            """,
            (
                code,
                str(prof.get("raw_industry") or ""),
                str(prof.get("products") or ""),
                str(prof.get("listing_date") or ""),
                str(prof.get("ceo") or ""),
                str(prof.get("homepage") or ""),
                str(prof.get("region") or ""),
                ov_json or "[]",
                lv_json or "{}",
                cs_json or "{}",
                str(prof.get("cik") or ""),
                now_iso if ov_json and ov_json != "[]" else "",
                now_iso if lv_json and lv_json != "{}" else "",
                now_iso,
            ),
        )


def get_ohlcv_stats(db_path: Path = DB_PATH) -> dict[str, tuple[int, str]]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT code, COUNT(*) AS cnt, MAX(trade_date) AS max_d FROM daily_ohlcv GROUP BY code"
        ).fetchall()
    return {r["code"]: (int(r["cnt"]), str(r["max_d"])) for r in rows}


def get_recent_ohlcv_tail(db_path: Path = DB_PATH, tail_n: int = 8) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT code, trade_date, close FROM (
                SELECT code, trade_date, close,
                       ROW_NUMBER() OVER (PARTITION BY code ORDER BY trade_date DESC) AS rn
                FROM daily_ohlcv
            ) WHERE rn <= ?
            """,
            (tail_n,),
        ).fetchall()
    for r in rows:
        out.setdefault(r["code"], {})[str(r["trade_date"])] = float(r["close"])
    return out


def get_fresh_financial_codes(max_age_days: int = 14, db_path: Path = DB_PATH) -> set[str]:
    cutoff = (datetime.now() - timedelta(days=max_age_days)).isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT code FROM financials WHERE updated_at >= ? AND statement_json != ''",
            (cutoff,),
        ).fetchall()
    return {r["code"] for r in rows}


def get_fresh_profile_codes(max_age_days: int = 30, db_path: Path = DB_PATH) -> set[str]:
    cutoff = (datetime.now() - timedelta(days=max_age_days)).isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT code FROM company_profiles WHERE overview_updated_at >= ? AND overview_json != '[]'",
            (cutoff,),
        ).fetchall()
    return {r["code"] for r in rows}


def stage_ranking_version(
    run_id: int,
    as_of_date: str,
    tab_bundles: dict[str, list[dict[str, Any]]],
    db_path: Path = DB_PATH,
) -> None:
    """P0-D: 포인터 승격 전에 비활성 ranking_versions만 안전하게 스테이징(기존 active_releases·daily_rankings 불변)."""
    with get_conn(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        for tab, rows in tab_bundles.items():
            conn.execute("DELETE FROM ranking_versions WHERE run_id = ? AND tab = ?", (run_id, tab))
            payload_v = []
            for idx, r in enumerate(rows, start=1):
                rank_pos = int(r.get("rank") or idx)
                payload_v.append((
                    run_id, as_of_date, tab, str(r["code"]), rank_pos,
                    int(r.get("fin_score") or 0), int(r.get("rebound_score") or 0),
                    float(r.get("close") or 0.0), str(r.get("name") or ""),
                    str(r.get("market") or ""), str(r.get("sector") or ""),
                ))
            if payload_v:
                conn.executemany(
                    """
                    INSERT INTO ranking_versions
                    (run_id, as_of_date, tab, code, rank_pos, fin_score, rebound_score, close, name, market, sector)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    payload_v,
                )
            conn.execute(
                """
                INSERT INTO ranking_version_tabs (run_id, as_of_date, tab, row_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(run_id, tab) DO UPDATE SET as_of_date = excluded.as_of_date, row_count = excluded.row_count
                """,
                (run_id, as_of_date, tab, len(payload_v)),
            )


def activate_ranking_release(
    run_id: int,
    as_of_date: str,
    release_dir: str,
    db_path: Path = DB_PATH,
) -> None:
    """P0-D: 포인터 커밋 이후 스테이징된 ranking_versions를 daily_rankings·active_releases에 반영."""
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_conn(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        tabs = [
            str(r["tab"])
            for r in conn.execute("SELECT DISTINCT tab FROM ranking_version_tabs WHERE run_id = ?", (run_id,)).fetchall()
        ]
        for tab in tabs:
            conn.execute("DELETE FROM daily_rankings WHERE as_of_date = ? AND tab = ?", (as_of_date, tab))
            conn.execute(
                """
                INSERT INTO daily_rankings
                (as_of_date, tab, code, rank_pos, fin_score, rebound_score, close, name, market, sector)
                SELECT as_of_date, tab, code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM ranking_versions
                WHERE run_id = ? AND tab = ?
                """,
                (run_id, tab),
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
            (as_of_date, run_id, release_dir, now_iso),
        )


def commit_ranking_version_and_activate(
    run_id: int,
    as_of_date: str,
    release_dir: str,
    tab_bundles: dict[str, list[dict[str, Any]]],
    db_path: Path = DB_PATH,
) -> None:
    stage_ranking_version(run_id, as_of_date, tab_bundles, db_path=db_path)
    activate_ranking_release(run_id, as_of_date, release_dir, db_path=db_path)


def get_previous_rankings(
    current_date: str,
    tab: str,
    target_trading_days: int = 5,
    db_path: Path = DB_PATH,
) -> tuple[str | None, dict[str, dict[str, Any]], int]:
    if not db_path.exists():
        return None, {}, 0
    with get_conn(db_path) as conn:
        dates_rows = conn.execute(
            "SELECT DISTINCT as_of_date FROM daily_rankings WHERE tab = ? AND as_of_date < ? ORDER BY as_of_date DESC LIMIT ?",
            (tab, current_date, max(target_trading_days, 1)),
        ).fetchall()
        if not dates_rows:
            return None, {}, 0
        picked_idx = min(len(dates_rows) - 1, target_trading_days - 1)
        prev_date = str(dates_rows[picked_idx]["as_of_date"])
        rows = conn.execute(
            "SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector FROM daily_rankings WHERE as_of_date = ? AND tab = ?",
            (prev_date, tab),
        ).fetchall()
    out = {
        str(r["code"]): {
            "rank": int(r["rank_pos"]),
            "fin_score": int(r["fin_score"]),
            "rebound_score": int(r["rebound_score"]),
            "close": float(r["close"]),
            "name": str(r["name"] or ""),
            "market": str(r["market"] or ""),
            "sector": str(r["sector"] or ""),
        }
        for r in rows
    }
    return prev_date, out, picked_idx + 1


def log_run_start(db_path: Path = DB_PATH) -> int:
    now_iso = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO run_logs (started_at, status, message) VALUES (?, 'running', '')",
            (now_iso,),
        )
        return int(cur.lastrowid)


def log_run_end(
    run_id: int,
    status: str,
    symbols_count: int = 0,
    analyzed_count: int = 0,
    message: str = "",
    db_path: Path = DB_PATH,
) -> None:
    now_iso = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        conn.execute(
            """
            UPDATE run_logs
            SET finished_at = ?, status = ?, symbols_count = ?, analyzed_count = ?, message = ?
            WHERE id = ?
            """,
            (now_iso, status, symbols_count, analyzed_count, message, run_id),
        )


_REL_DIR_RE = re.compile(r"^run_([1-9]\d*)(?:_|\Z)")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")


def atomic_write_json(path: Path, payload: Any) -> None:
    """P0-C: UTF-8 LF 바이트로 직접 기록해 Windows 작업 트리·Git blob·Linux CI 체크아웃 SHA-256을 100% 일치."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    payload_bytes = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    try:
        tmp.write_bytes(payload_bytes)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def resolve_active_release_dir(data_dir: Path = DATA_DIR, latest_dir: Path = LATEST_DIR) -> Path:
    ext_ptr = data_dir / "current_release.json"
    if ext_ptr.is_file():
        try:
            ptr = json.loads(ext_ptr.read_text(encoding="utf-8"))
            rel_name = str(ptr.get("release_dir") or "").strip()
            rid = ptr.get("run_id")
            as_of = str(ptr.get("as_of_date") or "").strip()
            acnt = ptr.get("analyzed_count")
            if (
                type(rid) is int and rid > 0
                and type(acnt) is int and acnt > 0
                and _ISO_DATE_RE.match(as_of)
                and rel_name and re.match(r"^[A-Za-z0-9_.-]+\Z", rel_name)
            ):
                m_dir = _REL_DIR_RE.match(rel_name)
                if (not m_dir) or int(m_dir.group(1)) == rid:
                    cand = data_dir / "releases" / rel_name
                    if cand.is_dir() and not (cand / ".uncommitted").exists() and (cand / "release.json").is_file():
                        return cand
        except Exception:
            pass
    # P0-G: During the brief pointer-commit -> .uncommitted-unlink window, NEVER fall back to mutable latest_dir
    # when an immutable prior committed release exists in releases/!
    lat_rel = latest_dir / "release.json"
    if lat_rel.is_file():
        try:
            lobj = json.loads(lat_rel.read_text(encoding="utf-8"))
            l_name = str(lobj.get("release_dir") or "").strip()
            if l_name and re.match(r"^[A-Za-z0-9_.-]+\Z", l_name):
                l_cand = data_dir / "releases" / l_name
                if l_cand.is_dir() and not (l_cand / ".uncommitted").exists() and (l_cand / "release.json").is_file():
                    return l_cand
        except Exception:
            pass
    rel_root = data_dir / "releases"
    if rel_root.is_dir():
        def _rel_sort_key(p: Path) -> tuple[int, str]:
            m_k = _REL_DIR_RE.match(p.name)
            return (int(m_k.group(1)) if m_k else -1, p.name)
        for d in sorted(rel_root.iterdir(), key=_rel_sort_key, reverse=True):
            if d.is_dir() and not (d / ".uncommitted").exists() and (d / "release.json").is_file():
                return d
    return latest_dir


def validate_snapshot_structure(
    snap: Any,
    *,
    expected_run_id: int | None = None,
    expected_as_of_date: str | None = None,
) -> tuple[bool, str]:
    if not isinstance(snap, dict):
        return False, "snapshot_not_dict"
    meta = snap.get("meta")
    macro = snap.get("macro")
    sectors = snap.get("sectors")
    tabs = snap.get("tabs")
    if not isinstance(meta, dict):
        return False, "meta_not_dict"
    if not isinstance(macro, dict) or not isinstance(macro.get("indices"), list):
        return False, "macro_invalid"
    if not isinstance(sectors, list):
        return False, "sectors_not_list"
    if not isinstance(tabs, dict):
        return False, "tabs_not_dict"
    for tk in ("top30", "top100", "weekly_surge", "weekly_changes", "watch_candidates", "etf_rebound"):
        if not isinstance(tabs.get(tk), list):
            return False, f"tab_{tk}_not_list"
    rid = meta.get("run_id")
    if type(rid) is not int or rid <= 0:
        return False, f"invalid_run_id:{rid!r}"
    if expected_run_id is not None and rid != expected_run_id:
        return False, f"run_id_mismatch:{rid}!={expected_run_id}"
    as_of = meta.get("as_of_date")
    if not isinstance(as_of, str) or not _ISO_DATE_RE.match(as_of):
        return False, f"invalid_as_of:{as_of!r}"
    if expected_as_of_date is not None and as_of != expected_as_of_date:
        return False, f"as_of_mismatch:{as_of}!={expected_as_of_date}"
    acnt = meta.get("analyzed_count")
    if type(acnt) is not int or acnt <= 0:
        return False, f"invalid_analyzed_count:{acnt!r}"
    return True, "ok"


def prune_old_releases(releases_root: Path, keep_names: set[str], max_keep: int = 8) -> None:
    if not releases_root.is_dir():
        return
    dirs = sorted(
        [d for d in releases_root.iterdir() if d.is_dir() and _REL_DIR_RE.match(d.name)],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    kept = 0
    for d in dirs:
        if d.name in keep_names:
            kept += 1
            continue
        if kept < max_keep:
            kept += 1
            continue
        try:
            shutil.rmtree(d)
        except OSError:
            pass
