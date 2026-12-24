"""collector.py — 미국 증시(NASDAQ·NYSE·AMEX·US ETF) 다중 무료 API 수집기.

연동 공식/무료 API:
  1. Naver 해외주식 API: NASDAQ/NYSE/AMEX 시총 상위 전종목·한글명·업종·공식 USD 시세·5년 일봉·연간/분기 재무·월가 컨센서스·기업개요·종목뉴스
  2. SEC EDGAR 공식 API (sec.gov / data.sec.gov): 전 미국 상장사 공식 CIK 매핑 + XBRL 10-K GAAP 재무(ROE·부채비율)
  3. Yahoo Finance v8 API: S&P500·나스닥·다우·SOX·러셀2000·VIX·미10년물·달러인덱스·WTI·금·BTC·원/달러 60일 캔들 + 1m/5m/15m/60m 프리·애프터 분봉 + 종목 영문 뉴스 + 5년 일봉 폴백
  4. CNN Fear & Greed Index API: 미국 증시 공포·탐욕 지수(0~100) 및 1일/1주/1달 변화
"""
from __future__ import annotations

import html
import json
import logging
import math
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from . import db
from .config import (
    AMEX_TOP_LIMIT,
    CNN_HEADERS,
    DB_PATH,
    HTTP_HEADERS,
    NASDAQ_TOP_LIMIT,
    NYSE_TOP_LIMIT,
    SEC_HEADERS,
    US_MAJOR_ETFS,
    canonical_us_ticker,
    map_us_sector,
)

try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception:
    ET = timezone(timedelta(hours=-5))

KST = timezone(timedelta(hours=9))
logger = logging.getLogger(__name__)

_thread_local = threading.local()
_sec_rate_lock = threading.Lock()
_sec_last_call = 0.0


