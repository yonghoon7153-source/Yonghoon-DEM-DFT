"""collector.py — KB부동산 데이터허브(날짜 정렬 결측 보존 파싱) 및 네이버금융 국고채 실시간 금리·2026-12 정책대출 수집기."""
from __future__ import annotations

import json
import math
import ssl
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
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


def _parse_decimal(val: Any) -> Decimal | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        s = str(val).replace(",", "").replace("%", "").strip()
        if not s:
            return None
        d = Decimal(s)
        return d if d.is_finite() else None
    except (InvalidOperation, TypeError, ValueError):
        return None


def _round_half_up(val: float | Decimal | str, digits: int = 2) -> float:
    d = val if isinstance(val, Decimal) else Decimal(str(val))
    q = Decimal("1").scaleb(-digits)
    return float(d.quantize(q, rounding=ROUND_HALF_UP))


def _validate_kb_date(raw: str, *, allow_ym: bool = False, max_date: str | None = None) -> str | None:
    s = str(raw or "").strip()
    if len(s) == 8 and s.isdigit():
        try:
            dt = datetime.strptime(s, "%Y%m%d")
            if 2000 <= dt.year <= 2100:
                iso = dt.strftime("%Y-%m-%d")
                if max_date and iso > max_date:
                    return None
                return iso
        except ValueError:
            return None
    if allow_ym and len(s) == 6 and s.isdigit():
        try:
            dt = datetime.strptime(s + "01", "%Y%m%d")
            if 2000 <= dt.year <= 2100:
                ym = dt.strftime("%Y-%m")
                if max_date and ym > max_date[:7]:
                    return None
                return ym
        except ValueError:
            return None
    return None


def _parse_positive_index(val: Any) -> float | None:
    v = _parse_float(val)
    if v is None or v <= 0.0:
        return None
    return v


def _find_prior_idx_by_days(date_objs: list[date], target_days: int, tol_days: int) -> int | None:
    """실제 달력 일수(예: 1주 7±2일, 4주 28±3일, 52주 364±3일) 기준으로 직전 관측 인덱스를 탐색."""
    if len(date_objs) < 2:
        return None
    latest_d = date_objs[-1]
    best_i: int | None = None
    best_err = tol_days + 1
    for i in range(len(date_objs) - 2, -1, -1):
        gap = (latest_d - date_objs[i]).days
        err = abs(gap - target_days)
        if err <= tol_days and err < best_err:
            best_err = err
            best_i = i
        if gap > target_days + tol_days:
            break
    return best_i


