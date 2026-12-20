"""collector.py — KRX 전종목(4,000+) 시세 · 5년치 일봉 · 재무 · 거시지표 무료 수집기.

API 키 없이 네이버 금융 JSON/XML API 및 KRX KIND 공식 상장목록을 사용해
KOSPI + KOSDAQ + KONEX + 국내 ETF 3,800~4,300개 종목을 로컬 SQLite에 증분 적재합니다.
"""
from __future__ import annotations

import html
import json
import logging
import math
import re
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from io import StringIO
from typing import Any

KST = timezone(timedelta(hours=9))


def _fmt_kst_observed(raw_iso: str | None) -> tuple[str, str]:
    """ISO 8601 타임스탬프를 KST 기준 (trade_date 'YYYY-MM-DD', observed_at 'MM-DD HH:MM KST')로 변환."""
    if not raw_iso:
        return "", ""
    try:
        dt = datetime.fromisoformat(str(raw_iso).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=KST)
        dt_kst = dt.astimezone(KST)
        return dt.strftime("%Y-%m-%d"), dt_kst.strftime("%m-%d %H:%M KST")
    except Exception:
        s = str(raw_iso)
        return s[:10], s[:16]


def parse_market_cap_krw(item: dict[str, Any]) -> int:
    """네이버 금융 시장 API 응답에서 시가총액(원)을 필드 단위 계약에 따라 정확히 파싱.

    - marketValueRaw: 항상 원(KRW) 단위 정수 문자열 (소형주라도 절대 1억을 다시 곱하지 않음)
    - marketValue: 항상 억원 단위 문자열 (× 100,000,000)
    """
    raw_val = item.get("marketValueRaw")
    if raw_val is not None and str(raw_val).strip() not in ("", "-", "null", "None"):
        parsed = _parse_int(raw_val, default=0)
        return max(0, min(parsed, 9_000_000_000_000_000_000))
    eok_val = item.get("marketValue")
    if eok_val is not None and str(eok_val).strip() not in ("", "-", "null", "None"):
        parsed = _parse_int(eok_val, default=0) * 100_000_000
        return max(0, min(parsed, 9_000_000_000_000_000_000))
    return 0


def parse_trading_value_krw(item: dict[str, Any]) -> int:
    """네이버 금융 거래대금(원)을 필드 단위 계약에 따라 파싱."""
    raw_val = item.get("accumulatedTradingValueRaw")
    if raw_val is not None and str(raw_val).strip() not in ("", "-", "null", "None"):
        parsed = _parse_int(raw_val, default=0)
        return max(0, min(parsed, 9_000_000_000_000_000_000))
    mil_val = item.get("accumulatedTradingValue")
    if mil_val is not None and str(mil_val).strip() not in ("", "-", "null", "None"):
        parsed = _parse_int(mil_val, default=0) * 1_000_000
        return max(0, min(parsed, 9_000_000_000_000_000_000))
    return 0

import pandas as pd
import requests

from .config import DB_PATH, HTTP_HEADERS, MACRO_TARGETS, OPENDART_API_KEY
from . import db

logger = logging.getLogger(__name__)
_thread_local = threading.local()


def _session() -> requests.Session:
    s = getattr(_thread_local, "session", None)
    if s is None:
        s = requests.Session()
        s.headers.update(HTTP_HEADERS)
        adapter = requests.adapters.HTTPAdapter(pool_connections=32, pool_maxsize=32)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        _thread_local.session = s
    return s