def _session() -> requests.Session:
    s = getattr(_thread_local, "sess", None)
    if s is None:
        s = requests.Session()
        retry = Retry(total=2, backoff_factor=0.35, status_forcelist=(429, 500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retry, pool_connections=32, pool_maxsize=32)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        s.headers.update(HTTP_HEADERS)
        _thread_local.sess = s
    return s


def _parse_float(raw: Any) -> float | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        f = float(raw)
        return f if math.isfinite(f) else None
    s = str(raw).replace(",", "").replace("%", "").replace("$", "").strip()
    if not s or s in ("-", "N/A", "NaN", "null", "None"):
        return None
    try:
        f = float(s)
        return f if math.isfinite(f) else None
    except ValueError:
        return None


def _parse_int(raw: Any) -> int:
    f = _parse_float(raw)
    return int(round(f)) if f is not None else 0


def _yahoo_ticker(code: str) -> str:
    """Convert canonical US ticker (e.g. BRK.B / BRK B / BRK_B) to Yahoo Finance symbol (BRK-B)."""
    return canonical_us_ticker(code).replace(".", "-")


def fetch_sec_cik_map() -> dict[str, str]:
    """SEC EDGAR 공식 company_tickers.json에서 표준 티커 -> 10자리 0패딩 CIK 매핑 로드."""
    out: dict[str, str] = {}
    try:
        r = _session().get(
            "https://www.sec.gov/files/company_tickers.json",
            headers=SEC_HEADERS,
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict):
            for rec in data.values():
                if not isinstance(rec, dict):
                    continue
                tk_raw = str(rec.get("ticker") or "").strip().upper()
                cik_i = rec.get("cik_str")
                if tk_raw and cik_i is not None:
                    cik_str = f"{int(cik_i):010d}"
                    canon = canonical_us_ticker(tk_raw)
                    out[canon] = cik_str
                    out[tk_raw] = cik_str
                    if "-" in tk_raw:
                        out[tk_raw.replace("-", ".")] = cik_str
        logger.info("SEC EDGAR 공식 CIK 매핑 %d개 로드 완료", len(out))
    except Exception as exc:
        logger.warning("SEC EDGAR CIK 매핑 로드 실패(계속 진행): %s", exc)
    return out


def _fetch_naver_exchange_stocks(exchange: str, max_count: int) -> list[dict[str, Any]]:
    """Naver 해외주식 시총 상위 종목 목록 수집 (NASDAQ / NYSE / AMEX)."""
    out: list[dict[str, Any]] = []
    page_size = 100
    max_pages = max(1, (max_count + page_size - 1) // page_size)
    sess = _session()
    for page in range(1, max_pages + 1):
        url = f"https://api.stock.naver.com/stock/exchange/{exchange}/marketValue?page={page}&pageSize={page_size}"
        try:
            r = sess.get(url, timeout=12)
            r.raise_for_status()
            data = r.json()
            stocks = data.get("stocks") or []
            if not stocks:
                break
            out.extend(stocks)
            if len(out) >= max_count or len(stocks) < page_size:
                break
        except Exception as exc:
            logger.warning("Naver %s page=%d 수집 실패: %s", exchange, page, exc)
            break
    return out[:max_count]


def _fetch_naver_etf_item(rc_hint: str, ticker: str, alias_ko: str, etf_cat: str) -> dict[str, Any] | None:
    sess = _session()
    cands = [rc_hint]
    for suf in ("", ".K", ".O"):
        c = f"{ticker}{suf}"
        if c not in cands:
            cands.append(c)
    for rc in cands:
        try:
            r = sess.get(f"https://api.stock.naver.com/stock/{quote(rc, safe='.')}/basic", timeout=8)
            if r.status_code != 200:
                continue
            d = r.json()
            if not isinstance(d, dict) or not d.get("closePrice"):
                continue
            cl = _parse_float(d.get("closePriceRaw") or d.get("closePrice")) or 0.0
            if cl <= 0:
                continue
            chg = _parse_float(d.get("fluctuationsRatioRaw") or d.get("fluctuationsRatio")) or 0.0
            vol = _parse_int(d.get("accumulatedTradingVolumeRaw") or d.get("accumulatedTradingVolume"))
            tval = _parse_float(d.get("accumulatedTradingValueRaw")) or (cl * vol)
            mcap = _parse_float(d.get("marketValueRaw")) or 0.0
            local_at = str(d.get("localTradedAt") or "").strip()
            # P1-E: Never fabricate current wall-clock timestamp when localTradedAt is missing
            upd = local_at[:19] if len(local_at) >= 10 else ""
            return {
                "code": ticker.upper(),
                "reuters_code": str(d.get("reutersCode") or rc).strip(),
                "name": alias_ko or str(d.get("stockName") or ticker).strip(),
                "name_en": str(d.get("stockNameEng") or d.get("stockName") or ticker).strip(),
                "market": "ETF",
                "sector": etf_cat,
                "industry_raw": etf_cat,
                "close": cl,
                "change_pct": chg,
                "market_cap": mcap,
                "volume": vol,
                "trading_value": tval,
                "is_etf": True,
                "cik": "",
                "dividend_yield": _parse_float(d.get("dividendYield")),
                "updated_at": upd,
            }
        except Exception:
            continue
    return None


def collect_universe(db_path: Path = DB_PATH, persist: bool = True) -> list[dict[str, Any]]:
    """NASDAQ·NYSE·AMEX 시총 상위 미국 주식 + 주요 미국 ETF ~2,000종목 수집 및 SEC CIK 매핑."""
    cik_map = fetch_sec_cik_map()

    raw_by_ex: dict[str, list[dict[str, Any]]] = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {
            ex.submit(_fetch_naver_exchange_stocks, "NASDAQ", NASDAQ_TOP_LIMIT): "NASDAQ",
            ex.submit(_fetch_naver_exchange_stocks, "NYSE", NYSE_TOP_LIMIT): "NYSE",
            ex.submit(_fetch_naver_exchange_stocks, "AMEX", AMEX_TOP_LIMIT): "AMEX",
        }
        for fut in as_completed(futs):
            mkt = futs[fut]
            try:
                raw_by_ex[mkt] = fut.result() or []
            except Exception as exc:
                logger.warning("거래소 %s 수집 오류: %s", mkt, exc)
                raw_by_ex[mkt] = []

    by_code: dict[str, dict[str, Any]] = {}
    for mkt in ("NASDAQ", "NYSE", "AMEX"):
        for s in raw_by_ex.get(mkt, []):
            code = canonical_us_ticker(str(s.get("symbolCode") or ""))
            if not code or len(code) > 12:
                continue
            cl = _parse_float(s.get("closePriceRaw") or s.get("closePrice")) or 0.0
            if cl <= 0:
                continue
            rc = str(s.get("reutersCode") or code).strip()
            name_ko = str(s.get("stockName") or code).strip()
            name_en = str(s.get("stockNameEng") or name_ko).strip()
            ind_obj = s.get("industryCodeType") or {}
            ind_raw = str(ind_obj.get("industryGroupKor") or "").strip() if isinstance(ind_obj, dict) else ""
            is_etf = str(s.get("stockEndType") or "").lower() == "etf"
            sec = map_us_sector(ind_raw, is_etf=is_etf)
            chg = _parse_float(s.get("fluctuationsRatioRaw") or s.get("fluctuationsRatio"))
            vol = _parse_int(s.get("accumulatedTradingVolumeRaw") or s.get("accumulatedTradingVolume"))
            tval = _parse_float(s.get("accumulatedTradingValueRaw")) or (cl * vol)
            mcap = _parse_float(s.get("marketValueRaw")) or 0.0
            local_at = str(s.get("localTradedAt") or "").strip()
            # P1-E: Never fabricate current ET date when localTradedAt is missing (prevents Sunday/future date poisoning breadth)
            upd = local_at[:19] if len(local_at) >= 10 else ""
            cik = (
                cik_map.get(code)
                or cik_map.get(code.replace(".", "-"))
                or cik_map.get(code.replace(".", ""))
                or ""
            )
            rec = {
                "code": code,
                "reuters_code": rc,
                "name": name_ko,
                "name_en": name_en,
                "market": "ETF" if is_etf else mkt,
                "sector": sec,
                "industry_raw": ind_raw,
                "close": cl,
                "change_pct": chg,
                "market_cap": mcap,
                "volume": vol,
                "trading_value": tval,
                "is_etf": is_etf,
                "cik": cik,
                "dividend_yield": _parse_float(s.get("dividendYield")),
                "updated_at": upd,
            }
            # Keep higher market cap entry if duplicated across exchanges
            if code not in by_code or rec["market_cap"] > by_code[code]["market_cap"]:
                by_code[code] = rec

    # Collect curated Major US ETFs concurrently
    etf_ok = 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        efuts = [
            ex.submit(_fetch_naver_etf_item, rc_hint, tk, alias_ko, etf_cat)
            for rc_hint, tk, alias_ko, etf_cat in US_MAJOR_ETFS
        ]
        for fut in as_completed(efuts):
            try:
                etf_rec = fut.result()
                if etf_rec:
                    by_code[etf_rec["code"]] = etf_rec
                    etf_ok += 1
            except Exception:
                continue

    universe = list(by_code.values())
    if persist:
        db.upsert_symbols(universe, db_path=db_path)
    logger.info(
        "미장 유니버스 %d종목 확보 완료 (NASDAQ %d · NYSE %d · AMEX %d · ETF %d)",
        len(universe),
        sum(1 for u in universe if u["market"] == "NASDAQ"),
        sum(1 for u in universe if u["market"] == "NYSE"),
        sum(1 for u in universe if u["market"] == "AMEX"),
        etf_ok,
    )
    return universe


def fetch_naver_us_ohlcv(
    code: str,
    reuters_code: str,
    days_back: int = 1900,
) -> list[tuple[str, str, float, float, float, float, int]]:
    """Naver 해외주식 일봉 API(5년치 ~1,260봉 고속 JSON)."""
    end_dt = datetime.now(KST) + timedelta(days=1)
    start_dt = end_dt - timedelta(days=max(30, days_back))
    rc = reuters_code or code
    url = (
        f"https://api.stock.naver.com/chart/foreign/item/{quote(rc, safe='.')}/day"
        f"?startDateTime={start_dt.strftime('%Y%m%d')}0000&endDateTime={end_dt.strftime('%Y%m%d')}2359"
    )
    try:
        r = _session().get(url, timeout=12)
        if r.status_code != 200:
            return []
        arr = r.json()
        if not isinstance(arr, list):
            return []
        rows: list[tuple[str, str, float, float, float, float, int]] = []
        for item in arr:
            if not isinstance(item, dict):
                continue
            ld = str(item.get("localDate") or "").strip()
            if len(ld) != 8 or not ld.isdigit():
                continue
            td = f"{ld[:4]}-{ld[4:6]}-{ld[6:8]}"
            cl = _parse_float(item.get("closePrice"))
            if cl is None or cl <= 0:
                continue
            op = _parse_float(item.get("openPrice")) or cl
            hi = _parse_float(item.get("highPrice")) or max(op, cl)
            lo = _parse_float(item.get("lowPrice")) or min(op, cl)
            lo = min(lo, op, cl)
            hi = max(hi, op, cl)
            vol = max(0, _parse_int(item.get("accumulatedTradingVolume")))
            rows.append((code, td, round(op, 4), round(hi, 4), round(lo, 4), round(cl, 4), vol))
        rows.sort(key=lambda x: x[1])
        return rows
    except Exception:
        return []


def fetch_yahoo_us_ohlcv(
    code: str,
    range_str: str = "5y",
) -> list[tuple[str, str, float, float, float, float, int]]:
    """Yahoo Finance v8 일봉 폴백 수집기 (액면분할 자동 반영)."""
    ysym = _yahoo_ticker(code)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ysym, safe='^-=.')}?range={range_str}&interval=1d"
    try:
        r = _session().get(url, timeout=12)
        if r.status_code != 200:
            return []
        res_list = ((r.json().get("chart") or {}).get("result")) or []
        if not res_list:
            return []
        res = res_list[0]
        ts_list = res.get("timestamp") or []
        q0 = ((res.get("indicators") or {}).get("quote") or [{}])[0]
        opens = q0.get("open") or []
        highs = q0.get("high") or []
        lows = q0.get("low") or []
        closes = q0.get("close") or []
        vols = q0.get("volume") or []
        meta = res.get("meta") or {}
        gmtoff = int(meta.get("gmtoffset") or -18000)
        tz_ex = timezone(timedelta(seconds=gmtoff))
        rows_map: dict[str, tuple[str, str, float, float, float, float, int]] = {}
        for i, ts in enumerate(ts_list):
            if i >= len(closes) or closes[i] is None:
                continue
            cl = float(closes[i])
            if not math.isfinite(cl) or cl <= 0:
                continue
            op = float(opens[i]) if (i < len(opens) and opens[i] is not None and math.isfinite(opens[i]) and opens[i] > 0) else cl
            hi = float(highs[i]) if (i < len(highs) and highs[i] is not None and math.isfinite(highs[i]) and highs[i] > 0) else max(op, cl)
            lo = float(lows[i]) if (i < len(lows) and lows[i] is not None and math.isfinite(lows[i]) and lows[i] > 0) else min(op, cl)
            lo = min(lo, op, cl)
            hi = max(hi, op, cl)
            v = int(vols[i]) if (i < len(vols) and vols[i] is not None and vols[i] >= 0) else 0
            td = datetime.fromtimestamp(int(ts), tz=tz_ex).strftime("%Y-%m-%d")
            rows_map[td] = (code, td, round(op, 4), round(hi, 4), round(lo, 4), round(cl, 4), v)
        return [rows_map[k] for k in sorted(rows_map.keys())]
    except Exception:
        return []


