"""analyzer.py — 3,000+ 국장 전종목 낙폭 · 재무(4/4) · 반등신호(5/5) · 섹터 히트맵 분석 엔진."""
from __future__ import annotations

import hashlib
import json
import logging
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from .config import DATA_DIR, DB_PATH, LATEST_DIR, MIN_AVG_TRADING_VALUE_KRW, SURGE_1W_PCT
from . import db

logger = logging.getLogger(__name__)


def _ema(arr: np.ndarray, span: int) -> np.ndarray:
    alpha = 2.0 / (span + 1.0)
    out = np.empty_like(arr, dtype=np.float64)
    out[0] = arr[0]
    for i in range(1, len(arr)):
        out[i] = alpha * arr[i] + (1.0 - alpha) * out[i - 1]
    return out


def _rsi(closes: np.ndarray, period: int = 14) -> np.ndarray:
    n = len(closes)
    out = np.full(n, 50.0, dtype=np.float64)
    if n <= period:
        return out
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = np.mean(gains[:period])
    avg_loss = np.mean(losses[:period])
    # Codex 6.3 R2 P1-9: Store initial Wilder RSI at index `period` (15th bar) instead of leaving default 50.0
    if avg_loss == 0:
        out[period] = 100.0 if avg_gain > 0 else 50.0
    else:
        out[period] = 100.0 - (100.0 / (1.0 + (avg_gain / avg_loss)))
    for i in range(period, n - 1):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        if avg_loss == 0:
            out[i + 1] = 100.0 if avg_gain > 0 else 50.0
        else:
            rs = avg_gain / avg_loss
            out[i + 1] = 100.0 - (100.0 / (1.0 + rs))
    return out


def _drawdown_pct(close_now: float, highs: np.ndarray, window: int) -> float:
    seg = highs[-window:] if len(highs) >= window else highs
    peak = float(np.max(seg)) if len(seg) else close_now
    if peak <= 0:
        return 0.0
    dd = ((close_now - peak) / peak) * 100.0
    return round(min(0.0, dd), 1)


def score_financials(fin: dict[str, Any] | None, is_etf: bool = False) -> tuple[int, list[dict[str, Any]]]:
    """4가지 재무 건전성·수익성·성장성·밸류 체크리스트 (0~4점)."""
    if is_etf:
        return 0, [
            {"key": "etf", "label": "ETF/ETN 상품", "passed": None, "detail": "개별 기업 재무제표 대상 아님 (지수·테마 추종 상품)"}
        ]
    if not fin:
        return 0, [
            {"key": "profit", "label": "흑자 경영", "passed": None, "detail": "재무 데이터 미수집 (0점 불합격과 구분)"},
            {"key": "growth", "label": "실적 성장", "passed": None, "detail": "재무 데이터 미수집"},
            {"key": "roe", "label": "자본 효율(ROE)", "passed": None, "detail": "재무 데이터 미수집"},
            {"key": "health", "label": "안정·밸류", "passed": None, "detail": "재무 데이터 미수집"},
        ]

    op = fin.get("op_income")
    op_prev = fin.get("op_income_prev")
    net = fin.get("net_income")
    rev_yoy = fin.get("revenue_yoy")
    roe = fin.get("roe")
    debt = fin.get("debt_ratio")
    per = fin.get("per")
    pbr = fin.get("pbr")
    period = str(fin.get("fin_period") or "").strip()
    raw_basis = str(fin.get("fin_basis") or "").strip()
    basis = raw_basis if period else "기간 미확인"
    stale_fin = False
    if len(period) >= 4 and period[:4].isdigit():
        if int(period[:4]) <= datetime.now().year - 3:
            stale_fin = True
    stale_note = " · 과거 결산기 주의" if stale_fin else ""
    period_tag = f" ({period} {basis}{stale_note})" if period else " (기간 미확인)"

    # 1. 흑자 경영 (영업이익 > 0 AND 순이익 > 0)
    c1 = (op is not None and op > 0) and (net is not None and net > 0)
    c1_detail = (
        f"영업이익 {op:,}억 · 순이익 {net:,}억{period_tag}"
        if op is not None and net is not None
        else "연간 손익 정보 부족"
    )

    # 2. 실적 성장 (매출 YoY > 0% OR 영업이익 증가 — 단, 매출 증가·영업이익 감소 괴리는 명시 경고)
    op_grow = op is not None and op_prev is not None and op > op_prev
    op_declined = op is not None and op_prev is not None and op < op_prev
    rev_grow = rev_yoy is not None and rev_yoy > 0
    c2 = bool(rev_grow or op_grow)
    parts2 = []
    if rev_yoy is not None:
        parts2.append(f"매출 YoY {rev_yoy:+.1f}%")
    if op is not None and op_prev is not None:
        diff = op - op_prev
        parts2.append(f"영업이익 {op_prev:,}→{op:,}억 ({diff:+,}억)")
    if rev_grow and op_declined:
        parts2.append("⚠ 매출 증가·영업이익 감소")
    c2_detail = " · ".join(parts2) if parts2 else "전년 비교 실적 부족"

    # 3. 자본 효율 (ROE >= 5% — 자본잠식 · 순손실 · 순이익 0억 · 저수익 사유를 정확히 분리)
    debt_negative = bool(debt is not None and debt < 0)
    net_loss = bool(net is not None and net < 0)
    net_zero = bool(net is not None and net == 0)
    if roe is None:
        c3 = False
        c3_detail = "ROE 정보 부족"
    elif debt_negative:
        c3 = False
        c3_detail = f"ROE {roe:.1f}% (⚠ 자본잠식·음수 자기자본으로 제외){period_tag}"
    elif net_loss:
        c3 = False
        c3_detail = f"ROE {roe:.1f}% (당기순손실로 제외){period_tag}"
    elif net_zero:
        c3 = False
        c3_detail = f"ROE {roe:.1f}% (순이익 0억·비흑자로 제외){period_tag}"
    else:
        c3 = roe >= 5.0
        c3_detail = f"ROE {roe:.1f}% (기준 ≥ 5%){period_tag}"

    # 4. 재무 건전성 & 적정 밸류 (0 <= 부채비율 <= 200% AND (PBR <= 3.5 OR 0 < PER <= 25))
    # Codex 6.3 P1: 음수 부채비율(자본잠식)은 안정 통과 불가!
    per_valid = per if (per is not None and per > 0) else None
    pbr_valid = pbr if (pbr is not None and pbr > 0) else None
    debt_ok = (debt is not None and 0.0 <= debt <= 200.0)
    val_ok = (pbr_valid is not None and pbr_valid <= 3.5) or (per_valid is not None and per_valid <= 25.0)
    if debt_negative:
        c4 = False
    elif debt is None:
        c4 = (pbr_valid is not None and pbr_valid <= 2.5) and (per_valid is not None and per_valid <= 20.0)
    else:
        c4 = bool(debt_ok and val_ok)
    parts4 = []
    if debt_negative:
        parts4.append(f"부채비율 {debt:.0f}% (⚠ 자본잠식 주의)")
    elif debt is not None:
        parts4.append(f"부채비율 {debt:.0f}%")
    else:
        parts4.append("부채비율 N/A")
    if pbr_valid is not None:
        parts4.append(f"PBR {pbr_valid:.2f}x")
    if per_valid is not None:
        parts4.append(f"PER {per_valid:.1f}x")
    if pbr_valid is None and per_valid is None:
        parts4.append("연간 PER·PBR 미산출")
    c4_detail = " · ".join(parts4) if parts4 else "부채·밸류 정보 부족"

    checks = [
        {"key": "profit", "label": "흑자 경영", "passed": c1, "detail": c1_detail},
        {"key": "growth", "label": "실적 성장", "passed": c2, "detail": c2_detail},
        {"key": "roe", "label": "자본 효율(ROE)", "passed": c3, "detail": c3_detail},
        {"key": "health", "label": "안정·밸류", "passed": c4, "detail": c4_detail},
    ]
    return sum(1 for c in checks if c["passed"]), checks


