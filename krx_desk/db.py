"""db.py — 3,000+ 종목 시세(5년치 일봉), 재무, 스냅샷 이력을 관리하는 로컬 SQLite 저장소."""
from __future__ import annotations

import ctypes
import json
import os
import re
import shutil
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

from .config import DATA_DIR, DB_PATH, LATEST_DIR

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
    statement_json TEXT DEFAULT '',  -- 연간/분기 요약 재무제표 JSON
    source TEXT DEFAULT 'naver',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS company_profiles (
    code TEXT PRIMARY KEY,
    raw_industry TEXT DEFAULT '',    -- KRX KIND 세부분야 (예: 소프트웨어 개발 및 공급업)
    products TEXT DEFAULT '',        -- KRX KIND 주요제품 (예: AI 관제 인프라, AI 관제 플랫폼 등)
    listing_date TEXT DEFAULT '',    -- 상장일 (YYYY-MM-DD)
    ceo TEXT DEFAULT '',             -- 대표자명
    homepage TEXT DEFAULT '',        -- 공식 홈페이지
    region TEXT DEFAULT '',          -- 본사 지역
    overview_json TEXT DEFAULT '[]', -- 기업 개요 요약 문장 리스트 JSON
    live_val_json TEXT DEFAULT '{}', -- 현재 밸류에이션(PER/PBR/EPS/BPS/외인비율/52주고저) JSON
    overview_updated_at TEXT DEFAULT '', -- WiseReport 기업개요 갱신 시각
    val_updated_at TEXT DEFAULT '',      -- 네이버 현재 밸류에이션 관측 시각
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

CREATE TABLE IF NOT EXISTS ranking_version_tabs (
    run_id INTEGER NOT NULL,
    as_of_date TEXT NOT NULL,
    tab TEXT NOT NULL,
    row_count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (run_id, tab)
);

CREATE INDEX IF NOT EXISTS idx_ranking_version_tabs_date ON ranking_version_tabs (as_of_date, tab, run_id);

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
    resolved_at INTEGER,
    request_key TEXT
);

CREATE TABLE IF NOT EXISTS faq_replies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    note_id INTEGER NOT NULL,
    author TEXT NOT NULL DEFAULT '',
    is_admin INTEGER NOT NULL DEFAULT 0,
    body TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    request_key TEXT,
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
        if "statement_json" not in fin_cols:
            conn.execute("ALTER TABLE financials ADD COLUMN statement_json TEXT DEFAULT ''")
        prof_cols = {r[1] for r in conn.execute("PRAGMA table_info(company_profiles)").fetchall()}
        # Codex 6.3 P1-4: Leave migrated overview/val timestamps blank instead of copying potentially KIND-touched updated_at
        if "overview_updated_at" not in prof_cols:
            conn.execute("ALTER TABLE company_profiles ADD COLUMN overview_updated_at TEXT DEFAULT ''")
        if "val_updated_at" not in prof_cols:
            conn.execute("ALTER TABLE company_profiles ADD COLUMN val_updated_at TEXT DEFAULT ''")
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
        _ensure_faq_tables(conn)
        conn.commit()


@contextmanager
def get_conn(db_path: Path = DB_PATH, *, immediate: bool = False):
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    if immediate:
        conn.isolation_level = None
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            if conn.in_transaction:
                conn.execute("COMMIT")
        except Exception:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()
        return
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
            float(r["change_pct"]) if r.get("change_pct") is not None else None,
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


INT32_VOLUME_CAP = 2_147_483_647


def is_quote_date_compatible_for_bar(bar_date: str, updated_at: str) -> bool:
    """symbols.updated_at 관측 시각이 bar_date 거래일 세션에 속하는지 검증.

    - 동일 거래일(day_gap == 0): 허용
    - 주말 휴장 구간(토/일, day_gap 1~2, 사이·당일 모두 토/일): 허용
    - 직후 평일 개장 전(09:00 KST 미만, day_gap 1~3, 사이 날짜는 모두 토/일): 허용
    - 평일 09:00 이후 전일 일봉 매칭 등(예: 화요일 일봉 + 수요일 09:27 시세)은 차단(fail-closed).
    """
    b_str = str(bar_date or "").strip()[:10]
    u_str = str(updated_at or "").strip().replace("T", " ")
    u_date = u_str[:10]
    u_time = u_str[11:16] if len(u_str) >= 16 else ""
    if len(b_str) != 10 or len(u_date) != 10:
        return False
    try:
        d_bar = datetime.strptime(b_str, "%Y-%m-%d").date()
        d_sym = datetime.strptime(u_date, "%Y-%m-%d").date()
    except ValueError:
        return False
    day_gap = (d_sym - d_bar).days
    if day_gap == 0:
        return True
    if day_gap < 0 or day_gap > 3:
        return False
    if day_gap <= 2 and all((d_bar + timedelta(days=k)).weekday() >= 5 for k in range(1, day_gap + 1)):
        return True
    if (
        d_sym.weekday() < 5
        and bool(u_time and u_time < "09:00")
        and all((d_bar + timedelta(days=k)).weekday() >= 5 for k in range(1, day_gap))
    ):
        return True
    return False


def is_closing_quote_for_bar(bar_date: str, updated_at: str) -> bool:
    """symbols.updated_at이 bar_date의 장 마감(>=15:35 KST) 이후 확정 시세 관측인지 검증."""
    b_str = str(bar_date or "").strip()[:10]
    u_str = str(updated_at or "").strip().replace("T", " ")
    u_date = u_str[:10]
    u_time = u_str[11:16] if len(u_str) >= 16 else ""
    if not is_quote_date_compatible_for_bar(b_str, u_str):
        return False
    if u_date == b_str:
        return bool(u_time and u_time >= "15:35")
    return True


def upsert_ohlcv_batch(rows: Iterable[tuple[str, str, int, int, int, int, int]], db_path: Path = DB_PATH) -> int:
    data = list(rows)
    if not data:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO daily_ohlcv
            (code, trade_date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code, trade_date) DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                volume = CASE
                    WHEN excluded.volume = 2147483647
                         AND daily_ohlcv.volume > 2147483647
                         AND daily_ohlcv.close = excluded.close
                    THEN daily_ohlcv.volume
                    ELSE excluded.volume
                END
            """,
            data,
        )
    return len(data)


def replace_ohlcv_for_code(
    code: str,
    rows: Iterable[tuple[str, str, int, int, int, int, int]],
    db_path: Path = DB_PATH,
    min_rows: int = 25,
    required_latest_date: str = "",
    verify_points: dict[str, int] | None = None,
    verify_ratio: float | None = None,
    verify_ratio_before: str = "",
    full_count: int = 1260,
) -> int:
    """수정주가·액면분할·병합 등으로 과거 종가 기준이 바뀐 종목의 일봉을 검증 후 원자 교체.

    Codex 6.3 R4 P0-1: 기존 DB 최신일·보존 거래일 집합·전체 중첩 구간의 조정 비율 일관성까지
    DELETE 실행 전에 엄격 검증해 동반 후퇴·중간 누락·부분 조정 응답으로 인한 이력 손실을 원천 차단합니다.
    """
    dedup: dict[str, tuple[str, str, int, int, int, int, int]] = {}
    for row in rows:
        if not row or len(row) < 7:
            continue
        r_code, td, o, h, l, c, v = row[0], str(row[1]), int(row[2]), int(row[3]), int(row[4]), int(row[5]), int(row[6])
        if r_code != code or len(td) != 10 or c <= 0:
            continue
        dedup[td] = (r_code, td, o, h, l, c, v)
    clean = [dedup[k] for k in sorted(dedup.keys())]
    if len(clean) < max(1, int(min_rows)):
        raise ValueError(f"Incomplete rebase OHLCV for {code}: got {len(clean)} < required {min_rows}")
    if required_latest_date and clean[-1][1] < required_latest_date:
        raise ValueError(
            f"Stale rebase latest date for {code}: got {clean[-1][1]} < required {required_latest_date}"
        )
    if verify_points:
        for v_td, v_close in verify_points.items():
            if v_close <= 0:
                continue
            hit = dedup.get(v_td)
            if hit is None:
                raise ValueError(f"Missing rebase verify date {v_td} for {code}")
            if abs(hit[5] - v_close) / max(1, v_close) > 0.02:
                raise ValueError(
                    f"Rebase price mismatch on {v_td} for {code}: got {hit[5]} vs expected {v_close}"
                )
    with get_conn(db_path) as conn:
        existing_rows = conn.execute(
            "SELECT trade_date, close FROM daily_ohlcv WHERE code = ? ORDER BY trade_date",
            (code,),
        ).fetchall()
        if existing_rows:
            existing_max_td = str(existing_rows[-1][0])
            req_floor = max(existing_max_td, required_latest_date) if required_latest_date else existing_max_td
            if clean[-1][1] < req_floor:
                raise ValueError(
                    f"Rebase regresses latest trade_date for {code}: got {clean[-1][1]} < floor {req_floor}"
                )
            # Enforce zero silent bar drops across the retained history window
            expected_min = min(len(existing_rows), max(1, int(full_count)))
            if len(clean) < expected_min:
                raise ValueError(
                    f"Rebase shrinks bar count for {code}: got {len(clean)} < existing {expected_min}"
                )
            first_new_td = clean[0][1]
            missing_dates = [str(td) for td, _ in existing_rows if str(td) >= first_new_td and str(td) not in dedup]
            if missing_dates:
                raise ValueError(
                    f"Rebase drops {len(missing_dates)} existing trade dates for {code} (e.g. {missing_dates[:3]})"
                )
            # Codex 6.3 R5/R7 P0-A & P0-1: Check EVERY overlapping pre-rebase bar against verify_ratio using
            # adaptive tight tolerance (blocks 0.9x/0.95x/0.8x/0.2x unadjusted middle bars while allowing integer tick
            # rounding), AND reject any NEW unadjusted >±35% single-day jump not already present in existing DB!
            old_by_td = {str(td): int(old_c or 0) for td, old_c in existing_rows}
            if verify_ratio is not None and verify_ratio > 0:
                cutoff_td = verify_ratio_before or existing_max_td
                pre_pairs = [
                    (str(td), int(old_c), dedup[str(td)][5])
                    for td, old_c in existing_rows
                    if str(td) <= cutoff_td and str(td) in dedup and int(old_c or 0) > 0
                ]
                if pre_pairs:
                    import math as _math
                    unadjusted_cnt = 0
                    bad_cnt = 0
                    # Walk backward from cutoff_td toward older bars so we detect a genuine historical
                    # split-cancellation boundary (e.g., 021045: old DB had a >=35% jump on 2024-09-24->25
                    # that a subsequent opposing reverse-split HEALED to <35% in the new series).
                    # NEVER switches segment ratio unless old DB ALREADY had a >=35% jump that new series healed!
                    active_ratio = float(verify_ratio)
                    next_old_c: int | None = None
                    next_new_c: int | None = None
                    for td_p, old_c, new_c in reversed(pre_pairs):
                        if (
                            next_old_c is not None
                            and next_new_c is not None
                            and old_c > 0
                            and new_c > 0
                            and abs(next_old_c - old_c) / old_c >= 0.35
                            and abs(next_new_c - new_c) / new_c < 0.35
                        ):
                            cand_seg_ratio = new_c / old_c
                            if abs(cand_seg_ratio - active_ratio) / max(1e-6, active_ratio) >= 0.05:
                                active_ratio = cand_seg_ratio
                        next_old_c = old_c
                        next_new_c = new_c

                        rel_tol = min(0.03, max(0.015, abs(active_ratio - 1.0) * 0.35))
                        expected_c = old_c * active_ratio
                        # Codex 6.3 R8 P2-1: Allow exact integer rounding of old_c * active_ratio first
                        # so ultra-cheap stocks (e.g. 5~8원 -> 4~7원 under 0.9x) are never false-rejected.
                        lo_r = max(1, _math.floor(expected_c))
                        hi_r = max(1, _math.ceil(expected_c))
                        if lo_r <= new_c <= hi_r:
                            continue
                        # Codex 6.3 R8 P0-1: ZERO tolerance for even 1 unadjusted old-price bar!
                        if abs(active_ratio - 1.0) >= 0.02 and abs(new_c - old_c) <= max(1.0, old_c * 0.01):
                            unadjusted_cnt += 1
                            continue
                        tick_slack = max(2.0, expected_c * rel_tol)
                        if abs(new_c - expected_c) > tick_slack:
                            bad_cnt += 1
                    if unadjusted_cnt > 0:
                        raise ValueError(
                            f"Rebase contains {unadjusted_cnt} unadjusted old-price bar(s) for {code} (expected ratio={verify_ratio:.4f})"
                        )
                    # Allow at most 1% tiny Nextrade tick outliers, NEVER unadjusted bars
                    max_outliers = max(0, int(len(pre_pairs) * 0.01))
                    if bad_cnt > max_outliers:
                        raise ValueError(
                            f"Rebase per-bar ratio mismatch for {code}: {bad_cnt}/{len(pre_pairs)} bars deviate from expected ratio={verify_ratio:.4f}"
                        )
            # Also verify the replacement series does not introduce a NEW unadjusted >±35% single-day jump
            # (allow pre-existing historical jumps whose exact relative ratio already existed in existing_rows)
            for k_c in range(1, len(clean)):
                td_prev_c, pc_c = clean[k_c - 1][1], clean[k_c - 1][5]
                td_curr_c, cc_c = clean[k_c][1], clean[k_c][5]
                if pc_c > 0 and cc_c > 0 and abs(cc_c - pc_c) / pc_c > 0.35:
                    old_pc = old_by_td.get(td_prev_c, 0)
                    old_cc = old_by_td.get(td_curr_c, 0)
                    if old_pc > 0 and old_cc > 0:
                        old_jump_r = old_cc / old_pc
                        new_jump_r = cc_c / pc_c
                        if abs(new_jump_r - old_jump_r) / max(1e-6, old_jump_r) <= 0.05:
                            continue
                    raise ValueError(
                        f"Rebase series still contains unadjusted jump on {td_curr_c} for {code}: {pc_c} -> {cc_c}"
                    )
        conn.execute("DELETE FROM daily_ohlcv WHERE code = ?", (code,))
        conn.executemany(
            """
            INSERT OR REPLACE INTO daily_ohlcv
            (code, trade_date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            clean,
        )
    return len(clean)


