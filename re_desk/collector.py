"""collector.py — KB부동산 데이터허브(날짜 정렬 결측 보존 파싱) 및 네이버금융 국고채 실시간 금리·2026-12 정책대출 수집기."""
from __future__ import annotations

import json
import math
import ssl
import urllib.parse
import urllib.request
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from re_desk.config import (
    DEFAULT_BOK_BASE_RATE,
    DEFAULT_BOK_RATE_DATE,
    DEFAULT_COFIX_BAL,
    DEFAULT_COFIX_MONTH,
    DEFAULT_COFIX_NEW,
    DEFAULT_COFIX_NEW_BAL,
    DEFAULT_COFIX_NEW_CHG_PP,
    KB_HEADERS,
    NAVER_HEADERS,
    POLICY_RULES,
)


def _get_json(url: str, headers: dict[str, str], timeout: int = 15) -> dict[str, Any]:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _parse_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        s = str(val).replace(",", "").replace("%", "").strip()
        if not s:
            return None
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def _round_half_up(val: float, digits: int = 2) -> float:
    q = Decimal("1").scaleb(-digits)
    return float(Decimal(str(val)).quantize(q, rounding=ROUND_HALF_UP))


def _validate_kb_date(raw: str, *, allow_ym: bool = False) -> str | None:
    s = str(raw or "").strip()
    if len(s) == 8 and s.isdigit():
        try:
            dt = datetime.strptime(s, "%Y%m%d")
            if 2000 <= dt.year <= 2100:
                return dt.strftime("%Y-%m-%d")
        except ValueError:
            return None
    if allow_ym and len(s) == 6 and s.isdigit():
        try:
            dt = datetime.strptime(s + "01", "%Y%m%d")
            if 2000 <= dt.year <= 2100:
                return dt.strftime("%Y-%m")
        except ValueError:
            return None
    return None


def _parse_positive_index(val: Any) -> float | None:
    v = _parse_float(val)
    if v is None or v <= 0.0:
        return None
    return v


def parse_kb_weekly_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """R2-P0-03: 달력 날짜·순서·중복·0 초과 지수·최소 관측기간을 엄격 검증하는 KB 주간 파서."""
    body = (payload.get("dataBody") or {}).get("data") or {}
    raw_dates = [str(d).strip() for d in (body.get("날짜리스트") or [])]
    n_dates = len(raw_dates)
    if n_dates == 0:
        return {"updated": "", "dates_52w": [], "by_code": {}, "error": "empty_dates"}

    # 모든 날짜가 실재 달력 날짜이고 중복 없이 엄격히 증가하는지 검증
    parsed_dates: list[str] = []
    for raw_d in raw_dates:
        iso = _validate_kb_date(raw_d, allow_ym=False)
        if not iso:
            return {"updated": "", "dates_52w": [], "by_code": {}, "error": f"invalid_calendar_date:{raw_d}"}
        if parsed_dates and iso <= parsed_dates[-1]:
            return {"updated": "", "dates_52w": [], "by_code": {}, "error": f"non_monotonic_dates:{parsed_dates[-1]}>={iso}"}
        parsed_dates.append(iso)

    raw_updated = str(body.get("업데이트일자") or raw_dates[-1]).strip()
    updated_iso = _validate_kb_date(raw_updated, allow_ym=False)
    if not updated_iso:
        return {"updated": "", "dates_52w": [], "by_code": {}, "error": f"invalid_updated_date:{raw_updated}"}

    by_code: dict[str, dict[str, Any]] = {}

    for row in body.get("데이터리스트") or []:
        kb_code = str(row.get("지역코드") or "").strip()
        if not kb_code:
            continue
        raw_vals = row.get("dataList") or []
        # 날짜리스트 길이와 정확히 정렬 (0 이하 비정상 지수 및 결측은 None으로 격리!)
        aligned: list[float | None] = [
            _parse_positive_index(raw_vals[i]) if i < len(raw_vals) else None for i in range(n_dates)
        ]
        # KB 주간 API는 len(dataList) == len(dates) + 1 일 때 마지막 원소가 공식 주간 변동률(%)
        wow_api = _parse_float(raw_vals[n_dates]) if len(raw_vals) == n_dates + 1 else None

        latest = aligned[-1] if n_dates >= 1 else None
        prev1 = aligned[-2] if n_dates >= 2 else None
        prev4 = aligned[-5] if n_dates >= 5 else None
        prev52 = aligned[-53] if n_dates >= 53 else None

        # 정확히 직전 주·4주 전·52주 전 날짜가 모두 0 초과 유효 지수일 때만 계산 (결측이면 None 보존!)
        if wow_api is not None and latest is not None and prev1 is not None:
            wow_pct: float | None = round(wow_api, 3)
        elif latest is not None and prev1 is not None and prev1 > 0:
            wow_pct = round(((latest - prev1) / prev1) * 100.0, 3)
        else:
            wow_pct = None

        m1_pct = round(((latest - prev4) / prev4) * 100.0, 2) if (latest is not None and prev4 is not None and prev4 > 0) else None
        y1_pct = round(((latest - prev52) / prev52) * 100.0, 2) if (latest is not None and prev52 is not None and prev52 > 0) else None

        # 2년 고점은 최소 26주 이상 유효 관측값이 있을 때만 산출 (1~2개 관측치로 가짜 신고가 산출 차단!)
        window_2y = [v for v in aligned[-104:] if v is not None and v > 0]
        if latest is not None and len(window_2y) >= 26:
            peak_2y: float | None = max(window_2y)
            dd_2y: float | None = round(((latest - peak_2y) / peak_2y) * 100.0, 2) if peak_2y > 0 else None
        else:
            peak_2y = None
            dd_2y = None

        by_code[kb_code] = {
            "kb_code": kb_code,
            "kb_name": str(row.get("지역명") or "").strip(),
            "latest_date": parsed_dates[-1],
            "latest": round(latest, 2) if latest is not None else None,
            "wow_pct": wow_pct,
            "m1_pct": m1_pct,
            "y1_pct": y1_pct,
            "dd_2y_pct": dd_2y,
            "peak_2y": round(peak_2y, 2) if peak_2y is not None else None,
            "series": [round(v, 2) if v is not None else None for v in aligned[-52:]],
        }

    return {
        "updated": raw_updated,
        "updated_iso": updated_iso,
        "latest_date_iso": parsed_dates[-1],
        "dates_52w": raw_dates[-52:],
        "dates_52w_iso": parsed_dates[-52:],
        "by_code": by_code,
        "error": None,
    }