def collect_ohlcv_incremental(
    symbols: list[dict[str, Any]],
    workers: int = 24,
    db_path: Path = DB_PATH,
    progress_cb=None,
) -> dict[str, Any]:
    """미장 전종목 5년 일봉 초기/증분 수집 + 액면분할 리베이스 자동 감지."""
    stats = db.get_ohlcv_stats(db_path)
    recent_tails = db.get_recent_ohlcv_tail(db_path, tail_n=8)

    tasks: list[tuple[str, str, int, int, str]] = []  # (code, reuters_code, days_back, old_cnt, old_max_d)
    today_dt = datetime.now(ET).date()
    full_cnt_n = 0
    inc_cnt_n = 0
    for s in symbols:
        cd = canonical_us_ticker(str(s["code"]))
        rc = str(s.get("reuters_code") or cd)
        cnt, max_d = stats.get(cd, (0, ""))
        if cnt < 220 or not max_d:
            tasks.append((cd, rc, 1900, cnt, max_d))
            full_cnt_n += 1
        else:
            gap_days = 45
            try:
                d_last = datetime.strptime(max_d[:10], "%Y-%m-%d").date()
                elapsed = max(0, (today_dt - d_last).days)
                if elapsed > 180:
                    tasks.append((cd, rc, 1900, cnt, max_d))
                    full_cnt_n += 1
                    continue
                gap_days = max(45, elapsed + 20)
            except ValueError:
                pass
            tasks.append((cd, rc, gap_days, cnt, max_d))
            inc_cnt_n += 1

    logger.info("미장 OHLCV 수집 시작: 대상 %d개 (5년 전체 %d / 증분 %d)", len(tasks), full_cnt_n, inc_cnt_n)

    def _fetch_one(item: tuple[str, str, int, int, str]):
        cd, rc, days_back, old_cnt, old_max_d = item
        rows = fetch_naver_us_ohlcv(cd, rc, days_back=days_back)
        if not rows or (days_back > 500 and len(rows) < 25):
            y_rng = "5y" if days_back > 500 else ("1y" if days_back > 90 else "3mo")
            y_rows = fetch_yahoo_us_ohlcv(cd, range_str=y_rng)
            if len(y_rows) > len(rows):
                rows = y_rows
        return cd, rc, days_back, old_cnt, old_max_d, rows

    buf: list[tuple[str, str, float, float, float, float, int]] = []
    rebase_targets: list[tuple[str, str, int, str]] = []
    rebase_failed: list[str] = []
    succeeded = 0
    failed = 0
    total_rows = 0
    done = 0
    succeeded_codes: set[str] = set()
    latest_bar_by_code: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_fetch_one, t) for t in tasks]
        for fut in as_completed(futs):
            done += 1
            try:
                cd, rc, days_back, old_cnt, old_max_d, rows = fut.result()
                if not rows:
                    failed += 1
                else:
                    row_max_d = max(str(r[1]) for r in rows)
                    # P0-H: Protect ALL existing histories (old_cnt >= 1, including <25 bars like WWB!) against split-mixing or truncation!
                    if old_cnt >= 1 and days_back >= 500:
                        req_min = max(25, math.ceil(old_cnt * 0.70)) if old_cnt >= 25 else max(1, math.ceil(old_cnt * 0.70))
                        if old_cnt >= 300:
                            req_min = max(req_min, min(old_cnt, 250))
                        try:
                            total_rows += db.replace_ohlcv_for_code(
                                cd, rows, db_path=db_path, min_rows=req_min, min_max_date=old_max_d
                            )
                            succeeded += 1
                            succeeded_codes.add(cd)
                            latest_bar_by_code[cd] = row_max_d
                        except Exception as exc:
                            logger.warning("미장 기존이력 안전교체 거부(%s, 기존 %d봉 보존): %s", cd, old_cnt, exc)
                            failed += 1
                            rebase_failed.append(cd)
                    else:
                        rebased = False
                        if old_cnt >= 1 and cd in recent_tails:
                            tail = recent_tails[cd]
                            overlaps = [(r[1], r[5], tail[r[1]]) for r in rows if r[1] in tail and tail[r[1]] > 0]
                            # P0-H: Catch split-adjusted rebasing on ALL overlap counts (0, 1~2, and >=3 bars!)
                            if len(overlaps) == 0:
                                rebased = True
                            elif len(overlaps) <= 2:
                                if any(abs(new_c - old_c) / old_c > 0.03 for _, new_c, old_c in overlaps):
                                    rebased = True
                            else:
                                prior_shifted = sum(1 for _, new_c, old_c in overlaps[:-1] if abs(new_c - old_c) / old_c > 0.03)
                                all_shifted = sum(1 for _, new_c, old_c in overlaps if abs(new_c - old_c) / old_c > 0.03)
                                big_prior_shift = any(abs(new_c - old_c) / old_c > 0.15 for _, new_c, old_c in overlaps[:-1])
                                if prior_shifted >= 2 or all_shifted >= 2 or big_prior_shift:
                                    rebased = True
                        elif old_cnt >= 1 and old_max_d:
                            # Existing history without tail cache -> verify overlap via safe replace
                            rebased = True
                        if rebased:
                            rebase_targets.append((cd, rc, old_cnt, old_max_d))
                        elif old_max_d and row_max_d < old_max_d:
                            # Stale response older than existing DB -> do NOT count as fresh success
                            failed += 1
                        else:
                            buf.extend(rows)
                            succeeded += 1
                            succeeded_codes.add(cd)
                            latest_bar_by_code[cd] = row_max_d
            except Exception:
                failed += 1

            if len(buf) >= 30_000:
                total_rows += db.upsert_ohlcv_batch(buf, db_path)
                buf.clear()
            if progress_cb and done % 250 == 0:
                progress_cb(done, len(tasks))

    if buf:
        total_rows += db.upsert_ohlcv_batch(buf, db_path)
        buf.clear()

    # Re-fetch full 5Y history for split-rebased / long-gap tickers (P0-H: strict ceiling >=70% AND >=250 when old_cnt>=300)
    if rebase_targets:
        logger.info("미장 액면분할·장기공백 감지 %d종목 → 5년 전체 안전 교체", len(rebase_targets))
        for cd, rc, old_cnt, old_max_d in rebase_targets:
            full_rows = fetch_naver_us_ohlcv(cd, rc, days_back=1900)
            req_min = max(25, math.ceil(old_cnt * 0.70)) if old_cnt >= 25 else max(1, math.ceil(old_cnt * 0.70))
            if old_cnt >= 300:
                req_min = max(req_min, min(old_cnt, 250))
            if len(full_rows) < req_min:
                y_full = fetch_yahoo_us_ohlcv(cd, range_str="5y")
                if len(y_full) > len(full_rows):
                    full_rows = y_full
            try:
                total_rows += db.replace_ohlcv_for_code(
                    cd,
                    full_rows,
                    db_path=db_path,
                    min_rows=req_min,
                    min_max_date=old_max_d,
                )
                succeeded += 1
                succeeded_codes.add(cd)
                if full_rows:
                    latest_bar_by_code[cd] = max(str(r[1]) for r in full_rows)
            except Exception as exc:
                logger.warning("미장 리베이스 실패(%s, 기존 이력 보존): %s", cd, exc)
                failed += 1
                rebase_failed.append(cd)

    logger.info("미장 OHLCV 수집 완료: 성공 %d / 실패 %d / 저장 %d행", succeeded, failed, total_rows)
    return {
        "attempted": done,
        "succeeded": succeeded,
        "failed": failed,
        "rows": total_rows,
        "rebase_failed": rebase_failed,
        "succeeded_codes": sorted(succeeded_codes),
        "latest_bar_by_code": latest_bar_by_code,
    }