def _resolve_official_chg_1d(sym: dict[str, Any] | Any, close_now: float, bar_date: str = "") -> float | None:
    """symbols.change_pct(KRX 정규장 전일 종가 기준)가 일봉 최종가·거래일과 정합 시 공식 기준값 반환.

    Codex 6.3 R4 P1-1: 누락(None), 거래일 불일치, 장 시작 직후 거래량 0주 0.00% 오시세를 차단합니다.
    """
    try:
        sym_close = int(sym["close"] or 0)
        sym_chg = sym["change_pct"]
        sym_vol = int(sym["volume"] or 0) if "volume" in sym.keys() else 1
        sym_upd = str(sym["updated_at"] or "").strip() if "updated_at" in sym.keys() else ""
    except Exception:
        return None
    if sym_close <= 0 or sym_chg is None or close_now <= 0:
        return None
    if bar_date and sym_upd:
        if not db.is_quote_date_compatible_for_bar(bar_date, sym_upd):
            return None
    # Codex 6.3 R5 P1-B: Require exact close match so a moved live/intraday price never reuses a stale official %
    if sym_close != int(round(close_now)):
        return None
    chg_f = float(sym_chg)
    # Guard 09:01 zero-volume stale 0.00% quote when daily OHLCV already traded at a different price
    if sym_vol == 0 and chg_f == 0.0 and sym_close != int(round(close_now)):
        return None
    return round(chg_f, 2)