def get_latest_ohlcv_closes(before_date: str, db_path: Path = DB_PATH) -> dict[str, tuple[str, int]]:
    """Codex 6.3 R3 P0-B: 거래정지 공백 기간과 무관하게 종목별 마지막 유효 거래일·종가 반환."""
    out: dict[str, tuple[str, int]] = {}
    if not db_path.exists():
        return out
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            SELECT o.code, o.trade_date, o.close
            FROM daily_ohlcv o
            JOIN (
                SELECT code, MAX(trade_date) AS mx
                FROM daily_ohlcv
                WHERE trade_date < ?
                GROUP BY code
            ) m ON o.code = m.code AND o.trade_date = m.mx
            """,
            (before_date,),
        )
        for code, td, cl in cur:
            out[str(code)] = (str(td), int(cl or 0))
    return out


def get_recent_ohlcv_closes(before_date: str, lookback_days: int = 25, db_path: Path = DB_PATH) -> dict[str, dict[str, int]]:
    """증분 일봉 갱신 시 수정주가·기준가 변동을 대조할 기존 종목별 (trade_date -> close) 맵 반환."""
    out: dict[str, dict[str, int]] = {}
    if not db_path.exists():
        return out
    try:
        from datetime import timedelta as _td
        cut_dt = (datetime.strptime(before_date[:10], "%Y-%m-%d") - _td(days=lookback_days * 2)).strftime("%Y-%m-%d")
    except Exception:
        cut_dt = "2000-01-01"
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "SELECT code, trade_date, close FROM daily_ohlcv WHERE trade_date >= ? AND trade_date < ?",
            (cut_dt, before_date),
        )
        for code, td, cl in cur:
            dmap = out.get(code)
            if dmap is None:
                dmap = {}
                out[code] = dmap
            dmap[td] = int(cl or 0)
    return out


def get_ohlcv_closes_for_codes(
    codes: list[str],
    before_date: str,
    db_path: Path = DB_PATH,
) -> dict[str, dict[str, int]]:
    """Codex 6.3 R6 P0-1: 기존 200봉 미만 종목의 전체 기존 (trade_date -> close) 이력을 조회해 부분 조정 오염 차단."""
    out: dict[str, dict[str, int]] = {}
    if not codes or not db_path.exists():
        return out
    chunk_sz = 400
    with get_conn(db_path) as conn:
        for i in range(0, len(codes), chunk_sz):
            sub = codes[i: i + chunk_sz]
            qmarks = ",".join("?" for _ in sub)
            cur = conn.execute(
                f"SELECT code, trade_date, close FROM daily_ohlcv WHERE code IN ({qmarks}) AND trade_date < ?",
                (*sub, before_date),
            )
            for code, td, cl in cur:
                dmap = out.get(code)
                if dmap is None:
                    dmap = {}
                    out[code] = dmap
                dmap[str(td)] = int(cl or 0)
    return out


def _merge_statement_json(existing_raw: str, incoming_raw: str) -> str:
    """연간/분기 블록 중 하나만 부분 실패해 누락된 경우 기존 유효 블록을 보존하며 병합."""
    inc_s = str(incoming_raw or "").strip()
    ext_s = str(existing_raw or "").strip()
    if not inc_s:
        return ext_s
    if not ext_s:
        return inc_s
    try:
        inc = json.loads(inc_s)
        ext = json.loads(ext_s)
        if isinstance(inc, dict) and isinstance(ext, dict):
            merged = dict(ext)
            for key in ("annual", "quarter"):
                blk = inc.get(key)
                if isinstance(blk, dict) and blk.get("cols") and blk.get("rows"):
                    merged[key] = blk
            return json.dumps(merged, ensure_ascii=False)
    except Exception:
        pass
    return inc_s


def upsert_financials(rows: Iterable[dict[str, Any]], db_path: Path = DB_PATH) -> int:
    rows_list = list(rows)
    if not rows_list:
        return 0
    now = datetime.now().isoformat(timespec="seconds")
    codes = [r["code"] for r in rows_list if r.get("code")]
    existing_map: dict[str, dict[str, Any]] = {}
    with get_conn(db_path) as conn:
        if codes:
            placeholders = ",".join("?" for _ in codes)
            for ex in conn.execute(f"SELECT * FROM financials WHERE code IN ({placeholders})", codes).fetchall():
                existing_map[ex["code"]] = dict(ex)

        payload = []
        for r in rows_list:
            code = r["code"]
            ext = existing_map.get(code)
            inc_period = str(r.get("fin_period") or "").strip()
            inc_basis = str(r.get("fin_basis") or "확정").strip()
            # Codex 6.3 P0-C: Only carry forward missing fields when BOTH fiscal period AND actual/estimate basis match!
            same_period_basis = bool(
                ext
                and inc_period
                and str(ext.get("fin_period") or "").strip() == inc_period
                and str(ext.get("fin_basis") or "").strip() == inc_basis
            )
            inc_loss = (r.get("net_income") is not None and r.get("net_income") <= 0)

            def _pick(key: str) -> Any:
                val = r.get(key)
                if val is not None:
                    return val
                if key == "per" and inc_loss:
                    return None
                return ext.get(key) if same_period_basis else None

            merged_stmt = _merge_statement_json(
                str(ext.get("statement_json") or "") if ext else "",
                str(r.get("statement_json") or ""),
            )
            payload.append((
                code,
                r.get("sector", ""),
                _pick("per"),
                _pick("pbr"),
                _pick("roe"),
                _pick("debt_ratio"),
                _pick("revenue_yoy"),
                _pick("op_income"),
                _pick("op_income_prev"),
                _pick("net_income"),
                _pick("div_yield"),
                inc_period,
                r.get("fin_basis", "확정"),
                merged_stmt,
                r.get("source", "naver"),
                now,
            ))

        conn.executemany(
            """
            INSERT INTO financials (
                code, sector, per, pbr, roe, debt_ratio, revenue_yoy,
                op_income, op_income_prev, net_income, div_yield,
                fin_period, fin_basis, statement_json, source, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                sector = CASE WHEN excluded.sector != '' THEN excluded.sector ELSE financials.sector END,
                per = excluded.per,
                pbr = excluded.pbr,
                roe = excluded.roe,
                debt_ratio = excluded.debt_ratio,
                revenue_yoy = excluded.revenue_yoy,
                op_income = excluded.op_income,
                op_income_prev = excluded.op_income_prev,
                net_income = excluded.net_income,
                div_yield = excluded.div_yield,
                fin_period = excluded.fin_period,
                fin_basis = excluded.fin_basis,
                statement_json = CASE WHEN excluded.statement_json != '' THEN excluded.statement_json ELSE financials.statement_json END,
                source = excluded.source,
                updated_at = excluded.updated_at
            """,
            payload,
        )
        # Also mirror discovered sector back to symbols table
        sector_pairs = [(r["sector"], r["code"]) for r in rows_list if r.get("sector")]
        if sector_pairs:
            conn.executemany(
                "UPDATE symbols SET sector = ? WHERE code = ?",
                sector_pairs,
            )
    return len(payload)


def upsert_company_profiles(rows: Iterable[dict[str, Any]], db_path: Path = DB_PATH) -> int:
    """KRX KIND 기본정보(주요제품·세부분야·상장일)와 기업개요·현재 밸류를 독립 갱신 시각과 함께 병합 저장."""
    now = datetime.now().isoformat(timespec="seconds")
    payload = []
    for r in rows:
        code = str(r.get("code") or "").strip()
        if not code:
            continue
        ov = r.get("overview_json")
        if ov is None and "overview" in r:
            ov_list = r.get("overview") or []
            ov = json.dumps(ov_list, ensure_ascii=False) if ov_list else ""
        lv = r.get("live_val_json")
        if lv is None and "live_val" in r:
            lv_dict = r.get("live_val") or {}
            lv = json.dumps(lv_dict, ensure_ascii=False) if lv_dict else ""
        ov_s = str(ov or "")
        lv_s = str(lv or "")
        has_ov = ov_s not in ("", "[]")
        has_lv = lv_s not in ("", "{}")
        ov_ts = str(r.get("overview_updated_at") or (now if has_ov else ""))
        val_ts = str(r.get("val_updated_at") or (now if has_lv else ""))
        payload.append((
            code,
            str(r.get("raw_industry") or "").strip(),
            str(r.get("products") or "").strip(),
            str(r.get("listing_date") or "").strip(),
            str(r.get("ceo") or "").strip(),
            str(r.get("homepage") or "").strip(),
            str(r.get("region") or "").strip(),
            ov_s,
            lv_s,
            ov_ts,
            val_ts,
            now,
        ))
    if not payload:
        return 0
    with get_conn(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO company_profiles (
                code, raw_industry, products, listing_date, ceo, homepage, region,
                overview_json, live_val_json, overview_updated_at, val_updated_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(code) DO UPDATE SET
                raw_industry = CASE WHEN excluded.raw_industry != '' THEN excluded.raw_industry ELSE company_profiles.raw_industry END,
                products = CASE WHEN excluded.products != '' THEN excluded.products ELSE company_profiles.products END,
                listing_date = CASE WHEN excluded.listing_date != '' THEN excluded.listing_date ELSE company_profiles.listing_date END,
                ceo = CASE WHEN excluded.ceo != '' THEN excluded.ceo ELSE company_profiles.ceo END,
                homepage = CASE WHEN excluded.homepage != '' THEN excluded.homepage ELSE company_profiles.homepage END,
                region = CASE WHEN excluded.region != '' THEN excluded.region ELSE company_profiles.region END,
                overview_json = CASE WHEN excluded.overview_json NOT IN ('', '[]') THEN excluded.overview_json ELSE company_profiles.overview_json END,
                live_val_json = CASE WHEN excluded.live_val_json NOT IN ('', '{}') THEN excluded.live_val_json ELSE company_profiles.live_val_json END,
                overview_updated_at = CASE WHEN excluded.overview_updated_at != '' THEN excluded.overview_updated_at ELSE company_profiles.overview_updated_at END,
                val_updated_at = CASE WHEN excluded.val_updated_at != '' THEN excluded.val_updated_at ELSE company_profiles.val_updated_at END,
                updated_at = excluded.updated_at
            """,
            payload,
        )
    return len(payload)


