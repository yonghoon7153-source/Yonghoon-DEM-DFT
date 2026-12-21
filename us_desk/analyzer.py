"""analyzer.py — 미장 전종목(~2,000개) 낙폭 · 재무(4/4) · 반등신호(5/5) · 1주 급등 · 섹터 히트맵 분석 엔진."""
from __future__ import annotations

import ast
import hashlib
import json
import logging
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from krx_desk.analyzer import (
    _drawdown_pct,
    _ema,
    _rsi,
    analyze_ohlcv_series,
    detail_bucket,
)
from . import db
from .config import (
    DATA_DIR,
    DB_PATH,
    LATEST_DIR,
    MIN_AVG_TRADING_VALUE_USD,
    MIN_LIQUID_PRICE_USD,
    SURGE_1W_PCT,
)

logger = logging.getLogger(__name__)

_DETAIL_ONLY_KEYS = frozenset({"chart", "profile", "fin_statement", "ret_1w_raw", "consensus"})


def _clean_industry_text(val: Any) -> str:
    """Naver industryCodeType 딕셔너리 또는 문자열에서 순수 한국어 업종명만 추출."""
    if isinstance(val, dict):
        return str(
            val.get("industryGroupKor")
            or val.get("name")
            or val.get("industryGroupEng")
            or ""
        ).strip()
    s = str(val or "").strip()
    if not s:
        return ""
    if s.startswith("{") and ("industryGroupKor" in s or "'name'" in s or '"name"' in s):
        try:
            obj = ast.literal_eval(s)
            if isinstance(obj, dict):
                return str(
                    obj.get("industryGroupKor")
                    or obj.get("name")
                    or obj.get("industryGroupEng")
                    or ""
                ).strip()
        except Exception:
            return ""
    return s


def _compact_tab_row(item: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if k not in _DETAIL_ONLY_KEYS}