def _parse_num(val: Any) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        if math.isnan(val) or math.isinf(val):
            return None
        return float(val)
    s = str(val).strip().replace(",", "").replace("%", "").replace("배", "").replace("원", "")
    if not s or s in ("-", "N/A", "nan", "None", "null"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _parse_int(val: Any, default: int = 0) -> int:
    n = _parse_num(val)
    return int(round(n)) if n is not None else default


def simplify_sector(raw_industry: str, name: str = "", is_etf: bool = False) -> str:
    """KRX 표준산업분류(KSIC) 업종명을 투자자가 한눈에 이해하는 대분류 섹터로 정리."""
    if is_etf:
        nm = name.upper()
        if any(k in nm for k in ("반도체", "AI", "테크", "IT")):
            return "ETF·반도체/AI"
        if any(k in nm for k in ("2차전지", "배터리", "친환경")):
            return "ETF·2차전지"
        if any(k in nm for k in ("미국", "나스닥", "S&P", "글로벌", "일본", "중국", "인도")):
            return "ETF·해외지수"
        if any(k in nm for k in ("채권", "국고채", "CD", "KOFR", "머니마켓", "금리")):
            return "ETF·채권/금리"
        if any(k in nm for k in ("배당", "고배당", "리츠", "밸류업")):
            return "ETF·배당/리츠"
        if any(k in nm for k in ("조선", "방산", "전력", "원자력", "바이오", "헬스케어")):
            return "ETF·국내테마"
        return "ETF·지수/기타"

    s = (raw_industry or "").strip()
    if not s:
        return "기타"
    rules = [
        ("반도체·전자부품", ("반도체", "전자부품", "다이오드", "인쇄회로", "디스플레이", "전자관")),
        ("소프트웨어·AI", ("소프트웨어", "컴퓨터 프로그래밍", "자료처리", "호스팅", "정보서비스", "포털")),
        ("바이오·헬스케어", ("의약품", "의료용", "생물학", "치과", "제약", "바이오", "건강기능")),
        ("2차전지·화학", ("일차전지", "축전지", "화학", "합성고무", "플라스틱", "도료", "화장품", "비누")),
        ("화장품·뷰티", ("화장품",)),  # checked carefully below
        ("자동차·모빌리티", ("자동차", "차체", "트레일러", "모터사이클", "자전거")),
        ("조선·방산·항공", ("선박", "보트", "항공기", "우주선", "무기", "총포", "엔진", "터빈")),
        ("기계·전력장비", ("기계", "전동기", "발전기", "변압기", "배전", "전선", "케이블", "로봇", "특수 목적용")),
        ("금융·증권·지주", ("금융", "은행", "증권", "보험", "신탁", "지주", "투자", "여신")),
        ("철강·금속·소재", ("철강", "제철", "금속", "알루미늄", "동 ", "주조", "시멘트", "유리", "요업")),
        ("건설·인프라", ("건설", "토목", "건축", "엔지니어링", "부동산")),
        ("음식료·소비재", ("식품", "음료", "제과", "도축", "사료", "의복", "섬유", "신발", "가구", "가전")),
        ("유통·무역", ("도매", "소매", "백화점", "전자상거래", "종합 상사", "무역")),
        ("통신·미디어·엔터", ("통신", "방송", "영화", "비디오", "오디오", "게임", "광고", "출판", "오락", "창작")),
        ("운송·물류·여행", ("운송", "해운", "항공 여객", "창고", "택배", "여행", "숙박", "호텔")),
        ("에너지·유틸리티", ("전기업", "가스", "석유", "정제", "에너지", "증기", "폐기물")),
    ]
    # Prioritize 화장품 specifically before 2차전지·화학
    if "화장품" in s or "향수" in s:
        return "화장품·뷰티"
    for label, keywords in rules:
        if label == "화장품·뷰티":
            continue
        if any(k in s for k in keywords):
            return label
    return "기타 제조·서비스"


def normalize_homepage_url(raw: str) -> str:
    """KRX KIND 홈페이지 문자열을 안전하게 정규화·검증한다 (중복 스킴·공백·잘못된 호스트 차단)."""
    from urllib.parse import urlparse

    s = str(raw or "").strip()
    if not s or s.lower() in ("nan", "none", "-", "http://", "https://"):
        return ""
    if any(ch.isspace() for ch in s):
        return ""
    # Collapse broken duplicated schemes such as "http://https://www.doosanenerbility.com/kr"
    s = re.sub(r"^(?:https?://)+", lambda m: "https://" if "https://" in m.group(0).lower() else "http://", s, flags=re.I)
    if not re.match(r"^https?://", s, re.I):
        s = "https://" + s
    try:
        parsed = urlparse(s)
    except Exception:
        return ""
    host = (parsed.hostname or "").strip().lower()
    if parsed.scheme not in ("http", "https") or not host or "." not in host:
        return ""
    if host in ("http", "https") or not re.match(r"^[a-z0-9.-]+$", host):
        return ""
    if host.startswith(".") or host.endswith(".") or ".." in host:
        return ""
    return s


def fetch_kind_sectors() -> dict[str, dict[str, str]]:
    """KRX KIND 공식 상장법인 목록에서 종목코드별 업종·주요제품·시장구분 수집 (1회 요청)."""
    url = "https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13"
    try:
        r = _session().get(url, timeout=20)
        r.raise_for_status()
        r.encoding = "euc-kr"
        dfs = pd.read_html(StringIO(r.text), converters={"종목코드": str})
        if not dfs:
            return {}
        df = dfs[0]
        mapping: dict[str, dict[str, str]] = {}
        for _, row in df.iterrows():
            raw_code = str(row.get("종목코드", "")).strip()
            if not raw_code or raw_code == "nan":
                continue
            code = raw_code.zfill(6)
            def _clean_cell(val: Any) -> str:
                s = str(val or "").strip()
                return "" if s.lower() == "nan" else s

            industry = _clean_cell(row.get("업종"))
            products = _clean_cell(row.get("주요제품"))
            mkt = _clean_cell(row.get("시장구분"))
            name = _clean_cell(row.get("회사명"))
            listing_date = _clean_cell(row.get("상장일"))[:10]
            ceo = _clean_cell(row.get("대표자명"))
            hp = normalize_homepage_url(_clean_cell(row.get("홈페이지")))
            region = _clean_cell(row.get("지역"))
            mapping[code] = {
                "code": code,
                "name": name,
                "raw_industry": industry,
                "sector": simplify_sector(industry, name=name, is_etf=False),
                "products": products,
                "listing_date": listing_date,
                "ceo": ceo,
                "homepage": hp,
                "region": region,
                "kind_market": mkt,
            }
        logger.info("KRX KIND 상장법인 %d개 업종·프로필 정보 수집 완료", len(mapping))
        return mapping
    except Exception as exc:
        logger.warning("KRX KIND 업종 목록 수집 실패 (무시하고 진행): %s", exc)
        return {}


def collect_kind_profiles(db_path=DB_PATH) -> int:
    """KRX KIND 1회 요청으로 전 상장법인(2,700+)의 주요제품·세부분야·상장일·대표자·홈페이지를 DB에 적재."""
    mapping = fetch_kind_sectors()
    if not mapping:
        return 0
    rows = [
        {
            "code": info["code"],
            "raw_industry": info.get("raw_industry", ""),
            "products": info.get("products", ""),
            "listing_date": info.get("listing_date", ""),
            "ceo": info.get("ceo", ""),
            "homepage": info.get("homepage", ""),
            "region": info.get("region", ""),
        }
        for info in mapping.values()
    ]
    return db.upsert_company_profiles(rows, db_path=db_path)


def _fetch_naver_market_page(market: str, page: int, page_size: int = 100) -> dict[str, Any]:
    url = f"https://m.stock.naver.com/api/stocks/marketValue/{market}?page={page}&pageSize={page_size}"
    for attempt in range(3):
        try:
            r = _session().get(url, timeout=15)
            r.raise_for_status()
            return r.json()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(0.4 * (attempt + 1))
    return {}


def fetch_etf_codes() -> dict[str, dict[str, Any]]:
    """네이버 금융 국내 ETF 전체 목록 (1회 요청, ~1,100+ 종목)."""
    url = "https://finance.naver.com/api/sise/etfItemList.nhn"
    try:
        r = _session().get(url, timeout=15)
        r.raise_for_status()
        items = r.json().get("result", {}).get("etfItemList", [])
        out: dict[str, dict[str, Any]] = {}
        for it in items:
            code = str(it.get("itemcode", "")).strip().zfill(6)
            if not code:
                continue
            name = str(it.get("itemname", "")).strip()
            out[code] = {
                "code": code,
                "name": name,
                "market": "ETF",
                "sector": simplify_sector("", name=name, is_etf=True),
                "close": _parse_int(it.get("nowVal")),
                # Codex 6.3 R5 P1-A: Preserve None when changeRate is missing (never fabricate 0.00%!)
                "change_pct": _parse_num(it.get("changeRate")),
                "market_cap": _parse_int(it.get("marketSum")) * 100_000_000,  # 억원 -> 원
                "volume": _parse_int(it.get("quant")),
                "trading_value": _parse_int(it.get("amonut")) * 1_000_000,  # 백만원 -> 원
                "is_etf": True,
            }
        logger.info("국내 ETF %d개 목록 수집 완료", len(out))
        return out
    except Exception as exc:
        logger.warning("ETF 목록 수집 실패: %s", exc)
        return {}


def fetch_universe() -> list[dict[str, Any]]:
    """KOSPI + KOSDAQ + ETF (+ KONEX) 전종목 유니버스(4,000+) 수집."""
    kind_map = fetch_kind_sectors()
    etf_map = fetch_etf_codes()
    symbols: dict[str, dict[str, Any]] = {}

    for market in ("KOSPI", "KOSDAQ"):
        first = _fetch_naver_market_page(market, 1, 100)
        total = int(first.get("totalCount", 0) or 0)
        pages = max(1, math.ceil(total / 100))
        all_items = list(first.get("stocks", []))

        if pages > 1:
            with ThreadPoolExecutor(max_workers=8) as ex:
                futs = {ex.submit(_fetch_naver_market_page, market, p, 100): p for p in range(2, pages + 1)}
                for fut in as_completed(futs):
                    try:
                        data = fut.result()
                        all_items.extend(data.get("stocks", []))
                    except Exception as exc:
                        logger.warning("%s page %d 수집 실패: %s", market, futs[fut], exc)

        for item in all_items:
            code = str(item.get("itemCode", "")).strip()
            if not code:
                continue
            name = str(item.get("stockName", "")).strip()
            end_type = str(item.get("stockEndType", "stock")).lower()
            is_etn = (end_type == "etn") or ("ETN" in name.upper())
            is_etf = (not is_etn) and (end_type == "etf" or code in etf_map)
            mkt_label = "ETN" if is_etn else ("ETF" if is_etf else market)
            kind_info = kind_map.get(code, {})
            if is_etn:
                sector = simplify_sector("", name=name, is_etf=True).replace("ETF·", "ETN·", 1)
            elif is_etf:
                sector = simplify_sector("", name=name, is_etf=True)
            else:
                sector = kind_info.get("sector") or "기타"
            close = _parse_int(item.get("closePriceRaw") or item.get("closePrice"))
            # P0-1: Strict per-field KRW contract (never multiply marketValueRaw by 1억!)
            mcap_krw = parse_market_cap_krw(item)
            tval_krw = parse_trading_value_krw(item)

            symbols[code] = {
                "code": code,
                "name": name,
                "market": mkt_label,
                "sector": sector,
                "close": close,
                # Codex 6.3 R4 P1-1: Preserve None when fluctuationsRatio is missing (never fabricate 0.00%!)
                "change_pct": _parse_num(item.get("fluctuationsRatio")),
                "market_cap": mcap_krw,
                "volume": _parse_int(item.get("accumulatedTradingVolumeRaw") or item.get("accumulatedTradingVolume")),
                "trading_value": tval_krw,
                "is_etf": is_etf,
            }

    # Ensure all ETFs from ETF list are included
    for code, etf_row in etf_map.items():
        if code not in symbols:
            symbols[code] = etf_row
        else:
            symbols[code]["is_etf"] = True
            symbols[code]["market"] = "ETF"
            symbols[code]["sector"] = etf_row["sector"]

    # Add KONEX companies from KRX KIND if not already listed
    for code, info in kind_map.items():
        if code not in symbols and "코넥스" in info.get("kind_market", ""):
            symbols[code] = {
                "code": code,
                "name": info["name"],
                "market": "KONEX",
                "sector": info["sector"],
                "close": 0,
                "change_pct": None,
                "market_cap": 0,
                "volume": 0,
                "trading_value": 0,
                "is_etf": False,
            }

    result = list(symbols.values())
    logger.info("전체 유니버스 %d개 종목 확보 완료", len(result))
    return result


def fetch_fchart_ohlcv(code: str, count: int = 1260) -> list[tuple[str, str, int, int, int, int, int]]:
    """네이버 fchart XML에서 종목별 일봉 OHLCV 수집 (최대 5년치 1,260 거래일)."""
    url = f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=day&count={count}&requestType=0"
    today_kst = datetime.now(KST).strftime("%Y-%m-%d")
    for attempt in range(3):
        try:
            r = _session().get(url, timeout=12)
            r.raise_for_status()
            root = ET.fromstring(r.text)
            rows: list[tuple[str, str, int, int, int, int, int]] = []
            for el in root.findall(".//item"):
                raw = el.attrib.get("data", "")
                parts = raw.split("|")
                if len(parts) < 6:
                    continue
                d = parts[0].strip()
                if len(d) != 8 or not d.isdigit():
                    continue
                iso = f"{d[:4]}-{d[4:6]}-{d[6:8]}"
                # Codex 6.3 R4 P0-4: Reject invalid calendar dates and future trade dates at ingestion
                try:
                    datetime.strptime(iso, "%Y-%m-%d")
                except ValueError:
                    continue
                if iso > today_kst:
                    continue
                o = _parse_int(parts[1])
                h = _parse_int(parts[2])
                l = _parse_int(parts[3])
                c = _parse_int(parts[4])
                v = _parse_int(parts[5])
                if c <= 0:
                    continue
                # Guard occasional 0 OHLC on halted days & normalize minor historical rounding drift (low <= o,c <= high)
                if o <= 0:
                    o = c
                if h <= 0:
                    h = max(o, c)
                else:
                    h = max(o, h, c)
                if l <= 0:
                    l = min(o, c)
                else:
                    l = min(o, l, c)
                rows.append((code, iso, o, h, l, c, v))
            return rows
        except Exception:
            if attempt == 2:
                return []
            time.sleep(0.3 * (attempt + 1))
    return []


def collect_ohlcv_incremental(
    codes: list[str],
    workers: int = 24,
    full_count: int = 1260,
    inc_count: int = 20,
    db_path=DB_PATH,
    progress_cb=None,
) -> dict[str, int]:
    """SQLite 기존 적재량을 확인해 신규 종목은 5년치, 기존 종목은 최근 20거래일 증분 수집.

    P0-2: 장중(16:00 KST 이전)에 수집된 미완결 당일 봉이 종가로 굳지 않도록
    오늘 날짜 봉은 항상 재조회해 최신 종가로 승격하며, 평일 장 종료(16:00 KST) 이후
    오늘 날짜까지 확보된 경우에만 스킵합니다.
    """
    existing = db.get_ohlcv_counts(db_path)
    now_kst = datetime.now(KST)
    today_iso = now_kst.strftime("%Y-%m-%d")
    after_close = now_kst.hour >= 16

    tasks: list[tuple[str, int]] = []
    skipped = 0
    for code in codes:
        cnt, max_d = existing.get(code, (0, ""))
        # Only skip if we have >=200 bars AND today's bar was already fetched AFTER market close
        if cnt >= 200 and max_d > today_iso:
            skipped += 1
            continue
        if cnt >= 200 and max_d == today_iso and after_close:
            # Refresh just 5 bars to guarantee final closing auction price
            tasks.append((code, 5))
            continue
        req_count = full_count if cnt < 200 else inc_count
        tasks.append((code, req_count))

    logger.info(
        "OHLCV 수집 시작: 대상 %d개 (5년 전체 %d / 증분 %d / 최신스킵 %d)",
        len(tasks),
        sum(1 for _, c in tasks if c == full_count),
        sum(1 for _, c in tasks if c < full_count),
        skipped,
    )

    total_rows = 0
    done_codes = 0
    succeeded = 0
    failed = 0
    buf: list[tuple[str, str, int, int, int, int, int]] = []

    # Codex 6.3 R4/R6 P0-1 & P1-3: Snapshot recent overlapping closes + full history for existing <200-bar stocks
    # + unconditional per-code last stored close; run identical rebase/partial-adjust/mixed-halt validation on BOTH
    # incremental (<full_count) AND existing short-history (<200 bars, full_count) paths!
    prior_closes = db.get_recent_ohlcv_closes(today_iso, lookback_days=inc_count + 5, db_path=db_path)
    short_existing_codes = [c_t for c_t, rc_t in tasks if rc_t >= full_count and existing.get(c_t, (0, ""))[0] > 0]
    short_prior_closes = db.get_ohlcv_closes_for_codes(short_existing_codes, today_iso, db_path=db_path)
    latest_prior_closes = db.get_latest_ohlcv_closes(today_iso, db_path=db_path)
    today_prior_closes: dict[str, int] = {}
    if db_path.exists():
        try:
            with db.get_conn(db_path) as conn:
                for tc_code, tc_close in conn.execute(
                    "SELECT code, close FROM daily_ohlcv WHERE trade_date = ?",
                    (today_iso,),
                ).fetchall():
                    today_prior_closes[str(tc_code)] = int(tc_close or 0)
        except Exception:
            pass
    rebase_specs: list[tuple[str, int, str, dict[str, int], float | None, str]] = []
    direct_rebase_rows: list[tuple[str, list[tuple[str, str, int, int, int, int, int]], int, str, dict[str, int], float | None, str]] = []
    rebase_failed: list[str] = []

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fetch_fchart_ohlcv, code, cnt): (code, cnt) for code, cnt in tasks}
        for fut in as_completed(futs):
            code_k, req_cnt = futs[fut]
            done_codes += 1
            try:
                rows = fut.result()
                # Filter out any future-dated rows defensively even from mocked/cached fchart feeds (P0-4)
                rows = [r_t for r_t in (rows or []) if r_t and len(r_t) >= 7 and str(r_t[1]) <= today_iso]
                if rows:
                    rebased = False
                    verify_pts: dict[str, int] = {}
                    det_ratio: float | None = None
                    ratio_before = ""
                    old_cnt, old_max_d = existing.get(code_k, (0, ""))
                    if old_cnt > 0:
                        prev_map = short_prior_closes.get(code_k) or prior_closes.get(code_k) or {}
                        overlap_found = False
                        last_overlap_td = ""
                        overlap_new_by_td: dict[str, int] = {}
                        shifted_entries: list[tuple[str, int, float, float]] = []
                        unchanged_prior_cnt = 0
                        for r_tup in rows:
                            td_r, cl_r = r_tup[1], int(r_tup[5] or 0)
                            old_cl = prev_map.get(td_r, 0)
                            if old_cl > 0 and cl_r > 0 and td_r < today_iso:
                                overlap_found = True
                                overlap_new_by_td[td_r] = cl_r
                                if td_r > last_overlap_td:
                                    last_overlap_td = td_r
                                rel_diff = abs(cl_r - old_cl) / old_cl
                                # Codex 6.3 R7 P0-1: Past completed trading days NEVER shift by >=2% unless adjusted
                                # (catches 0.9x, 0.95x, 0.8x, 0.2x partial or full adjustments on ALL history lengths!)
                                if rel_diff >= 0.02:
                                    shifted_entries.append((td_r, cl_r, cl_r / old_cl, rel_diff))
                                elif old_max_d and td_r < old_max_d:
                                    unchanged_prior_cnt += 1
                        # Nextrade(NXT) 애프터마켓(15:46~20:00)·장중 잠정→확정 정산 시에는 직전 최신 1거래일(old_max_d)만
                        # ±35% 미만으로 변동하고 그 이전 과거봉(< old_max_d)은 100% 동일(비율 1.0)하게 유지됩니다.
                        # 실제 액면분할·권리락·수정주가 리베이스는 old_max_d 이전 과거봉도 함께 변동하므로,
                        # 직전 1일만 <35% 변동하고 이전 과거봉이 1개 이상 모두 무변동이면 리베이스로 오인하지 않고 정상 갱신합니다.
                        is_single_latest_bar_settlement = (
                            len(shifted_entries) == 1
                            and bool(old_max_d)
                            and shifted_entries[0][0] == old_max_d
                            and shifted_entries[0][3] < 0.35
                            and unchanged_prior_cnt >= 1
                        )
                        if shifted_entries and not is_single_latest_bar_settlement:
                            rebased = True
                            shifted_ratios = []
                            last_shifted_td = ""
                            for td_s, cl_s, ratio_s, _ in shifted_entries:
                                verify_pts[td_s] = cl_s
                                shifted_ratios.append(ratio_s)
                                if td_s > last_shifted_td:
                                    last_shifted_td = td_s
                            shifted_ratios.sort()
                            det_ratio = shifted_ratios[len(shifted_ratios) // 2]
                            # Verify EVERY overlapping historical bar (< today_iso), EXCEPT when DB ALREADY had a
                            # >=35% corporate-action jump right after last_shifted_td that the new feed healed
                            # (e.g., 038060: resumption day 12-16 was already post-split in DB while <=12-15 adjusted a day later).
                            ratio_before = last_overlap_td
                            if last_shifted_td and last_shifted_td < last_overlap_td:
                                after_tds = sorted(t for t in overlap_new_by_td if t > last_shifted_td)
                                if after_tds:
                                    next_td = after_tds[0]
                                    old_p = prev_map.get(last_shifted_td, 0)
                                    old_n = prev_map.get(next_td, 0)
                                    new_p = overlap_new_by_td.get(last_shifted_td, 0)
                                    new_n = overlap_new_by_td.get(next_td, 0)
                                    all_after_unchanged = all(
                                        prev_map.get(t, 0) > 0
                                        and abs(overlap_new_by_td[t] - prev_map[t]) / prev_map[t] < 0.02
                                        for t in after_tds
                                    )
                                    if (
                                        old_p > 0 and old_n > 0 and new_p > 0 and new_n > 0
                                        and abs(old_n - old_p) / old_p >= 0.35
                                        and abs(new_n - new_p) / new_p < 0.35
                                        and all_after_unchanged
                                    ):
                                        ratio_before = last_shifted_td
                        # Unconditional gap check (handles 51+, 90+, 365+ day trading halts without 50-day window blindspot)
                        if not rebased and not overlap_found and code_k in latest_prior_closes:
                            prev_td_last, boundary_old = latest_prior_closes[code_k]
                            first_td, first_new = rows[0][1], int(rows[0][5] or 0)
                            if boundary_old > 0 and first_new > 0 and abs(first_new - boundary_old) / boundary_old >= 0.12:
                                rebased = True
                                verify_pts[first_td] = first_new
                                det_ratio = first_new / boundary_old
                                ratio_before = prev_td_last
                        # P1-3 & P0-A/P0-1/R8 P0-3: Mixed response after long halt or newly introduced >=35% internal jump.
                        # Skip jumps that ALREADY exist identically in DB (both incremental AND full paths!) so stocks with
                        # historical jumps (009140/261780/417010) or already-recorded today resumption (038060) still receive closing updates!
                        if not rebased and len(rows) >= 2:
                            for idx_m in range(1, len(rows)):
                                td_prev_m, c_prev_m = rows[idx_m - 1][1], int(rows[idx_m - 1][5] or 0)
                                td_curr_m, c_curr_m = rows[idx_m][1], int(rows[idx_m][5] or 0)
                                if c_prev_m > 0 and c_curr_m > 0 and abs(c_curr_m - c_prev_m) / c_prev_m >= 0.35:
                                    if (
                                        td_prev_m in prev_map
                                        and td_curr_m in prev_map
                                        and prev_map[td_prev_m] == c_prev_m
                                        and prev_map[td_curr_m] == c_curr_m
                                    ):
                                        continue
                                    if (
                                        td_curr_m == today_iso
                                        and td_prev_m in prev_map
                                        and prev_map[td_prev_m] == c_prev_m
                                        and code_k in today_prior_closes
                                        and today_prior_closes[code_k] > 0
                                        and abs(c_curr_m - today_prior_closes[code_k]) / today_prior_closes[code_k] < 0.12
                                    ):
                                        continue
                                    rebased = True
                                    verify_pts[td_curr_m] = c_curr_m
                                    det_ratio = c_curr_m / c_prev_m
                                    ratio_before = td_prev_m
                                    break
                    if rebased:
                        req_latest = max(old_max_d or "", rows[-1][1])
                        verify_pts[rows[-1][1]] = int(rows[-1][5] or 0)
                        if req_cnt < full_count:
                            rebase_specs.append((code_k, old_cnt, req_latest, verify_pts, det_ratio, ratio_before))
                        else:
                            direct_rebase_rows.append((code_k, rows, old_cnt, req_latest, verify_pts, det_ratio, ratio_before))
                    else:
                        buf.extend(rows)
                        succeeded += 1
                else:
                    failed += 1
            except Exception:
                failed += 1

            if len(buf) >= 35_000:
                total_rows += db.upsert_ohlcv_batch(buf, db_path)
                buf.clear()

            if progress_cb and done_codes % 300 == 0:
                progress_cb(done_codes, len(tasks))

    if buf:
        total_rows += db.upsert_ohlcv_batch(buf, db_path)
        buf.clear()

    # Codex 6.3 R6 P0-1: Validate & replace existing <200-bar full_count responses through the exact same strict guard!
    for c_d, full_rows_d, old_cnt_d, req_latest_d, v_pts_d, d_ratio_d, r_before_d in direct_rebase_rows:
        try:
            min_req_d = max(1, min(old_cnt_d, full_count))
            replaced_d = db.replace_ohlcv_for_code(
                c_d,
                full_rows_d,
                db_path=db_path,
                min_rows=min_req_d,
                required_latest_date=req_latest_d,
                verify_points=v_pts_d,
                verify_ratio=d_ratio_d,
                verify_ratio_before=r_before_d,
                full_count=full_count,
            )
            total_rows += replaced_d
            succeeded += 1
        except Exception as exc:
            logger.warning("리베이스 검증/저장 실패 (%s, <200봉): %s — 기존 이력 보존", c_d, exc)
            failed += 1
            rebase_failed.append(c_d)

    if rebase_specs:
        logger.info("수정주가·권리락 기준가 변동 감지 %d종목 → 5년 전체 일봉 검증 재수집", len(rebase_specs))
        with ThreadPoolExecutor(max_workers=min(workers, 8)) as ex_r:
            rfuts = {
                ex_r.submit(fetch_fchart_ohlcv, c_r, full_count): (c_r, old_cnt, req_latest, v_pts, d_ratio, r_before)
                for c_r, old_cnt, req_latest, v_pts, d_ratio, r_before in rebase_specs
            }
            for rfut in as_completed(rfuts):
                c_r, old_cnt, req_latest, v_pts, d_ratio, r_before = rfuts[rfut]
                try:
                    full_rows = rfut.result()
                    full_rows = [r_t for r_t in (full_rows or []) if r_t and len(r_t) >= 7 and str(r_t[1]) <= today_iso]
                    if not full_rows:
                        logger.warning("리베이스 재수집 빈 응답 (%s) — 기존 이력 보존", c_r)
                        failed += 1
                        rebase_failed.append(c_r)
                        continue
                    min_req = max(25, min(old_cnt, full_count)) if old_cnt >= 25 else 25
                    replaced = db.replace_ohlcv_for_code(
                        c_r,
                        full_rows,
                        db_path=db_path,
                        min_rows=min_req,
                        required_latest_date=req_latest,
                        verify_points=v_pts,
                        verify_ratio=d_ratio,
                        verify_ratio_before=r_before,
                        full_count=full_count,
                    )
                    total_rows += replaced
                    succeeded += 1
                except Exception as exc:
                    logger.warning("리베이스 재수집 검증/저장 실패 (%s): %s — 기존 이력 보존", c_r, exc)
                    failed += 1
                    rebase_failed.append(c_r)

    reconcile_int32_capped_volumes(db_path=db_path)

    logger.info(
        "OHLCV 수집 완료: 시도 %d / 성공 %d / 실패 %d (리베이스 실패 %d) / 저장 %d행",
        done_codes, succeeded, failed, len(rebase_failed), total_rows,
    )
    return {
        "attempted": done_codes,
        "processed": done_codes,
        "succeeded": succeeded,
        "rows": total_rows,
        "skipped": skipped,
        "failed": failed,
        "rebase_failed": rebase_failed,
    }


def reconcile_int32_capped_volumes(db_path: Path = DB_PATH) -> int:
    """Codex 6.3 R8 P1-2: Naver fchart XML의 signed int32(2,147,483,647) 거래량 상한 절단을
    동일 거래 세션(당일·주말·익영업일 09:00 이전)·동일 종가의 신뢰 가능한 64비트 symbols.volume 및
    거래대금/가격 범위 교차 검증으로 보정."""
    if not db_path.exists():
        return 0
    INT32_MAX = db.INT32_VOLUME_CAP
    fixed = 0
    try:
        with db.get_conn(db_path) as conn:
            cands = conn.execute(
                """
                SELECT o.code, o.trade_date, o.low, o.high, o.close, s.volume, s.trading_value, s.updated_at
                FROM daily_ohlcv o
                JOIN symbols s ON o.code = s.code
                JOIN (
                    SELECT code, MAX(trade_date) AS max_td
                    FROM daily_ohlcv
                    GROUP BY code
                ) m ON o.code = m.code AND o.trade_date = m.max_td
                WHERE o.volume = ?
                  AND s.volume > ?
                  AND s.close = o.close
                """,
                (INT32_MAX, INT32_MAX),
            ).fetchall()
            updates = []
            for code_v, td_v, lo_v, hi_v, cl_v, sym_vol, sym_tval, sym_upd in cands:
                if not db.is_quote_date_compatible_for_bar(str(td_v), str(sym_upd or "")):
                    continue
                sym_vol_i = int(sym_vol or 0)
                sym_tval_i = int(sym_tval or 0)
                lo_i, hi_i = int(lo_v or cl_v), int(hi_v or cl_v)
                if sym_tval_i > 0 and lo_i > 0 and hi_i > 0:
                    if not (sym_vol_i * lo_i <= sym_tval_i * 1.15 and sym_vol_i * hi_i >= sym_tval_i * 0.85):
                        continue
                updates.append((sym_vol_i, str(code_v), str(td_v)))
            if updates:
                conn.executemany(
                    "UPDATE daily_ohlcv SET volume = ? WHERE code = ? AND trade_date = ?",
                    updates,
                )
                fixed = len(updates)
                logger.info("fchart int32 거래량 상한 보정 완료: %d건", fixed)
    except Exception as exc:
        logger.warning("int32 거래량 상한 보정 중 경고: %s", exc)
    return fixed


def catchup_lagging_closing_ohlcv(
    db_path: Path = DB_PATH,
    *,
    today_iso: str | None = None,
    max_codes: int = 150,
    max_passes: int = 2,
    wait_sec: float = 8.0,
    workers: int = 8,
) -> dict[str, int]:
    """15:35~20:00 NXT 애프터마켓 구간에서 fchart CDN 캐시가 marketValue 누적 거래량보다
    수 초~수십 초 뒤처진 소수 종목의 당일 봉만 안전하게 타깃 재조회하여 보완.

    - 이미 당일(today_iso) 봉이 존재하는 종목의 당일 봉만 갱신하므로 과거 리베이스 가드를 절대 우회하지 않음.
    """
    if not db_path.exists():
        return {"checked": 0, "caught_up": 0, "remaining": 0, "passes": 0}
    if today_iso is None:
        now_dt = datetime.now()
        if now_dt.strftime("%H:%M") < "15:35":
            return {"checked": 0, "caught_up": 0, "remaining": 0, "passes": 0}
        today_iso = now_dt.strftime("%Y-%m-%d")

    def _find_lagging() -> list[str]:
        with db.get_conn(db_path) as conn:
            rows = conn.execute(
                """
                SELECT o.code
                FROM daily_ohlcv o
                JOIN symbols s ON o.code = s.code
                WHERE o.trade_date = ?
                  AND substr(s.updated_at, 1, 10) = ?
                  AND substr(s.updated_at, 12, 5) >= '15:35'
                  AND s.close > 0 AND s.volume > 0
                  AND (
                      o.volume < s.volume
                      OR (o.volume = s.volume AND o.close != s.close)
                  )
                """,
                (today_iso, today_iso),
            ).fetchall()
        return [str(r[0]) for r in rows]

    lagging = _find_lagging()
    initial_cnt = len(lagging)
    if initial_cnt == 0:
        return {"checked": 0, "caught_up": 0, "remaining": 0, "passes": 0}
    if initial_cnt > max_codes:
        logger.warning(
            "애프터마켓 지연 일봉 보완 건너뜀: 대상 %d종목 > 상한 %d종목",
            initial_cnt,
            max_codes,
        )
        return {"checked": initial_cnt, "caught_up": 0, "remaining": initial_cnt, "passes": 0}

    passes_run = 0
    for p_idx in range(1, max_passes + 1):
        passes_run = p_idx
        prev_cnt = len(lagging)
        if wait_sec > 0:
            time.sleep(wait_sec)
        today_rows: list[tuple[str, str, int, int, int, int, int]] = []
        with ThreadPoolExecutor(max_workers=max(1, min(workers, prev_cnt))) as ex:
            futs = {ex.submit(fetch_fchart_ohlcv, cd, 5): cd for cd in lagging}
            for fut in as_completed(futs):
                try:
                    fetched = fut.result() or []
                    for r in fetched:
                        if r and len(r) >= 7 and str(r[1]) == today_iso:
                            today_rows.append(r)
                except Exception:
                    continue
        if today_rows:
            db.upsert_ohlcv_batch(today_rows, db_path)
            reconcile_int32_capped_volumes(db_path=db_path)
        lagging = _find_lagging()
        logger.info(
            "NXT 애프터마켓 지연 일봉 보완 %d차: 시도 %d → 잔여 %d종목",
            p_idx,
            prev_cnt,
            len(lagging),
        )
        if not lagging:
            break

    return {
        "checked": initial_cnt,
        "caught_up": max(0, initial_cnt - len(lagging)),
        "remaining": len(lagging),
        "passes": passes_run,
    }


def _extract_finance_table(
    fi: dict[str, Any],
    row_titles: tuple[str, ...],
    max_cols: int = 4,
) -> dict[str, Any] | None:
    """네이버 financeInfo JSON에서 최근 max_cols 결산기 요약 재무제표 테이블을 추출."""
    cols = [c for c in (fi.get("trTitleList") or []) if c.get("key")]
    row_list = fi.get("rowList") or []
    if not cols or not row_list:
        return None
    by_title: dict[str, dict[str, Any]] = {}
    for row in row_list:
        t = str(row.get("title", "")).strip()
        by_title[t] = row.get("columns") or {}

    def _cell_val(title: str, key: str) -> float | None:
        cell = by_title.get(title, {}).get(key)
        raw = cell.get("value") if isinstance(cell, dict) else cell
        v = _parse_num(raw)
        if title in ("PER", "PBR") and v is not None and v <= 0:
            return None
        return v

    # Keep only columns that have at least one actual core income value
    populated_cols = []
    for c in cols:
        k = c["key"]
        if any(_cell_val(t, k) is not None for t in ("매출액", "영업이익", "당기순이익")):
            populated_cols.append(c)
    if not populated_cols:
        return None
    picked = populated_cols[-max_cols:]
    out_cols = [
        {
            "key": str(c["key"]),
            "title": str(c.get("title") or c["key"]).strip().rstrip("."),
            "est": c.get("isConsensus") == "Y",
        }
        for c in picked
    ]
    out_rows: dict[str, list[float | int | None]] = {}
    int_rows = {"매출액", "영업이익", "당기순이익"}
    for t in row_titles:
        vals: list[float | int | None] = []
        for c in picked:
            v = _cell_val(t, c["key"])
            if v is None:
                vals.append(None)
            elif t in int_rows:
                vals.append(int(round(v)))
            else:
                vals.append(round(v, 2))
        if any(v is not None for v in vals):
            out_rows[t] = vals
    if not out_rows:
        return None
    return {"cols": out_cols, "rows": out_rows}


def fetch_stock_financials_naver(code: str) -> dict[str, Any] | None:
    """네이버 금융 연간·분기 재무제표 API에서 최근 확정 실적 + 4개년/4분기 요약 재무제표 추출."""
    url = f"https://m.stock.naver.com/api/stock/{code}/finance/annual"
    for attempt in range(2):
        try:
            r = _session().get(url, timeout=10)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            fi = r.json().get("financeInfo") or {}
            cols = fi.get("trTitleList") or []
            row_list = fi.get("rowList") or []
            if not cols or not row_list:
                return None

            by_title: dict[str, dict[str, Any]] = {}
            for row in row_list:
                t = str(row.get("title", "")).strip()
                by_title[t] = row.get("columns") or {}

            def get_val(title: str, key: str | None) -> float | None:
                if not key:
                    return None
                cell = by_title.get(title, {}).get(key)
                if isinstance(cell, dict):
                    return _parse_num(cell.get("value"))
                return _parse_num(cell)

            def _col_has_data(col_key: str) -> bool:
                return any(
                    get_val(t, col_key) is not None
                    for t in ("매출액", "영업이익", "당기순이익", "ROE", "부채비율")
                )

            # P1-7 & Codex P1-2: Strictly prefer confirmed actual annual columns that actually have financial data;
            # never mark a completely blank future consensus column (e.g. 2027.12 all null) as collected 0/4!
            actual_cols = [c for c in cols if c.get("isConsensus") == "N" and c.get("key") and _col_has_data(c["key"])]
            all_cols = [c for c in cols if c.get("key") and _col_has_data(c["key"])]
            if actual_cols:
                use_cols = actual_cols
                fin_basis = "확정"
            elif all_cols:
                use_cols = all_cols
                fin_basis = "추정"
            else:
                return None

            use_keys = [c["key"] for c in use_cols]
            latest_col = use_cols[-1]
            latest_key = latest_col["key"]
            fin_period = str(latest_col.get("title") or latest_key).strip()
            prev_key = use_keys[-2] if len(use_keys) >= 2 else None

            rev_curr = get_val("매출액", latest_key)
            rev_prev = get_val("매출액", prev_key)
            rev_yoy = None
            if rev_curr is not None and rev_prev is not None and rev_prev > 0:
                rev_yoy = round(((rev_curr - rev_prev) / abs(rev_prev)) * 100.0, 2)

            op_curr = get_val("영업이익", latest_key)
            op_prev = get_val("영업이익", prev_key)
            net_curr = get_val("당기순이익", latest_key)
            # Read ROE/debt/PER/PBR strictly from the SAME confirmed fiscal column (no mixing across years/estimates)
            roe = get_val("ROE", latest_key)
            debt = get_val("부채비율", latest_key)
            per = get_val("PER", latest_key)
            pbr = get_val("PBR", latest_key)
            # Pre-IPO fiscal years report PBR/PER as 0.00 — treat non-positive as missing (None), never fake 0.00x
            if per is not None and per <= 0:
                per = None
            if pbr is not None and pbr <= 0:
                pbr = None

            stmt: dict[str, Any] = {}
            ann_tbl = _extract_finance_table(
                fi,
                ("매출액", "영업이익", "당기순이익", "영업이익률", "ROE", "부채비율", "PER", "PBR"),
                max_cols=4,
            )
            if ann_tbl:
                stmt["annual"] = ann_tbl

            # Fetch quarterly summary statement (best-effort; never fail annual if quarter unavailable)
            try:
                rq = _session().get(f"https://m.stock.naver.com/api/stock/{code}/finance/quarter", timeout=8)
                if rq.ok:
                    fiq = rq.json().get("financeInfo") or {}
                    q_tbl = _extract_finance_table(
                        fiq,
                        ("매출액", "영업이익", "당기순이익", "영업이익률", "ROE", "부채비율"),
                        max_cols=4,
                    )
                    if q_tbl:
                        stmt["quarter"] = q_tbl
            except Exception:
                pass

            div_y = get_val("시가배당률", latest_key)
            if div_y is None:
                div_y = get_val("배당수익률", latest_key)

            return {
                "code": code,
                "per": per,
                "pbr": pbr,
                "roe": roe,
                "debt_ratio": debt,
                "revenue_yoy": rev_yoy,
                "op_income": int(round(op_curr)) if op_curr is not None else None,
                "op_income_prev": int(round(op_prev)) if op_prev is not None else None,
                "net_income": int(round(net_curr)) if net_curr is not None else None,
                "div_yield": div_y,
                "fin_period": fin_period,
                "fin_basis": fin_basis,
                "statement_json": json.dumps(stmt, ensure_ascii=False) if stmt else "",
                "source": "naver_annual" if fin_basis == "확정" else "naver_annual_est",
            }
        except Exception:
            if attempt == 1:
                return None
            time.sleep(0.25)
    return None


def fetch_company_overview_and_valuation(code: str) -> dict[str, Any] | None:
    """WiseReport 기업개요(2~3줄) + 네이버 integration 현재 밸류(PER/PBR/EPS/BPS/외인비율/52주고저) 수집."""
    overview: list[str] = []
    live_val: dict[str, str] = {}

    try:
        rw = _session().get(
            f"https://navercomp.wisereport.co.kr/v2/company/c1010001.aspx?cmp_cd={code}",
            timeout=10,
        )
        if rw.ok and rw.text:
            for raw_li in re.findall(r'<li[^>]*class="dot_cmp"[^>]*>(.*?)</li>', rw.text, re.S):
                txt = html.unescape(re.sub(r"<[^>]+>", " ", raw_li))
                txt = re.sub(r"\s+", " ", txt).strip()
                if txt and len(txt) >= 12:
                    overview.append(txt)
                if len(overview) >= 3:
                    break
    except Exception:
        pass

    try:
        ri = _session().get(f"https://m.stock.naver.com/api/stock/{code}/integration", timeout=8)
        if ri.ok:
            j = ri.json()
            keep_keys = {
                "per": "per",
                "pbr": "pbr",
                "eps": "eps",
                "bps": "bps",
                "dividendYieldRatio": "div_yield",
                "foreignRate": "foreign_rate",
                "highPriceOf52Weeks": "high_52w",
                "lowPriceOf52Weeks": "low_52w",
            }
            for ti in j.get("totalInfos") or []:
                k = keep_keys.get(str(ti.get("code") or ""))
                raw_v = ti.get("value")
                val = "" if raw_v is None else str(raw_v).strip()
                if not k or val == "" or val in ("-", "N/A"):
                    continue
                if k in ("per", "pbr") and val in ("0.00배", "0배", "0", "0.0"):
                    continue
                live_val[k] = val
    except Exception:
        pass

    if not overview and not live_val:
        return None
    return {"code": code, "overview": overview, "live_val": live_val}


def collect_company_profiles_smart(
    target_codes: list[str],
    max_age_days: int = 30,
    val_max_age_days: int = 1,
    workers: int = 16,
    db_path=DB_PATH,
) -> dict[str, int]:
    """우선순위 종목의 WiseReport 기업개요(30일) + 현재 밸류에이션(1일)을 독립 캐시 시각 기준으로 증분 수집."""
    fresh = db.get_fresh_profile_codes(
        max_age_days=max_age_days,
        val_max_age_days=val_max_age_days,
        db_path=db_path,
    )
    todo = [c for c in target_codes if c not in fresh]
    logger.info("기업개요 수집 대상: %d개 (캐시 스킵 %d개)", len(todo), len(target_codes) - len(todo))
    if not todo:
        return {"attempted": 0, "succeeded": 0, "failed": 0, "skipped": len(target_codes)}

    buf: list[dict[str, Any]] = []
    succeeded = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fetch_company_overview_and_valuation, c): c for c in todo}
        for fut in as_completed(futs):
            try:
                res = fut.result()
            except Exception:
                res = None
            if res is not None:
                buf.append(res)
                succeeded += 1
            else:
                failed += 1
            if len(buf) >= 100:
                db.upsert_company_profiles(buf, db_path=db_path)
                buf.clear()
    if buf:
        db.upsert_company_profiles(buf, db_path=db_path)
    return {
        "attempted": len(todo),
        "succeeded": succeeded,
        "failed": failed,
        "skipped": len(target_codes) - len(todo),
    }