def fetch_kb_weekly_index(sido_code: str, deal_code: str) -> dict[str, Any]:
    """KB부동산 주간 아파트 매매(01)/전세(02) 가격지수 시계열 (서울=1100000000, 경기=4100000000)."""
    url = "https://data-api.kbland.kr/bfmstat/weekMnthlyHuseTrnd/priceIndex?" + urllib.parse.urlencode(
        {
            "매물종별구분": "01",
            "매매전세코드": deal_code,
            "월간주간구분코드": "02",
            "지역코드": sido_code,
        }
    )
    payload = _get_json(url, KB_HEADERS, timeout=18)
    return parse_kb_weekly_payload(payload)


def fetch_kb_monthly_avg_prices() -> dict[str, Any]:
    """KB부동산 월간 아파트 평균 매매가·전세가 (매매·전세 각각의 기준월을 분리 보존)."""
    out: dict[str, Any] = {"month": "", "sale_month": "", "jeonse_month": "", "sale": {}, "jeonse": {}}
    for kind, deal_code in (("sale", "01"), ("jeonse", "02")):
        url = "https://data-api.kbland.kr/bfmstat/weekMnthlyHuseTrnd/avgPrc?" + urllib.parse.urlencode(
            {
                "매물종별구분": "01",
                "매매전세코드": deal_code,
                "지역코드": "1100000000",
            }
        )
        try:
            payload = _get_json(url, KB_HEADERS, timeout=15)
            body = (payload.get("dataBody") or {}).get("data") or {}
            dates = [str(d).strip() for d in (body.get("날짜리스트") or [])]
            n_dates = len(dates)
            if dates:
                out[f"{kind}_month"] = dates[-1]
                if not out["month"]:
                    out["month"] = dates[-1]
            for row in body.get("데이터리스트") or []:
                name = str(row.get("지역명") or "").strip()
                raw_vals = row.get("dataList") or []
                aligned = [_parse_float(raw_vals[i]) if i < len(raw_vals) else None for i in range(n_dates)]
                cur_man = aligned[-1] if n_dates >= 1 else None
                prev_man = aligned[-2] if n_dates >= 2 else None
                if cur_man is None:
                    continue
                mom_pct = round(((cur_man - prev_man) / prev_man) * 100.0, 2) if (prev_man is not None and prev_man > 0) else None
                out[kind][name] = {
                    "eok": round(cur_man / 10000.0, 2),
                    "man": int(round(cur_man)),
                    "mom_pct": mom_pct,
                    "month": dates[-1] if dates else "",
                    "series_12m_eok": [round(v / 10000.0, 2) if v is not None else None for v in aligned[-12:]],
                }
        except Exception:
            continue
    return out