def score_us_financials(fin: dict[str, Any] | None, is_etf: bool = False) -> tuple[int, list[dict[str, Any]]]:
    """미국 기업 4가지 재무 건전성·수익성·성장성·밸류 체크리스트 (0~4점)."""
    if is_etf:
        return 0, [
            {"key": "etf", "label": "미국 ETF 상품", "passed": None, "detail": "개별 기업 재무제표 대상 아님 (지수·섹터·채권 추종 상품)"}
        ]
    if not fin:
        return 0, [
            {"key": "profit", "label": "흑자 경영", "passed": None, "detail": "재무 데이터 미수집 (0점 불합격과 구분)"},
            {"key": "growth", "label": "실적 성장", "passed": None, "detail": "재무 데이터 미수집"},
            {"key": "roe", "label": "자본 효율(ROE/ROA)", "passed": None, "detail": "재무 데이터 미수집"},
            {"key": "health", "label": "안정·밸류", "passed": None, "detail": "재무 데이터 미수집"},
        ]

    op = fin.get("op_income")
    op_prev = fin.get("op_income_prev")
    net = fin.get("net_income")
    rev_yoy = fin.get("revenue_yoy")
    roe = fin.get("roe")
    roa = fin.get("roa")
    debt = fin.get("debt_ratio")
    per = fin.get("per")
    pbr = fin.get("pbr")
    period = str(fin.get("fin_period") or "").strip()
    basis = str(fin.get("fin_basis") or "확정").strip() if period else "기간 미확인"
    period_tag = f" ({period} {basis})" if period else " (기간 미확인)"

    # 1. 흑자 경영 (영업이익 EBIT > 0 AND 순이익 > 0)
    c1 = (op is not None and op > 0) and (net is not None and net > 0)
    c1_detail = (
        f"영업이익 ${op:,.0f}M · 순이익 ${net:,.0f}M{period_tag}"
        if (op is not None and net is not None)
        else "연간 손익 정보 부족"
    )

    # 2. 실적 성장 (매출 YoY > 0% OR 영업이익 증가)
    op_grow = op is not None and op_prev is not None and op > op_prev
    op_declined = op is not None and op_prev is not None and op < op_prev
    rev_grow = rev_yoy is not None and rev_yoy > 0
    c2 = bool(rev_grow or op_grow)
    parts2 = []
    if rev_yoy is not None:
        parts2.append(f"매출 YoY {rev_yoy:+.1f}%")
    if op is not None and op_prev is not None:
        diff = op - op_prev
        parts2.append(f"영업이익 ${op_prev:,.0f}→${op:,.0f}M ({diff:+,.0f}M)")
    if rev_grow and op_declined:
        parts2.append("⚠ 매출 증가·영업이익 감소")
    c2_detail = " · ".join(parts2) if parts2 else "전년 비교 실적 부족"

    # 3. 자본 효율 (P0-02: 음수 자기자본을 ROE/ROA보다 먼저 판정 — 자본잠식 기업 ROA 우회 차단)
    debt_negative = bool(debt is not None and debt < 0)
    net_loss = bool(net is not None and net <= 0)
    if debt_negative:
        c3: bool | None = False
        eff_txt = f"ROE {roe:.1f}%" if roe is not None else (f"ROA {roa:.1f}%" if roa is not None else "ROE/ROA")
        c3_detail = f"{eff_txt} (⚠ 자기자본 음수·자본잠식으로 자본 효율 제외){period_tag}"
    elif roe is not None:
        if net_loss:
            c3 = False
            c3_detail = f"ROE {roe:.1f}% (비흑자로 제외){period_tag}"
        else:
            c3 = roe >= 5.0
            c3_detail = f"ROE {roe:.1f}% (SEC 10-K 기준 ≥ 5%){period_tag}"
    elif roa is not None:
        c3 = (not net_loss) and (roa >= 5.0)
        c3_detail = f"ROA {roa:.1f}% (ROE 미제공 시 ROA ≥ 5% 보조 기준){period_tag}"
    else:
        c3 = False
        c3_detail = "ROE·ROA 정보 부족"

    # 4. 안정·밸류 (P0-02: 검증된 부채비율 0~250% + 밸류 충족 시에만 통과; 부채비율 미수집은 None으로 분리)
    per_valid = per if (per is not None and per > 0) else None
    pbr_valid = pbr if (pbr is not None and pbr > 0) else None
    val_ok = (per_valid is not None and per_valid <= 35.0) or (pbr_valid is not None and pbr_valid <= 6.0)
    if debt_negative:
        c4: bool | None = False
    elif debt is None:
        c4 = None
    else:
        c4 = bool(0.0 <= debt <= 250.0 and val_ok)

    parts4 = []
    if debt_negative:
        parts4.append("자기자본 음수 (⚠ 자본잠식·자사주 소각 확인)")
    elif debt is None:
        parts4.append("부채비율 미수집 (SEC 10-K 확인 필요 · 4/4 미부여)")
    else:
        parts4.append(f"부채비율 {debt:.0f}%")
    if pbr_valid is not None:
        parts4.append(f"PBR {pbr_valid:.2f}x")
    if per_valid is not None:
        parts4.append(f"PER {per_valid:.1f}x")
    if not parts4:
        parts4.append("부채·밸류 정보 부족")
    c4_detail = " · ".join(parts4)

    checks = [
        {"key": "profit", "label": "흑자 경영", "passed": c1, "detail": c1_detail},
        {"key": "growth", "label": "실적 성장", "passed": c2, "detail": c2_detail},
        {"key": "roe", "label": "자본 효율(ROE/ROA)", "passed": c3, "detail": c3_detail},
        {"key": "health", "label": "안정·밸류", "passed": c4, "detail": c4_detail},
    ]
    return sum(1 for c in checks if c["passed"] is True), checks