def collect_financials_smart(
    target_codes: list[str],
    max_age_days: int = 14,
    workers: int = 16,
    db_path=DB_PATH,
    require_statement: bool = False,
) -> dict[str, int]:
    """캐시 유효기간(14일)이 지난 종목만 선택적으로 재무 데이터 갱신."""
    fresh = db.get_fresh_financial_codes(
        max_age_days=max_age_days,
        db_path=db_path,
        require_statement=require_statement,
    )
    todo = [c for c in target_codes if c not in fresh]
    logger.info("재무 수집 대상: %d개 (캐시 스킵 %d개)", len(todo), len(target_codes) - len(todo))
    if not todo:
        return {"attempted": 0, "succeeded": 0, "failed": 0, "fetched": 0, "skipped": len(target_codes)}

    results: list[dict[str, Any]] = []
    succeeded = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fetch_stock_financials_naver, c): c for c in todo}
        for fut in as_completed(futs):
            try:
                res = fut.result()
            except Exception:
                res = None
            if res is not None:
                results.append(res)
                succeeded += 1
            else:
                failed += 1
            if len(results) >= 120:
                db.upsert_financials(results, db_path)
                results.clear()

    if results:
        db.upsert_financials(results, db_path)

    if OPENDART_API_KEY:
        logger.info("OPENDART_API_KEY 감지됨 — 추후 공시 정밀 보강 파이프라인 활성화 상태")

    return {
        "attempted": len(todo),
        "succeeded": succeeded,
        "failed": failed,
        "fetched": succeeded,
        "skipped": len(target_codes) - len(todo),
    }