def get_fresh_profile_codes(
    max_age_days: int = 30,
    val_max_age_days: int = 1,
    db_path: Path = DB_PATH,
) -> set[str]:
    """기업개요(30일)와 현재 밸류에이션(1일) 각각의 전용 KST 갱신 시각이 모두 유효한 종목만 fresh로 반환."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            SELECT code FROM company_profiles
            WHERE TRIM(COALESCE(overview_json, '')) NOT IN ('', '[]')
              AND TRIM(COALESCE(overview_updated_at, '')) != ''
              AND julianday('now', '+9 hours') - julianday(overview_updated_at) <= ?
              AND TRIM(COALESCE(live_val_json, '')) NOT IN ('', '{}')
              AND TRIM(COALESCE(val_updated_at, '')) != ''
              AND julianday('now', '+9 hours') - julianday(val_updated_at) <= ?
            """,
            (max_age_days, val_max_age_days),
        )
        return {row["code"] for row in cur.fetchall()}


def get_ohlcv_counts(db_path: Path = DB_PATH) -> dict[str, tuple[int, str]]:
    """Return {code: (row_count, max_trade_date)} for incremental fetching."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "SELECT code, COUNT(*) AS cnt, MAX(trade_date) AS max_d FROM daily_ohlcv GROUP BY code"
        )
        return {row["code"]: (int(row["cnt"]), str(row["max_d"] or "")) for row in cur.fetchall()}


def get_fresh_financial_codes(
    max_age_days: int = 14,
    db_path: Path = DB_PATH,
    require_statement: bool = False,
) -> set[str]:
    """결산기(fin_period)가 정상 기록된 최신 재무 캐시 종목만 스킵 대상으로 반환."""
    extra = " AND statement_json LIKE '%\"annual\"%'" if require_statement else ""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            f"""
            SELECT code FROM financials
            WHERE julianday('now', '+9 hours') - julianday(updated_at) <= ?
              AND TRIM(COALESCE(fin_period, '')) != ''{extra}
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
            conn.execute("DELETE FROM ranking_version_tabs WHERE run_id = ?", (int(run_id),))
            for tab, items in tab_items.items():
                conn.execute(
                    """
                    INSERT INTO ranking_version_tabs (run_id, as_of_date, tab, row_count)
                    VALUES (?, ?, ?, ?)
                    """,
                    (int(run_id), as_of_date, tab, len(items)),
                )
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
    """P0-3 Phase 1: 라이브 daily_rankings를 건드리지 않고 run_id별 ranking_versions 및
    ranking_version_tabs(빈 탭 0건 포함!)에 단일 트랜잭션으로 준비합니다."""
    if type(run_id) is not int or run_id <= 0:
        raise ValueError(f"유효하지 않은 run_id: {run_id!r}")
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM ranking_versions WHERE run_id = ?", (run_id,))
        conn.execute("DELETE FROM ranking_version_tabs WHERE run_id = ?", (run_id,))
        for tab, items in tab_items.items():
            conn.execute(
                """
                INSERT INTO ranking_version_tabs (run_id, as_of_date, tab, row_count)
                VALUES (?, ?, ?, ?)
                """,
                (run_id, as_of_date, tab, len(items)),
            )
            v_payload = []
            seen_codes_db: set[str] = set()
            for idx_r, item in enumerate(items):
                cd_raw = item["code"]
                if not isinstance(cd_raw, str) or not cd_raw or cd_raw != cd_raw.strip():
                    raise ValueError(f"유효하지 않은 랭킹 종목코드 ({tab}[{idx_r}]={cd_raw!r})")
                if cd_raw in seen_codes_db:
                    raise ValueError(f"중복 랭킹 종목코드 ({tab}: {cd_raw})")
                seen_codes_db.add(cd_raw)
                rk_raw = item["rank"]
                if type(rk_raw) is not int or rk_raw != idx_r + 1:
                    raise ValueError(
                        f"불연속/중복/비정수 랭킹 순위 ({tab}[{idx_r}] rank={rk_raw!r} != {idx_r + 1})"
                    )
                fin_raw = item["fin_score"]
                reb_raw = item["rebound_score"]
                cls_raw = item["close"]
                if type(fin_raw) is not int or type(reb_raw) is not int:
                    raise ValueError(f"비정수 점수 ({tab}[{idx_r}] fin={fin_raw!r} reb={reb_raw!r})")
                if type(cls_raw) is not int:
                    raise ValueError(f"비정수 종가 ({tab}[{idx_r}] close={cls_raw!r})")
                v_payload.append((
                    run_id,
                    as_of_date,
                    tab,
                    cd_raw,
                    rk_raw,
                    fin_raw,
                    reb_raw,
                    cls_raw,
                    str(item.get("name", "")),
                    str(item.get("market", "")),
                    str(item.get("sector", "")),
                ))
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
    """미승격(롤백된) run_id의 스테이징 랭킹과 탭 메타를 함께 정리합니다."""
    try:
        with get_conn(db_path) as conn:
            conn.execute("DELETE FROM ranking_versions WHERE run_id = ?", (int(run_id),))
            conn.execute("DELETE FROM ranking_version_tabs WHERE run_id = ?", (int(run_id),))
    except Exception:
        pass


def _verify_ranking_rows_match_snapshot(
    rows_by_tab: dict[str, list[sqlite3.Row]],
    snap_tabs: dict[str, Any],
) -> bool:
    """Codex 6.3 R22 P1-03: Strictly verify ranking rows match snapshot tabs row-for-row with exact int typing
    (rejecting float close like 382000.5) AND full stock identification (code, name, market, sector)."""
    if not isinstance(snap_tabs, dict):
        return False
    for tname in ("top30", "top100"):
        exp_rows = snap_tabs.get(tname)
        if not isinstance(exp_rows, list):
            return False
        db_rows = rows_by_tab.get(tname)
        if db_rows is None or len(db_rows) != len(exp_rows):
            return False
        for expected_rank, (db_r, exp_r) in enumerate(zip(db_rows, exp_rows), start=1):
            if not isinstance(exp_r, dict):
                return False
            db_rk = db_r["rank_pos"]
            if type(db_rk) is not int or db_rk != expected_rank:
                return False
            exp_rk = exp_r.get("rank", expected_rank)
            if type(exp_rk) is not int or exp_rk != expected_rank:
                return False
            db_cd = db_r["code"]
            exp_cd = exp_r.get("code")
            if not isinstance(db_cd, str) or not isinstance(exp_cd, str) or not db_cd or db_cd != exp_cd:
                return False
            db_fin = db_r["fin_score"]
            exp_fin = exp_r.get("fin_score")
            if type(db_fin) is not int or type(exp_fin) is not int or db_fin != exp_fin:
                return False
            db_reb = db_r["rebound_score"]
            exp_reb = exp_r.get("rebound_score")
            if type(db_reb) is not int or type(exp_reb) is not int or db_reb != exp_reb:
                return False
            db_cls = db_r["close"]
            exp_cls = exp_r.get("close")
            if type(db_cls) is not int or type(exp_cls) is not int or db_cls != exp_cls:
                return False
            if str(db_r["name"] or "") != str(exp_r.get("name") or ""):
                return False
            if str(db_r["market"] or "") != str(exp_r.get("market") or ""):
                return False
            if str(db_r["sector"] or "") != str(exp_r.get("sector") or ""):
                return False
    return True


def _verify_staged_rankings_match_snapshot(
    conn: sqlite3.Connection,
    run_id: int,
    as_of_date: str,
    snap_tabs: dict[str, Any],
) -> bool:
    """Codex 6.3 R20/R22 P1-5 & P1-03: Verify staged ranking_version_tabs & ranking_versions match snapshot.json tabs
    row-for-row (tab set, as_of_date, row_count, contiguous ranks 1..N, strict int types, code/scores/close/name/market/sector)."""
    if not isinstance(snap_tabs, dict):
        return False
    tab_meta_rows = conn.execute(
        "SELECT as_of_date, tab, row_count FROM ranking_version_tabs WHERE run_id = ?",
        (int(run_id),),
    ).fetchall()
    if not tab_meta_rows:
        return False
    meta_by_tab: dict[str, int] = {}
    for mr in tab_meta_rows:
        if str(mr["as_of_date"]) != as_of_date:
            return False
        tname = str(mr["tab"])
        rc = mr["row_count"]
        if type(rc) is not int or rc < 0:
            return False
        meta_by_tab[tname] = rc
    required_tabs = ("top30", "top100")
    if set(meta_by_tab.keys()) != set(required_tabs):
        return False

    all_rows = conn.execute(
        """
        SELECT as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector
        FROM ranking_versions
        WHERE run_id = ?
        ORDER BY tab, rank_pos
        """,
        (int(run_id),),
    ).fetchall()
    rows_by_tab: dict[str, list[sqlite3.Row]] = {t: [] for t in required_tabs}
    for r in all_rows:
        if str(r["as_of_date"]) != as_of_date:
            return False
        tname = str(r["tab"])
        if tname not in rows_by_tab:
            return False
        rows_by_tab[tname].append(r)

    for tname in required_tabs:
        exp_rows = snap_tabs.get(tname)
        if not isinstance(exp_rows, list):
            return False
        if meta_by_tab[tname] != len(exp_rows):
            return False
    return _verify_ranking_rows_match_snapshot(rows_by_tab, snap_tabs)