def _extract_naver_us_table(fi: dict[str, Any] | None, max_cols: int = 4) -> dict[str, Any] | None:
    if not isinstance(fi, dict):
        return None
    cols = [c for c in (fi.get("trTitleList") or []) if isinstance(c, dict) and c.get("key")]
    row_list = fi.get("rowList") or []
    if not cols or not row_list:
        return None
    by_title: dict[str, dict[str, Any]] = {}
    for row in row_list:
        if isinstance(row, dict):
            by_title[str(row.get("title") or "").strip()] = row.get("columns") or {}

    def _cell(title: str, key: str) -> float | None:
        cell = by_title.get(title, {}).get(key)
        raw = cell.get("value") if isinstance(cell, dict) else cell
        v = _parse_float(raw)
        if title in ("PER", "PBR") and v is not None and v <= 0:
            return None
        return v

    pop_cols = [c for c in cols if any(_cell(t, c["key"]) is not None for t in ("매출액", "EBIT", "당기순이익"))]
    if not pop_cols:
        return None
    picked = pop_cols[-max_cols:]
    out_cols = [
        {"key": str(c["key"]), "title": str(c.get("title") or c["key"]).strip()[:7], "est": c.get("isConsensus") == "Y"}
        for c in picked
    ]
    out_rows: dict[str, list[float | None]] = {}
    row_spec = [
        ("매출액", "매출액"),
        ("EBIT", "영업이익"),
        ("당기순이익", "당기순이익"),
        ("ROA", "ROA"),
        ("PER", "PER"),
        ("PBR", "PBR"),
        ("배당수익률", "배당수익률"),
    ]
    rev_vals = [_cell("매출액", c["key"]) for c in picked]
    ebit_vals = [_cell("EBIT", c["key"]) for c in picked]
    opm_vals = [
        round((eb / rv) * 100.0, 1) if (eb is not None and rv is not None and rv > 0) else None
        for eb, rv in zip(ebit_vals, rev_vals)
    ]

    for src_t, disp_t in row_spec:
        vals = [_cell(src_t, c["key"]) for c in picked]
        if any(v is not None for v in vals):
            out_rows[disp_t] = vals
        if disp_t == "당기순이익" and any(v is not None for v in opm_vals):
            out_rows["영업이익률"] = opm_vals

    return {"cols": out_cols, "rows": out_rows, "unit": "백만 달러($M)"}


def _fetch_sec_xbrl_ratios(cik: str) -> dict[str, Any]:
    """SEC EDGAR 공식 XBRL companyfacts에서 최신 연간 10-K ROE(%) 및 부채비율(%) 추출."""
    global _sec_last_call
    if not cik or len(cik) != 10 or not cik.isdigit():
        return {}
    # SEC policy: max 10 req/sec -> throttle cleanly to ~6 req/sec
    with _sec_rate_lock:
        now = time.monotonic()
        wait = 0.16 - (now - _sec_last_call)
        if wait > 0:
            time.sleep(wait)
        _sec_last_call = time.monotonic()

    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    try:
        r = _session().get(url, headers=SEC_HEADERS, timeout=10)
        if r.status_code != 200:
            return {}
        us_gaap = ((r.json().get("facts") or {}).get("us-gaap")) or {}
    except Exception:
        return {}

    def _annual_by_end(tags: tuple[str, ...], is_flow: bool = False) -> dict[str, tuple[float, str]]:
        """P0-03: 10-K/20-F/10-K/A + fp=FY 동시 충족 + (손익항목 300~400일 기간 검증) + 정정공시(filed) 최신 우선."""
        by_end: dict[str, tuple[float, str]] = {}
        for tag in tags:
            units = (us_gaap.get(tag) or {}).get("units") or {}
            entries = units.get("USD") or []
            for e in entries:
                form = str(e.get("form") or "").upper()
                fp = str(e.get("fp") or "").upper()
                if form not in ("10-K", "20-F", "10-K/A") or fp != "FY":
                    continue
                val = _parse_float(e.get("val"))
                end = str(e.get("end") or "")[:10]
                filed = str(e.get("filed") or "")[:10]
                if val is None or len(end) < 10:
                    continue
                if is_flow:
                    start = str(e.get("start") or "")[:10]
                    if len(start) < 10:
                        continue
                    try:
                        d_s = datetime.strptime(start, "%Y-%m-%d").date()
                        d_e = datetime.strptime(end, "%Y-%m-%d").date()
                        span = (d_e - d_s).days
                        if not (300 <= span <= 400):
                            continue
                    except ValueError:
                        continue
                prev = by_end.get(end)
                if prev is None or filed >= prev[1]:
                    by_end[end] = (val, filed)
            if by_end:
                break
        return by_end

    ni_map = _annual_by_end(("NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"), is_flow=True)
    eq_map = _annual_by_end((
        "StockholdersEquity",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
    ), is_flow=False)
    liab_map = _annual_by_end(("Liabilities",), is_flow=False)
    assets_map = _annual_by_end(("Assets",), is_flow=False)

    if not eq_map:
        return {}

    # Choose the latest equity fiscal-year end and ONLY combine metrics from the SAME fiscal year-end (±7d for 52/53w calendars)
    def _match_end(m: dict[str, tuple[float, str]], target_end: str) -> float | None:
        if target_end in m:
            return m[target_end][0]
        try:
            dt_t = datetime.strptime(target_end, "%Y-%m-%d").date()
            for k, (v, _) in sorted(m.items(), reverse=True):
                dt_k = datetime.strptime(k, "%Y-%m-%d").date()
                if abs((dt_t - dt_k).days) <= 7:
                    return v
        except ValueError:
            pass
        return None

    best_end = max(eq_map.keys())
    equity = eq_map[best_end][0]
    net_inc = _match_end(ni_map, best_end)
    liab = _match_end(liab_map, best_end)
    assets = _match_end(assets_map, best_end)
    if liab is None and assets is not None and equity is not None:
        liab = assets - equity

    out: dict[str, Any] = {}
    if equity is not None and equity != 0:
        if equity < 0:
            out["debt_ratio"] = -1.0
        else:
            if net_inc is not None:
                out["roe"] = round((net_inc / equity) * 100.0, 1)
            if liab is not None:
                out["debt_ratio"] = round((liab / equity) * 100.0, 1)
    out["sec_period"] = best_end[:7].replace("-", ".")
    return out