def _reconcile_kr_index_quote(entry: dict[str, Any], idx_bars: list[dict[str, Any]]) -> bool:
    """개장 직후(09:00~09:01) 네이버 /basic이 전일 종가를 보합(0.00%)으로 돌려주는 현상을 일봉과 대조해 보정한다.

    실제 보합(0.00%)은 전일 종가가 당일 고저 범위([l, h]) 안에 포함되므로 그대로 보존하고,
    기본 시세가 전일 종가와 같으면서 당일 고저 범위를 벗어난 명백한 스테일 응답일 때만 당일 봉으로 교정한다.
    """
    if len(idx_bars) < 2:
        return False
    today_bar = idx_bars[-1]
    prev_bar = idx_bars[-2]
    c_now = entry.get("close")
    if c_now is None or not today_bar.get("d") or today_bar.get("d") != entry.get("trade_date"):
        return False
    prev_c = prev_bar.get("c")
    t_low = today_bar.get("l")
    t_high = today_bar.get("h")
    t_close = today_bar.get("c")
    if not prev_c or t_low is None or t_high is None or t_close is None:
        return False
    same_as_prev = abs(float(c_now) - float(prev_c)) < 0.01
    outside_today_range = not (float(t_low) - 0.01 <= float(c_now) <= float(t_high) + 0.01)
    if same_as_prev and outside_today_range:
        new_close = round(float(t_close), 2)
        new_chg = round(new_close - float(prev_c), 2)
        new_pct = round((new_chg / float(prev_c)) * 100.0, 2)
        entry["close"] = new_close
        entry["change"] = new_chg
        entry["change_pct"] = new_pct
        return True
    return False