def analyze_ohlcv_series(
    dates: list[str],
    opens: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    closes: np.ndarray,
    volumes: np.ndarray,
    official_chg_1d: float | None = None,
    price_label: str = "종가",
    currency: str = "KRW",
) -> dict[str, Any] | None:
    """단일 종목의 일봉 시계열에서 낙폭 · 1주 수익률 · 반등신호 5/5 · 차트 스냅샷 계산.

    Codex 6.3 R2 P0-1: official_chg_1d(KRX 공식 기준 등락률)를 기술적 점수(r4)와 차트 최신 봉 산출 전에
    일관되게 적용해 드로어·차트·반등 순위 간 괴리를 제거합니다.
    """
    n = len(closes)
    if n < 25:
        return None

    close_now = float(closes[-1])
    if close_now <= 0:
        return None

    # Daily change (prefer official KRX change_pct; Codex 6.3 R5/R6 P0-B & P1-1: check exact unrounded >±35% BEFORE rounding!)
    prev_close = float(closes[-2])
    raw_chg_1d_exact = ((close_now - prev_close) / prev_close) * 100.0 if prev_close > 0 else 0.0
    raw_chg_1d = round(raw_chg_1d_exact, 2)
    if official_chg_1d is not None:
        chg_1d: float | None = round(float(official_chg_1d), 2)
        change_source = "official"
    elif prev_close > 0 and abs(raw_chg_1d_exact) > 35.0:
        chg_1d = None
        change_source = "held"
    else:
        chg_1d = raw_chg_1d
        change_source = "ohlcv"

    # 1-week (5 trading days) return (keep raw float for strict threshold checks before rounding)
    idx_1w = max(0, n - 6)
    c_1w = float(closes[idx_1w])
    ret_1w_raw = ((close_now - c_1w) / c_1w) * 100.0 if c_1w > 0 else 0.0
    ret_1w = round(ret_1w_raw, 1)

    # 3-day return for sharp-spike detection
    c_3d = float(closes[max(0, n - 4)])
    ret_3d_raw = ((close_now - c_3d) / c_3d) * 100.0 if c_3d > 0 else 0.0
    ret_3d = round(ret_3d_raw, 1)

    # Codex 6.3 R4 P0-C & P1-8: Scan entire history for the latest unadjusted jump (>±35%).
    # - Within recent 60 bars -> hold period returns/RSI/score & suppress chart indicators.
    # - Older than 60 bars -> re-seed Wilder RSI & MACD cleanly from post-jump segment so ancient jumps never pollute RSI=97.7!
    last_disc_idx = -1
    for k_i in range(1, n):
        pc = float(closes[k_i - 1])
        cc = float(closes[k_i])
        if pc > 0:
            day_r = ((cc - pc) / pc) * 100.0
            if day_r > 35.0 or day_r < -35.0:
                last_disc_idx = k_i
    has_price_discontinuity = bool(last_disc_idx >= max(1, n - 60))

    # High drawdowns (5Y, 1Y, 6M, 3M, 1M)
    dd_5y = _drawdown_pct(close_now, highs, 1250)
    dd_1y = _drawdown_pct(close_now, highs, 250)
    dd_6m = _drawdown_pct(close_now, highs, 125)
    dd_3m = _drawdown_pct(close_now, highs, 63)
    dd_1m = _drawdown_pct(close_now, highs, 21)

    # Moving averages (Codex 6.3 R8 P2-2: Return None for ma60 when <60 bars instead of copying ma20!)
    ma5 = float(np.mean(closes[-5:]))
    ma20 = float(np.mean(closes[-20:]))
    ma60: float | None = float(np.mean(closes[-60:])) if n >= 60 else None
    ma20_prev5 = float(np.mean(closes[-25:-5])) if n >= 25 else ma20

    # MACD (12, 26, 9) & RSI(14) — re-seed cleanly after any historical discontinuity > 60 bars ago
    seed_idx = last_disc_idx if (0 < last_disc_idx < n - 60) else 0
    closes_clean = closes[seed_idx:]
    ema12 = _ema(closes_clean, 12)
    ema26 = _ema(closes_clean, 26)
    macd_line = ema12 - ema26
    signal_line = _ema(macd_line, 9)
    hist = macd_line - signal_line
    hist_now = float(hist[-1])
    hist_prev = float(hist[-4]) if len(hist) >= 5 else float(hist[0])

    # RSI 14
    rsi_arr = np.full(n, 50.0, dtype=np.float64)
    rsi_arr[seed_idx:] = _rsi(closes_clean, 14)
    rsi_now = float(rsi_arr[-1])
    rsi_prev5 = float(rsi_arr[-6]) if n >= 6 else rsi_now

    # Volume momentum & liquidity risk metrics (compare BEFORE rounding!)
    vol5 = float(np.mean(volumes[-5:]))
    vol20 = float(np.mean(volumes[-20:]))
    vol_ratio_raw = (vol5 / vol20) if vol20 > 0 else 0.0
    vol_ratio = round(vol_ratio_raw, 2)
    tval20_arr = closes[-20:] * volumes[-20:]
    avg_tval20 = float(np.mean(tval20_arr))
    median_tval20 = float(np.median(tval20_arr))
    zero_vol_days_20d = int(np.sum(volumes[-20:] <= 0))
    last_vol = int(volumes[-1])
    is_low_liquidity = bool(median_tval20 < 500_000_000 or last_vol <= 0 or close_now < 1000)

    # Higher-low structure & 1M recovery
    low_recent10 = float(np.min(lows[-10:]))
    low_prior20 = float(np.min(lows[-30:-10])) if n >= 30 else float(np.min(lows[:-10]))
    low_20 = float(np.min(lows[-20:]))
    bounce_from_20low = ((close_now - low_20) / low_20) * 100.0 if low_20 > 0 else 0.0
    higher_low_ok = bool(low_recent10 >= low_prior20 * 0.99 and bounce_from_20low >= 3.0)
    near_1m_high_ok = bool(dd_1m >= -5.0 and ret_1w > 0)

    # ── 5가지 기술적 조건 체크 (수익률 보장이 아닌 스크리닝 기준) ────────────
    from decimal import Decimal, ROUND_HALF_UP

    is_usd = str(currency or "KRW").upper() == "USD"
    ma_dec = 4 if (is_usd and abs(float(closes[-1])) < 1.0) else (2 if is_usd else 1)

    def _px_out(v: float) -> int | float:
        if not is_usd:
            return int(v)
        fv = float(v)
        q = Decimal("0.0001") if abs(fv) < 1.0 else Decimal("0.01")
        return float(Decimal(str(fv)).quantize(q, rounding=ROUND_HALF_UP))

    def _ma_out_window(arr_slice: np.ndarray) -> float:
        if not is_usd:
            return round(float(np.mean(arr_slice)), 1)
        # P1-A: Exact Decimal mean + ROUND_HALF_UP so 259.665 -> 259.67 (no binary-float midpoint drift!)
        s_dec = sum((Decimal(str(float(x))) for x in arr_slice), Decimal("0"))
        avg_dec = s_dec / Decimal(len(arr_slice))
        q = Decimal("0.0001") if ma_dec == 4 else Decimal("0.01")
        return float(avg_dec.quantize(q, rounding=ROUND_HALF_UP))

    ma5_disp = _ma_out_window(closes[-5:])
    ma20_disp = _ma_out_window(closes[-20:])
    ma60_disp = _ma_out_window(closes[-60:]) if n >= 60 else None
    close_disp = _px_out(close_now)

    # 1) 단기 추세 회복: 종가(장중 시 장중가) > MA20 AND (MA5 >= MA20*0.995 OR MA20 상승 전환)
    r1 = (close_now > ma20) and (ma5 >= ma20 * 0.995 or ma20 >= ma20_prev5)
    if is_usd:
        def _fmt_usd_px(v: float) -> str:
            return f"${v:,.4f}" if ma_dec == 4 else f"${v:,.2f}"
        # P1-B: Format r1_detail using exact ROUND_HALF_UP display values matching close & chart[-1]!
        r1_detail = f"{price_label} {_fmt_usd_px(float(close_disp))} · 5일선 {_fmt_usd_px(ma5_disp)} · 20일선 {_fmt_usd_px(ma20_disp)}"
    else:
        r1_detail = f"{price_label} {int(close_now):,}원 · 5일선 {int(ma5):,}원 · 20일선 {int(ma20):,}원"

    # 2) MACD 모멘텀: 히스토그램 > 0 OR 3거래일 전 대비 개선되며 MACD선 상승
    r2 = (hist_now > 0) or (hist_now > hist_prev and macd_line[-1] > macd_line[-5])
    r2_tag = "양수 유지" if hist_now > 0 else ("음수 구간 개선" if r2 else "약세")
    r2_detail = (
        f"MACD 히스토그램 {hist_now:+.2f} (3일 전 {hist_prev:+.2f} · {r2_tag})"
        if is_usd
        else f"MACD 히스토그램 {hist_now:+.1f} (3일 전 {hist_prev:+.1f} · {r2_tag})"
    )

    # 3) RSI 중립~강세 구간: RSI 38~74 구간이면서 5일 전 대비 상승 또는 50 상회
    r3 = (38.0 <= rsi_now <= 74.0) and (rsi_now >= rsi_prev5 or rsi_now >= 50.0)
    r3_detail = f"일봉 RSI(14) {rsi_now:.1f} (5일 전 {rsi_prev5:.1f})"

    # 4) 거래량 비율: 비교는 반올림 전 원값(>= 1.05)으로 엄격 수행 + 기준 등락률(KRX 공식 정합) 일관 반영
    price_dir_ok = (ret_1w >= 0.0) or (chg_1d is not None and chg_1d > 0.0)
    r4 = (vol_ratio_raw >= 1.05) and price_dir_ok
    if 1.04 <= vol_ratio_raw < 1.05:
        vol_ratio_txt = f"{vol_ratio_raw:.4f}배 (기준 1.0500 미만)"
    else:
        vol_ratio_txt = f"{vol_ratio:.2f}배"
    r4_fail_note = " · 주간·당일 상승 미충족" if (vol_ratio_raw >= 1.05 and not price_dir_ok) else ""
    if is_usd:
        if median_tval20 >= 1_000_000_000:
            tval_txt = f"${median_tval20 / 1_000_000_000:.2f}B"
        elif median_tval20 >= 1_000_000:
            tval_txt = f"${median_tval20 / 1_000_000:.1f}M"
        elif median_tval20 >= 1_000:
            tval_txt = f"${median_tval20 / 1_000:.0f}K"
        else:
            tval_txt = f"${median_tval20:,.0f}"
        r4_detail = (
            f"최근 5일 거래량 = 20일 평균 대비 {vol_ratio_txt} "
            f"(20일 추정 거래대금 중앙값 {tval_txt}{r4_fail_note})"
        )
    else:
        r4_detail = (
            f"최근 5일 거래량 = 20일 평균 대비 {vol_ratio_txt} "
            f"(20일 추정 거래대금 중앙값 {int(median_tval20 // 100_000_000):,}억{r4_fail_note})"
        )

    # 5) 저점 높이기(Higher Low) 또는 1M 고점 재접근(-5% 이내) — 어떤 경로로 충족됐는지 구분 표시
    r5 = higher_low_ok or near_1m_high_ok
    r5_mode = (
        "저점 높이기+고점 재접근"
        if (higher_low_ok and near_1m_high_ok)
        else ("저점 높이기 충족" if higher_low_ok else ("1M 고점 재접근(저점 미상승)" if near_1m_high_ok else "미충족"))
    )
    r5_detail = f"{r5_mode} · 20일 저점 대비 +{bounce_from_20low:.1f}% · 1M {dd_1m:.0f}%"

    if has_price_discontinuity:
        # Codex 6.3 R2 P0-2: 가격 불연속(감자·병합·권리락·거래재개 ±35%↑) 종목은 왜곡된 기간 수익률·기술 점수 산출 보류
        hold_msg = "기준가 급변동(감자·병합·거래재개 등)으로 산출 보류"
        rebound_checks = [
            {"key": "ma", "label": "단기 이평선 상회", "passed": None, "detail": hold_msg},
            {"key": "macd", "label": "MACD 모멘텀 개선", "passed": None, "detail": hold_msg},
            {"key": "rsi", "label": "일봉 RSI 중립~강세", "passed": None, "detail": hold_msg},
            {"key": "vol", "label": "거래량 비율 1.05x+", "passed": None, "detail": hold_msg},
            {"key": "hl", "label": "저점 유지·1M 고점 근접", "passed": None, "detail": hold_msg},
        ]
        rebound_score = 0
        is_surge = False
        surge_reason = ""
        is_weak = False
        higher_low_ok = False
        out_ret_1w: float | None = None
        out_ret_1w_raw: float | None = None
        out_ret_3d: float | None = None
        out_rsi14: float | None = None
    else:
        rebound_checks = [
            {"key": "ma", "label": "단기 이평선 상회", "passed": bool(r1), "detail": r1_detail},
            {"key": "macd", "label": "MACD 모멘텀 개선", "passed": bool(r2), "detail": r2_detail},
            {"key": "rsi", "label": "일봉 RSI 중립~강세", "passed": bool(r3), "detail": r3_detail},
            {"key": "vol", "label": "거래량 비율 1.05x+", "passed": bool(r4), "detail": r4_detail},
            {"key": "hl", "label": "저점 유지·1M 고점 근접", "passed": bool(r5), "detail": r5_detail},
        ]
        rebound_score = sum(1 for c in rebound_checks if c["passed"])
        is_surge_1w = bool(ret_1w_raw >= SURGE_1W_PCT)
        is_surge_3d = bool(ret_3d_raw >= 12.0)
        is_surge = bool(is_surge_1w or is_surge_3d)
        surge_reason = "1w" if is_surge_1w else ("3d" if is_surge_3d else "")
        is_weak = bool(rebound_score <= 2 and dd_3m <= -15.0)
        out_ret_1w = ret_1w
        out_ret_1w_raw = ret_1w_raw
        out_ret_3d = ret_3d
        out_rsi14 = round(rsi_now, 1)

    # Compact last 60-day chart points for slide-over drawer
    tail = min(60, n)
    chart_series = []
    start_idx = n - tail

    for i in range(start_idx, n):
        pt: dict[str, Any] = {
            "d": dates[i],
            "o": _px_out(opens[i]),
            "h": _px_out(highs[i]),
            "l": _px_out(lows[i]),
            "c": _px_out(closes[i]),
            "v": int(volumes[i]),
        }
        # Codex 6.3 R3/R6/R7 & US P1-A: Compute post-jump MAs strictly after ma_seed so chart[-1] and top-level ma5/20/60 match 100%!
        ma_seed = last_disc_idx if last_disc_idx > 0 else 0
        if i >= ma_seed + 4:
            pt["m5"] = _ma_out_window(closes[i - 4: i + 1])
        elif ma_seed == 0:
            pt["m5"] = _ma_out_window(closes[0: i + 1])
        if i >= ma_seed + 19:
            pt["m20"] = _ma_out_window(closes[i - 19: i + 1])
        elif ma_seed == 0:
            pt["m20"] = _ma_out_window(closes[0: i + 1])
        if i >= ma_seed + 59:
            pt["m60"] = _ma_out_window(closes[i - 59: i + 1])
        if (not has_price_discontinuity) and i >= ma_seed + 14:
            pt["r"] = round(float(rsi_arr[i]), 1)
        chart_series.append(pt)
    # Codex 6.3 R2 P0-1: Embed reconciled official KRX daily % on the latest bar so chart readout matches header exactly
    if chart_series and official_chg_1d is not None:
        chart_series[-1]["chg"] = chg_1d

    # Codex 6.3 R7/R8 P2-2 & US P1-A: Top-level MA5/MA20/MA60 use exact same post-discontinuity bar thresholds as chart[-1]!
    if last_disc_idx > 0:
        post_disc_bars = n - last_disc_idx
        out_ma5 = ma5_disp if post_disc_bars >= 5 else None
        out_ma20 = ma20_disp if post_disc_bars >= 20 else None
        out_ma60 = ma60_disp if (ma60_disp is not None and post_disc_bars >= 60) else None
    else:
        out_ma5 = ma5_disp
        out_ma20 = ma20_disp
        out_ma60 = ma60_disp

    return {
        "as_of": dates[-1],
        "first_date": dates[0],
        "bars_count": n,
        "has_5y": n >= 1250,
        "has_1y": n >= 250,
        "has_6m": n >= 125,
        "has_3m": n >= 63,
        "close": _px_out(close_now),
        "change_1d": chg_1d,
        "change_source": change_source,
        "ret_1w": out_ret_1w,
        "ret_1w_raw": out_ret_1w_raw,
        "ret_3d": out_ret_3d,
        "dd_5y": dd_5y,
        "dd_1y": dd_1y,
        "dd_6m": dd_6m,
        "dd_3m": dd_3m,
        "dd_1m": dd_1m,
        "ma5": out_ma5,
        "ma20": out_ma20,
        "ma60": out_ma60,
        "rsi14": out_rsi14,
        "vol_ratio": vol_ratio,
        "avg_tval20": int(avg_tval20),
        "median_tval20": int(median_tval20),
        "zero_vol_days_20d": zero_vol_days_20d,
        "last_vol": last_vol,
        "is_low_liquidity": is_low_liquidity,
        "rebound_score": rebound_score,
        "rebound_checks": rebound_checks,
        "is_confirmed": rebound_score == 5,
        "is_surge": is_surge,
        "surge_reason": surge_reason,
        "has_price_discontinuity": has_price_discontinuity,
        "is_weak": is_weak,
        "higher_low_ok": higher_low_ok,
        "chart": chart_series,
    }