def commit_release_rankings(
    run_id: int,
    as_of_date: str,
    release_dir: str = "",
    promoted_at: str = "",
    db_path: Path = DB_PATH,
    expected_tabs: dict[str, Any] | None = None,
    data_dir: Path | None = None,
) -> None:
    """P0-3 Phase 3 & Codex 6.3 R20/R22 P1-01 & P1-03:
    1) expected_tabs를 필수화(미전달 시 release_dir/외부 포인터의 snapshot.json에서 로드, 없으면 거부)합니다.
    2) 검증 전에 명시적 BEGIN IMMEDIATE 쓰기 트랜잭션을 열어 별도 SQLite 연결의 동시 변경을 차단합니다.
    3) 스테이징 행을 단 1회 읽어 스냅샷과 행·정수타입·식별정보(name/market/sector) 단위 검증한 바로 그 행을
       daily_rankings 및 active_releases에 확정 반영합니다."""
    if expected_tabs is None:
        ddir = data_dir if data_dir is not None else db_path.parent
        rel_name = str(release_dir or "").strip()
        if not rel_name:
            ptr = _read_external_release_pointer(db_path, data_dir=ddir)
            if ptr is not None and ptr["run_id"] == int(run_id) and ptr["as_of_date"] == as_of_date:
                rel_name = ptr["release_dir"]
        if rel_name and re.match(r"^[A-Za-z0-9_.-]+\Z", rel_name):
            releases_root = (ddir / "releases").resolve()
            cand_dir = (releases_root / rel_name).resolve()
            if cand_dir.parent == releases_root and (cand_dir / "snapshot.json").is_file():
                try:
                    sobj = json.loads((cand_dir / "snapshot.json").read_text(encoding="utf-8"))
                except Exception as exc:
                    raise ValueError(f"commit_release_rankings snapshot 읽기 실패 ({rel_name}): {exc}") from exc
                ok_s, msg_s = validate_snapshot_structure(
                    sobj,
                    expected_run_id=int(run_id),
                    expected_as_of_date=as_of_date,
                )
                if not ok_s:
                    raise ValueError(f"commit_release_rankings snapshot 구조 오류 ({msg_s})")
                expected_tabs = sobj["tabs"]
        if expected_tabs is None:
            raise ValueError(
                f"commit_release_rankings requires expected_tabs or verified release_dir snapshot (run_id={run_id})"
            )

    with get_conn(db_path, immediate=True) as conn:
        tab_meta_rows = conn.execute(
            "SELECT as_of_date, tab, row_count FROM ranking_version_tabs WHERE run_id = ?",
            (int(run_id),),
        ).fetchall()
        if not tab_meta_rows:
            raise ValueError(f"ranking_version_tabs 누락 (run_id={run_id}, as_of={as_of_date})")
        meta_by_tab: dict[str, int] = {}
        for mr in tab_meta_rows:
            if str(mr["as_of_date"]) != as_of_date:
                raise ValueError(f"ranking_version_tabs as_of_date mismatch ({mr['as_of_date']} != {as_of_date})")
            rc = mr["row_count"]
            if type(rc) is not int or rc < 0:
                raise ValueError(f"ranking_version_tabs invalid row_count ({rc!r})")
            meta_by_tab[str(mr["tab"])] = rc
        required_tabs = ("top30", "top100")
        if set(meta_by_tab.keys()) != set(required_tabs):
            raise ValueError(f"ranking_version_tabs tab set mismatch ({sorted(meta_by_tab.keys())})")

        rows = conn.execute(
            """
            SELECT as_of_date, code, rank_pos, tab, fin_score, rebound_score, close, name, market, sector
            FROM ranking_versions
            WHERE run_id = ?
            ORDER BY tab, rank_pos
            """,
            (int(run_id),),
        ).fetchall()
        rows_by_tab: dict[str, list[sqlite3.Row]] = {t: [] for t in required_tabs}
        for r in rows:
            if str(r["as_of_date"]) != as_of_date:
                raise ValueError(f"ranking_versions as_of_date mismatch ({r['as_of_date']} != {as_of_date})")
            tname = str(r["tab"])
            if tname not in rows_by_tab:
                raise ValueError(f"ranking_versions unexpected tab={tname}")
            rows_by_tab[tname].append(r)
        for tname in required_tabs:
            if meta_by_tab[tname] != len(rows_by_tab[tname]):
                raise ValueError(
                    f"ranking_version_tabs row_count mismatch tab={tname} "
                    f"(meta={meta_by_tab[tname]} actual={len(rows_by_tab[tname])})"
                )
        if not _verify_ranking_rows_match_snapshot(rows_by_tab, expected_tabs):
            raise ValueError(f"스테이징 랭킹 무결성 불일치 (run_id={run_id}, as_of={as_of_date})")
        tabs_to_replace = list(required_tabs)
        for tab in tabs_to_replace:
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


_ISO_DATE_RE_LOCAL = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")


def _validate_pointer_dict(data: Any) -> dict[str, Any] | None:
    """Codex 6.3 R20 P0-1: Single unified 4-field strict external/internal pointer validator.
    ALL 4 fields (run_id, release_dir, as_of_date, analyzed_count) are MANDATORY with strict non-padded types."""
    if not isinstance(data, dict):
        return None
    raw_rid = data.get("run_id")
    if type(raw_rid) is not int or raw_rid <= 0:
        return None
    raw_as_of = data.get("as_of_date")
    raw_rel_dir = data.get("release_dir")
    if (
        not isinstance(raw_as_of, str)
        or not raw_as_of
        or raw_as_of != raw_as_of.strip()
        or not _ISO_DATE_RE_LOCAL.match(raw_as_of)
        or not isinstance(raw_rel_dir, str)
        or not raw_rel_dir
        or raw_rel_dir != raw_rel_dir.strip()
        or not re.match(r"^[A-Za-z0-9_.-]+\Z", raw_rel_dir)
    ):
        return None
    m_rd = _REL_DIR_RID_RE.match(raw_rel_dir)
    if m_rd and int(m_rd.group(1)) != raw_rid:
        return None
    raw_acnt = data.get("analyzed_count")
    if type(raw_acnt) is not int or raw_acnt <= 0:
        return None
    return {
        "run_id": raw_rid,
        "release_dir": raw_rel_dir,
        "as_of_date": raw_as_of,
        "promoted_at": str(data.get("promoted_at") or "").strip(),
        "analyzed_count": raw_acnt,
    }


def _read_external_release_pointer(db_path: Path | None = None, data_dir: Path | None = None) -> dict[str, Any] | None:
    base_dir = data_dir if data_dir is not None else (db_path.parent if db_path is not None else DATA_DIR)
    ptr_path = base_dir / "current_release.json"
    if not ptr_path.exists():
        return None
    try:
        data = json.loads(ptr_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return _validate_pointer_dict(data)


def resolve_active_release_dir(data_dir: Path = DATA_DIR, latest_dir: Path | None = None) -> Path:
    """단일 활성 포인터(data/current_release.json)를 최우선으로 따라 불변 릴리스 디렉터리를 반환합니다.
    외부 포인터가 없을 때는 latest/current.json과 latest/release.json의 세대가 일치할 때만 불변 디렉터리로 이동하며,
    불일치 또는 파일시스템 접근 오류(OSError/PermissionError) 시 안전하게 latest 디렉터리를 반환해
    상위 매니페스트 검증이 503으로 실패하도록 합니다."""
    lat = latest_dir if latest_dir is not None else (data_dir / "latest")
    try:
        ext_ptr = data_dir / "current_release.json"
        if ext_ptr.exists():
            try:
                ptr = json.loads(ext_ptr.read_text(encoding="utf-8"))
            except Exception:
                ptr = None
            if isinstance(ptr, dict) and ptr.get("release_dir"):
                rel_name = str(ptr["release_dir"]).strip()
                if re.match(r"^[A-Za-z0-9_.-]+$", rel_name):
                    cand = data_dir / "releases" / rel_name
                    if cand.is_dir() and (cand / "snapshot.json").exists():
                        return cand
            return lat

        # Codex 6.3 R12 P0-1: Without external pointer, cross-check latest/current.json against latest/release.json
        # BEFORE ever dereferencing latest/current.json into releases/<old_gen>!
        lat_cur = lat / "current.json"
        lat_rel = lat / "release.json"
        if lat_cur.exists():
            try:
                cur = json.loads(lat_cur.read_text(encoding="utf-8"))
            except Exception:
                return lat
            if not isinstance(cur, dict) or not cur.get("release_dir"):
                return lat
            if lat_rel.exists():
                try:
                    rel = json.loads(lat_rel.read_text(encoding="utf-8"))
                except Exception:
                    return lat
                if not isinstance(rel, dict):
                    return lat
                if cur.get("run_id") != rel.get("run_id") or str(cur.get("release_dir") or "").strip() != str(rel.get("release_dir") or "").strip():
                    return lat
            rel_name = str(cur["release_dir"]).strip()
            if re.match(r"^[A-Za-z0-9_.-]+$", rel_name):
                cand = data_dir / "releases" / rel_name
                if cand.is_dir() and (cand / "snapshot.json").exists():
                    return cand
    except OSError:
        return lat
    return lat


def _rename_retry_local(src: Path, dst: Path) -> None:
    for i in range(6):
        try:
            src.rename(dst)
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.2 * (i + 1))


def _verify_committed_rankings_match_snapshot(
    conn: sqlite3.Connection,
    as_of_date: str,
    snap_tabs: dict[str, Any],
) -> bool:
    """Codex 6.3 R21/R22 P1-02 & P1-03: Verify committed daily_rankings rows match snapshot.json tabs row-for-row
    with strict int types (no float truncation) and full stock identification (code, name, market, sector)."""
    if not isinstance(snap_tabs, dict):
        return False
    rows_by_tab: dict[str, list[sqlite3.Row]] = {}
    for tname in ("top30", "top100"):
        db_rows = conn.execute(
            """
            SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
            FROM daily_rankings
            WHERE as_of_date = ? AND tab = ?
            ORDER BY rank_pos ASC
            """,
            (as_of_date, tname),
        ).fetchall()
        rows_by_tab[tname] = list(db_rows)
    return _verify_ranking_rows_match_snapshot(rows_by_tab, snap_tabs)


def reconcile_active_release(db_path: Path = DB_PATH, data_dir: Path | None = None) -> int | None:
    """재시작·장애 복구 시 외부 활성 포인터(current_release.json) 4개 필수 필드,
    불변 릴리스 68/68 SHA-256 + Flask/freeze 동등 구조, 그리고 DB 스테이징 랭킹 ↔ snapshot.json 행·순위 단위
    일치를 모두 검증한 뒤에만 SQLite active_releases 및 daily_rankings를 단일 트랜잭션으로 수렴시킵니다."""
    ptr = _read_external_release_pointer(db_path, data_dir=data_dir)
    if not ptr:
        return None
    rid = ptr["run_id"]
    as_of = ptr["as_of_date"]
    ddir = data_dir if data_dir is not None else db_path.parent
    rel_name = ptr["release_dir"]
    releases_root = (ddir / "releases").resolve()
    active_rel_dir = (releases_root / rel_name).resolve()
    if (
        active_rel_dir.parent != releases_root
        or not active_rel_dir.is_dir()
        or not _verify_release_dir_full_hashes(
            active_rel_dir,
            expected_run_id=rid,
            expected_rel_dir=rel_name,
            expected_as_of_date=as_of,
            expected_analyzed_count=ptr["analyzed_count"],
        )
    ):
        return None
    try:
        snap_obj = json.loads((active_rel_dir / "snapshot.json").read_text(encoding="utf-8"))
        snap_tabs = snap_obj.get("tabs") if isinstance(snap_obj, dict) else None
        if not isinstance(snap_tabs, dict):
            return None
        with get_conn(db_path) as conn:
            # Codex 6.3 R19/R20/R21 P0-1, P1-5 & P1-02: Verify staged ranking_version_tabs + ranking_versions match snapshot.json row-for-row!
            if not _verify_staged_rankings_match_snapshot(conn, rid, as_of, snap_tabs):
                return None
            cur_act = conn.execute(
                "SELECT run_id FROM active_releases WHERE as_of_date = ?",
                (as_of,),
            ).fetchone()
            if (
                cur_act
                and int(cur_act["run_id"]) == rid
                and _verify_committed_rankings_match_snapshot(conn, as_of, snap_tabs)
            ):
                return rid
        commit_release_rankings(
            rid,
            as_of,
            release_dir=ptr["release_dir"],
            promoted_at=ptr["promoted_at"],
            db_path=db_path,
            expected_tabs=snap_tabs,
            data_dir=ddir,
        )
        return rid
    except Exception:
        return None


_REQUIRED_CORE_RELEASE_FILES = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
_REL_DIR_RID_RE = re.compile(r"^run_([1-9]\d*)(?:_|$)")


def _sha256_file_local(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _unlink_retry_local(path: Path) -> None:
    for i in range(6):
        try:
            if path.exists():
                path.unlink()
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.15 * (i + 1))


_STRICT_REL_TAG_RE_LOCAL = re.compile(r"^run([1-9]\d*)(?:_([0-9A-Za-z]+))?\Z")
REQUIRED_SNAPSHOT_TABS = ("top30", "top100", "weekly_changes", "watch_candidates", "etf_rebound")