def fetch_macro_and_breadth() -> dict[str, Any]:
    """국내(KOSPI·KOSDAQ 수급/등락종목수) + 글로벌(나스닥·S&P500·SOX·원달러 환율) 수집.

    P0-2: 결측 시 0으로 위장하지 않고 None 유지, 시리즈별 trade_date · observed_at · session · source 기록.
    """
    indices: list[dict[str, Any]] = []
    breadth: dict[str, Any] = {}

    for target in MACRO_TARGETS:
        kind = target["kind"]
        sym = target["symbol"]
        entry: dict[str, Any] = {
            "id": target["id"],
            "name": target["name"],
            "unit": target["unit"],
            "close": None,
            "change": None,
            "change_pct": None,
            "trade_date": "",
            "observed_at": "",
            "session": "미집계",
            "source": "",
            "sparkline": [],
        }
        try:
            if kind == "kr_index":
                r = _session().get(f"https://m.stock.naver.com/api/index/{sym}/basic", timeout=10).json()
                entry["close"] = _parse_num(r.get("closePrice"))
                entry["change"] = _parse_num(r.get("compareToPreviousClosePrice"))
                entry["change_pct"] = _parse_num(r.get("fluctuationsRatio"))
                td, obs = _fmt_kst_observed(r.get("localTradedAt"))
                entry["trade_date"] = td
                entry["observed_at"] = obs
                mstat = str(r.get("marketStatus", "")).upper()
                entry["session"] = "마감" if mstat == "CLOSE" else ("장중" if mstat == "OPEN" else "확인필요")
                entry["source"] = "네이버금융/KRX"
                # Sparkline 30d
                hist = fetch_fchart_ohlcv(sym, count=30)
                entry["sparkline"] = [row[5] for row in hist]

                # Investor flow & advance/decline breadth
                integ = _session().get(f"https://m.stock.naver.com/api/index/{sym}/integration", timeout=10).json()
                deal = integ.get("dealTrendInfo") or {}
                ud = integ.get("upDownStockInfo") or {}

                def _opt_int(val: Any) -> int | None:
                    n = _parse_num(val)
                    return int(round(n)) if n is not None else None

                breadth[sym] = {
                    "bizdate": deal.get("bizdate", ""),
                    "observed_at": obs,
                    "session": entry["session"],
                    "source": "네이버금융/KRX",
                    "personal_eok": _opt_int(deal.get("personalValue")),
                    "foreign_eok": _opt_int(deal.get("foreignValue")),
                    "institution_eok": _opt_int(deal.get("institutionalValue")),
                    "upper": _opt_int(ud.get("upperCount")),
                    "rise": _opt_int(ud.get("riseCount")),
                    "steady": _opt_int(ud.get("steadyCount")),
                    "fall": _opt_int(ud.get("fallCount")),
                    "lower": _opt_int(ud.get("lowerCount")),
                }
                # 60거래일 국내 지수(KOSPI/KOSDAQ) 일봉 추이 수집 → 홈 트레이딩뷰 차트용
                try:
                    hist_rows = _session().get(
                        f"https://m.stock.naver.com/api/index/{sym}/price?pageSize=60&page=1",
                        timeout=8,
                    ).json()
                    if isinstance(hist_rows, list) and hist_rows:
                        idx_bars = []
                        for hr in reversed(hist_rows):
                            dt_s = str(hr.get("localTradedAt") or "").strip()[:10]
                            c_v = _parse_num(hr.get("closePrice"))
                            if not dt_s or c_v is None:
                                continue
                            o_v = _parse_num(hr.get("openPrice")) or c_v
                            h_v = _parse_num(hr.get("highPrice")) or max(o_v, c_v)
                            l_v = _parse_num(hr.get("lowPrice")) or min(o_v, c_v)
                            idx_bars.append({
                                "d": dt_s,
                                "o": round(o_v, 2),
                                "h": round(h_v, 2),
                                "l": round(l_v, 2),
                                "c": round(c_v, 2),
                            })
                        if idx_bars:
                            entry["chart"] = idx_bars
                            entry["sparkline"] = [b["c"] for b in idx_bars[-30:]]
                            # 개장 직후 /basic이 전일 종가(보합)를 반환하고 당일 고저 범위를 벗어난 경우 1회 재조회 후 교정
                            if len(idx_bars) >= 2 and idx_bars[-1]["d"] == entry.get("trade_date"):
                                prev_c = idx_bars[-2]["c"]
                                t_lo, t_hi = idx_bars[-1]["l"], idx_bars[-1]["h"]
                                if (
                                    entry["close"] is not None
                                    and abs(float(entry["close"]) - float(prev_c)) < 0.01
                                    and not (t_lo - 0.01 <= float(entry["close"]) <= t_hi + 0.01)
                                ):
                                    try:
                                        time.sleep(1.2)
                                        r2 = _session().get(f"https://m.stock.naver.com/api/index/{sym}/basic", timeout=10).json()
                                        c2 = _parse_num(r2.get("closePrice"))
                                        if c2 is not None and (t_lo - 0.01 <= c2 <= t_hi + 0.01):
                                            entry["close"] = c2
                                            entry["change"] = _parse_num(r2.get("compareToPreviousClosePrice"))
                                            entry["change_pct"] = _parse_num(r2.get("fluctuationsRatio"))
                                            td2, obs2 = _fmt_kst_observed(r2.get("localTradedAt"))
                                            if td2:
                                                entry["trade_date"] = td2
                                                entry["observed_at"] = obs2
                                                breadth[sym]["observed_at"] = obs2
                                    except Exception:
                                        pass
                                if _reconcile_kr_index_quote(entry, idx_bars):
                                    logger.warning(
                                        "%s 개장 직후 스테일 시세 감지 → 당일 봉 기준 보정: %.2f (%+.2f%%)",
                                        sym, entry["close"], entry["change_pct"],
                                    )
                except Exception:
                    pass
            elif kind == "world_index":
                r = _session().get(f"https://api.stock.naver.com/index/{sym}/basic", timeout=10).json()
                entry["close"] = _parse_num(r.get("closePrice"))
                entry["change"] = _parse_num(r.get("compareToPreviousClosePrice"))
                entry["change_pct"] = _parse_num(r.get("fluctuationsRatio"))
                td, obs = _fmt_kst_observed(r.get("localTradedAt"))
                entry["trade_date"] = td
                entry["observed_at"] = obs
                mstat = str(r.get("marketStatus", "")).upper()
                entry["session"] = "마감" if mstat == "CLOSE" else ("장중" if mstat == "OPEN" else "전일마감")
                entry["source"] = "네이버금융/해외지수"
                # P0-2: Preserve genuine 0.0% flat returns! Only fall back to daily candle when change_pct is None,
                # and atomically replace price + trade_date + observed_at + session + source together.
                if entry["change_pct"] is None:
                    try:
                        c_resp = _session().get(
                            f"https://api.stock.naver.com/chart/foreign/index/{sym}?periodType=dayCandle",
                            timeout=8,
                        ).json()
                        pis = c_resp.get("priceInfos") or []
                        if len(pis) >= 2:
                            c1 = _parse_num(pis[-1].get("closePrice"))
                            c0 = _parse_num(pis[-2].get("closePrice"))
                            if c1 is not None and c0 is not None and c0 > 0:
                                entry["close"] = round(c1, 2)
                                entry["change"] = round(c1 - c0, 2)
                                entry["change_pct"] = round(((c1 - c0) / c0) * 100.0, 2)
                                d_last = str(pis[-1].get("localDate", "")).strip()
                                if len(d_last) == 8 and d_last.isdigit():
                                    td_c = f"{d_last[:4]}-{d_last[4:6]}-{d_last[6:8]}"
                                    entry["trade_date"] = td_c
                                    entry["observed_at"] = f"{td_c[5:]} 마감"
                                else:
                                    # Never mix old intraday trade_date onto a fallback daily candle!
                                    entry["trade_date"] = ""
                                    entry["observed_at"] = "전일 마감(날짜 미확인)"
                                entry["session"] = "전일마감"
                                entry["source"] = "네이버금융/해외지수(일봉)"
                    except Exception:
                        pass
            elif kind == "fx":
                r = _session().get(f"https://api.stock.naver.com/marketindex/exchange/{sym}", timeout=10).json()
                info = r.get("exchangeInfo") or {}
                entry["close"] = _parse_num(info.get("closePrice"))
                entry["change"] = _parse_num(info.get("fluctuations"))
                entry["change_pct"] = _parse_num(info.get("fluctuationsRatio"))
                td, obs = _fmt_kst_observed(info.get("localTradedAt"))
                entry["trade_date"] = td
                entry["observed_at"] = obs
                mstat = str(info.get("marketStatus", "")).upper()
                entry["session"] = "마감" if mstat == "CLOSE" else "실시간/지연"
                entry["source"] = "네이버금융/외환"
        except Exception as exc:
            logger.warning("거시지표 %s 수집 실패: %s", target["id"], exc)
        indices.append(entry)

    return {
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "indices": indices,
        "breadth": breadth,
    }