_DETAIL_ONLY_KEYS = frozenset({"chart", "profile", "fin_statement", "ret_1w_raw"})


def _compact_tab_row(item: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if k not in _DETAIL_ONLY_KEYS}


def _parse_profile_row(prof: dict[str, Any] | None) -> dict[str, Any] | None:
    if not prof:
        return None
    overview: list[str] = []
    raw_ov = str(prof.get("overview_json") or "").strip()
    if raw_ov:
        try:
            parsed_ov = json.loads(raw_ov)
            if isinstance(parsed_ov, list):
                overview = [str(s).strip() for s in parsed_ov if str(s).strip()][:3]
        except Exception:
            overview = []
    live_val: dict[str, str] = {}
    raw_lv = str(prof.get("live_val_json") or "").strip()
    if raw_lv:
        try:
            parsed_lv = json.loads(raw_lv)
            if isinstance(parsed_lv, dict):
                live_val = {str(k): str(v) for k, v in parsed_lv.items() if v is not None and str(v).strip() != ""}
        except Exception:
            live_val = {}
    val_ts_raw = str(prof.get("val_updated_at") or "").strip().replace("T", " ")
    out = {
        "raw_industry": str(prof.get("raw_industry") or "").strip(),
        "products": str(prof.get("products") or "").strip(),
        "listing_date": str(prof.get("listing_date") or "").strip(),
        "ceo": str(prof.get("ceo") or "").strip(),
        "homepage": str(prof.get("homepage") or "").strip(),
        "region": str(prof.get("region") or "").strip(),
        "overview": overview,
        "live_val": live_val,
        "val_as_of": val_ts_raw[:16] if len(val_ts_raw) >= 16 else val_ts_raw[:10],
    }
    if not any(v for k, v in out.items() if k != "val_as_of"):
        return None
    return out


def _parse_statement_row(fin: dict[str, Any] | None) -> dict[str, Any] | None:
    if not fin:
        return None
    raw = str(fin.get("statement_json") or "").strip()
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict) and (parsed.get("annual") or parsed.get("quarter")):
            return parsed
    except Exception:
        pass
    return None


def _short_products(prof_parsed: dict[str, Any] | None) -> str:
    if not prof_parsed:
        return ""
    txt = prof_parsed.get("products") or prof_parsed.get("raw_industry") or ""
    if len(txt) > 54:
        return txt[:53].rstrip() + "…"
    return txt


def _is_spac_or_preferred(name: str, code: str) -> bool:
    if "스팩" in name or "SPAC" in name.upper():
        return True
    if name.endswith(("우", "우B", "우C", "1우", "2우B")) and not code.endswith("0"):
        return True
    return False