def fetch_us_financial_and_profile(
    code: str,
    reuters_code: str,
    cik: str = "",
    use_sec_xbrl: bool = True,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Naver 해외주식 재무(연간/분기)·컨센서스·기업개요 + SEC EDGAR XBRL(ROE·부채비율) 결합 수집."""
    sess = _session()
    rc = quote(reuters_code or code, safe=".")
    fin_a = None
    fin_q = None
    integ = None
    ov = None
    try:
        r = sess.get(f"https://api.stock.naver.com/stock/{rc}/finance/annual", timeout=8)
        if r.status_code == 200:
            fin_a = r.json()
    except Exception:
        pass
    try:
        r = sess.get(f"https://api.stock.naver.com/stock/{rc}/finance/quarter", timeout=8)
        if r.status_code == 200:
            fin_q = r.json()
    except Exception:
        pass
    try:
        r = sess.get(f"https://api.stock.naver.com/stock/{rc}/integration", timeout=8)
        if r.status_code == 200:
            integ = r.json()
    except Exception:
        pass
    try:
        r = sess.get(f"https://api.stock.naver.com/stock/{rc}/overview", timeout=8)
        if r.status_code == 200:
            ov = r.json()
    except Exception:
        pass

    # Extract Wall Street Analyst Consensus
    consensus_obj: dict[str, Any] = {}
    if isinstance(integ, dict) and isinstance(integ.get("consensusInfo"), dict):
        ci = integ["consensusInfo"]
        pt_mean = _parse_float(ci.get("priceTargetMean"))
        pt_hi = _parse_float(ci.get("priceTargetHigh"))
        pt_lo = _parse_float(ci.get("priceTargetLow"))
        rec_mean = _parse_float(ci.get("recommMean"))
        if pt_mean is not None or rec_mean is not None:
            consensus_obj = {
                "target_mean": round(pt_mean, 2) if pt_mean is not None else None,
                "target_high": round(pt_hi, 2) if pt_hi is not None else None,
                "target_low": round(pt_lo, 2) if pt_lo is not None else None,
                "rating": round(rec_mean, 2) if rec_mean is not None else None,
                "as_of": str(ci.get("createDate") or "")[:10],
            }

    # Build financial record from Naver annual/quarter + SEC EDGAR XBRL
    ann_tbl = _extract_naver_us_table(fin_a, max_cols=4)
    qtr_tbl = _extract_naver_us_table(fin_q, max_cols=4)
    stmt_obj: dict[str, Any] = {}
    if ann_tbl:
        stmt_obj["annual"] = ann_tbl
    if qtr_tbl:
        stmt_obj["quarter"] = qtr_tbl

    def _parse_col_date(col_obj: dict[str, Any]) -> date | None:
        # P0-B: Always inspect full 8-digit key (e.g. '20251231') BEFORE month-truncated title ('2025.12')!
        raw_k = str(col_obj.get("key") or "").strip()
        raw_t = str(col_obj.get("title") or "").strip()
        for cand in (raw_k, raw_t):
            digits = re.sub(r"[^0-9]", "", cand)
            if len(digits) >= 8:
                try:
                    return date(int(digits[:4]), int(digits[4:6]), int(digits[6:8]))
                except ValueError:
                    pass
        for cand in (raw_k, raw_t):
            digits = re.sub(r"[^0-9]", "", cand)
            if len(digits) >= 6:
                try:
                    return date(int(digits[:4]), int(digits[4:6]), 15)
                except ValueError:
                    pass
        return None

    def _periods_match_month(p_a: str, p_b: str) -> bool:
        """P0-A: Exact YYYY.MM match (or ±1 month for 52/53-week fiscal calendars crossing month-end, NEVER different fiscal year!)."""
        da = re.sub(r"[^0-9]", "", str(p_a or ""))
        db_s = re.sub(r"[^0-9]", "", str(p_b or ""))
        if len(da) < 6 or len(db_s) < 6:
            return False
        ya, ma = int(da[:4]), int(da[4:6])
        yb, mb = int(db_s[:4]), int(db_s[4:6])
        return abs((ya * 12 + ma) - (yb * 12 + mb)) <= 1

    fin_rec: dict[str, Any] | None = None
    if isinstance(fin_a, dict) and fin_a.get("trTitleList") and fin_a.get("rowList"):
        cols = [c for c in fin_a["trTitleList"] if isinstance(c, dict) and c.get("key")]
        by_t = {str(r.get("title") or "").strip(): (r.get("columns") or {}) for r in fin_a["rowList"] if isinstance(r, dict)}

        def _val_in_col(title: str, col_obj: dict[str, Any]) -> float | None:
            cmap = by_t.get(title) or {}
            cell = cmap.get(col_obj["key"])
            return _parse_float(cell.get("value") if isinstance(cell, dict) else cell)

        # P0-A: Pick ONE canonical latest actual (non-consensus) annual column that has EBIT/NI/Rev
        actual_cols = [c for c in cols if c.get("isConsensus") != "Y"]
        cand_cols = actual_cols if actual_cols else cols
        target_col = None
        for c in reversed(cand_cols):
            if any(_val_in_col(t, c) is not None for t in ("EBIT", "당기순이익", "매출액")):
                target_col = c
                break

        if target_col is not None:
            target_period = str(target_col.get("title") or target_col["key"]).strip()[:7]
            target_basis = "추정" if target_col.get("isConsensus") == "Y" else "확정"
            target_dt = _parse_col_date(target_col)

            # P0-B: Find prior annual column whose fiscal-end date is strictly 300..400 days earlier (rejects 2-day TTMI duplicates!)
            prev_col = None
            if target_dt is not None:
                for c in reversed(cand_cols):
                    if c["key"] == target_col["key"]:
                        continue
                    c_dt = _parse_col_date(c)
                    if c_dt is None:
                        continue
                    gap = (target_dt - c_dt).days
                    if 300 <= gap <= 400:
                        prev_col = c
                        break

            # Extract ALL Naver annual metrics strictly from target_col (zero cross-period mixing!)
            rev_cur = _val_in_col("매출액", target_col)
            eb_cur = _val_in_col("EBIT", target_col)
            ni_cur = _val_in_col("당기순이익", target_col)
            per_cur = _val_in_col("PER", target_col)
            pbr_cur = _val_in_col("PBR", target_col)
            roa_cur = _val_in_col("ROA", target_col)
            div_cur = _val_in_col("배당수익률", target_col)

            rev_prev = _val_in_col("매출액", prev_col) if prev_col is not None else None
            eb_prev = _val_in_col("EBIT", prev_col) if prev_col is not None else None

            rev_yoy = None
            if rev_cur is not None and rev_prev is not None and rev_prev > 0:
                rev_yoy = round(((rev_cur - rev_prev) / abs(rev_prev)) * 100.0, 1)

            # Pull official SEC EDGAR XBRL ROE & Debt Ratio
            sec_r = _fetch_sec_xbrl_ratios(cik) if (use_sec_xbrl and cik) else {}
            sec_roe = sec_r.get("roe")
            sec_debt = sec_r.get("debt_ratio")
            sec_period = str(sec_r.get("sec_period") or "").strip()

            # P0-A: Attach SEC ROE / Debt Ratio to ann_tbl ONLY in the exact matching month column (NEVER year-only!)
            if ann_tbl and sec_period and (sec_roe is not None or (sec_debt is not None and sec_debt >= 0)):
                n_cols = len(ann_tbl["cols"])
                match_idx = None
                for idx_c, col_obj in enumerate(ann_tbl["cols"]):
                    if col_obj.get("est"):
                        continue
                    ct = str(col_obj.get("title") or "").strip()
                    if _periods_match_month(ct, sec_period):
                        match_idx = idx_c
                if match_idx is not None:
                    if sec_roe is not None:
                        row_r = [None] * n_cols
                        row_r[match_idx] = sec_roe
                        ann_tbl["rows"]["ROE"] = row_r
                    if sec_debt is not None and sec_debt >= 0:
                        row_d = [None] * n_cols
                        row_d[match_idx] = sec_debt
                        ann_tbl["rows"]["부채비율"] = row_d

            # P0-A: Use SEC ROE / Debt Ratio for current scoring ONLY when sec_period matches target_period (±1 month)!
            sec_matches_target = bool(sec_period and _periods_match_month(target_period, sec_period))
            roe_val = sec_roe if sec_matches_target else None
            debt_val = sec_debt if sec_matches_target else None

            fin_rec = {
                "per": per_cur if (per_cur is not None and per_cur > 0) else None,
                "pbr": pbr_cur if (pbr_cur is not None and pbr_cur > 0) else None,
                "roe": roe_val,
                "roa": roa_cur,
                "debt_ratio": debt_val,
                "revenue_yoy": rev_yoy,
                "op_income": round(eb_cur, 1) if eb_cur is not None else None,
                "op_income_prev": round(eb_prev, 1) if eb_prev is not None else None,
                "net_income": round(ni_cur, 1) if ni_cur is not None else None,
                "div_yield": div_cur,
                "fin_period": target_period,
                "fin_basis": target_basis,
                "statement_json": json.dumps(stmt_obj, ensure_ascii=False) if stmt_obj else "",
                "consensus_json": json.dumps(consensus_obj, ensure_ascii=False) if consensus_obj else "",
                "source": "naver_sec" if sec_matches_target else "naver",
            }

    # Build company profile (Korean overview + live valuation + consensus + CIK)
    prof_rec: dict[str, Any] | None = None
    ov_lines: list[str] = []
    raw_ind = ""
    if isinstance(ov, dict):
        ind_val = ov.get("industry")
        if isinstance(ind_val, dict):
            raw_ind = str(
                ind_val.get("industryGroupKor")
                or ind_val.get("name")
                or ind_val.get("industryGroupEng")
                or ""
            ).strip()
        elif isinstance(ind_val, str):
            raw_ind = ind_val.strip()
        raw_sum = str(ov.get("summary") or "").strip()
        if raw_sum:
            cleaned = re.sub(r"<br\s*/?>", "\n", raw_sum, flags=re.I)
            cleaned = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
            for para in cleaned.splitlines():
                p_s = re.sub(r"\s+", " ", para).strip()
                if len(p_s) >= 12:
                    ov_lines.append(p_s[:280])
                if len(ov_lines) >= 3:
                    break
        if not ov_lines and isinstance(ov.get("summaries"), list):
            ov_lines = [str(x).strip()[:280] for x in ov["summaries"] if str(x).strip()][:3]

    if ov_lines or consensus_obj or raw_ind or cik:
        prof_rec = {
            "raw_industry": raw_ind,
            "products": raw_ind,
            "overview_json": json.dumps(ov_lines, ensure_ascii=False),
            "consensus_json": json.dumps(consensus_obj, ensure_ascii=False),
            "cik": cik,
        }

    return fin_rec, prof_rec


def collect_financials_and_profiles_smart(
    targets: list[dict[str, Any]],
    max_age_days: int = 14,
    workers: int = 8,
    sec_limit: int = 450,
    db_path: Path = DB_PATH,
) -> dict[str, int]:
    """우선순위 종목(TOP 후보 + 시총 상위)의 재무·컨센서스·기업개요 캐시 기반 수집."""
    fresh_fin = db.get_fresh_financial_codes(max_age_days=max_age_days, db_path=db_path)
    fresh_prof = db.get_fresh_profile_codes(max_age_days=30, db_path=db_path)
    todo = [t for t in targets if (t["code"] not in fresh_fin or t["code"] not in fresh_prof)]
    skipped = len(targets) - len(todo)
    if not todo:
        return {"attempted": 0, "succeeded": 0, "failed": 0, "skipped": skipped}

    logger.info("미장 재무·컨센서스·기업개요 수집 대상: %d개 (캐시 스킵 %d개)", len(todo), skipped)
    succeeded = 0
    failed = 0

    def _work(idx_item: tuple[int, dict[str, Any]]):
        idx, t = idx_item
        cd = str(t["code"])
        rc = str(t.get("reuters_code") or cd)
        cik = str(t.get("cik") or "")
        use_sec = bool(cik and idx < sec_limit)
        fin, prof = fetch_us_financial_and_profile(cd, rc, cik=cik, use_sec_xbrl=use_sec)
        return cd, fin, prof

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_work, (i, t)) for i, t in enumerate(todo)]
        for fut in as_completed(futs):
            try:
                cd, fin, prof = fut.result()
                if fin:
                    db.upsert_financial(cd, fin, db_path=db_path)
                if prof:
                    db.upsert_company_profile(cd, prof, db_path=db_path)
                if fin or prof:
                    succeeded += 1
                else:
                    failed += 1
            except Exception:
                failed += 1

    return {"attempted": len(todo), "succeeded": succeeded, "failed": failed, "skipped": skipped}


def _fetch_yahoo_macro_item(
    idx_id: str,
    ysym: str,
    name: str,
    unit: str,
    include_chart: bool = False,
) -> dict[str, Any] | None:
    rng = "3mo" if include_chart else "10d"
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ysym, safe='^-=.')}?range={rng}&interval=1d"
    try:
        r = _session().get(url, timeout=10)
        if r.status_code != 200:
            return None
        res_list = ((r.json().get("chart") or {}).get("result")) or []
        if not res_list:
            return None
        res = res_list[0]
        meta = res.get("meta") or {}
        ts_list = res.get("timestamp") or []
        q0 = ((res.get("indicators") or {}).get("quote") or [{}])[0]
        opens = q0.get("open") or []
        highs = q0.get("high") or []
        lows = q0.get("low") or []
        closes = q0.get("close") or []
        gmtoff = int(meta.get("gmtoffset") or -18000)
        tz_ex = timezone(timedelta(seconds=gmtoff))

        bars_by_date: dict[str, dict[str, Any]] = {}
        raw_c_by_date: dict[str, float] = {}
        for i, ts in enumerate(ts_list):
            if i >= len(closes) or closes[i] is None:
                continue
            cl = float(closes[i])
            if not math.isfinite(cl) or cl <= 0:
                continue
            op = float(opens[i]) if (i < len(opens) and opens[i] is not None and math.isfinite(opens[i])) else cl
            hi = float(highs[i]) if (i < len(highs) and highs[i] is not None and math.isfinite(highs[i])) else max(op, cl)
            lo = float(lows[i]) if (i < len(lows) and lows[i] is not None and math.isfinite(lows[i])) else min(op, cl)
            td = datetime.fromtimestamp(int(ts), tz=tz_ex).strftime("%Y-%m-%d")
            bars_by_date[td] = {"d": td, "o": round(op, 2), "h": round(hi, 2), "l": round(lo, 2), "c": round(cl, 2)}
            raw_c_by_date[td] = cl

        sorted_dates = sorted(bars_by_date.keys())
        bars = [bars_by_date[k] for k in sorted_dates]
        # P1-G: Use unrounded raw closes for exact 1:1 parity with functions/api/us/live-macro.js (round ONLY final outputs)!
        raw_closes = [raw_c_by_date[k] for k in sorted_dates]

        last_raw_val = _parse_float(closes[-1]) if closes else None
        last_raw_is_null = bool(closes) and (last_raw_val is None or last_raw_val <= 0)
        prev_raw_val = _parse_float(closes[-2]) if len(closes) >= 2 else None
        prev_slot_is_null = (not last_raw_is_null) and len(closes) >= 2 and (prev_raw_val is None or prev_raw_val <= 0)
        live_reg_price = _parse_float(meta.get("regularMarketPrice"))
        reg_price = (
            live_reg_price
            if (live_reg_price is not None and live_reg_price > 0)
            else (raw_closes[-1] if raw_closes else None)
        )
        meta_prev = _parse_float(meta.get("previousClose")) or _parse_float(meta.get("chartPreviousClose"))
        prev_close: float | None = None
        if prev_slot_is_null:
            # Yahoo multi-day charts occasionally leave yesterday's bar as null ([..., t-2, null, t]);
            # range=1d&interval=1d always carries the authoritative 1-day prior close in chartPreviousClose.
            try:
                url_1d = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ysym, safe='^-=.')}?range=1d&interval=1d"
                r1d = _session().get(url_1d, timeout=6)
                if r1d.status_code == 200:
                    res1d = ((r1d.json().get("chart") or {}).get("result") or [None])[0] or {}
                    m1d = res1d.get("meta") or {}
                    p1d = _parse_float(m1d.get("previousClose")) or _parse_float(m1d.get("chartPreviousClose"))
                    if p1d is not None and p1d > 0:
                        prev_close = p1d
            except Exception:
                pass
        if prev_close is not None:
            pass
        elif last_raw_is_null and live_reg_price is not None and live_reg_price > 0 and len(raw_closes) >= 1:
            prev_close = raw_closes[-1]
        elif len(raw_closes) >= 2 and raw_closes[-2] > 0:
            prev_close = raw_closes[-2]
        elif meta_prev is not None and meta_prev > 0:
            prev_close = meta_prev

        # P1-G: Exact ECMA-262 §21.3.2.28 Math.round(x) using exact rational Fraction(x) + 1/2
        # (handles 0.49999999999999994 -> 0 identically to V8/Edge live-macro.js across all IEEE-754 floats!)
        from fractions import Fraction

        def _ecma_round(x: float) -> float:
            return float(math.floor(Fraction(x) + Fraction(1, 2)))

        def _js_round2(v: float) -> float:
            return _ecma_round(v * 100.0) / 100.0

        chg = _js_round2(reg_price - prev_close) if (reg_price is not None and prev_close) else None
        chg_pct = (
            _ecma_round(((reg_price - prev_close) / prev_close) * 10000.0) / 100.0
            if (reg_price is not None and prev_close and prev_close > 0)
            else None
        )

        mkt_time = meta.get("regularMarketTime")
        obs_str = ""
        trade_date = bars[-1]["d"] if bars else ""
        if mkt_time:
            dt_kst = datetime.fromtimestamp(int(mkt_time), tz=timezone.utc).astimezone(KST)
            obs_str = dt_kst.strftime("%m-%d %H:%M KST")

        # P1-H: Exact 1:1 marketState mapping with Edge API (unknown/empty -> "", CLOSED -> "마감")
        mstate = str(meta.get("marketState") or "").strip().upper()
        if mstate == "REGULAR":
            session = "정규장"
        elif mstate in ("PRE", "PREPRE"):
            session = "프리장"
        elif mstate in ("POST", "POSTPOST"):
            session = "애프터"
        elif mstate == "CLOSED":
            session = "마감"
        else:
            session = ""

        item: dict[str, Any] = {
            "id": idx_id,
            "name": name,
            "unit": unit,
            "close": _js_round2(reg_price) if reg_price is not None else None,
            "change": chg,
            "change_pct": chg_pct,
            "trade_date": trade_date,
            "observed_at": obs_str,
            "session": session,
            "source": "Yahoo Finance",
            "sparkline": [b["c"] for b in bars[-30:]],
        }
        if include_chart:
            item["chart"] = bars[-60:]
        return item
    except Exception as exc:
        logger.debug("Yahoo macro %s(%s) 실패: %s", idx_id, ysym, exc)
        return None


def fetch_cnn_fear_greed() -> dict[str, Any]:
    """CNN Fear & Greed Index 공식 JSON 수집."""
    rating_ko_map = {
        "extreme fear": "극도 공포",
        "fear": "공포",
        "neutral": "중립",
        "greed": "탐욕",
        "extreme greed": "극도 탐욕",
    }
    try:
        r = _session().get(
            "https://production.dataviz.cnn.io/index/fearandgreed/graphdata",
            headers=CNN_HEADERS,
            timeout=10,
        )
        r.raise_for_status()
        fg = (r.json() or {}).get("fear_and_greed") or {}
        score = _parse_float(fg.get("score"))
        if score is None:
            return {}
        rating_en = str(fg.get("rating") or "").strip().lower()
        p_close = _parse_float(fg.get("previous_close"))
        p_1w = _parse_float(fg.get("previous_1_week"))
        p_1m = _parse_float(fg.get("previous_1_month"))
        return {
            "score": round(score, 1),
            "rating": rating_en,
            "rating_ko": rating_ko_map.get(rating_en, rating_en or "중립"),
            "previous_close": round(p_close, 1) if p_close is not None else None,
            "previous_1_week": round(p_1w, 1) if p_1w is not None else None,
            "previous_1_month": round(p_1m, 1) if p_1m is not None else None,
            "timestamp": str(fg.get("timestamp") or "")[:19],
            "source": "CNN Fear & Greed",
        }
    except Exception as exc:
        logger.debug("CNN Fear & Greed 수집 실패: %s", exc)
        return {}


def compute_us_breadth_from_db(db_path: Path = DB_PATH) -> dict[str, dict[str, Any]]:
    """us_market.db 최신 활성 유니버스(last_seen_date 기준) NASDAQ·NYSE 전종목 등락 종목 수 산출."""
    out: dict[str, dict[str, Any]] = {}
    if not db_path.exists():
        return out
    try:
        with db.get_conn(db_path) as conn:
            max_seen_row = conn.execute("SELECT MAX(last_seen_date) FROM symbols").fetchone()
            max_seen = str(max_seen_row[0] or "") if max_seen_row else ""
            # P1-E: Determine dominant latest trade date within the ACTIVE universe (last_seen_date = max_seen)
            # Strict >= 25.0% floor with NO <25% fallback so fragmented stale quotes honestly report empty breadth!
            max_upd = ""
            has_dated_rows = False
            if max_seen:
                date_rows = conn.execute(
                    """
                    SELECT substr(updated_at, 1, 10) AS d, COUNT(*) AS cnt
                    FROM symbols
                    WHERE is_etf = 0 AND close > 0 AND change_pct IS NOT NULL
                      AND market IN ('NYSE', 'NASDAQ') AND last_seen_date = ?
                      AND length(updated_at) >= 10
                    GROUP BY d
                    ORDER BY d DESC
                    """,
                    (max_seen,),
                ).fetchall()
                if date_rows:
                    has_dated_rows = True
                    total_dated = sum(int(r["cnt"]) for r in date_rows)
                    # P1-E: Strict >= 25.0% threshold — if NO date meets >=25%, return empty breadth (never pick <25%!)
                    min_dominant = max(1, math.ceil(total_dated * 0.25))
                    dom = next((str(r["d"]) for r in date_rows if int(r["cnt"]) >= min_dominant), None)
                    max_upd = dom or ""
            if max_seen and has_dated_rows and not max_upd:
                return out
            if max_seen and len(max_upd) == 10:
                rows = conn.execute(
                    """
                    SELECT market,
                           SUM(CASE WHEN change_pct > 0.0001 THEN 1 ELSE 0 END) AS rise,
                           SUM(CASE WHEN ABS(change_pct) <= 0.0001 THEN 1 ELSE 0 END) AS steady,
                           SUM(CASE WHEN change_pct < -0.0001 THEN 1 ELSE 0 END) AS fall,
                           COUNT(*) AS total
                    FROM symbols
                    WHERE is_etf = 0 AND close > 0 AND change_pct IS NOT NULL
                      AND market IN ('NYSE', 'NASDAQ') AND last_seen_date = ?
                      AND substr(updated_at, 1, 10) = ?
                    GROUP BY market
                    """,
                    (max_seen, max_upd),
                ).fetchall()
            elif max_seen:
                rows = conn.execute(
                    """
                    SELECT market,
                           SUM(CASE WHEN change_pct > 0.0001 THEN 1 ELSE 0 END) AS rise,
                           SUM(CASE WHEN ABS(change_pct) <= 0.0001 THEN 1 ELSE 0 END) AS steady,
                           SUM(CASE WHEN change_pct < -0.0001 THEN 1 ELSE 0 END) AS fall,
                           COUNT(*) AS total
                    FROM symbols
                    WHERE is_etf = 0 AND close > 0 AND change_pct IS NOT NULL
                      AND market IN ('NYSE', 'NASDAQ') AND last_seen_date = ?
                    GROUP BY market
                    """,
                    (max_seen,),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT market,
                           SUM(CASE WHEN change_pct > 0.0001 THEN 1 ELSE 0 END) AS rise,
                           SUM(CASE WHEN ABS(change_pct) <= 0.0001 THEN 1 ELSE 0 END) AS steady,
                           SUM(CASE WHEN change_pct < -0.0001 THEN 1 ELSE 0 END) AS fall,
                           COUNT(*) AS total
                    FROM symbols
                    WHERE is_etf = 0 AND close > 0 AND change_pct IS NOT NULL
                      AND market IN ('NYSE', 'NASDAQ')
                    GROUP BY market
                    """
                ).fetchall()
        for r in rows:
            mkt = str(r["market"])
            # Map NYSE -> SPX hero card, NASDAQ -> IXIC hero card
            key = "SPX" if mkt == "NYSE" else "IXIC"
            out[key] = {
                "exchange": mkt,
                "rise": int(r["rise"] or 0),
                "upper": 0,
                "steady": int(r["steady"] or 0),
                "fall": int(r["fall"] or 0),
                "lower": 0,
                "total": int(r["total"] or 0),
                "source": f"Naver 해외주식 ({mkt} 상위 {int(r['total'] or 0):,}종목)",
            }
    except Exception:
        pass
    return out