def parse_kb_weekly_payload(payload: dict[str, Any], *, max_date: str | None = None) -> dict[str, Any]:
    """R2-P0-03 (R3 강화): 달력 날짜·미래일 차단·순서·중복·0 초과 지수·실제 일수 기반 기간·공급 변동률 모순 검증."""
    body = (payload.get("dataBody") or {}).get("data") or {}
    raw_dates = [str(d).strip() for d in (body.get("날짜리스트") or [])]
    n_dates = len(raw_dates)
    if n_dates == 0:
        return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": "empty_dates"}

    limit_date = max_date or datetime.now().strftime("%Y-%m-%d")

    # 모든 날짜가 실재 달력 날짜·미래일 금지·중복 없이 엄격히 증가하는지 검증
    parsed_dates: list[str] = []
    date_objs: list[date] = []
    for raw_d in raw_dates:
        iso_cal = _validate_kb_date(raw_d, allow_ym=False)
        if not iso_cal:
            return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": f"invalid_calendar_date:{raw_d}"}
        if iso_cal > limit_date:
            return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": f"future_kb_date:{iso_cal}>{limit_date}"}
        if parsed_dates and iso_cal <= parsed_dates[-1]:
            return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": f"non_monotonic_dates:{parsed_dates[-1]}>={iso_cal}"}
        parsed_dates.append(iso_cal)
        date_objs.append(date.fromisoformat(iso_cal))

    raw_updated = str(body.get("업데이트일자") or raw_dates[-1]).strip()
    updated_iso = _validate_kb_date(raw_updated, allow_ym=False)
    if not updated_iso:
        return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": f"invalid_updated_date:{raw_updated}"}
    if updated_iso > limit_date:
        return {"updated": "", "dates_all": [], "dates_all_iso": [], "dates_52w": [], "dates_52w_iso": [], "by_code": {}, "error": f"future_updated_date:{updated_iso}>{limit_date}"}

    # 실제 달력 일수 기반 직전 주(7±2일)·4주(28±3일)·52주(364±3일) 인덱스 (설·추석 휴주에도 정확한 364일 비교!)
    idx_1w = _find_prior_idx_by_days(date_objs, 7, 2)
    idx_4w = _find_prior_idx_by_days(date_objs, 28, 3)
    idx_52w = _find_prior_idx_by_days(date_objs, 364, 3)
    latest_d = date_objs[-1]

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
        prev1 = aligned[idx_1w] if idx_1w is not None else None
        prev4 = aligned[idx_4w] if idx_4w is not None else None
        prev52 = aligned[idx_52w] if idx_52w is not None else None

        # 직전 주(7±2일)가 유효할 때만 주간 변동률 산출 + Decimal 정확 비교로 반대 부호(0.005 경계 포함)·0.05%p 초과 괴리 즉시 차단!
        if latest is not None and prev1 is not None and prev1 > 0:
            d_latest = Decimal(str(latest))
            d_prev1 = Decimal(str(prev1))
            d_calc_wow = ((d_latest - d_prev1) / d_prev1) * Decimal("100")
            calc_wow = float(d_calc_wow)
            if wow_api is not None:
                d_api = Decimal(str(wow_api))
                opposite_sign = (d_latest > d_prev1 and d_api < 0) or (d_latest < d_prev1 and d_api > 0)
                if opposite_sign or abs(d_api - d_calc_wow) > Decimal("0.05"):
                    return {
                        "updated": raw_updated,
                        "dates_all": raw_dates,
                        "dates_all_iso": parsed_dates,
                        "dates_52w": raw_dates[-52:],
                        "dates_52w_iso": parsed_dates[-52:],
                        "by_code": {},
                        "error": f"contradictory_wow_api:{kb_code}:api={wow_api:.3f}!=calc={calc_wow:.3f}",
                    }
                wow_pct: float | None = round(wow_api, 3)
            else:
                wow_pct = round(calc_wow, 3)
        else:
            wow_pct = None

        m1_pct = round(((latest - prev4) / prev4) * 100.0, 2) if (latest is not None and prev4 is not None and prev4 > 0) else None
        y1_pct = round(((latest - prev52) / prev52) * 100.0, 2) if (latest is not None and prev52 is not None and prev52 > 0) else None

        # 2년 고점: 최근 735일 내 유효 관측 >= 26건 AND 최초~최신 유효 관측 간격 >= 175일(25주 이상, 일별 26건 차단!)
        valid_2y = [
            (date_objs[i], aligned[i])
            for i in range(n_dates)
            if aligned[i] is not None and aligned[i] > 0 and (latest_d - date_objs[i]).days <= 735
        ]
        if latest is not None and len(valid_2y) >= 26 and (valid_2y[-1][0] - valid_2y[0][0]).days >= 175:
            peak_2y: float | None = max(v for _, v in valid_2y)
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
        "dates_all": raw_dates,
        "dates_all_iso": parsed_dates,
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