def validate_snapshot_structure(
    sobj: Any,
    *,
    expected_run_id: int | None = None,
    expected_as_of_date: str | None = None,
    expected_analyzed_count: int | None = None,
) -> tuple[bool, str]:
    """Codex 6.3 R22 P0-01 & P0-02: Single canonical snapshot.json structure validator shared across
    promotion (_promote_release), backup verification (_verify_release_dir_full_hashes), Flask SSR, and freeze.
    Guarantees every SSR-referenced structure (meta, market_counts, macro/indices/breadth, sectors, mandatory tabs)
    exists with strict types so NO corrupt release or backup can ever trigger HTTP 500 or delete a healthy spare!"""
    if not isinstance(sobj, dict):
        return False, "snapshot root is not dict"
    smeta = sobj.get("meta")
    if not isinstance(smeta, dict):
        return False, "snapshot.meta missing or not dict"
    acnt = smeta.get("analyzed_count")
    if type(acnt) is not int or acnt <= 0:
        return False, f"snapshot.meta.analyzed_count invalid ({acnt!r})"
    if expected_analyzed_count is not None and acnt != expected_analyzed_count:
        return False, f"snapshot.meta.analyzed_count mismatch ({acnt} != {expected_analyzed_count})"
    s_as_of = smeta.get("as_of_date")
    if not isinstance(s_as_of, str) or not s_as_of or s_as_of != s_as_of.strip() or s_as_of == "-":
        return False, f"snapshot.meta.as_of_date invalid ({s_as_of!r})"
    if expected_as_of_date is not None and s_as_of != expected_as_of_date:
        return False, f"snapshot.meta.as_of_date mismatch ({s_as_of!r} != {expected_as_of_date!r})"
    s_rid = smeta.get("run_id")
    if type(s_rid) is not int or s_rid <= 0:
        return False, f"snapshot.meta.run_id invalid ({s_rid!r})"
    if expected_run_id is not None and s_rid != expected_run_id:
        return False, f"snapshot.meta.run_id mismatch ({s_rid} != {expected_run_id})"
    stag = smeta.get("release_tag")
    if not isinstance(stag, str) or not stag or stag != stag.strip():
        return False, f"snapshot.meta.release_tag 형식/공백 오류 ({stag!r})"
    m_st = _STRICT_REL_TAG_RE_LOCAL.match(stag)
    if not m_st or int(m_st.group(1)) != s_rid:
        return False, f"snapshot.meta.release_tag run_id mismatch ({stag!r} vs {s_rid})"
    if "market_counts" in smeta and not isinstance(smeta.get("market_counts"), dict):
        return False, "snapshot.meta.market_counts not dict"
    if "surge_sectors" in smeta:
        ss = smeta.get("surge_sectors")
        if not isinstance(ss, list) or any(not isinstance(el, dict) for el in ss):
            return False, "snapshot.meta.surge_sectors invalid"

    # Macro (MANDATORY dict — SSR base.html & home.html access S.macro.indices & S.macro.breadth!)
    macro = sobj.get("macro")
    if not isinstance(macro, dict):
        return False, "snapshot.macro missing or not dict"
    m_indices = macro.get("indices")
    if not isinstance(m_indices, list) or any(not isinstance(el, dict) for el in m_indices):
        return False, "snapshot.macro.indices missing or invalid"
    m_breadth = macro.get("breadth")
    if not isinstance(m_breadth, dict) or any(not isinstance(v, dict) for v in m_breadth.values()):
        return False, "snapshot.macro.breadth missing or invalid"

    # Sectors (MANDATORY list of dict — SSR home.html & screener.html iterate S.sectors!)
    sectors = sobj.get("sectors")
    if not isinstance(sectors, list) or any(not isinstance(el, dict) for el in sectors):
        return False, "snapshot.sectors missing or invalid"

    # Tabs (MANDATORY dict with all SSR-required tabs — screener.html accesses S.tabs.top30/top100/weekly_changes/watch_candidates/etf_rebound!)
    stabs = sobj.get("tabs")
    if not isinstance(stabs, dict):
        return False, "snapshot.tabs missing or not dict"
    for req_t in REQUIRED_SNAPSHOT_TABS:
        if req_t not in stabs:
            return False, f"snapshot.tabs.{req_t} missing"
        t_rows = stabs[req_t]
        if not isinstance(t_rows, list) or any(not isinstance(r, dict) for r in t_rows):
            return False, f"snapshot.tabs.{req_t} invalid"
    for t_k, t_rows in stabs.items():
        if not isinstance(t_rows, list) or any(not isinstance(r, dict) for r in t_rows):
            return False, f"snapshot.tabs.{t_k} invalid"
    return True, "ok"


def validate_briefing_structure(bobj: Any) -> tuple[bool, str]:
    """Codex 6.3 R22 P0-01 & P0-02: Single canonical briefing.json structure validator shared across
    promotion, backup verification, Flask SSR, API, and freeze (rejects hot_topics=[null] / null arrays / non-dict items!)."""
    if not isinstance(bobj, dict):
        return False, "briefing root is not dict"
    b_date = bobj.get("date")
    if not isinstance(b_date, str) or not b_date.strip():
        return False, "briefing.date missing or empty"
    for b_arr_key in ("hot_topics", "news", "youtube"):
        if b_arr_key in bobj:
            arr_val = bobj[b_arr_key]
            if not isinstance(arr_val, list) or any(not isinstance(el, dict) for el in arr_val):
                return False, f"briefing.{b_arr_key} must be list of dicts"
    for tp in bobj.get("hot_topics") or []:
        if "news_urls" in tp and tp["news_urls"] is not None:
            if not isinstance(tp["news_urls"], list) or any(not isinstance(u, str) for u in tp["news_urls"]):
                return False, "briefing.hot_topics[].news_urls invalid"
        if "video_ids" in tp and tp["video_ids"] is not None:
            if not isinstance(tp["video_ids"], list) or any(not isinstance(v, str) for v in tp["video_ids"]):
                return False, "briefing.hot_topics[].video_ids invalid"
    if "comic" in bobj and bobj["comic"] is not None and not isinstance(bobj["comic"], dict):
        return False, "briefing.comic must be dict or null"
    return True, "ok"


def _verify_release_dir_full_hashes(
    rel_dir: Path,
    *,
    expected_run_id: int | None = None,
    expected_rel_dir: str = "",
    expected_as_of_date: str = "",
    expected_analyzed_count: int | None = None,
    require_current_json: bool = False,
) -> bool:
    """Codex 6.3 R16/R19 P0-1 & P0-2: Verify release.json, snapshot.json meta, optional/required current.json parity,
    and ALL 68 SHA-256 hashes (full parity with Flask verify_release_manifest + load_snapshot_strict)."""
    rel_json = rel_dir / "release.json"
    if not rel_json.exists():
        return False
    try:
        robj = json.loads(rel_json.read_text(encoding="utf-8"))
    except Exception:
        return False
    if not isinstance(robj, dict):
        return False
    rid = robj.get("run_id")
    if type(rid) is not int or rid <= 0:
        return False
    if expected_run_id is not None and rid != expected_run_id:
        return False
    raw_rdir = robj.get("release_dir")
    if not isinstance(raw_rdir, str) or not raw_rdir or raw_rdir != raw_rdir.strip():
        return False
    rdir_name = raw_rdir
    if expected_rel_dir and rdir_name != expected_rel_dir:
        return False
    m_rd = _REL_DIR_RID_RE.match(rdir_name)
    if m_rd and int(m_rd.group(1)) != rid:
        return False
    acnt = robj.get("analyzed_count")
    if type(acnt) is not int or acnt <= 0:
        return False
    if expected_analyzed_count is not None and acnt != expected_analyzed_count:
        return False
    raw_rel_as_of = robj.get("as_of_date")
    if not isinstance(raw_rel_as_of, str) or not raw_rel_as_of or raw_rel_as_of != raw_rel_as_of.strip():
        return False
    rel_as_of = raw_rel_as_of
    if expected_as_of_date and rel_as_of != expected_as_of_date:
        return False

    # Codex 6.3 R19 P0-2: Validate internal current.json parity whenever required OR present!
    cur_json = rel_dir / "current.json"
    if require_current_json or cur_json.exists():
        if not cur_json.exists():
            return False
        try:
            cobj = json.loads(cur_json.read_text(encoding="utf-8"))
        except Exception:
            return False
        if not isinstance(cobj, dict):
            return False
        c_rid = cobj.get("run_id")
        if type(c_rid) is not int or c_rid != rid:
            return False
        c_rdir = cobj.get("release_dir")
        if not isinstance(c_rdir, str) or c_rdir != rdir_name:
            return False
        c_as_of = cobj.get("as_of_date")
        if not isinstance(c_as_of, str) or c_as_of != rel_as_of:
            return False
        c_acnt = cobj.get("analyzed_count")
        if type(c_acnt) is not int or c_acnt != acnt:
            return False

    checksums = robj.get("checksums")
    shard_checksums = robj.get("shard_checksums")
    if not isinstance(checksums, dict) or not isinstance(shard_checksums, dict):
        return False
    for fname in _REQUIRED_CORE_RELEASE_FILES:
        exp_sha = str(checksums.get(fname) or "").strip().lower()
        if not re.match(r"^[0-9a-f]{64}$", exp_sha):
            return False
        fpath = rel_dir / fname
        if not fpath.exists() or _sha256_file_local(fpath) != exp_sha:
            return False
    details_dir = rel_dir / "details"
    for b_idx in range(64):
        bname = f"{b_idx:02d}.json"
        exp_sha = str(shard_checksums.get(bname) or "").strip().lower()
        if not re.match(r"^[0-9a-f]{64}$", exp_sha):
            return False
        fpath = details_dir / bname
        if not fpath.exists() or _sha256_file_local(fpath) != exp_sha:
            return False

    # Codex 6.3 R20 P0-2: Enforce 100% Flask + freeze parity on snapshot.json, stocks_index.json,
    # featured_details.json, briefing.json, AND ALL 64 detail shards (NEVER skip missing meta.run_id/release_tag!)
    try:
        sobj = json.loads((rel_dir / "snapshot.json").read_text(encoding="utf-8"))
        idx_obj = json.loads((rel_dir / "stocks_index.json").read_text(encoding="utf-8"))
        feat_obj = json.loads((rel_dir / "featured_details.json").read_text(encoding="utf-8"))
        brief_obj = json.loads((rel_dir / "briefing.json").read_text(encoding="utf-8"))
    except Exception:
        return False
    ok_snap_s, _ = validate_snapshot_structure(
        sobj,
        expected_run_id=rid,
        expected_as_of_date=rel_as_of,
        expected_analyzed_count=acnt,
    )
    if not ok_snap_s:
        return False
    stag = sobj["meta"]["release_tag"]

    if not isinstance(idx_obj, dict) or idx_obj.get("release_tag") != stag:
        return False
    idx_items = idx_obj.get("items")
    if not isinstance(idx_items, list) or len(idx_items) != acnt:
        return False
    # Codex 6.3 R21 P0-01: stocks_index.count is MANDATORY (full parity with freeze.py!)
    if type(idx_obj.get("count")) is not int or idx_obj["count"] != acnt:
        return False
    idx_codes: set[str] = set()
    for it in idx_items:
        if not isinstance(it, dict):
            return False
        cd_it = it.get("code")
        if not isinstance(cd_it, str) or not cd_it or cd_it != cd_it.strip() or cd_it in idx_codes:
            return False
        idx_codes.add(cd_it)
    if len(idx_codes) != acnt:
        return False

    if not isinstance(feat_obj, dict):
        return False
    for f_cd, f_val in feat_obj.items():
        if not isinstance(f_cd, str) or not f_cd or f_cd != f_cd.strip() or f_cd not in idx_codes:
            return False
        if not isinstance(f_val, dict) or f_val.get("release_tag") != stag:
            return False

    # Codex 6.3 R21/R22 P0-01 & P0-02: Canonical briefing.json structure validation
    ok_brief_s, _ = validate_briefing_structure(brief_obj)
    if not ok_brief_s:
        return False

    # Codex 6.3 R21 P0-01: Verify ALL 64 shards code-set == idx_codes, exact bucket placement, and internal code match!
    shard_codes: set[str] = set()
    for b_idx in range(64):
        bkey = f"{b_idx:02d}"
        try:
            sh_obj = json.loads((details_dir / f"{bkey}.json").read_text(encoding="utf-8"))
        except Exception:
            return False
        if not isinstance(sh_obj, dict):
            return False
        for d_cd, d_val in sh_obj.items():
            if not isinstance(d_cd, str) or not d_cd or d_cd != d_cd.strip():
                return False
            exp_bkt = f"{sum((i + 1) * ord(ch) for i, ch in enumerate(d_cd)) % 64:02d}"
            if exp_bkt != bkey or d_cd in shard_codes:
                return False
            if not isinstance(d_val, dict) or d_val.get("release_tag") != stag:
                return False
            if d_val.get("code") is not None and d_val.get("code") != d_cd:
                return False
            shard_codes.add(d_cd)
    if shard_codes != idx_codes:
        return False
    return True