def fetch_us_macro_and_sentiment(db_path: Path = DB_PATH) -> dict[str, Any]:
    """미국 10대 핵심 거시 지표(60일 캔들 포함) + CNN 공포·탐욕 지수 + NYSE/NASDAQ 등락폭 동시 수집."""
    specs = [
        ("SPX", "^GSPC", "S&P 500", "pt", True),
        ("IXIC", "^IXIC", "나스닥", "pt", True),
        ("DJI", "^DJI", "다우존스", "pt", False),
        ("SOX", "^SOX", "반도체 SOX", "pt", False),
        ("RUT", "^RUT", "러셀 2000", "pt", False),
        ("VIX", "^VIX", "VIX 공포", "pt", False),
        ("US10Y", "^TNX", "미 10년 국채", "%", False),
        ("DXY", "DX-Y.NYB", "달러 인덱스", "pt", False),
        ("WTI", "CL=F", "WTI 유가", "$", False),
        ("USDKRW", "KRW=X", "원/달러", "원", False),
    ]
    results: dict[str, dict[str, Any]] = {}
    fg_data: dict[str, Any] = {}
    with ThreadPoolExecutor(max_workers=11) as ex:
        futs = {ex.submit(_fetch_yahoo_macro_item, *sp): sp[0] for sp in specs}
        fg_fut = ex.submit(fetch_cnn_fear_greed)
        for fut in as_completed(futs):
            iid = futs[fut]
            try:
                item = fut.result()
                if item:
                    results[iid] = item
            except Exception:
                continue
        try:
            fg_data = fg_fut.result() or {}
        except Exception:
            fg_data = {}

    ordered_indices = [results[sp[0]] for sp in specs if sp[0] in results]
    breadth = compute_us_breadth_from_db(db_path=db_path)
    return {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "indices": ordered_indices,
        "breadth": breadth,
        "fear_greed": fg_data,
    }