def _with_ma(bars: list[dict[str, Any]], seed_start: int = 0) -> list[dict[str, Any]]:
    closes = [b["c"] for b in bars]
    s0 = max(0, int(seed_start))
    for i, b in enumerate(bars):
        if i >= s0 + 4:
            b["m5"] = round(sum(closes[i - 4: i + 1]) / 5, 1)
        elif s0 == 0:
            seg5 = closes[0: i + 1]
            b["m5"] = round(sum(seg5) / len(seg5), 1)
        if i >= s0 + 19:
            b["m20"] = round(sum(closes[i - 19: i + 1]) / 20, 1)
        elif s0 == 0:
            seg20 = closes[0: i + 1]
            b["m20"] = round(sum(seg20) / len(seg20), 1)
        if i >= s0 + 59:
            b["m60"] = round(sum(closes[i - 59: i + 1]) / 60, 1)
    return bars


def _aggregate_minute_bars(bars: list[dict[str, Any]], bucket_mins: int) -> list[dict[str, Any]]:
    """5분봉 원본을 15분봉 / 60분봉 OHLCV로 정확히 집계."""
    grouped: list[dict[str, Any]] = []
    cur_key = None
    cur: dict[str, Any] | None = None
    for b in bars:
        raw = b["_raw_dt"]  # YYYYMMDDHHMM
        day = raw[:8]
        hh = int(raw[8:10])
        mm = int(raw[10:12])
        total_m = hh * 60 + mm
        b_start = (total_m // bucket_mins) * bucket_mins
        bh, bm = divmod(b_start, 60)
        key = f"{day}{bh:02d}{bm:02d}"
        if key != cur_key:
            if cur is not None:
                grouped.append(cur)
            cur_key = key
            cur = {
                "d": f"{day[4:6]}-{day[6:8]} {bh:02d}:{bm:02d}",
                "o": b["o"],
                "h": b["h"],
                "l": b["l"],
                "c": b["c"],
                "v": b["v"],
            }
        else:
            assert cur is not None
            cur["h"] = max(cur["h"], b["h"])
            cur["l"] = min(cur["l"], b["l"])
            cur["c"] = b["c"]
            cur["v"] += b["v"]
    if cur is not None:
        grouped.append(cur)
    return grouped


def fetch_stock_chart(code: str, timeframe: str = "5m") -> list[dict[str, Any]]:
    """네이버 금융에서 최신 분봉(1m · 5m · 15m · 60m) · 일봉(day) · 주봉(week) 실시간 조회."""
    from datetime import timedelta

    tf = timeframe.lower().strip()
    now = datetime.now()
    end_dt = now.strftime("%Y%m%d%H%M")

    if tf in ("1m", "5m", "15m", "60m"):
        is_1m = tf == "1m"
        endpoint = "minute" if is_1m else "minute5"
        lookback_days = 4 if is_1m else (7 if tf == "5m" else (14 if tf == "15m" else 30))
        start_dt = (now - timedelta(days=lookback_days)).strftime("%Y%m%d0900")
        url = (
            f"https://api.stock.naver.com/chart/domestic/item/{code}/{endpoint}"
            f"?startDateTime={start_dt}&endDateTime={end_dt}"
        )
        r = _session().get(url, timeout=10)
        if r.status_code != 200:
            return []
        raw_list = r.json()
        if not isinstance(raw_list, list) or not raw_list:
            return []

        parsed: list[dict[str, Any]] = []
        for it in raw_list:
            dt = str(it.get("localDateTime", ""))
            if len(dt) < 12:
                continue
            c = _parse_int(it.get("currentPrice"))
            if c <= 0:
                continue
            o = _parse_int(it.get("openPrice")) or c
            h = _parse_int(it.get("highPrice")) or max(o, c)
            l = _parse_int(it.get("lowPrice")) or min(o, c)
            v = _parse_int(it.get("accumulatedTradingVolume"))
            parsed.append({
                "_raw_dt": dt[:12],
                "d": f"{dt[4:6]}-{dt[6:8]} {dt[8:10]}:{dt[10:12]}",
                "o": o,
                "h": h,
                "l": l,
                "c": c,
                "v": v,
            })

        if tf == "15m":
            bars = _aggregate_minute_bars(parsed, 15)
        elif tf == "60m":
            bars = _aggregate_minute_bars(parsed, 60)
        else:
            bars = [{k: v for k, v in p.items() if k != "_raw_dt"} for p in parsed]

        bars = bars[-90:]
        return _with_ma(bars)

    if tf == "week":
        url = f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=week&count=80&requestType=0"
        r = _session().get(url, timeout=10)
        if r.status_code != 200:
            return []
        root = ET.fromstring(r.text)
        bars = []
        for el in root.findall(".//item"):
            parts = el.attrib.get("data", "").split("|")
            if len(parts) < 6:
                continue
            d = parts[0].strip()
            c = _parse_int(parts[4])
            if len(d) != 8 or c <= 0:
                continue
            o = _parse_int(parts[1]) or c
            h = _parse_int(parts[2]) or max(o, c)
            l = _parse_int(parts[3]) or min(o, c)
            v = _parse_int(parts[5])
            bars.append({"d": f"{d[:4]}-{d[4:6]}-{d[6:8]}", "o": o, "h": h, "l": l, "c": c, "v": v})
        return _with_ma(bars[-65:])

    # Default: day — Codex 6.3 R4 P1-2 & P0-2: seed full-history Wilder RSI(14) without DB date inversion,
    # re-seed RSI after >60-bar-old discontinuities, suppress distorted indicators on recent 60-bar discontinuities,
    # and attach official daily % ONLY when final bar date matches symbols.updated_at[:10].
    hist = fetch_fchart_ohlcv(code, count=90)
    if not hist:
        return []
    today_kst = datetime.now(KST).strftime("%Y-%m-%d")
    hist = [r for r in hist if str(r[1]) <= today_kst]
    if not hist:
        return []
    hist_max_td = str(hist[-1][1])
    merged_map: dict[str, tuple[int, int, int, int, int]] = {}
    sym_info: dict[str, Any] | None = None
    try:
        if DB_PATH.exists():
            with db.get_conn(DB_PATH) as conn:
                for td_db, o_db, h_db, l_db, c_db, v_db in conn.execute(
                    "SELECT trade_date, open, high, low, close, volume FROM daily_ohlcv WHERE code = ? AND trade_date <= ? ORDER BY trade_date",
                    (code, hist_max_td),
                ).fetchall():
                    merged_map[str(td_db)] = (int(o_db), int(h_db), int(l_db), int(c_db), int(v_db))
                sym_r = conn.execute("SELECT close, change_pct, volume, updated_at FROM symbols WHERE code = ?", (code,)).fetchone()
                if sym_r:
                    sym_info = dict(sym_r)
    except Exception:
        pass
    for row in hist:
        merged_map[row[1]] = (int(row[2]), int(row[3]), int(row[4]), int(row[5]), int(row[6]))
    all_dates = sorted(merged_map.keys())
    all_bars = [
        {"d": dt_k, "o": merged_map[dt_k][0], "h": merged_map[dt_k][1], "l": merged_map[dt_k][2], "c": merged_map[dt_k][3], "v": merged_map[dt_k][4]}
        for dt_k in all_dates
    ]
    n_all = len(all_bars)
    last_disc_idx = -1
    for i_d in range(1, n_all):
        pc_d, cc_d = all_bars[i_d - 1]["c"], all_bars[i_d]["c"]
        if pc_d > 0 and cc_d > 0 and abs((cc_d - pc_d) / pc_d) * 100.0 > 35.0:
            last_disc_idx = i_d
    recent_disc = bool(last_disc_idx >= max(1, n_all - 60))

    if recent_disc:
        out_bars = all_bars[-75:]
    else:
        seed_start = last_disc_idx if last_disc_idx > 0 else 0
        enriched = _with_ma(all_bars, seed_start=seed_start)
        try:
            import numpy as _np
            from krx_desk.analyzer import _rsi as _calc_full_rsi
            # Re-seed Wilder RSI cleanly after any historical discontinuity older than 60 bars
            closes_seg = _np.array([float(b["c"]) for b in enriched[seed_start:]], dtype=_np.float64)
            rsi_seg = _calc_full_rsi(closes_seg, 14)
            for j_r in range(14, len(closes_seg)):
                enriched[seed_start + j_r]["r"] = round(float(rsi_seg[j_r]), 1)
        except Exception:
            pass
        out_bars = enriched[-75:]

    if out_bars and sym_info and sym_info.get("close") and sym_info.get("change_pct") is not None:
        final_td = str(out_bars[-1]["d"])
        sym_td = str(sym_info.get("updated_at") or "").strip()[:10]
        final_c = int(out_bars[-1]["c"] or 0)
        sym_c = int(sym_info.get("close") or 0)
        sym_v = int(sym_info.get("volume") or 0)
        sym_chg_f = float(sym_info["change_pct"])
        # Codex 6.3 R5 P1-B: Same weekday required (allow >0 days ONLY across weekend Sat/Sun),
        # AND require exact close match on live local refresh so moved live price never reuses stale %!
        date_ok = False
        if sym_td and final_td:
            try:
                from datetime import timedelta as _td
                d_sym = datetime.strptime(sym_td, "%Y-%m-%d").date()
                d_bar = datetime.strptime(final_td, "%Y-%m-%d").date()
                dg = (d_sym - d_bar).days
                if dg == 0:
                    date_ok = True
                elif 1 <= dg <= 2:
                    date_ok = all((d_bar + _td(days=k)).weekday() >= 5 for k in range(1, dg + 1))
            except ValueError:
                date_ok = False
        if (
            final_c > 0
            and date_ok
            and sym_c == final_c
            and not (sym_v == 0 and sym_chg_f == 0.0 and sym_c != final_c)
        ):
            out_bars[-1]["chg"] = round(sym_chg_f, 2)
    return out_bars


_KO_PARTICLE_TAIL = re.compile(
    r"^(?:은|는|이|가|을|를|의|에|와|과|도|만|로|으로|서|에서|까지|부터|등|측|발|행|주)(?:$|[\s,.:;!?·()\[\]\"'’”%+\-])"
)


def rss_title_matches_stock(title: str, name: str) -> bool:
    """Codex 6.3 P1-10: RSS 제목에서 SK→SK하이닉스·LG→LG에너지솔루션·한화→한화오션 같은 자회사 오매칭 차단."""
    nm = (name or "").strip()
    t = (title or "").strip()
    if not nm or not t:
        return False
    nm_low = nm.lower()
    t_low = t.lower()
    idx = t_low.find(nm_low)
    while idx != -1:
        prev_ch = t_low[idx - 1] if idx > 0 else ""
        tail = t_low[idx + len(nm_low):]
        next_ch = tail[0] if tail else ""
        prev_ok = (not prev_ch) or (not re.match(r"[0-9a-z가-힣]", prev_ch))
        next_ok = (
            (not next_ch)
            or (not re.match(r"[0-9a-z가-힣]", next_ch))
            or bool(_KO_PARTICLE_TAIL.match(tail))
        )
        if prev_ok and next_ok:
            return True
        idx = t_low.find(nm_low, idx + 1)
    return False


def fetch_stock_recent_news(code: str, limit: int = 5, name: str = "") -> list[dict[str, str]]:
    """종목 상세 드로어에서 실시간으로 해당 종목 최신 뉴스 5건을 조회 (로컬 호스트 서버 전용).

    네이버 종목코드 뉴스가 비어 있는 신규상장·중소형주는 Google News 한국어 RSS로 종목명 기반 보강.
    """
    items: list[dict[str, str]] = []
    url = f"https://m.stock.naver.com/api/news/stock/{code}?pageSize={limit}&page=1"
    try:
        r = _session().get(url, timeout=8)
        if r.status_code == 200:
            data = r.json()
            for group in data:
                for it in group.get("items", []):
                    oid = it.get("officeId", "")
                    aid = it.get("articleId", "")
                    link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if oid and aid else ""
                    dt_raw = str(it.get("datetime", ""))
                    dt_fmt = f"{dt_raw[:4]}-{dt_raw[4:6]}-{dt_raw[6:8]} {dt_raw[8:10]}:{dt_raw[10:12]}" if len(dt_raw) >= 12 else dt_raw
                    items.append({
                        "title": html.unescape(re.sub(r"<[^>]+>", "", str(it.get("title", "")))).strip(),
                        "press": str(it.get("officeName", "")),
                        "published": dt_fmt,
                        "url": link,
                    })
                    if len(items) >= limit:
                        return items
    except Exception:
        pass

    if items or not name or len(name.strip()) < 2:
        return items

    # Fallback: Google News KR RSS for newly listed or thinly tagged stocks (strictly recent <= 45d)
    try:
        from email.utils import parsedate_to_datetime
        from urllib.parse import quote

        q = quote(f'"{name.strip()}" (주가 OR 주식 OR 실적 OR 상장) when:30d')
        rss_url = f"https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"
        rr = _session().get(rss_url, timeout=8)
        if rr.status_code != 200:
            return []
        root = ET.fromstring(rr.text)
        now_kst = datetime.now(KST)
        cutoff = now_kst - timedelta(days=45)
        # Codex 6.3 R2 P1-6: Block future-dated RSS articles (allow only <= 5 min clock skew)
        future_cap = now_kst + timedelta(minutes=5)
        for el in root.findall(".//item")[: limit * 3]:
            raw_t = html.unescape((el.findtext("title") or "").strip())
            press = html.unescape((el.findtext("source") or "Google 뉴스").strip())
            if press and raw_t.endswith(f" - {press}"):
                raw_t = raw_t[: -(len(press) + 3)].strip()
            link = (el.findtext("link") or "").strip()
            pub_raw = (el.findtext("pubDate") or "").strip()
            if not pub_raw:
                continue
            try:
                dt = parsedate_to_datetime(pub_raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                dt_kst = dt.astimezone(KST)
                if dt_kst < cutoff or dt_kst > future_cap:
                    continue
                pub_fmt = dt_kst.strftime("%Y-%m-%d %H:%M")
            except Exception:
                continue
            if raw_t and link.startswith(("http://", "https://")) and rss_title_matches_stock(raw_t, name):
                items.append({"title": raw_t, "press": press, "published": pub_fmt, "url": link})
            if len(items) >= limit:
                break
        return items[:limit]
    except Exception:
        return []