def fetch_korean_rates() -> dict[str, Any]:
    """네이버금융 한국 국고채(1Y·3Y·5Y·10Y) 실시간 금리 + 2026-12 기준금리·COFIX·주담대·정책대출."""
    bonds: dict[str, dict[str, Any]] = {}
    targets = [
        ("kr1y", "KR1YT=RR", "국고채 1년", 3.67),
        ("kr3y", "KR3YT=RR", "국고채 3년", 3.53),
        ("kr5y", "KR5YT=RR", "국고채 5년", 3.61),
        ("kr10y", "KR10YT=RR", "국고채 10년", 3.67),
    ]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    valid_count = 0
    for key, rcode, label, fallback in targets:
        val = fallback
        chg: float | None = None
        obs = ""
        src = "기준 참고값(수집실패)"
        is_fb = True
        try:
            url = f"https://m.stock.naver.com/front-api/marketIndex/productDetail?category=bond&reutersCode={rcode}"
            d = _get_json(url, NAVER_HEADERS, timeout=10)
            res = d.get("result") or {}
            cp = _parse_float(res.get("closePrice") or res.get("calcPrice"))
            fl = _parse_float(res.get("fluctuations"))
            if cp is not None and 0.5 <= cp <= 15.0:
                val = _round_half_up(cp, 3)
                chg = _round_half_up(fl, 3) if fl is not None else None
                raw_obs = str(res.get("localTradedAt") or "").strip()
                obs = raw_obs[:16].replace("T", " ") if raw_obs else ""
                src = "네이버금융 채권"
                is_fb = False
                valid_count += 1
        except Exception:
            pass
        bonds[key] = {
            "id": key.upper(),
            "name": label,
            "reuters": rcode,
            "value": _round_half_up(val, 2),
            "change": _round_half_up(chg, 3) if chg is not None else None,
            "observed_at": obs,
            "source": src,
            "is_fallback": is_fb,
        }

    kr5y_val = bonds["kr5y"]["value"]
    fixed_low = round(kr5y_val + 0.65, 2)
    fixed_high = round(kr5y_val + 2.00, 2)
    var_low = round(DEFAULT_COFIX_NEW + 0.95, 2)
    var_high = round(DEFAULT_COFIX_NEW + 2.75, 2)
    jeonse_low = round(DEFAULT_COFIX_NEW + 0.15, 2)
    jeonse_high = round(DEFAULT_COFIX_NEW + 1.20, 2)

    return {
        "ok": valid_count > 0,
        "valid_count": valid_count,
        "is_fallback": valid_count == 0,
        "as_of": now_str,
        "bok_base_rate": DEFAULT_BOK_BASE_RATE,
        "bok_rate_date": DEFAULT_BOK_RATE_DATE,
        "cofix_new": DEFAULT_COFIX_NEW,
        "cofix_new_chg_pp": DEFAULT_COFIX_NEW_CHG_PP,
        "cofix_bal": DEFAULT_COFIX_BAL,
        "cofix_new_bal": DEFAULT_COFIX_NEW_BAL,
        "cofix_month": DEFAULT_COFIX_MONTH,
        "stress_dsr_capital": POLICY_RULES["stress_dsr_capital_pp"],
        "stress_dsr_local": POLICY_RULES["stress_dsr_local_pp"],
        "policy_rules": POLICY_RULES,
        "kr1y": bonds["kr1y"]["value"],
        "kr3y": bonds["kr3y"]["value"],
        "kr5y": bonds["kr5y"]["value"],
        "kr10y": bonds["kr10y"]["value"],
        "bonds": bonds,
        "mortgage_bands": [
            {
                "kind": "주담대 5년 주기형 (30년 기준)",
                "benchmark": f"금융채 5년 연동 추정 (국고 5년 {kr5y_val:.2f}% + 가산폭 참고)",
                "low": fixed_low,
                "high": fixed_high,
                "stress_ratio": "30년 만기 40% 반영 (+1.20%p)",
                "note": "수도권 3.00%p 스트레스 기준에서 한도 확보에 가장 유리",
            },
            {
                "kind": "주담대 5년 혼합형 (30년 기준)",
                "benchmark": "금융채 5년 연동 추정 (참고 밴드)",
                "low": round(fixed_low + 0.10, 2),
                "high": round(fixed_high + 0.10, 2),
                "stress_ratio": "30년 만기 80% 반영 (+2.40%p)",
                "note": "주기형 대비 스트레스 가산 비중이 2배 높아 한도 축소",
            },
            {
                "kind": "주담대 변동형 (6개월 변동)",
                "benchmark": f"신규 COFIX {DEFAULT_COFIX_NEW:.2f}% ({DEFAULT_COFIX_MONTH}, 은행연합회)",
                "low": var_low,
                "high": var_high,
                "stress_ratio": "100% 전액 반영 (+3.00%p)",
                "note": "수도권 3.00%p 전액 가산으로 한도·금리 상단 부담 최대",
            },
            {
                "kind": "전세자금대출 (시중은행 참고)",
                "benchmark": f"신규 COFIX {DEFAULT_COFIX_NEW:.2f}% / 금융채 2년 연동 추정",
                "low": jeonse_low,
                "high": jeonse_high,
                "stress_ratio": "1주택자·수도권 이자상환분 DSR 반영 여부 확인",
                "note": "HUG·HF·SGI 보증기관별 가입 요건·한도 비교 필수",
            },
        ],
        # R2-P0-02: 주택도시기금·금융위·HF 2026-12 공식 공시 금리·소득·한도·심사요건 정합 반영
        "policy_loans": [
            {
                "name": "신생아 특례 디딤돌 (구입)",
                "target": "신청일 기준 2년 내 출산·입양 무주택 가구",
                "income": "부부합산 연 1.3억 원 이하 (맞벌이 2억 원 이하)",
                "house_cap": "9억 원 이하 · 전용 85㎡ 이하",
                "limit": "최대 4억 원 (수도권 한도 조정 반영)",
                "rate": "연 1.8% ~ 4.5% (5년 특례 기본, 우대 별도)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0503/FP05030801.jsp",
            },
            {
                "name": "내집마련 디딤돌대출",
                "target": "무주택 세대주 (일반·생애최초·신혼·2자녀)",
                "income": "연 6,000만 (생애최초 7,000만 · 신혼 8,500만 이하)",
                "house_cap": "5억 원 이하 (신혼·2자녀 6억 원 이하)",
                "limit": "일반 2억 · 생애최초 2.4억 · 신혼/2자녀 3.2억",
                "rate": "연 2.85% ~ 4.15% (소득·만기별 기본금리)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0503/FP05030103.jsp",
            },
            {
                "name": "아낌e 보금자리론",
                "target": "무주택자 또는 일시적 2주택 처분 조건",
                "income": "부부합산 연 7,000만 원 이하 (신혼 8,500만)",
                "house_cap": "6억 원 이하",
                "limit": "최대 3.6억 원 (생애최초 4.2억 · LTV·DTI 요건 충족 시)",
                "rate": "연 5.00% ~ 5.30% (2026-12 HF 공시 기본금리 · 우대 별도)",
                "source": "한국주택금융공사 (2026-12 공시)",
                "url": "https://bank.hf.go.kr/IBPD01M001",
            },
            {
                "name": "신생아 특례 버팀목 (전세)",
                "target": "2년 내 출산·입양 무주택 임차 가구",
                "income": "부부합산 연 1.3억 원 이하 (맞벌이 2억 원 이하)",
                "house_cap": "수도권 보증금 5억 원 이하 · 85㎡ 이하",
                "limit": "최대 2.4억 원 (보증금 80% 이내, 조정 반영)",
                "rate": "연 1.3% ~ 4.3% (4년 특례 기본, 우대 별도)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0502/FP05021401.jsp",
            },
        ],
    }