def fetch_us_intraday_chart(code: str, interval: str = "5m") -> dict[str, Any]:
    """Yahoo Finance v8 실시간/프리·애프터 포함 미국 분봉·일봉·주봉 차트."""
    cfg_map = {
        "1m": ("1d", "1m", True, "1분봉 (프리·애프터 포함)"),
        "5m": ("5d", "5m", True, "5분봉 (프리·애프터 포함)"),
        "15m": ("5d", "15m", True, "15분봉 (프리·애프터 포함)"),
        "60m": ("1mo", "60m", True, "60분봉 (프리·애프터 포함)"),
        "1d": ("6mo", "1d", False, "일봉 (최근 6개월)"),
        "1wk": ("2y", "1wk", False, "주봉 (최근 2년)"),
    }
    rng, iv, prepost, label = cfg_map.get(interval, cfg_map["5m"])
    ysym = _yahoo_ticker(code)
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(ysym, safe='^-=.')}"
        f"?range={rng}&interval={iv}&includePrePost={'true' if prepost else 'false'}"
    )
    bars: list[dict[str, Any]] = []
    try:
        r = _session().get(url, timeout=10)
        if r.status_code == 200:
            res_list = ((r.json().get("chart") or {}).get("result")) or []
            if res_list:
                res = res_list[0]
                meta = res.get("meta") or {}
                ts_list = res.get("timestamp") or []
                q0 = ((res.get("indicators") or {}).get("quote") or [{}])[0]
                opens = q0.get("open") or []
                highs = q0.get("high") or []
                lows = q0.get("low") or []
                closes = q0.get("close") or []
                vols = q0.get("volume") or []
                # P1-F: Use IANA DST-aware ZoneInfo (America/New_York) so DST transitions never shift intraday timestamps by 1h!
                tz_name = str(meta.get("exchangeTimezoneName") or "America/New_York").strip()
                try:
                    tz_ex = ZoneInfo(tz_name)
                except Exception:
                    tz_ex = ET
                is_intra = iv in ("1m", "5m", "15m", "60m")
                for i, ts in enumerate(ts_list):
                    if i >= len(closes) or closes[i] is None:
                        continue
                    cl = float(closes[i])
                    if not math.isfinite(cl) or cl <= 0:
                        continue
                    op = float(opens[i]) if (i < len(opens) and opens[i] is not None and math.isfinite(opens[i]) and opens[i] > 0) else cl
                    hi = float(highs[i]) if (i < len(highs) and highs[i] is not None and math.isfinite(highs[i]) and highs[i] > 0) else max(op, cl)
                    lo = float(lows[i]) if (i < len(lows) and lows[i] is not None and math.isfinite(lows[i]) and lows[i] > 0) else min(op, cl)
                    lo = min(lo, op, cl)
                    hi = max(hi, op, cl)
                    v = int(vols[i]) if (i < len(vols) and vols[i] is not None and vols[i] >= 0) else 0
                    dt_loc = datetime.fromtimestamp(int(ts), tz=tz_ex)
                    d_lbl = dt_loc.strftime("%m-%d %H:%M") if is_intra else dt_loc.strftime("%Y-%m-%d")
                    bars.append({
                        "d": d_lbl,
                        "o": round(op, 4),
                        "h": round(hi, 4),
                        "l": round(lo, 4),
                        "c": round(cl, 4),
                        "v": v,
                    })
    except Exception as exc:
        logger.debug("US 분봉 조회 실패(%s %s): %s", code, interval, exc)
    return {
        "code": code,
        "interval": interval,
        "label": label,
        "currency": "USD",
        "bars": bars[-120:],
        "source": "Yahoo Finance",
    }