def _quarantine_uncommitted_stage(
    data_dir: Path,
    stage_dir: Path,
    *,
    run_id_hint: int | None = None,
    db_path: Path | None = None,
) -> bool:
    """Strip release.json/current.json, move uncommitted stage out of releases/, and delete staged DB rows."""
    for mfn in ("release.json", "current.json"):
        mp = stage_dir / mfn
        if mp.exists():
            try:
                _unlink_retry_local(mp)
            except OSError:
                pass
    rid = run_id_hint
    if rid is None:
        m = _REL_DIR_RID_RE.match(stage_dir.name)
        if m:
            rid = int(m.group(1))
    if db_path is not None and isinstance(rid, int) and rid > 0:
        delete_staged_release_rankings(rid, db_path=db_path)
    try:
        releases_root = (data_dir / "releases").resolve()
        if stage_dir.exists() and stage_dir.resolve().parent == releases_root:
            failed_root = data_dir / ".failed_releases"
            failed_root.mkdir(parents=True, exist_ok=True)
            q_dst = failed_root / f"{stage_dir.name}_{int(time.time() * 1000)}"
            if q_dst.exists():
                shutil.rmtree(q_dst, ignore_errors=True)
            _rename_retry_local(stage_dir, q_dst)
            return True
    except Exception:
        return False
    return not stage_dir.exists()