def parse_kb_monthly_payload(payload: dict[str, Any], *, max_ym: str | None = None) -> dict[str, Any]:
    """R2-P0-03 (R3 강화): 월간 기준월 달력·미래월·단조증가 및 양수 평균가 엄격 검증."""
    body = (payload.get("dataBody") or {}).get("data") or {}
    raw_dates = [str(d).strip() for d in (body.get("날짜리스트") or [])]
    n_dates = len(raw_dates)
    if n_dates == 0:
        return {"month": "", "month_iso": "", "by_name": {}, "error": "empty_monthly_dates"}

    limit_ym = max_ym or datetime.now().strftime("%Y-%m")
    parsed_yms: list[str] = []
    for raw_d in raw_dates:
        ym = _validate_kb_date(raw_d, allow_ym=True)
        if not ym:
            return {"month": "", "month_iso": "", "by_name": {}, "error": f"invalid_monthly_date:{raw_d}"}
        if ym > limit_ym:
            return {"month": "", "month_iso": "", "by_name": {}, "error": f"future_monthly_date:{ym}>{limit_ym}"}
        if parsed_yms and ym <= parsed_yms[-1]:
            return {"month": "", "month_iso": "", "by_name": {}, "error": f"non_monotonic_monthly:{parsed_yms[-1]}>={ym}"}
        parsed_yms.append(ym)

    # 직전 월이 정확히 1개월 전인지 확인 (월 누락 시 전월비 오계산 방지)
    def _is_prev_month(cur_ym: str, prev_ym: str) -> bool:
        cy, cm = int(cur_ym[:4]), int(cur_ym[5:7])
        py, pm = int(prev_ym[:4]), int(prev_ym[5:7])
        return (cy * 12 + cm) - (py * 12 + pm) == 1

    has_adj_prev = n_dates >= 2 and _is_prev_month(parsed_yms[-1], parsed_yms[-2])

    by_name: dict[str, dict[str, Any]] = {}
    for row in body.get("데이터리스트") or []:
        name = str(row.get("지역명") or "").strip()
        if not name:
            continue
        raw_vals = row.get("dataList") or []
        aligned = [_parse_positive_index(raw_vals[i]) if i < len(raw_vals) else None for i in range(n_dates)]
        raw_latest = _parse_float(raw_vals[n_dates - 1]) if n_dates - 1 < len(raw_vals) else None
        if raw_latest is not None and raw_latest <= 0:
            return {"month": raw_dates[-1], "month_iso": parsed_yms[-1], "by_name": {}, "error": f"non_positive_monthly_price:{name}:{raw_latest}"}
        cur_man = aligned[-1] if n_dates >= 1 else None
        if cur_man is None:
            continue
        prev_man = aligned[-2] if has_adj_prev else None
        mom_pct = round(((cur_man - prev_man) / prev_man) * 100.0, 2) if (prev_man is not None and prev_man > 0) else None
        by_name[name] = {
            "eok": round(cur_man / 10000.0, 2),
            "man": int(round(cur_man)),
            "mom_pct": mom_pct,
            "month": raw_dates[-1],
            "month_iso": parsed_yms[-1],
            "series_12m_eok": [round(v / 10000.0, 2) if v is not None else None for v in aligned[-12:]],
        }
    return {"month": raw_dates[-1], "month_iso": parsed_yms[-1], "by_name": by_name, "error": None}