def _parse_json_safe(raw: Any, default: Any) -> Any:
    s = str(raw or "").strip()
    if not s:
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def _resolve_us_official_chg(sym: dict[str, Any], close_now: float, bar_date: str) -> float | None:
    sym_cl = float(sym.get("close") or 0.0)
    sym_chg = sym.get("change_pct")
    sym_upd = str(sym.get("updated_at") or "").strip()
    if sym_cl <= 0 or sym_chg is None or close_now <= 0:
        return None
    if bar_date and sym_upd and not db.is_us_quote_date_compatible(bar_date, sym_upd):
        return None
    # P1-01: Tight 0.05% match (cents rounding only) so prior-day quotes never attach to moved bars
    if abs(sym_cl - close_now) / max(sym_cl, close_now) > 0.0005:
        return None
    return round(float(sym_chg), 2)


def run_full_analysis(
    macro_data: dict[str, Any] | None = None,
    db_path: Path = DB_PATH,
    write_outputs: bool = True,
    output_dir: Path | None = None,
    commit_rankings: bool = True,
    run_id: int | None = None,
    active_codes: set[str] | None = None,
) -> dict[str, Any]:
    """us_market.db 전체 미장 종목 일괄 분석 → 스냅샷·색인·64샤드 JSON 생성."""
    with db.get_conn(db_path) as conn:
        sym_rows = [dict(r) for r in conn.execute("SELECT * FROM symbols").fetchall()]
        if active_codes is not None:
            sym_rows = [s for s in sym_rows if str(s["code"]) in active_codes]
        fin_rows = {r["code"]: dict(r) for r in conn.execute("SELECT * FROM financials").fetchall()}
        prof_rows = {r["code"]: dict(r) for r in conn.execute("SELECT * FROM company_profiles").fetchall()}
        cur = conn.execute(
            "SELECT code, trade_date, open, high, low, close, volume FROM daily_ohlcv ORDER BY code, trade_date"
        )
        ohlcv_by_code: dict[str, list[tuple]] = defaultdict(list)
        for row in cur:
            ohlcv_by_code[row[0]].append((row[1], row[2], row[3], row[4], row[5], row[6]))

    logger.info("미장 분석 시작: 심볼 %d개, OHLCV %d개, 재무 %d개", len(sym_rows), len(ohlcv_by_code), len(fin_rows))

    quote_ts_counts: dict[str, int] = defaultdict(int)
    for s in sym_rows:
        u = str(s.get("updated_at") or "").strip().replace("T", " ")[:16]
        if len(u) >= 10:
            quote_ts_counts[u] += 1
    quotes_updated_at = max(quote_ts_counts.items(), key=lambda kv: (kv[1], kv[0]))[0] if quote_ts_counts else ""
    today_iso = datetime.now().strftime("%Y-%m-%d")

    analyzed_all: list[dict[str, Any]] = []
    as_of_counts: dict[str, int] = defaultdict(int)

    for sym in sym_rows:
        code = str(sym["code"])
        raw_bars = ohlcv_by_code.get(code)
        bars = [b for b in raw_bars if str(b[0]) <= today_iso] if raw_bars else []
        if len(bars) < 25:
            continue

        dates = [b[0] for b in bars]
        opens = np.array([b[1] for b in bars], dtype=np.float64)
        highs = np.array([b[2] for b in bars], dtype=np.float64)
        lows = np.array([b[3] for b in bars], dtype=np.float64)
        closes = np.array([b[4] for b in bars], dtype=np.float64)
        volumes = np.array([b[5] for b in bars], dtype=np.float64)

        off_chg = _resolve_us_official_chg(sym, float(closes[-1]), dates[-1])
        tech = analyze_ohlcv_series(
            dates, opens, highs, lows, closes, volumes,
            official_chg_1d=off_chg,
            price_label="종가",
            currency="USD",
        )
        if tech is None:
            continue

        # Preserve exact ROUND_HALF_UP USD decimal precision from analyze_ohlcv_series (guarantees close == chart[-1].c!)
        close_usd = float(tech["close"])
        # Override KRW liquidity flag with USD liquidity thresholds ($5M median 20d dollar volume & $2+ price)
        med20 = float(tech.get("median_tval20") or 0.0)
        is_low_liq = bool(
            med20 < MIN_AVG_TRADING_VALUE_USD
            or int(tech.get("last_vol") or 0) <= 0
            or close_usd < MIN_LIQUID_PRICE_USD
        )
        tech["is_low_liquidity"] = is_low_liq

        as_of_counts[tech["as_of"]] += 1
        is_etf = bool(sym.get("is_etf")) or sym.get("market") == "ETF"
        fin = fin_rows.get(code)
        has_fin_data = bool(
            (not is_etf)
            and fin is not None
            and any(fin.get(k) is not None for k in ("op_income", "net_income", "revenue_yoy", "roe", "roa", "per", "pbr"))
        )
        fin_score, fin_checks = score_us_financials(fin if has_fin_data else None, is_etf=is_etf)
        fin_status = "na_etf" if is_etf else ("collected" if has_fin_data else "uncollected")

        prof_raw = prof_rows.get(code)
        ov_list = _parse_json_safe((prof_raw or {}).get("overview_json"), [])
        consensus = _parse_json_safe((prof_raw or {}).get("consensus_json") or (fin or {}).get("consensus_json"), None)
        if not isinstance(consensus, dict) or not consensus:
            consensus = None
        fin_stmt = _parse_json_safe((fin or {}).get("statement_json"), None)
        if not isinstance(fin_stmt, dict) or not (fin_stmt.get("annual") or fin_stmt.get("quarter")):
            fin_stmt = None

        prof_parsed = None
        raw_ind = _clean_industry_text((prof_raw or {}).get("raw_industry") or sym.get("industry_raw") or "")
        if ov_list or raw_ind or consensus:
            prof_parsed = {
                "raw_industry": raw_ind,
                "products": raw_ind,
                "listing_date": "",
                "ceo": "",
                "homepage": "",
                "region": "USA",
                "overview": ov_list[:3] if isinstance(ov_list, list) else [],
                "live_val": {},
                "consensus": consensus,
            }

        op_declined = bool(
            has_fin_data and fin and fin.get("op_income") is not None and fin.get("op_income_prev") is not None
            and fin["op_income"] < fin["op_income_prev"]
        )
        rev_up_op_down = bool(op_declined and fin and fin.get("revenue_yoy") is not None and fin["revenue_yoy"] > 0)

        analyzed_all.append({
            "code": code,
            "reuters_code": str(sym.get("reuters_code") or code),
            "cik": str(sym.get("cik") or (prof_raw or {}).get("cik") or ""),
            "name": str(sym.get("name") or code),
            "name_en": str(sym.get("name_en") or ""),
            "market": "ETF" if is_etf else str(sym.get("market") or "NASDAQ"),
            "sector": str(sym.get("sector") or "기타"),
            "products": raw_ind[:54],
            "currency": "USD",
            "is_etf": is_etf,
            "is_etn": False,
            "is_spac": False,
            "market_cap": float(sym.get("market_cap") or 0.0),
            "fin_score": fin_score,
            "fin_status": fin_status,
            "fin_period": str(fin.get("fin_period") or "") if (has_fin_data and fin) else "",
            "fin_basis": str(fin.get("fin_basis") or "확정") if (has_fin_data and fin) else "",
            "op_profit_declined": op_declined,
            "rev_up_op_down": rev_up_op_down,
            "fin_checks": fin_checks,
            "fin_metrics": {
                "per": (fin.get("per") if fin and fin.get("per") and fin.get("per") > 0 else None),
                "pbr": (fin.get("pbr") if fin and fin.get("pbr") and fin.get("pbr") > 0 else None),
                "roe": (fin.get("roe") if fin else None),
                "roa": (fin.get("roa") if fin else None),
                "debt_ratio": (fin.get("debt_ratio") if fin else None),
                "revenue_yoy": (fin.get("revenue_yoy") if fin else None),
                "op_income": (fin.get("op_income") if fin else None),
                "net_income": (fin.get("net_income") if fin else None),
                "div_yield": (fin.get("div_yield") if fin else sym.get("dividend_yield")),
            } if (has_fin_data and fin) else {},
            "consensus": consensus,
            "profile": prof_parsed,
            "fin_statement": fin_stmt,
            **tech,
        })

    as_of_date = max(as_of_counts.items(), key=lambda kv: (kv[1], kv[0]))[0] if as_of_counts else today_iso
    for x in analyzed_all:
        x["is_stale"] = bool(x["as_of"] != as_of_date)

    # Liquid US corporate stock pool
    corp_stocks = [
        x for x in analyzed_all
        if not x["is_etf"] and not x["is_stale"] and not x["is_low_liquidity"]
    ]
    corp_eligible_codes = {x["code"] for x in corp_stocks}

    # TAB 1 & 3: TOP 30 / TOP 100 (Financials + Rebound Technicals + Drawdown Depth)
    rebound_pool = [
        x for x in corp_stocks
        if not x.get("has_price_discontinuity")
        and x["rebound_score"] >= 4
        and (x["fin_score"] >= 3 or (x["fin_status"] == "uncollected" and x["rebound_score"] == 5 and x["market_cap"] >= 5_000_000_000))
    ]
    rebound_pool.sort(
        key=lambda x: (
            1 if x["fin_status"] == "collected" else 0,
            x["fin_score"],
            x["rebound_score"],
            0 if x["is_surge"] else 1,
            -x["dd_1y"],
            x["market_cap"],
        ),
        reverse=True,
    )
    top30 = [{**_compact_tab_row(x), "rank": i} for i, x in enumerate(rebound_pool[:30], start=1)]
    top100 = [{**_compact_tab_row(x), "rank": i} for i, x in enumerate(rebound_pool[:100], start=1)]

    # TAB 4: Watch Candidates (Deep drawdown + Strong Financials, rebound 2~3)
    watch_pool = [
        x for x in corp_stocks
        if not x.get("has_price_discontinuity")
        and x["fin_score"] >= 3
        and x["dd_1y"] <= -15.0
        and 2 <= x["rebound_score"] <= 3
    ]
    watch_pool.sort(key=lambda x: (x["fin_score"], -x["dd_1y"], x["market_cap"]), reverse=True)
    watch_candidates = [{**_compact_tab_row(x), "rank": i} for i, x in enumerate(watch_pool[:60], start=1)]

    # TAB 2: Weekly Changes (IN / OUT vs 5 trading days prior)
    prev_date, prev_top30, days_back = db.get_previous_rankings(as_of_date, "top30", target_trading_days=5, db_path=db_path)
    by_code_all = {x["code"]: x for x in analyzed_all}
    weekly_changes: list[dict[str, Any]] = []
    if prev_date is not None:
        cur_codes30 = {x["code"] for x in top30}
        for item in top30:
            pinfo = prev_top30.get(item["code"])
            if pinfo is None:
                item["delta_badge"] = "IN"
                item["delta_rank"] = None
                weekly_changes.append({**item, "change_kind": "IN"})
            else:
                d = pinfo["rank"] - item["rank"]
                item["delta_badge"] = f"+{d}" if d > 0 else (str(d) if d < 0 else "—")
                item["delta_rank"] = d
        for code, pinfo in sorted(prev_top30.items(), key=lambda kv: kv[1]["rank"]):
            if code not in cur_codes30:
                base = _compact_tab_row(by_code_all[code]) if code in by_code_all else {
                    "code": code, "name": pinfo["name"], "market": pinfo["market"], "sector": pinfo["sector"],
                    "close": pinfo["close"], "change_1d": 0.0, "ret_1w": 0.0, "dd_5y": 0.0, "dd_1y": 0.0,
                    "dd_6m": 0.0, "dd_3m": 0.0, "dd_1m": 0.0, "fin_score": pinfo["fin_score"],
                    "fin_status": "uncollected", "rebound_score": pinfo["rebound_score"],
                    "is_confirmed": False, "is_surge": False, "is_weak": False, "is_low_liquidity": True,
                }
                base.update({"rank": pinfo["rank"], "delta_badge": "OUT", "delta_rank": None, "change_kind": "OUT"})
                weekly_changes.append(base)
        weekly_compare_status = "ready"
        weekly_compare_note = f"{prev_date} ({days_back}거래일 전 TOP 30 확정 명단 대비)"
    else:
        for item in top30:
            item["delta_badge"] = "—"
            item["delta_rank"] = None
        weekly_compare_status = "waiting"
        weekly_compare_note = f"첫 기준일 {as_of_date} · 과거 확정 명단 축적 후 IN/OUT 비교 시작"

    for item in top100:
        item.setdefault("delta_badge", "—")
    for item in watch_candidates:
        item["delta_badge"] = "—"

    # Sector Heatmap (US GICS Korean sectors with >= 5 stocks)
    sec_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for x in corp_stocks:
        sec_buckets[x["sector"]].append(x)
    sectors = []
    for sec_name, members in sec_buckets.items():
        if len(members) < 5 or sec_name == "기타":
            continue
        chg_vals = [m["change_1d"] for m in members if m.get("change_1d") is not None]
        w_vals = [m["ret_1w"] for m in members if m.get("ret_1w") is not None]
        avg_1d = round(float(np.mean(chg_vals)), 2) if chg_vals else 0.0
        avg_1w = round(float(np.mean(w_vals)), 2) if w_vals else 0.0
        confirmed_cnt = sum(1 for m in members if m["is_confirmed"])
        top_rep = max(members, key=lambda m: (m["rebound_score"], m["fin_score"], m["market_cap"]))
        sectors.append({
            "sector": sec_name,
            "count": len(members),
            "avg_1d": avg_1d,
            "avg_1w": avg_1w,
            "confirmed_count": confirmed_cnt,
            "leader_code": top_rep["code"],
            "leader_name": top_rep["name"],
            "leader_rebound": top_rep["rebound_score"],
        })
    sectors.sort(key=lambda s: (s["avg_1w"], s["confirmed_count"]), reverse=True)

    # TAB 5: US Weekly Surge (+15% 1W liquid stocks)
    liquid_surge_base = [
        x for x in corp_stocks
        if not x.get("has_price_discontinuity") and x.get("ret_1w") is not None
    ]
    surge_pool = [x for x in liquid_surge_base if x.get("ret_1w_raw", x["ret_1w"]) >= SURGE_1W_PCT]
    surge_threshold = SURGE_1W_PCT
    if len(surge_pool) < 10:
        surge_pool = [x for x in liquid_surge_base if x.get("ret_1w_raw", x["ret_1w"]) >= 10.0]
        surge_threshold = 10.0
    surge_pool.sort(
        key=lambda x: (x.get("ret_1w_raw", x["ret_1w"]), x["median_tval20"], x["avg_tval20"]),
        reverse=True,
    )
    top30_delta = {x["code"]: x.get("delta_badge", "—") for x in top30}
    weekly_surge = []
    for idx_s, x in enumerate(surge_pool, start=1):
        row = _compact_tab_row(x)
        row["rank"] = idx_s
        row["delta_badge"] = top30_delta.get(x["code"], "—")
        row["median_tval20_m"] = round(x["median_tval20"] / 1_000_000.0, 1)
        row["market_cap_b"] = round(x["market_cap"] / 1_000_000_000.0, 1)
        weekly_surge.append(row)

    surge_sec_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for x in surge_pool:
        sn = x.get("sector") or ""
        if sn and sn != "기타":
            surge_sec_map[sn].append(x)
    surge_sectors = sorted(
        [
            {
                "sector": sec,
                "count": len(mems),
                "avg_1w": round(float(np.mean([m["ret_1w"] for m in mems])), 1),
                "leader_code": max(mems, key=lambda m: (m["median_tval20"], m["ret_1w"]))["code"],
                "leader_name": max(mems, key=lambda m: (m["median_tval20"], m["ret_1w"]))["name"],
            }
            for sec, mems in surge_sec_map.items()
        ],
        key=lambda s: (s["count"], s["avg_1w"]),
        reverse=True,
    )[:6]

    # TAB 6: US ETF Rebound
    etf_rebound_raw = sorted(
        [
            x for x in analyzed_all
            if x["is_etf"] and not x["is_stale"] and not x.get("has_price_discontinuity")
            and int(x.get("last_vol") or 0) > 0 and x["rebound_score"] >= 4
        ],
        key=lambda x: (x["rebound_score"], x["avg_tval20"]),
        reverse=True,
    )[:25]
    etf_rebound = [{**_compact_tab_row(x), "rank": i, "delta_badge": "—"} for i, x in enumerate(etf_rebound_raw, start=1)]

    # Summary stats (P0-E: separate fresh_market_counts excluding is_stale=True so stale-only exchange cannot pass promotion!)
    market_counts: dict[str, int] = defaultdict(int)
    fresh_market_counts: dict[str, int] = defaultdict(int)
    for x in analyzed_all:
        market_counts[x["market"]] += 1
        if not x.get("is_stale"):
            fresh_market_counts[x["market"]] += 1
    confirmed_total = sum(1 for x in corp_stocks if x["is_confirmed"])
    surge_total = sum(1 for x in corp_stocks if x["is_surge"])
    fin3_reb5 = sum(1 for x in corp_stocks if x["fin_score"] >= 3 and x["rebound_score"] == 5)
    fin4_reb5 = sum(1 for x in corp_stocks if x["fin_score"] == 4 and x["rebound_score"] == 5)

    # Compact searchable index for all US stocks + ETFs
    analyzed_sorted = sorted(
        analyzed_all,
        key=lambda x: (0 if x["is_etf"] else 1, x["fin_score"], x["rebound_score"], x["market_cap"]),
        reverse=True,
    )
    all_compact = []
    for idx, x in enumerate(analyzed_sorted, start=1):
        all_compact.append({
            "rank": idx,
            "code": x["code"],
            "reuters_code": x["reuters_code"],
            "name": x["name"],
            "name_en": x["name_en"],
            "market": x["market"],
            "sector": x["sector"],
            "products": x.get("products", ""),
            "currency": "USD",
            "is_etf": x["is_etf"],
            "is_etn": False,
            "is_corp_eligible": x["code"] in corp_eligible_codes,
            "close": x["close"],
            "change_1d": x["change_1d"],
            "change_source": x.get("change_source", "ohlcv"),
            "ret_1w": x["ret_1w"],
            "dd_5y": x["dd_5y"],
            "dd_1y": x["dd_1y"],
            "dd_6m": x["dd_6m"],
            "dd_3m": x["dd_3m"],
            "dd_1m": x["dd_1m"],
            "bars_count": x["bars_count"],
            "has_5y": x["has_5y"],
            "has_1y": x["has_1y"],
            "fin_score": x["fin_score"],
            "fin_status": x["fin_status"],
            "rebound_score": x["rebound_score"],
            "is_confirmed": x["is_confirmed"],
            "is_surge": x["is_surge"],
            "is_weak": x["is_weak"],
            "is_low_liquidity": x["is_low_liquidity"],
            "is_stale": x["is_stale"],
            "has_price_discontinuity": x.get("has_price_discontinuity", False),
            "as_of": x["as_of"],
            "rsi14": x["rsi14"],
            "vol_ratio": x["vol_ratio"],
            "market_cap_b": round(x["market_cap"] / 1_000_000_000.0, 2),
            "median_tval20_m": round(x["median_tval20"] / 1_000_000.0, 1),
            "delta_badge": top30_delta.get(x["code"], "—"),
        })

    mkt_sec_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for x in analyzed_all:
        sec_n = str(x.get("sector") or "").strip()
        mkt_n = str(x.get("market") or "").strip()
        if sec_n:
            mkt_sec_counts["ALL"][sec_n] += 1
            if mkt_n:
                mkt_sec_counts[mkt_n][sec_n] += 1

    now_kst_dt = datetime.now()
    eff_run_id = int(run_id) if (run_id is not None and int(run_id) > 0) else 1
    release_tag = f"run{eff_run_id}_{now_kst_dt.strftime('%Y%m%d%H%M%S')}"

    snapshot = {
        "meta": {
            "market_desk": "us",
            "currency": "USD",
            "run_id": eff_run_id,
            "release_tag": release_tag,
            "generated_at": now_kst_dt.strftime("%Y-%m-%d %H:%M KST"),
            "as_of_date": as_of_date,
            "quotes_updated_at": quotes_updated_at,
            "is_intraday_snapshot": False,
            "prev_compare_date": prev_date or "비교 대기",
            "weekly_compare_status": weekly_compare_status,
            "weekly_compare_note": weekly_compare_note,
            "total_symbols_db": len(sym_rows),
            "analyzed_count": len(analyzed_all),
            "corp_liquid_count": len(corp_stocks),
            "market_counts": dict(market_counts),
            "fresh_market_counts": dict(fresh_market_counts),
            "market_sector_counts": {k: dict(v) for k, v in mkt_sec_counts.items()},
            "confirmed_5_5_count": confirmed_total,
            "fin_and_rebound_count": fin3_reb5,
            "fin4_and_rebound5_exact": fin4_reb5,
            "surge_warn_count": surge_total,
            "weekly_surge_count": len(weekly_surge),
            "weekly_surge_threshold": surge_threshold,
            "surge_sectors": surge_sectors,
            "fin_collected_count": len(fin_rows),
            "profiles_collected_count": len(prof_rows),
        },
        "macro": macro_data or {"updated_at": "", "indices": [], "breadth": {}, "fear_greed": {}},
        "sectors": sectors,
        "tabs": {
            "top30": top30,
            "weekly_surge": weekly_surge,
            "weekly_changes": weekly_changes,
            "top100": top100,
            "watch_candidates": watch_candidates,
            "etf_rebound": etf_rebound,
        },
    }

    if write_outputs:
        target_dir = output_dir if output_dir is not None else LATEST_DIR
        target_dir.mkdir(parents=True, exist_ok=True)
        for item in by_code_all.values():
            item["release_tag"] = release_tag
        featured_codes = {
            x["code"]
            for grp in (top30, top100, watch_candidates, weekly_changes, etf_rebound, weekly_surge)
            for x in grp
        }
        featured_details = {cd: by_code_all[cd] for cd in featured_codes if cd in by_code_all}
        db.atomic_write_json(target_dir / "snapshot.json", snapshot)
        db.atomic_write_json(target_dir / "stocks_index.json", {
            "as_of_date": as_of_date,
            "release_tag": release_tag,
            "count": len(all_compact),
            "items": all_compact,
        })
        db.atomic_write_json(target_dir / "featured_details.json", featured_details)

        shards: dict[str, dict[str, Any]] = {f"{i:02d}": {} for i in range(64)}
        for code, detail in by_code_all.items():
            shards[detail_bucket(code)][code] = detail
        details_dir = target_dir / "details"
        if details_dir.exists():
            shutil.rmtree(details_dir)
        details_dir.mkdir(parents=True, exist_ok=True)
        for bucket, payload in shards.items():
            db.atomic_write_json(details_dir / f"{bucket}.json", payload)

    logger.info(
        "미장 분석 완료: 전체 %d개 (NASDAQ %d · NYSE %d · ETF %d), 5/5 충족 %d개, 쓰기=%s",
        len(analyzed_all),
        market_counts.get("NASDAQ", 0),
        market_counts.get("NYSE", 0),
        market_counts.get("ETF", 0),
        confirmed_total,
        write_outputs,
    )
    return snapshot