def _ensure_current_json(target_dir: Path, ptr: dict[str, Any]) -> bool:
    """Atomically write current.json in target_dir ONLY from a strictly validated 4-field pointer dict."""
    clean_ptr = _validate_pointer_dict(ptr)
    if clean_ptr is None:
        return False
    cur_path = target_dir / "current.json"
    needs_write = True
    if cur_path.exists():
        try:
            cobj = json.loads(cur_path.read_text(encoding="utf-8"))
            clean_cur = _validate_pointer_dict(cobj)
            if (
                clean_cur is not None
                and clean_cur["run_id"] == clean_ptr["run_id"]
                and clean_cur["release_dir"] == clean_ptr["release_dir"]
                and clean_cur["as_of_date"] == clean_ptr["as_of_date"]
                and clean_cur["analyzed_count"] == clean_ptr["analyzed_count"]
            ):
                needs_write = False
        except Exception:
            needs_write = True
    if not needs_write:
        return False
    tmp_cur = target_dir / f".current_repair_{os.getpid()}.tmp"
    tmp_cur.write_text(json.dumps(clean_ptr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp_cur.replace(cur_path)
    return True


def reconcile_latest_mirror(
    data_dir: Path = DATA_DIR,
    latest_dir: Path | None = None,
    lock_path: Path | None = None,
    hold_lock: bool = True,
) -> bool:
    """P0-3 / Codex 6.3 R16/R20 P0-1 & P0-2: 단일 4필드 외부 포인터 검증기와 68/68 SHA-256 + Flask 동등
    메타 검증을 모두 통과한 불변 릴리스를 기준으로만 stage_dir 메타데이터와 data/latest/ 미러를 복구합니다."""
    lat = latest_dir if latest_dir is not None else (data_dir / "latest")
    ptr0 = _read_external_release_pointer(data_dir=data_dir)
    if ptr0 is None:
        return False
    releases_root = (data_dir / "releases").resolve()
    active_dir0 = (releases_root / ptr0["release_dir"]).resolve()
    if active_dir0.parent != releases_root or not active_dir0.is_dir() or not (active_dir0 / "snapshot.json").exists():
        return False

    lk = None
    if hold_lock:
        lp = lock_path if lock_path is not None else (data_dir / "run_daily.lock")
        lk = acquire_batch_lock(lock_path=lp)
        if lk is None:
            return False

    try:
        # Re-read & strictly validate all 4 mandatory fields after acquiring lock!
        ptr = _read_external_release_pointer(data_dir=data_dir)
        if ptr is None:
            return False
        rel_name = ptr["release_dir"]
        want_run_id = ptr["run_id"]
        want_as_of = ptr["as_of_date"]
        want_acnt = ptr["analyzed_count"]
        active_dir = (releases_root / rel_name).resolve()
        if active_dir.parent != releases_root or not active_dir.is_dir() or not (active_dir / "snapshot.json").exists():
            return False
        # Codex 6.3 R16/R19/R20 P0-1 & P0-2: Re-verify ALL 68 SHA-256 hashes + Flask-parity meta BEFORE writing anything!
        if not _verify_release_dir_full_hashes(
            active_dir,
            expected_run_id=want_run_id,
            expected_rel_dir=rel_name,
            expected_as_of_date=want_as_of,
            expected_analyzed_count=want_acnt,
        ):
            return False

        repaired_any = False
        # Finalize active_dir metadata if post-commit crash/PermissionError left current.json missing or .uncommitted intact
        try:
            if _ensure_current_json(active_dir, ptr):
                repaired_any = True
        except OSError:
            pass
        act_uncomm = active_dir / ".uncommitted"
        if act_uncomm.exists():
            try:
                _unlink_retry_local(act_uncomm)
                repaired_any = True
            except OSError:
                pass

        needs_repair = False
        if (
            not lat.is_dir()
            or not (lat / "snapshot.json").exists()
            or not (lat / "release.json").exists()
            or (lat / ".uncommitted").exists()
            or not _verify_release_dir_full_hashes(
                lat,
                expected_run_id=want_run_id,
                expected_rel_dir=rel_name,
                expected_as_of_date=want_as_of,
                expected_analyzed_count=want_acnt,
                require_current_json=True,
            )
        ):
            needs_repair = True

        if not needs_repair:
            return repaired_any

        parent = lat.parent
        pid = os.getpid()
        repair_stage = parent / f".{lat.name}_repair_{pid}"
        repair_old = parent / f".{lat.name}_repair_old_{pid}"
        if repair_stage.exists():
            shutil.rmtree(repair_stage, ignore_errors=True)
        if repair_old.exists():
            shutil.rmtree(repair_old, ignore_errors=True)

        try:
            shutil.copytree(active_dir, repair_stage)
            rep_uncomm = repair_stage / ".uncommitted"
            if rep_uncomm.exists():
                _unlink_retry_local(rep_uncomm)
            (repair_stage / "current.json").write_text(
                json.dumps(ptr, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            had_lat = lat.exists()
            if had_lat:
                _rename_retry_local(lat, repair_old)
            try:
                _rename_retry_local(repair_stage, lat)
            except Exception:
                if had_lat and repair_old.exists() and not lat.exists():
                    _rename_retry_local(repair_old, lat)
                raise
            # Clean orphaned staging/backup directories left by prior crashed swaps
            for orphan in parent.glob(f".{lat.name}_*"):
                if orphan.is_dir():
                    shutil.rmtree(orphan, ignore_errors=True)
            return True
        finally:
            if repair_stage.exists():
                shutil.rmtree(repair_stage, ignore_errors=True)
            if repair_old.exists() and lat.exists():
                shutil.rmtree(repair_old, ignore_errors=True)
    finally:
        if lk is not None:
            release_batch_lock(lk)


def reconcile_runtime_state(
    db_path: Path = DB_PATH,
    data_dir: Path | None = None,
    latest_dir: Path | None = None,
    hold_lock: bool = True,
) -> dict[str, Any]:
    """기동·배치 시작 시 활성 포인터(current_release.json)와 68/68 SHA-256 무결성을 기준으로
    DB 이력, latest/ 미러, 잔존 .uncommitted/.release_promoting 마커, 미승격 스테이지를 함께 수렴."""
    ddir = data_dir if data_dir is not None else db_path.parent
    lat = latest_dir if latest_dir is not None else (ddir / "latest")

    lk = None
    if hold_lock:
        lk = acquire_batch_lock(lock_path=ddir / "run_daily.lock")
        if lk is None:
            rid = reconcile_active_release(db_path=db_path, data_dir=ddir)
            return {"reconciled_run_id": rid, "mirror_repaired": False, "markers_cleaned": False}

    markers_cleaned = False
    try:
        ptr_path = ddir / "current_release.json"
        ptr_exists = ptr_path.exists()
        ptr_valid = False
        ptr_obj: dict[str, Any] | None = None
        ptr_rid: int | None = None
        ptr_rel_name = ""
        active_dir: Path | None = None
        db_tracks_releases = False

        if ptr_exists:
            cand_ptr = _read_external_release_pointer(data_dir=ddir)
            if cand_ptr is not None:
                cand_rel = cand_ptr["release_dir"]
                cand_rid = cand_ptr["run_id"]
                cand_as_of = cand_ptr["as_of_date"]
                cand_acnt = cand_ptr["analyzed_count"]
                releases_root_chk = (ddir / "releases").resolve()
                cand_dir = (releases_root_chk / cand_rel).resolve()
                if (
                    cand_dir.parent == releases_root_chk
                    and cand_dir.is_dir()
                    and _verify_release_dir_full_hashes(
                        cand_dir,
                        expected_run_id=cand_rid,
                        expected_rel_dir=cand_rel,
                        expected_as_of_date=cand_as_of,
                        expected_analyzed_count=cand_acnt,
                    )
                ):
                    # Codex 6.3 R19/R20/R21/R22 P0-1, P1-5 & P1-02: Verify DB staging/committed rankings BEFORE cleaning markers/backups!
                    # Never treat total staging loss (while DB active_releases is still on a prior run!) as healthy!
                    staged_ok = True
                    if db_path.exists():
                        try:
                            snap_chk = json.loads((cand_dir / "snapshot.json").read_text(encoding="utf-8"))
                            snap_tabs_chk = snap_chk.get("tabs") if isinstance(snap_chk, dict) else None
                            with get_conn(db_path) as _conn_sd:
                                has_staged = bool(
                                    _conn_sd.execute(
                                        """
                                        SELECT 1 FROM ranking_version_tabs WHERE run_id = ?
                                        UNION
                                        SELECT 1 FROM ranking_versions WHERE run_id = ?
                                        LIMIT 1
                                        """,
                                        (cand_rid, cand_rid),
                                    ).fetchone()
                                )
                                has_db_history = bool(
                                    _conn_sd.execute(
                                        """
                                        SELECT 1 FROM active_releases
                                        UNION
                                        SELECT 1 FROM ranking_version_tabs
                                        LIMIT 1
                                        """
                                    ).fetchone()
                                )
                                db_tracks_releases = has_staged or has_db_history
                                if has_staged:
                                    if not _verify_staged_rankings_match_snapshot(
                                        _conn_sd, cand_rid, cand_as_of, snap_tabs_chk or {}
                                    ):
                                        staged_ok = False
                                elif has_db_history:
                                    # Total staging loss for cand_rid when DB tracks releases -> ONLY valid if ALREADY committed with intact rows!
                                    cur_act_sd = _conn_sd.execute(
                                        "SELECT run_id FROM active_releases WHERE as_of_date = ?",
                                        (cand_as_of,),
                                    ).fetchone()
                                    if not (
                                        cur_act_sd
                                        and int(cur_act_sd["run_id"]) == cand_rid
                                        and _verify_committed_rankings_match_snapshot(
                                            _conn_sd, cand_as_of, snap_tabs_chk or {}
                                        )
                                    ):
                                        staged_ok = False
                        except Exception:
                            staged_ok = False
                    if staged_ok:
                        ptr_valid = True
                        ptr_obj = cand_ptr
                        ptr_rel_name = cand_rel
                        ptr_rid = cand_rid
                        active_dir = cand_dir

        # Codex 6.3 R18 P0-1 & P0-2: Whenever current_release.json EXISTS on disk but CANNOT be read/parsed/verified 68/68
        # (transient PermissionError, missing release_dir, corrupt JSON, or 67/68 shard mismatch),
        # FAIL CLOSED completely: NEVER activate DB, NEVER quarantine ANY release dir, NEVER delete ANY staged DB rows,
        # and NEVER strip markers or intact mirror — preserve everything for the next recovery pass!
        if ptr_exists and not ptr_valid:
            return {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}

        db_converged = True
        if ptr_valid:
            rid = reconcile_active_release(db_path=db_path, data_dir=ddir)
            db_converged = (not db_tracks_releases) or (rid == ptr_rid)
            # Codex 6.3 R22 P1-02: If DB tracks releases and active_releases/daily_rankings FAILED to converge
            # (e.g., persistent SQLite OperationalError), FAIL CLOSED completely — NEVER remove .uncommitted,
            # .release_promoting, or .latest_backup_* until DB convergence succeeds!
            if not db_converged:
                return {"reconciled_run_id": None, "mirror_repaired": False, "markers_cleaned": False}
            repaired = reconcile_latest_mirror(data_dir=ddir, latest_dir=lat, hold_lock=False)
        else:
            rid = None
            repaired = False

        # Quarantine any uncommitted orphan stages in releases/ (NEVER touch committed active_dir!)
        releases_root = ddir / "releases"
        if releases_root.is_dir():
            act_resolved = active_dir.resolve() if active_dir is not None else None
            for sub in list(releases_root.iterdir()):
                if not sub.is_dir():
                    continue
                if act_resolved is not None and sub.resolve() == act_resolved:
                    continue
                if (sub / ".uncommitted").exists():
                    if _quarantine_uncommitted_stage(ddir, sub, db_path=db_path):
                        markers_cleaned = True

        def _backup_sort_key(b: Path) -> tuple[int, float]:
            b_rid = 0
            try:
                robj = json.loads((b / "release.json").read_text(encoding="utf-8"))
                if isinstance(robj, dict) and type(robj.get("run_id")) is int and robj["run_id"] > 0:
                    b_rid = robj["run_id"]
            except Exception:
                pass
            try:
                mt = b.stat().st_mtime
            except OSError:
                mt = 0.0
            return (b_rid, mt)

        def _find_valid_backups(pm_rid_hint: int | None = None) -> list[Path]:
            """Codex 6.3 R19 P0-2: Require FULL current.json <-> release.json <-> snapshot.json + 68/68 SHA-256 parity
            on every backup candidate so a backup with corrupted internal current.json is NEVER selected!"""
            valid_list: list[Path] = []
            exact_b = (lat.parent / f".{lat.name}_backup_{pm_rid_hint}") if pm_rid_hint is not None else None
            others: list[Path] = []
            for b in lat.parent.glob(f".{lat.name}_backup_*"):
                if not b.is_dir():
                    continue
                if (
                    not (b / ".uncommitted").exists()
                    and _verify_release_dir_full_hashes(b, require_current_json=True)
                ):
                    if exact_b is not None and b.resolve() == exact_b.resolve():
                        valid_list.insert(0, b)
                    else:
                        others.append(b)
            others.sort(key=_backup_sort_key, reverse=True)
            valid_list.extend(others)
            return valid_list

        # Reconcile .release_promoting marker(s) based on external commit pointer & verified integrity
        pm_paths = list({(ddir / ".release_promoting").resolve(), (lat.parent / ".release_promoting").resolve()})
        for pm_path in pm_paths:
            if not pm_path.exists():
                continue
            pm_obj: dict[str, Any] = {}
            try:
                raw_pm = json.loads(pm_path.read_text(encoding="utf-8"))
                if isinstance(raw_pm, dict):
                    pm_obj = raw_pm
            except Exception:
                pm_obj = {}
            pm_rid = pm_obj.get("run_id") if type(pm_obj.get("run_id")) is int and pm_obj.get("run_id") > 0 else None
            pm_rel_dir = str(pm_obj.get("release_dir") or "").strip()

            if ptr_valid and active_dir is not None and ptr_obj is not None:
                # If promote_marker belonged to a DIFFERENT uncommitted run, quarantine it & its DB staging rows first
                if pm_rid is not None and pm_rid != ptr_rid:
                    if pm_rel_dir and re.match(r"^[A-Za-z0-9_.-]+\Z", pm_rel_dir):
                        cand_fail = ddir / "releases" / pm_rel_dir
                        if cand_fail.is_dir() and cand_fail.resolve() != active_dir.resolve():
                            _quarantine_uncommitted_stage(ddir, cand_fail, run_id_hint=pm_rid, db_path=db_path)
                    else:
                        delete_staged_release_rankings(pm_rid, db_path=db_path)
                # Clear promote_marker ONLY once active_dir & latest are clean and hash+metadata verified!
                ptr_as_of_s = str(ptr_obj.get("as_of_date") or "").strip()
                ptr_acnt_s = ptr_obj.get("analyzed_count")
                active_clean = (
                    not (active_dir / ".uncommitted").exists()
                    and _verify_release_dir_full_hashes(
                        active_dir,
                        expected_run_id=ptr_rid,
                        expected_rel_dir=ptr_rel_name,
                        expected_as_of_date=ptr_as_of_s,
                        expected_analyzed_count=ptr_acnt_s,
                        require_current_json=True,
                    )
                )
                latest_clean = (
                    lat.is_dir()
                    and not (lat / ".uncommitted").exists()
                    and _verify_release_dir_full_hashes(
                        lat,
                        expected_run_id=ptr_rid,
                        expected_rel_dir=ptr_rel_name,
                        expected_as_of_date=ptr_as_of_s,
                        expected_analyzed_count=ptr_acnt_s,
                        require_current_json=True,
                    )
                )
                if db_converged and active_clean and latest_clean:
                    try:
                        _unlink_retry_local(pm_path)
                        markers_cleaned = True
                    except OSError:
                        pass
                    for orphan in lat.parent.glob(f".{lat.name}_*"):
                        if orphan.is_dir():
                            shutil.rmtree(orphan, ignore_errors=True)
                    for tmp_c in list(active_dir.glob(".current_*.tmp")) + list(lat.glob(".current_*.tmp")):
                        try:
                            tmp_c.unlink()
                        except OSError:
                            pass
            elif not ptr_exists:
                # No external commit pointer: pre-commit crash or locked rollback recovery!
                if pm_rid is not None:
                    if pm_rel_dir and re.match(r"^[A-Za-z0-9_.-]+\Z", pm_rel_dir):
                        cand_fail = ddir / "releases" / pm_rel_dir
                        if cand_fail.is_dir():
                            _quarantine_uncommitted_stage(ddir, cand_fail, run_id_hint=pm_rid, db_path=db_path)
                    else:
                        delete_staged_release_rankings(pm_rid, db_path=db_path)

                # Codex 6.3 R17/R18 P0-2 & P0-3: Select target backup (exact pm_rid first, else highest verified run_id),
                # restore into latest/ even when latest/ is absent, and decouple marker cleanup from older leftover backups!
                valid_backups = _find_valid_backups(pm_rid)
                backup_cand = valid_backups[0] if valid_backups else None
                tmp_rm = lat.parent / f".{lat.name}_recover_rm_{os.getpid()}"

                if not lat.exists():
                    for backup_cand in valid_backups:
                        try:
                            _rename_retry_local(backup_cand, lat)
                            repaired = True
                            break
                        except Exception:
                            pass
                else:
                    lat_is_uncommitted = (
                        (lat / ".uncommitted").exists()
                        or not _verify_release_dir_full_hashes(lat, require_current_json=True)
                    )
                    if lat_is_uncommitted:
                        if valid_backups:
                            for backup_cand in valid_backups:
                                try:
                                    if tmp_rm.exists():
                                        shutil.rmtree(tmp_rm, ignore_errors=True)
                                    _rename_retry_local(lat, tmp_rm)
                                    _rename_retry_local(backup_cand, lat)
                                    shutil.rmtree(tmp_rm, ignore_errors=True)
                                    repaired = True
                                    break
                                except Exception:
                                    if tmp_rm.exists() and not lat.exists():
                                        try:
                                            _rename_retry_local(tmp_rm, lat)
                                        except Exception:
                                            pass
                        else:
                            try:
                                if tmp_rm.exists():
                                    shutil.rmtree(tmp_rm, ignore_errors=True)
                                _rename_retry_local(lat, tmp_rm)
                                shutil.rmtree(tmp_rm, ignore_errors=True)
                            except Exception:
                                shutil.rmtree(lat, ignore_errors=True)
                            if lat.exists():
                                # Still locked: strip release.json/current.json so it can NEVER verify cleanly
                                for mfn in ("release.json", "current.json"):
                                    mp = lat / mfn
                                    if mp.exists():
                                        try:
                                            _unlink_retry_local(mp)
                                        except OSError:
                                            pass
                            else:
                                repaired = True

                # Codex 6.3 R18/R19 P0-2 & P0-3: ONLY after latest/ itself passes FULL current.json <-> release.json <-> snapshot.json
                # + 68/68 SHA-256 verification do we clean older leftover backups & unlink promote_marker!
                lat_verified = (
                    lat.is_dir()
                    and not (lat / ".uncommitted").exists()
                    and _verify_release_dir_full_hashes(lat, require_current_json=True)
                )
                if lat_verified:
                    for orphan in lat.parent.glob(f".{lat.name}_*"):
                        if orphan.is_dir():
                            shutil.rmtree(orphan, ignore_errors=True)
                    try:
                        _unlink_retry_local(pm_path)
                        markers_cleaned = True
                    except OSError:
                        pass
                elif not lat.exists() and not any(b.is_dir() for b in lat.parent.glob(f".{lat.name}_backup_*")):
                    try:
                        _unlink_retry_local(pm_path)
                        markers_cleaned = True
                    except OSError:
                        pass

        # Codex 6.3 R17/R18/R19 P0-2 & P0-3: Even if .release_promoting was absent while external pointer & latest/ are absent,
        # restore the highest fully-verified backup directory automatically and clean older backups ONLY once latest verifies!
        if not ptr_exists and not lat.exists():
            valid_backups_orphan = _find_valid_backups(None)
            for b_cand in valid_backups_orphan:
                try:
                    _rename_retry_local(b_cand, lat)
                    if lat.is_dir() and not (lat / ".uncommitted").exists() and _verify_release_dir_full_hashes(lat, require_current_json=True):
                        repaired = True
                        for orphan in lat.parent.glob(f".{lat.name}_*"):
                            if orphan.is_dir():
                                shutil.rmtree(orphan, ignore_errors=True)
                    break
                except Exception:
                    pass

        # Clean stale temporary pointer files
        for tmp_p in ddir.glob(".current_release_*.tmp"):
            try:
                tmp_p.unlink()
            except OSError:
                pass

        return {"reconciled_run_id": rid, "mirror_repaired": repaired, "markers_cleaned": markers_cleaned}
    finally:
        if lk is not None:
            release_batch_lock(lk)


def get_active_rankings(
    as_of_date: str,
    tab: str,
    db_path: Path = DB_PATH,
    data_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """특정 기준일·탭의 활성 판본 랭킹을 조회합니다 (current_release.json과 동일한 run_id 보장,
    확정된 0건 빈 명단일 때 과거 daily_rankings로 되돌아가지 않음)."""
    reconcile_active_release(db_path=db_path, data_dir=data_dir)
    with get_conn(db_path) as conn:
        act = conn.execute(
            "SELECT run_id FROM active_releases WHERE as_of_date = ?",
            (as_of_date,),
        ).fetchone()
        if act:
            act_run_id = int(act["run_id"])
            tab_committed = conn.execute(
                "SELECT row_count FROM ranking_version_tabs WHERE run_id = ? AND tab = ?",
                (act_run_id, tab),
            ).fetchone()
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM ranking_versions WHERE run_id = ? AND tab = ?
                ORDER BY rank_pos
                """,
                (act_run_id, tab),
            ).fetchall()
            # If this active release explicitly committed this tab (even with 0 rows!), NEVER fall back to legacy rows!
            if tab_committed is not None or rows:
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
    3) 외부 활성 포인터(current_release.json)와 active_releases/ranking_version_tabs/ranking_versions를 대조해
       웹과 동일한 확정 판본(0건 빈 명단 포함)만 읽습니다.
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
                JOIN ranking_version_tabs rvt ON rvt.run_id = ar.run_id AND rvt.tab = ?
                WHERE ar.as_of_date < ?
                UNION
                SELECT ar.as_of_date AS d
                FROM active_releases ar
                JOIN ranking_versions rv ON rv.run_id = ar.run_id AND rv.tab = ?
                WHERE ar.as_of_date < ?
            )
            ORDER BY d DESC
            LIMIT 25
            """,
            (tab, as_of_date, tab, as_of_date, tab, as_of_date),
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
        if act:
            act_run_id = int(act["run_id"])
            tab_committed = conn.execute(
                "SELECT row_count FROM ranking_version_tabs WHERE run_id = ? AND tab = ?",
                (act_run_id, tab),
            ).fetchone()
            rows = conn.execute(
                """
                SELECT code, rank_pos, fin_score, rebound_score, close, name, market, sector
                FROM ranking_versions WHERE run_id = ? AND tab = ?
                ORDER BY rank_pos
                """,
                (act_run_id, tab),
            ).fetchall()
            if tab_committed is not None or rows:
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
            resolved_at INTEGER,
            request_key TEXT
        );
        CREATE TABLE IF NOT EXISTS faq_replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER NOT NULL,
            author TEXT NOT NULL DEFAULT '',
            is_admin INTEGER NOT NULL DEFAULT 0,
            body TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            request_key TEXT,
            FOREIGN KEY (note_id) REFERENCES faq_notes(id) ON DELETE CASCADE
        );
        """
    )
    note_cols = {r[1] for r in conn.execute("PRAGMA table_info(faq_notes)").fetchall()}
    if "request_key" not in note_cols:
        conn.execute("ALTER TABLE faq_notes ADD COLUMN request_key TEXT")
    rep_cols = {r[1] for r in conn.execute("PRAGMA table_info(faq_replies)").fetchall()}
    if "request_key" not in rep_cols:
        conn.execute("ALTER TABLE faq_replies ADD COLUMN request_key TEXT")
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_faq_notes_req_key ON faq_notes (request_key) WHERE request_key IS NOT NULL"
    )
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_faq_replies_req_key ON faq_replies (request_key) WHERE request_key IS NOT NULL"
    )


def _hydrate_faq_notes(conn: sqlite3.Connection, raw_rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    notes = [dict(r) for r in raw_rows]
    if not notes:
        return []
    note_ids = [int(n["id"]) for n in notes]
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
        nid = int(d.pop("note_id"))
        d["is_admin"] = bool(d["is_admin"])
        by_note.setdefault(nid, []).append(d)
    for n in notes:
        n["is_admin"] = bool(n["is_admin"])
        n["replies"] = by_note.get(int(n["id"]), [])
    return notes


def get_faq_note(note_id: int, db_path: Path = DB_PATH) -> dict[str, Any] | None:
    """단건 F&Q 항목을 SQL WHERE id=?로 직접 조회합니다 (201번째 이상 항목도 누락 없음)."""
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        row = conn.execute(
            """
            SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
            FROM faq_notes WHERE id = ?
            """,
            (int(note_id),),
        ).fetchone()
        if not row:
            return None
        return _hydrate_faq_notes(conn, [row])[0]


def get_faq_meta(db_path: Path = DB_PATH) -> dict[str, Any]:
    """전체 건수·미해결·해결·최종 갱신 시각을 SQL 집계로 정확히 조회합니다."""
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_count,
                COALESCE(SUM(CASE WHEN resolved_at IS NULL THEN 1 ELSE 0 END), 0) AS open_count,
                COALESCE(SUM(CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END), 0) AS resolved_count,
                COALESCE(MAX(updated_at), 0) AS latest_updated_at
            FROM faq_notes
            """
        ).fetchone()
        return {
            "total_count": int(row["total_count"] or 0),
            "open_count": int(row["open_count"] or 0),
            "resolved_count": int(row["resolved_count"] or 0),
            "counts_exact": True,
            "latest_updated_at": int(row["latest_updated_at"] or 0),
        }


def query_faq_page(
    status: str = "all",
    limit: int = 50,
    cursor: int = 0,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """상태별 SQL 페이지네이션 + 정확한 전체 COUNT (201건 이상에서도 최신 해결 글·단건 누락 없음)."""
    lim = max(1, min(100, int(limit)))
    cur = max(0, int(cursor))
    st = status if status in ("open", "resolved") else "all"

    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        cnt_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_count,
                COALESCE(SUM(CASE WHEN resolved_at IS NULL THEN 1 ELSE 0 END), 0) AS open_count,
                COALESCE(SUM(CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END), 0) AS resolved_count
            FROM faq_notes
            """
        ).fetchone()
        total_count = int(cnt_row["total_count"] or 0)
        open_count = int(cnt_row["open_count"] or 0)
        resolved_count = int(cnt_row["resolved_count"] or 0)

        if st in ("open", "resolved"):
            cond = "resolved_at IS NULL" if st == "open" else "resolved_at IS NOT NULL"
            pool_total = open_count if st == "open" else resolved_count
            rows = conn.execute(
                f"""
                SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
                FROM faq_notes
                WHERE {cond}
                ORDER BY created_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (lim, cur),
            ).fetchall()
            items = _hydrate_faq_notes(conn, rows)
            next_cur = str(cur + lim) if (cur + lim) < pool_total else None
            return {
                "status": st,
                "total_count": total_count,
                "displayed_count": len(items),
                "open_count": open_count,
                "resolved_count": resolved_count,
                "counts_exact": True,
                "has_more": next_cur is not None,
                "next_cursor": next_cur,
                "items": items,
            }

        open_rows = conn.execute(
            """
            SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
            FROM faq_notes
            WHERE resolved_at IS NULL
            ORDER BY created_at DESC, id DESC
            LIMIT ? OFFSET 0
            """,
            (lim,),
        ).fetchall()
        done_rows = conn.execute(
            """
            SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
            FROM faq_notes
            WHERE resolved_at IS NOT NULL
            ORDER BY created_at DESC, id DESC
            LIMIT ? OFFSET 0
            """,
            (lim,),
        ).fetchall()
        open_items = _hydrate_faq_notes(conn, open_rows)
        done_items = _hydrate_faq_notes(conn, done_rows)
        open_next = str(lim) if open_count > lim else None
        done_next = str(lim) if resolved_count > lim else None
        combined = open_items + done_items
        return {
            "status": "all",
            "total_count": total_count,
            "displayed_count": len(combined),
            "open_count": open_count,
            "resolved_count": resolved_count,
            "counts_exact": True,
            "has_more": bool(open_next or done_next),
            "open_has_more": open_next is not None,
            "open_next_cursor": open_next,
            "resolved_has_more": done_next is not None,
            "resolved_next_cursor": done_next,
            "next_cursor": open_next or done_next,
            "open_items": open_items,
            "resolved_items": done_items,
            "items": combined,
        }


def list_faq_notes(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        rows = conn.execute(
            """
            SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
            FROM faq_notes
            ORDER BY (resolved_at IS NOT NULL) ASC, created_at DESC, id DESC
            """
        ).fetchall()
        return _hydrate_faq_notes(conn, rows)


def create_faq_note(
    kind: str,
    screen: str,
    author: str,
    body: str,
    is_admin: bool = False,
    db_path: Path = DB_PATH,
    request_key: str | None = None,
    return_duplicate: bool = False,
) -> Any:
    now_ms = int(time.time() * 1000)
    rk = (request_key or "").strip() or None
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        if rk:
            existing = conn.execute(
                """
                SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
                FROM faq_notes WHERE request_key = ?
                """,
                (rk,),
            ).fetchone()
            if existing:
                note_obj = _hydrate_faq_notes(conn, [existing])[0]
                return (note_obj, True) if return_duplicate else note_obj
        try:
            cur = conn.execute(
                """
                INSERT INTO faq_notes (kind, screen, author, is_admin, body, created_at, updated_at, resolved_at, request_key)
                VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?)
                """,
                (kind, screen, author, 1 if is_admin else 0, body, now_ms, now_ms, rk),
            )
            nid = int(cur.lastrowid)
        except sqlite3.IntegrityError:
            if rk:
                existing = conn.execute(
                    """
                    SELECT id, kind, screen, author, is_admin, body, created_at, updated_at, resolved_at
                    FROM faq_notes WHERE request_key = ?
                    """,
                    (rk,),
                ).fetchone()
                if existing:
                    note_obj = _hydrate_faq_notes(conn, [existing])[0]
                    return (note_obj, True) if return_duplicate else note_obj
            raise
        note_obj = {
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
        return (note_obj, False) if return_duplicate else note_obj


def add_faq_reply(
    note_id: int,
    author: str,
    body: str,
    is_admin: bool = False,
    db_path: Path = DB_PATH,
    request_key: str | None = None,
    return_duplicate: bool = False,
) -> Any:
    now_ms = int(time.time() * 1000)
    rk = (request_key or "").strip() or None
    with get_conn(db_path) as conn:
        _ensure_faq_tables(conn)
        row = conn.execute("SELECT id FROM faq_notes WHERE id = ?", (note_id,)).fetchone()
        if not row:
            return (None, False) if return_duplicate else None
        if rk:
            existing = conn.execute(
                "SELECT id, author, is_admin, body, created_at FROM faq_replies WHERE request_key = ?",
                (rk,),
            ).fetchone()
            if existing:
                d = dict(existing)
                d["is_admin"] = bool(d["is_admin"])
                return (d, True) if return_duplicate else d
        try:
            cur = conn.execute(
                """
                INSERT INTO faq_replies (note_id, author, is_admin, body, created_at, request_key)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (note_id, author, 1 if is_admin else 0, body, now_ms, rk),
            )
            rid = int(cur.lastrowid)
        except sqlite3.IntegrityError:
            if rk:
                existing = conn.execute(
                    "SELECT id, author, is_admin, body, created_at FROM faq_replies WHERE request_key = ?",
                    (rk,),
                ).fetchone()
                if existing:
                    d = dict(existing)
                    d["is_admin"] = bool(d["is_admin"])
                    return (d, True) if return_duplicate else d
            raise
        conn.execute("UPDATE faq_notes SET updated_at = ? WHERE id = ?", (now_ms, note_id))
        rep_obj = {
            "id": rid,
            "created_at": now_ms,
            "author": author,
            "is_admin": bool(is_admin),
            "body": body,
        }
        return (rep_obj, False) if return_duplicate else rep_obj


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
    return get_faq_note(note_id, db_path=db_path)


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