def run_full_analysis(
    macro_data: dict[str, Any] | None = None,
    db_path: Path = DB_PATH,
    write_outputs: bool = True,
    output_dir: Path | None = None,
    commit_rankings: bool = True,
    run_id: int | None = None,
) -> dict[str, Any]:
    """SQLite 전체 종목을 일괄 분석해 스냅샷 JSON과 랭킹 히스토리 생성.

    P0-3: write_outputs=False 일 때는 순수 메모리 계산만 수행(DB·JSON 쓰기 전혀 없음).
    """
    with db.get_conn(db_path) as conn:
        sym_rows = [dict(r) for r in conn.execute("SELECT * FROM symbols").fetchall()]
        fin_rows = {r["code"]: dict(r) for r in conn.execute("SELECT * FROM financials").fetchall()}
        try:
            prof_rows = {r["code"]: dict(r) for r in conn.execute("SELECT * FROM company_profiles").fetchall()}
        except Exception:
            prof_rows = {}
        cur = conn.execute(
            "SELECT code, trade_date, open, high, low, close, volume FROM daily_ohlcv ORDER BY code, trade_date"
        )
        ohlcv_by_code: dict[str, list[tuple]] = defaultdict(list)
        for row in cur:
            ohlcv_by_code[row[0]].append((row[1], row[2], row[3], row[4], row[5], row[6]))

    logger.info("분석 시작: 심볼 %d개, OHLCV 보유 %d개, 재무 보유 %d개", len(sym_rows), len(ohlcv_by_code), len(fin_rows))

    # Determine quote observation timestamp & intraday status upfront so technical labels stay consistent (P1-7)
    quote_ts_counts: dict[str, int] = defaultdict(int)
    for s in sym_rows:
        u = str(s.get("updated_at") or "").strip().replace("T", " ")[:16]
        if len(u) >= 10:
            quote_ts_counts[u] += 1
    quotes_updated_at = max(quote_ts_counts.items(), key=lambda kv: (kv[1], kv[0]))[0] if quote_ts_counts else ""
    today_kst = datetime.now().strftime("%Y-%m-%d")
    quote_date_part = quotes_updated_at[:10] if len(quotes_updated_at) >= 10 else ""
    prelim_intraday = bool(len(quotes_updated_at) >= 16 and quotes_updated_at[11:16] < "15:35")
    price_lbl = "장중가" if prelim_intraday else "종가"

    analyzed_all: list[dict[str, Any]] = []
    as_of_date_counts: dict[str, int] = defaultdict(int)
    corp_as_of_counts: dict[str, int] = defaultdict(int)

    for sym in sym_rows:
        code = sym["code"]
        raw_bars = ohlcv_by_code.get(code)
        # Codex 6.3 R4 P0-4: Drop any bogus future-dated OHLCV rows (> today KST) before analysis
        bars = [b for b in raw_bars if str(b[0]) <= today_kst] if raw_bars else []
        if len(bars) < 25:
            continue

        dates = [b[0] for b in bars]
        opens = np.array([b[1] for b in bars], dtype=np.float64)
        highs = np.array([b[2] for b in bars], dtype=np.float64)
        lows = np.array([b[3] for b in bars], dtype=np.float64)
        closes = np.array([b[4] for b in bars], dtype=np.float64)
        volumes = np.array([b[5] for b in bars], dtype=np.float64)
        # Codex 6.3 R8 P1-2: Reconcile Naver fchart signed int32 volume cap (2,147,483,647) with verified 64-bit symbols.volume
        if len(volumes) and int(volumes[-1]) == db.INT32_VOLUME_CAP:
            sym_v64 = int(sym.get("volume") or 0)
            sym_u_raw = str(sym.get("updated_at") or "").strip()
            sym_c_i = int(sym.get("close") or 0)
            sym_tv_i = int(sym.get("trading_value") or 0)
            if (
                sym_v64 > db.INT32_VOLUME_CAP
                and db.is_quote_date_compatible_for_bar(dates[-1], sym_u_raw)
                and sym_c_i == int(round(closes[-1]))
            ):
                lo_f, hi_f = float(lows[-1]), float(highs[-1])
                tval_ok = (sym_tv_i <= 0) or (sym_v64 * lo_f <= sym_tv_i * 1.15 and sym_v64 * hi_f >= sym_tv_i * 0.85)
                if tval_ok:
                    volumes[-1] = float(sym_v64)

        official_chg = _resolve_official_chg_1d(sym, float(closes[-1]) if len(closes) else 0.0, bar_date=dates[-1])
        tech = analyze_ohlcv_series(
            dates, opens, highs, lows, closes, volumes,
            official_chg_1d=official_chg,
            price_label=(price_lbl if (not quote_date_part or dates[-1] == quote_date_part) else "종가"),
        )
        if tech is None:
            continue

        as_of_date_counts[tech["as_of"]] += 1
        sym_nm_check = str(sym["name"] or "").upper()
        if not (bool(sym["is_etf"]) or sym["market"] in ("ETF", "ETN") or "ETN" in sym_nm_check):
            corp_as_of_counts[tech["as_of"]] += 1

        # Codex 6.3 R3 P1-C: Separate ETN from ETF cleanly even on existing SQLite rows
        sym_name_u = str(sym["name"] or "").upper()
        is_etn = (sym["market"] == "ETN") or ("ETN" in sym_name_u)
        is_etf = (not is_etn) and (bool(sym["is_etf"]) or sym["market"] == "ETF")
        is_etp = is_etf or is_etn
        norm_market = "ETN" if is_etn else ("ETF" if is_etf else sym["market"])
        raw_sec = sym["sector"] or "기타"
        norm_sector = raw_sec.replace("ETF·", "ETN·", 1) if is_etn and raw_sec.startswith("ETF·") else (raw_sec if not is_etn else (raw_sec if raw_sec.startswith("ETN·") else "ETN·기타"))
        fin = fin_rows.get(code)
        has_fin_data = bool(
            fin
            and any(
                fin.get(k) is not None
                for k in ("op_income", "net_income", "revenue_yoy", "roe", "debt_ratio", "per", "pbr")
            )
        )
        fin_for_score = fin if has_fin_data else None
        prof_parsed = None if is_etp else _parse_profile_row(prof_rows.get(code))
        fin_statement = None if is_etp else _parse_statement_row(fin)
        fin_score, fin_checks = score_financials(fin_for_score, is_etf=is_etp)
        fin_status = "na_etn" if is_etn else ("na_etf" if is_etf else ("collected" if has_fin_data else "uncollected"))
        fin_period = str(fin.get("fin_period") or "").strip() if has_fin_data else ""
        fin_basis = (str(fin.get("fin_basis") or "확정").strip() if fin_period else "기간 미확인") if has_fin_data else ""
        op_declined = bool(
            fin
            and fin.get("op_income") is not None
            and fin.get("op_income_prev") is not None
            and fin["op_income"] < fin["op_income_prev"]
        )
        rev_up_op_down = bool(
            op_declined
            and fin
            and fin.get("revenue_yoy") is not None
            and fin["revenue_yoy"] > 0
        )

        item = {
            "code": code,
            "name": sym["name"],
            "market": norm_market,
            "sector": norm_sector,
            "products": _short_products(prof_parsed),
            "is_etf": is_etf,
            "is_etn": is_etn,
            "is_spac": _is_spac_or_preferred(sym["name"], code),
            "market_cap": int(sym["market_cap"] or 0),
            "close": tech["close"],
            "change_1d": tech["change_1d"],
            "change_source": tech["change_source"],
            "ret_1w": tech["ret_1w"],
            "ret_1w_raw": tech["ret_1w_raw"],
            "ret_3d": tech["ret_3d"],
            "has_price_discontinuity": tech.get("has_price_discontinuity", False),
            "dd_5y": tech["dd_5y"],
            "dd_1y": tech["dd_1y"],
            "dd_6m": tech["dd_6m"],
            "dd_3m": tech["dd_3m"],
            "dd_1m": tech["dd_1m"],
            "bars_count": tech["bars_count"],
            "first_date": tech["first_date"],
            "has_5y": tech["has_5y"],
            "has_1y": tech["has_1y"],
            "has_6m": tech["has_6m"],
            "has_3m": tech["has_3m"],
            "fin_score": fin_score,
            "fin_status": fin_status,
            "fin_period": fin_period,
            "fin_basis": fin_basis,
            "op_profit_declined": op_declined,
            "rev_up_op_down": rev_up_op_down,
            "fin_checks": fin_checks,
            "fin_statement": fin_statement,
            "profile": prof_parsed,
            "fin_metrics": {
                "per": (fin.get("per") if fin and fin.get("per") and fin.get("per") > 0 else None),
                "pbr": (fin.get("pbr") if fin and fin.get("pbr") and fin.get("pbr") > 0 else None),
                "roe": fin.get("roe") if fin else None,
                "debt_ratio": fin.get("debt_ratio") if fin else None,
                "revenue_yoy": fin.get("revenue_yoy") if fin else None,
                "op_income": fin.get("op_income") if fin else None,
                "op_income_prev": fin.get("op_income_prev") if fin else None,
                "net_income": fin.get("net_income") if fin else None,
                "div_yield": fin.get("div_yield") if fin else None,
                "fin_period": fin_period,
                "fin_basis": fin_basis,
            },
            "rebound_score": tech["rebound_score"],
            "rebound_checks": tech["rebound_checks"],
            "is_confirmed": tech["is_confirmed"],
            "is_surge": tech["is_surge"],
            "surge_reason": tech["surge_reason"],
            "is_weak": tech["is_weak"],
            "is_low_liquidity": tech["is_low_liquidity"],
            "higher_low_ok": tech["higher_low_ok"],
            "rsi14": tech["rsi14"],
            "vol_ratio": tech["vol_ratio"],
            "avg_tval20": tech["avg_tval20"],
            "median_tval20": tech["median_tval20"],
            "zero_vol_days_20d": tech["zero_vol_days_20d"],
            "last_vol": tech["last_vol"],
            "ma5": tech["ma5"],
            "ma20": tech["ma20"],
            "ma60": tech["ma60"],
            "as_of": tech["as_of"],
            "chart": tech["chart"],
        }
        analyzed_all.append(item)

    # Codex 6.3 R5 P0-D: Determine market reference date by majority (>=50%) of corporate stocks (fallback modal),
    # so a partial feed (e.g. 440 ETFs + 1 corporate stock on a rogue/next date) can NEVER hijack market as_of_date!
    n_corp_analyzed = sum(corp_as_of_counts.values())
    if corp_as_of_counts:
        min_corp_support = max(1, (n_corp_analyzed + 1) // 2)
        supported_corp = [d for d, cnt in corp_as_of_counts.items() if cnt >= min_corp_support]
        if supported_corp:
            as_of_date = max(supported_corp)
        else:
            as_of_date = max(corp_as_of_counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
    elif as_of_date_counts:
        as_of_date = max(as_of_date_counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
    else:
        as_of_date = today_kst

    # Codex 6.3 P0-B: Flag stale symbols whose last OHLCV date differs from market reference as_of_date
    for x in analyzed_all:
        x["is_stale"] = bool(as_of_date and x.get("as_of") != as_of_date)

    # Eligible corporate stocks for core rebound/surge screeners:
    # fresh trading day, active today (last_vol > 0), continuous price history, liquid, non-ETF/ETN, non-SPAC/preferred
    corp_stocks = [
        x for x in analyzed_all
        if (
            not x["is_etf"]
            and not x.get("is_etn")
            and not x["is_spac"]
            and not x["is_stale"]
            and not x.get("has_price_discontinuity")
            and int(x.get("last_vol") or 0) > 0
            and x["avg_tval20"] >= MIN_AVG_TRADING_VALUE_KRW
        )
    ]
    corp_eligible_codes = {x["code"] for x in corp_stocks}

    # ── TAB 1: TOP 30 (낙폭과대 + 반등 >= 3/5, 재무 4/4 우선 -> 반등 5/5 우선) ──
    rebound_pool = [
        x for x in corp_stocks
        if x["rebound_score"] >= 3 and (x["dd_1y"] <= -10.0 or x["dd_5y"] <= -25.0)
    ]
    rebound_pool.sort(
        key=lambda x: (
            x["fin_score"],
            x["rebound_score"],
            0 if x["is_surge"] else 1,
            x["market_cap"],
            x["avg_tval20"],
        ),
        reverse=True,
    )
    top30 = []
    for idx, x in enumerate(rebound_pool[:30], start=1):
        row = _compact_tab_row(x)
        row["rank"] = idx
        top30.append(row)

    # ── TAB 3: 반등 신호 TOP 100 (반등 5/5 확정 우선 -> 재무 -> 거래대금) ──
    top100_pool = [x for x in corp_stocks if x["rebound_score"] >= 3]
    top100_pool.sort(
        key=lambda x: (
            x["rebound_score"],
            x["fin_score"],
            0 if x["is_surge"] else 1,
            x["avg_tval20"],
        ),
        reverse=True,
    )
    top100 = []
    for idx, x in enumerate(top100_pool[:100], start=1):
        row = _compact_tab_row(x)
        row["rank"] = idx
        top100.append(row)

    # ── TAB 4: 관찰 후보 (재무 건전 >= 3/4 + 낙폭과대, 아직 반등 1~2/5 바닥 다지기 중) ──
    watch_pool = [
        x for x in corp_stocks
        if x["fin_score"] >= 3 and x["rebound_score"] in (1, 2) and (x["dd_1y"] <= -15.0 or x["dd_5y"] <= -30.0)
    ]
    watch_pool.sort(
        key=lambda x: (x["fin_score"], -x["dd_1y"], x["market_cap"]),
        reverse=True,
    )
    watch_candidates = []
    for idx, x in enumerate(watch_pool[:60], start=1):
        row = _compact_tab_row(x)
        row["rank"] = idx
        watch_candidates.append(row)

    # ── TAB 2: 최근 1주 변동 (P0-4: 같은 탭의 실제 과거 확정 명단과만 정확히 비교, 이력 없으면 비교 대기) ──
    prev_date, prev_top30, days_back30 = db.get_previous_rankings(as_of_date, "top30", target_trading_days=5, db_path=db_path)
    by_code_all = {x["code"]: x for x in analyzed_all}

    weekly_changes: list[dict[str, Any]] = []
    if prev_date is not None:
        curr_codes = {x["code"] for x in top30}
        for item in top30:
            prev_info = prev_top30.get(item["code"])
            if prev_info is None:
                item["delta_badge"] = "IN"
                item["delta_rank"] = None
                weekly_changes.append({**item, "change_kind": "IN"})
            else:
                diff = prev_info["rank"] - item["rank"]
                item["delta_badge"] = f"+{diff}" if diff > 0 else (str(diff) if diff < 0 else "—")
                item["delta_rank"] = diff
                if abs(diff) >= 3:
                    weekly_changes.append({**item, "change_kind": "UP" if diff > 0 else "DOWN"})
        # OUT items — preserve even if symbol left current universe via historical ranking metadata
        for code, prev_info in sorted(prev_top30.items(), key=lambda kv: kv[1]["rank"]):
            if code not in curr_codes:
                if code in by_code_all:
                    base = _compact_tab_row(by_code_all[code])
                else:
                    base = {
                        "code": code,
                        "name": prev_info.get("name") or code,
                        "market": prev_info.get("market") or "-",
                        "sector": prev_info.get("sector") or "이탈/거래확인",
                        "is_etf": False,
                        "close": prev_info.get("close", 0),
                        "change_1d": 0.0,
                        "ret_1w": 0.0,
                        "dd_5y": 0.0,
                        "dd_1y": 0.0,
                        "dd_6m": 0.0,
                        "dd_3m": 0.0,
                        "dd_1m": 0.0,
                        "fin_score": prev_info.get("fin_score", 0),
                        "fin_status": "uncollected",
                        "rebound_score": prev_info.get("rebound_score", 0),
                        "is_confirmed": False,
                        "is_surge": False,
                        "is_weak": False,
                        "is_low_liquidity": True,
                    }
                base["rank"] = prev_info["rank"]
                base["delta_badge"] = "OUT"
                base["delta_rank"] = None
                base["change_kind"] = "OUT"
                weekly_changes.append(base)
        weekly_compare_status = "ready"
        weekly_compare_note = f"{prev_date} ({days_back30}거래일 전 TOP 30 확정 명단 대비)"
    else:
        # Honest day-1 baseline: NEVER fabricate IN/OUT from other tabs or price heuristics!
        for item in top30:
            item["delta_badge"] = "—"
            item["delta_rank"] = None
        weekly_compare_status = "waiting"
        weekly_compare_note = f"첫 기준일 {as_of_date} · 과거 확정 명단 축적 후 IN/OUT 비교 시작"

    # Populate delta_badge on top100 & watch_candidates strictly from same-tab history
    prev_date100, prev_top100, _ = db.get_previous_rankings(as_of_date, "top100", target_trading_days=5, db_path=db_path)
    for item in top100:
        if prev_date100 is not None:
            pinfo = prev_top100.get(item["code"])
            if pinfo is None:
                item["delta_badge"] = "IN"
            else:
                d = pinfo["rank"] - item["rank"]
                item["delta_badge"] = f"+{d}" if d > 0 else (str(d) if d < 0 else "—")
        else:
            item["delta_badge"] = "—"
    for item in watch_candidates:
        item["delta_badge"] = "—"

    # Persist today's rankings atomically ONLY when explicitly requested (run_daily defers until post-validation promotion)
    if write_outputs and commit_rankings:
        db.save_rankings_bundle(as_of_date, {"top30": top30, "top100": top100}, db_path=db_path)

    # ── Sector Heatmap (corporate sectors with >= 5 stocks) ──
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

    # ── Market Summary Stats ──
    market_counts = defaultdict(int)
    for x in analyzed_all:
        market_counts[x["market"]] += 1

    confirmed_total = sum(1 for x in corp_stocks if x["is_confirmed"])
    surge_total = sum(1 for x in corp_stocks if x["is_surge"])
    fin3_rebound5 = sum(1 for x in corp_stocks if x["fin_score"] >= 3 and x["rebound_score"] == 5)
    fin4_rebound5_exact = sum(1 for x in corp_stocks if x["fin_score"] == 4 and x["rebound_score"] == 5)
    etf_rebound = sorted(
        [
            x for x in analyzed_all
            if (
                x["is_etf"]
                and not x["is_stale"]
                and not x.get("has_price_discontinuity")
                and int(x.get("last_vol") or 0) > 0
                and x["rebound_score"] >= 4
                and x["avg_tval20"] >= 500_000_000
            )
        ],
        key=lambda x: (x["rebound_score"], x["avg_tval20"]),
        reverse=True,
    )[:20]

    # ── TAB 5: 최근 1주 급등주 (20일 중앙 거래대금 5억↑·주가 1,000원↑ 유동성 통과·당일 정상거래 법인주 중 1주 +15%↑) ──
    # Codex P0-2 & 6.3 P1: 전체 급등 후보를 누락 없이 보존해 홈 거래대금 TOP 10·업종 칩 건수·스크리너 모집단을 100% 일치시킴.
    top30_delta = {x["code"]: x.get("delta_badge", "—") for x in top30}
    liquid_surge_base = [
        x for x in corp_stocks
        if not x["is_low_liquidity"] and not x.get("has_price_discontinuity") and x.get("ret_1w") is not None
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
    weekly_surge: list[dict[str, Any]] = []
    for idx, x in enumerate(surge_pool, start=1):
        row = _compact_tab_row(x)
        row.pop("ret_1w_raw", None)
        row["rank"] = idx
        row["median_tval20_eok"] = round(x["median_tval20"] / 100_000_000, 1)
        row["ma20_gap_pct"] = round(((x["close"] / x["ma20"]) - 1.0) * 100.0, 1) if x.get("ma20") else 0.0
        row["delta_badge"] = top30_delta.get(x["code"], "—")
        weekly_surge.append(row)

    surge_sec_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for x in surge_pool:
        sec_n = x.get("sector") or ""
        if sec_n and sec_n != "기타":
            surge_sec_map[sec_n].append(x)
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

    # Build lightweight search & explorer index for ALL 4,300+ symbols (served via /api/stocks.json)
    all_compact = []
    analyzed_sorted = sorted(
        analyzed_all,
        key=lambda x: (
            0 if x["is_etf"] else 1,
            x["fin_score"],
            x["rebound_score"],
            x["market_cap"],
        ),
        reverse=True,
    )
    for idx, x in enumerate(analyzed_sorted, start=1):
        all_compact.append({
            "rank": idx,
            "code": x["code"],
            "name": x["name"],
            "market": x["market"],
            "sector": x["sector"],
            "products": x.get("products", ""),
            "is_etf": x["is_etf"],
            "is_etn": x.get("is_etn", False),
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
            "is_stale": x.get("is_stale", False),
            "has_price_discontinuity": x.get("has_price_discontinuity", False),
            "as_of": x.get("as_of", ""),
            "rsi14": x["rsi14"],
            "vol_ratio": x["vol_ratio"],
            "market_cap_eok": round(x["market_cap"] / 100_000_000),
            "median_tval20_eok": round(x["median_tval20"] / 100_000_000, 1),
            "delta_badge": top30_delta.get(x["code"], "—"),
        })

    # Pre-save detailed payloads for featured stocks AND 100 sharded buckets covering ALL 4,392 stocks!
    featured_codes = {
        x["code"]
        for group in (top30, top100, watch_candidates, weekly_changes, etf_rebound, weekly_surge)
        for x in group
    }
    featured_details = {
        code: by_code_all[code]
        for code in featured_codes
        if code in by_code_all
    }

    # Codex 6.3 R3 P1-F: Mark snapshots collected before 15:35 KST market close as intraday provisional bars
    is_intraday_snapshot = bool(
        quotes_updated_at
        and len(quotes_updated_at) >= 16
        and quotes_updated_at[:10] == as_of_date
        and quotes_updated_at[11:16] < "15:35"
    )

    mkt_sec_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for x in analyzed_all:
        sec_n = str(x.get("sector") or "").strip()
        mkt_n = str(x.get("market") or "").strip()
        if sec_n:
            mkt_sec_counts["ALL"][sec_n] += 1
            if mkt_n:
                mkt_sec_counts[mkt_n][sec_n] += 1
    sectors_by_market = {
        mkt: [k for k, _ in sorted(cmap.items(), key=lambda kv: (-kv[1], kv[0]))]
        for mkt, cmap in mkt_sec_counts.items()
    }

    now_dt = datetime.now()
    generated_at_str = now_dt.strftime("%Y-%m-%d %H:%M")
    stamp_sec = now_dt.strftime("%Y%m%d%H%M%S")
    release_tag = f"run{int(run_id)}_{stamp_sec}" if run_id is not None else stamp_sec

    for detail_obj in by_code_all.values():
        detail_obj["release_tag"] = release_tag

    snapshot = {
        "meta": {
            "generated_at": generated_at_str,
            "release_tag": release_tag,
            **({"run_id": int(run_id)} if run_id is not None else {}),
            "quotes_updated_at": quotes_updated_at,
            "is_intraday_snapshot": is_intraday_snapshot,
            "as_of_date": as_of_date,
            "prev_compare_date": prev_date,
            "weekly_compare_status": weekly_compare_status,
            "weekly_compare_note": weekly_compare_note,
            "total_symbols_db": len(sym_rows),
            "analyzed_count": len(analyzed_all),
            "corp_liquid_count": len(corp_stocks),
            "market_counts": dict(market_counts),
            "sectors_by_market": sectors_by_market,
            "confirmed_5_5_count": confirmed_total,
            "fin_and_rebound_count": fin3_rebound5,
            "fin4_and_rebound5_exact": fin4_rebound5_exact,
            "surge_warn_count": surge_total,
            "weekly_surge_count": len(surge_pool),
            "weekly_surge_threshold": surge_threshold,
            "surge_sectors": surge_sectors,
        },
        "macro": macro_data or {"updated_at": "", "indices": [], "breadth": {}},
        "sectors": sectors,
        "tabs": {
            "top30": top30,
            "weekly_surge": weekly_surge,
            "weekly_changes": weekly_changes,
            "top100": top100,
            "watch_candidates": watch_candidates,
            "etf_rebound": [_compact_tab_row(x) for x in etf_rebound],
        },
    }

    if write_outputs:
        target_dir = output_dir or LATEST_DIR
        target_dir.mkdir(parents=True, exist_ok=True)
        _write_json(target_dir / "snapshot.json", snapshot)
        _write_json(
            target_dir / "stocks_index.json",
            {
                "as_of_date": as_of_date,
                "release_tag": release_tag,
                "generated_at": generated_at_str,
                "count": len(all_compact),
                "items": all_compact,
            },
        )
        _write_json(target_dir / "featured_details.json", featured_details)
        # P0-7: Sharded static detail buckets (always all 64 deterministic buckets 00..63)
        shards: dict[str, dict[str, Any]] = {f"{i:02d}": {} for i in range(64)}
        for code, detail in by_code_all.items():
            shards[detail_bucket(code)][code] = detail
        shards_dir = target_dir / "details"
        tmp_shards = target_dir / ".details_tmp"
        if tmp_shards.exists():
            shutil.rmtree(tmp_shards)
        tmp_shards.mkdir(parents=True, exist_ok=True)
        for bkey in sorted(shards.keys()):
            _write_json(tmp_shards / f"{bkey}.json", shards[bkey])
        if shards_dir.exists():
            shutil.rmtree(shards_dir)
        tmp_shards.rename(shards_dir)

    logger.info(
        "분석 완료: 전체 %d개 분석 (KOSPI %d · KOSDAQ %d · ETF %d), 5/5 충족 %d개, 쓰기=%s",
        len(analyzed_all),
        market_counts.get("KOSPI", 0),
        market_counts.get("KOSDAQ", 0),
        market_counts.get("ETF", 0),
        confirmed_total,
        write_outputs,
    )
    return snapshot


def get_stock_detail_from_db(code: str, db_path: Path = DB_PATH) -> dict[str, Any] | None:
    """로컬 호스트 서버에서 3,800+ 전종목 중 어느 종목이든 클릭 즉시 상세 분석·60일 차트 반환."""
    with db.get_conn(db_path) as conn:
        sym = conn.execute("SELECT * FROM symbols WHERE code = ?", (code,)).fetchone()
        if not sym:
            return None
        fin = conn.execute("SELECT * FROM financials WHERE code = ?", (code,)).fetchone()
        try:
            prof = conn.execute("SELECT * FROM company_profiles WHERE code = ?", (code,)).fetchone()
        except Exception:
            prof = None
        bars = conn.execute(
            "SELECT trade_date, open, high, low, close, volume FROM daily_ohlcv WHERE code = ? ORDER BY trade_date",
            (code,),
        ).fetchall()

    today_kst = datetime.now().strftime("%Y-%m-%d")
    bars = [b for b in bars if str(b[0]) <= today_kst]
    if not bars or len(bars) < 5:
        return None
    dates = [b[0] for b in bars]
    opens = np.array([b[1] for b in bars], dtype=np.float64)
    highs = np.array([b[2] for b in bars], dtype=np.float64)
    lows = np.array([b[3] for b in bars], dtype=np.float64)
    closes = np.array([b[4] for b in bars], dtype=np.float64)
    volumes = np.array([b[5] for b in bars], dtype=np.float64)

    sym_upd_full = str(sym["updated_at"] or "").strip().replace("T", " ")
    det_intraday = bool(len(sym_upd_full) >= 16 and sym_upd_full[:10] == dates[-1] and sym_upd_full[11:16] < "15:35")
    official_chg = _resolve_official_chg_1d(sym, float(closes[-1]) if len(closes) else 0.0, bar_date=dates[-1])
    tech = analyze_ohlcv_series(
        dates, opens, highs, lows, closes, volumes,
        official_chg_1d=official_chg,
        price_label="장중가" if det_intraday else "종가",
    )
    if tech is None:
        return None

    sym_name_u = str(sym["name"] or "").upper()
    is_etn = (sym["market"] == "ETN") or ("ETN" in sym_name_u)
    is_etf = (not is_etn) and (bool(sym["is_etf"]) or sym["market"] == "ETF")
    is_etp = is_etf or is_etn
    norm_market = "ETN" if is_etn else ("ETF" if is_etf else sym["market"])
    raw_sec = sym["sector"] or "기타"
    norm_sector = raw_sec.replace("ETF·", "ETN·", 1) if is_etn and raw_sec.startswith("ETF·") else (raw_sec if not is_etn else (raw_sec if raw_sec.startswith("ETN·") else "ETN·기타"))
    fin_dict = dict(fin) if fin else None
    has_fin_data = bool(
        fin_dict
        and any(
            fin_dict.get(k) is not None
            for k in ("op_income", "net_income", "revenue_yoy", "roe", "debt_ratio", "per", "pbr")
        )
    )
    fin_for_score = fin_dict if has_fin_data else None
    prof_parsed = None if is_etp else _parse_profile_row(dict(prof) if prof else None)
    fin_statement = None if is_etp else _parse_statement_row(fin_dict)
    fin_score, fin_checks = score_financials(fin_for_score, is_etf=is_etp)
    fin_status = "na_etn" if is_etn else ("na_etf" if is_etf else ("collected" if has_fin_data else "uncollected"))
    fin_period = str(fin_dict.get("fin_period") or "").strip() if has_fin_data else ""
    fin_basis = (str(fin_dict.get("fin_basis") or "확정").strip() if fin_period else "기간 미확인") if has_fin_data else ""
    op_declined = bool(
        fin_dict
        and fin_dict.get("op_income") is not None
        and fin_dict.get("op_income_prev") is not None
        and fin_dict["op_income"] < fin_dict["op_income_prev"]
    )
    rev_up_op_down = bool(
        op_declined
        and fin_dict
        and fin_dict.get("revenue_yoy") is not None
        and fin_dict["revenue_yoy"] > 0
    )
    return {
        "code": sym["code"],
        "name": sym["name"],
        "market": norm_market,
        "sector": norm_sector,
        "products": _short_products(prof_parsed),
        "is_etf": is_etf,
        "is_etn": is_etn,
        "market_cap": int(sym["market_cap"] or 0),
        "close": tech["close"],
        "change_1d": tech["change_1d"],
        "change_source": tech["change_source"],
        "ret_1w": tech["ret_1w"],
        "ret_3d": tech["ret_3d"],
        "has_price_discontinuity": tech.get("has_price_discontinuity", False),
        "dd_5y": tech["dd_5y"],
        "dd_1y": tech["dd_1y"],
        "dd_6m": tech["dd_6m"],
        "dd_3m": tech["dd_3m"],
        "dd_1m": tech["dd_1m"],
        "bars_count": tech["bars_count"],
        "first_date": tech["first_date"],
        "has_5y": tech["has_5y"],
        "has_1y": tech["has_1y"],
        "has_6m": tech["has_6m"],
        "has_3m": tech["has_3m"],
        "fin_score": fin_score,
        "fin_status": fin_status,
        "fin_period": fin_period,
        "fin_basis": fin_basis,
        "op_profit_declined": op_declined,
        "rev_up_op_down": rev_up_op_down,
        "fin_checks": fin_checks,
        "fin_statement": fin_statement,
        "profile": prof_parsed,
        "fin_metrics": {
            "per": (fin_dict.get("per") if fin_dict and fin_dict.get("per") and fin_dict.get("per") > 0 else None),
            "pbr": (fin_dict.get("pbr") if fin_dict and fin_dict.get("pbr") and fin_dict.get("pbr") > 0 else None),
            "roe": fin_dict.get("roe") if fin_dict else None,
            "debt_ratio": fin_dict.get("debt_ratio") if fin_dict else None,
            "revenue_yoy": fin_dict.get("revenue_yoy") if fin_dict else None,
            "op_income": fin_dict.get("op_income") if fin_dict else None,
            "op_income_prev": fin_dict.get("op_income_prev") if fin_dict else None,
            "net_income": fin_dict.get("net_income") if fin_dict else None,
            "div_yield": fin_dict.get("div_yield") if fin_dict else None,
            "fin_period": fin_period,
            "fin_basis": fin_basis,
        },
        "rebound_score": tech["rebound_score"],
        "rebound_checks": tech["rebound_checks"],
        "is_confirmed": tech["is_confirmed"],
        "is_surge": tech["is_surge"],
        "surge_reason": tech["surge_reason"],
        "is_weak": tech["is_weak"],
        "is_low_liquidity": tech["is_low_liquidity"],
        "higher_low_ok": tech["higher_low_ok"],
        "rsi14": tech["rsi14"],
        "vol_ratio": tech["vol_ratio"],
        "avg_tval20": tech["avg_tval20"],
        "median_tval20": tech["median_tval20"],
        "zero_vol_days_20d": tech["zero_vol_days_20d"],
        "last_vol": tech["last_vol"],
        "ma5": tech["ma5"],
        "ma20": tech["ma20"],
        "ma60": tech["ma60"],
        "as_of": tech["as_of"],
        "chart": tech["chart"],
    }


def detail_bucket(code: str) -> str:
    """Python/JS 양쪽에서 동일하게 계산되는 64개 정적 상세 샤드 키 (00~63)."""
    acc = 0
    for idx, ch in enumerate(code):
        acc = (acc + (idx + 1) * ord(ch)) % 64
    return f"{acc:02d}"


def _write_json(path: Path, payload: Any) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)