def fetch_us_stock_news(code: str, reuters_code: str = "", max_items: int = 8) -> list[dict[str, Any]]:
    """종목별 실시간 뉴스: Naver 해외주식 한글 번역 뉴스 + Yahoo Finance 영문 뉴스 결합."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    sess = _session()
    rc = reuters_code or code
    # 1. Naver World Stock Korean news (Reuters/MarketWatch 번역 등)
    try:
        r = sess.get(
            f"https://api.stock.naver.com/news/worldStock/{quote(rc, safe='.')}?page=1&pageSize=6",
            timeout=8,
        )
        if r.status_code == 200:
            arr = r.json()
            if isinstance(arr, list):
                for it in arr:
                    if not isinstance(it, dict):
                        continue
                    tit = html.unescape(str(it.get("tit") or "")).strip()
                    oid = str(it.get("oid") or "").strip()
                    aid = str(it.get("aid") or "").strip()
                    if not tit or tit in seen:
                        continue
                    seen.add(tit)
                    dt_raw = str(it.get("dt") or "")
                    dt_fmt = (
                        f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]} {dt_raw[8:10]}:{dt_raw[10:12]}"
                        if len(dt_raw) >= 12 and dt_raw[:12].isdigit()
                        else dt_raw
                    )
                    link = f"https://m.stock.naver.com/worldstock/stock/{quote(rc, safe='.')}/news"
                    if oid and aid and oid.isdigit() and aid.isdigit():
                        link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}"
                    out.append({
                        "title": tit,
                        "press": str(it.get("ohnm") or "해외속보").strip(),
                        "published": dt_fmt,
                        "link": link,
                    })
    except Exception:
        pass

    # 2. Yahoo Finance English stock news
    try:
        ysym = _yahoo_ticker(code)
        r = sess.get(
            f"https://query1.finance.yahoo.com/v1/finance/search?q={quote(ysym)}&quotesCount=0&newsCount=6",
            timeout=8,
        )
        if r.status_code == 200:
            for it in (r.json().get("news") or []):
                if not isinstance(it, dict):
                    continue
                tit = str(it.get("title") or "").strip()
                lnk = str(it.get("link") or "").strip()
                if not tit or not lnk or tit in seen:
                    continue
                seen.add(tit)
                ts = it.get("providerPublishTime")
                pub = (
                    datetime.fromtimestamp(int(ts), tz=timezone.utc).astimezone(KST).strftime("%Y-%m-%d %H:%M")
                    if ts
                    else ""
                )
                out.append({
                    "title": tit,
                    "press": str(it.get("publisher") or "Yahoo Finance").strip(),
                    "published": pub,
                    "link": lnk,
                })
    except Exception:
        pass

    return out[:max_items]