def fetch_kb_monthly_avg_prices() -> dict[str, Any]:
    """KB부동산 월간 아파트 평균 매매가·전세가 (매매·전세 각각의 기준월·양수·오류 분리 보존)."""
    out: dict[str, Any] = {"month": "", "sale_month": "", "jeonse_month": "", "sale": {}, "jeonse": {}, "error": None}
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
            parsed = parse_kb_monthly_payload(payload)
            if parsed.get("error"):
                out["error"] = f"{kind}:{parsed['error']}"
                continue
            out[f"{kind}_month"] = parsed["month"]
            if not out["month"]:
                out["month"] = parsed["month"]
            out[kind] = parsed["by_name"]
        except Exception as exc:
            out["error"] = f"{kind}:fetch_error:{exc}"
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
        val_dec: Decimal = Decimal(str(fallback))
        chg_dec: Decimal | None = None
        obs = ""
        src = "기준 참고값(수집실패)"
        is_fb = True
        try:
            url = f"https://m.stock.naver.com/front-api/marketIndex/productDetail?category=bond&reutersCode={rcode}"
            d = _get_json(url, NAVER_HEADERS, timeout=10)
            res = d.get("result") or {}
            cp = _parse_decimal(res.get("closePrice") or res.get("calcPrice"))
            fl = _parse_decimal(res.get("fluctuations"))
            if cp is not None and Decimal("0.5") <= cp <= Decimal("15.0"):
                # R2-P1-11: 원문 문자열에서 단일 Decimal ROUND_HALF_UP 반올림 (중간 반올림 3.6249->3.63 오차 제거!)
                val_dec = cp
                chg_dec = fl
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
            "value": _round_half_up(val_dec, 2),
            "change": _round_half_up(chg_dec, 3) if chg_dec is not None else None,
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
        # R2-P0-02 + R3-P1-01: 주택도시기금·금융위·HF 2026-12 공식 금리·개인별/가구별 소득요건·한도·심사요건 정합 반영
        "policy_loans": [
            {
                "name": "신생아 특례 디딤돌 (구입)",
                "target": "신청일 기준 2년 내 출산·입양 무주택 가구",
                "income": "부부합산 연 1.3억 원 이하 (맞벌이 합산 2억 원 이하 · 단, 부부 각자 소득 1.3억 원 이하)",
                "house_cap": "9억 원 이하 · 전용 85㎡ 이하",
                "limit": "최대 4억 원 (수도권 한도 조정 반영)",
                "rate": "연 1.8% ~ 4.5% (5년 특례 기본, 우대 별도)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0503/FP05030801.jsp",
            },
            {
                "name": "내집마련 디딤돌대출",
                "target": "무주택 세대주 (일반·생애최초·신혼·2자녀 이상)",
                "income": "부부합산 연 6,000만 원 이하 (생애최초·2자녀 이상 7,000만 · 신혼 8,500만 원 이하)",
                "house_cap": "5억 원 이하 (신혼·2자녀 6억 원 이하)",
                "limit": "일반 2억 · 생애최초 2.4억 · 신혼/2자녀 3.2억",
                "rate": "연 2.85% ~ 4.15% (소득·만기별 기본금리)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0503/FP05030103.jsp",
            },
            {
                "name": "아낌e 보금자리론",
                "target": "무주택자 또는 일시적 2주택 처분 조건",
                "income": "부부합산 연 7,000만 원 이하 (신혼 8,500만 · 미성년 1자녀 9,000만 · 다자녀 1억 원 이하)",
                "house_cap": "6억 원 이하",
                "limit": "최대 3.6억 원 (생애최초 4.2억 · LTV·DTI 요건 충족 시)",
                "rate": "연 5.00% ~ 5.30% (2026-12 HF 공시 기본금리 · 우대 별도)",
                "source": "한국주택금융공사 (2026-12 공시)",
                "url": "https://bank.hf.go.kr/IBPD01M001",
            },
            {
                "name": "신생아 특례 버팀목 (전세)",
                "target": "2년 내 출산·입양 무주택 임차 가구",
                "income": "부부합산 연 1.3억 원 이하 (맞벌이 합산 2억 원 이하 · 단, 부부 각자 소득 1.3억 원 이하)",
                "house_cap": "수도권 보증금 5억 원 이하 · 85㎡ 이하",
                "limit": "최대 2.4억 원 (보증금 80% 이내, 조정 반영)",
                "rate": "연 1.3% ~ 4.3% (4년 특례 기본, 우대 별도)",
                "source": "주택도시기금 · 금융위(2025.6 조정)",
                "url": "https://nhuf.molit.go.kr/FP/FP05/FP0502/FP05021401.jsp",
            },
        ],
    }
