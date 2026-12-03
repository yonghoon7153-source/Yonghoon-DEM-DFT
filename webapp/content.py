"""content.py — 웹앱 뷰 모델 · 스냅샷 로더 · 서버 계산 SVG 스파크라인 · 초보자 용어집."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from krx_desk import comic_pipeline, db
from krx_desk.config import COMICS_DIR, DB_PATH, LATEST_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE

NAV_ITEMS = [
    ("home", "/", "모닝 브리핑", "i-home"),
    ("screener", "/screener", "반등 스크리너", "i-chart"),
    ("comic", "/comic", "오늘의 국장", "i-comic"),
    ("guide", "/guide", "초보자 가이드", "i-book"),
]

BEGINNER_GLOSSARY = [
    {
        "term": "고점 대비 낙폭 (5Y · 1Y · 6M · 3M · 1M)",
        "badge": "가격 위치",
        "desc": "해당 기간 중 가장 비쌌던 고점 대비 현재 주가가 몇 % 내려와 있는지 보여줍니다. 상장 기간이 5년(1,000봉) 또는 1년(200봉) 미만인 종목은 상세 화면에 실제 관측 봉 수(상장 N봉)를 함께 표시합니다.",
    },
    {
        "term": "재무 점수 (0/4 ~ 4/4 · 미수집 구분)",
        "badge": "기업 체력",
        "desc": "① 흑자 경영(영업이익·순이익 흑자), ② 실적 성장(매출 또는 영업이익 증가 — 단, 매출 증가·영업이익 감소 시 별도 경고 표시), ③ 자본 효율(ROE 5% 이상), ④ 안정·밸류(부채비율 200% 이하 & 적정 PBR/PER) 4가지 기준입니다. 재무 미수집 기업은 0점 불합격과 구분해 '미수집'으로 표시합니다.",
    },
    {
        "term": "기술 조건 (0/5 ~ 5/5 충족)",
        "badge": "스크리닝 체크",
        "desc": "① 20일 이평선 상회, ② MACD 모멘텀 개선, ③ 일봉 RSI(14) 38~74 중립~강세 구간, ④ 5일/20일 평균 거래량 비율 1.05배 이상, ⑤ 저점 높이기(Higher Low) 또는 1M 고점 근접 5가지 기술 조건의 충족 개수입니다. '5/5 충족'은 수익률이나 바닥 확정을 보장하지 않으며, 반드시 유동성·급등(🔥)·실적·공시를 함께 검증해야 합니다.",
    },
    {
        "term": "🔥 급등 주의 (단기 급등 — 쫓아가지 않기)",
        "badge": "위험 경고",
        "desc": "최근 1주(5거래일) +15% 이상 또는 3일 +12% 이상 급등한 종목에 붙습니다. 기술 조건 5/5를 충족하더라도 이미 단기 급등한 구간은 변동성이 크므로 추격 매수 자제를 권장합니다.",
    },
    {
        "term": "IN 신규 진입 / OUT 이탈 (실제 이력 비교)",
        "badge": "주간 변화",
        "desc": "직전 5거래일 전 같은 탭의 확정 명단과 비교해 새로 진입한 종목은 IN, 이탈한 종목은 OUT으로 표시합니다. 과거 확정 이력이 없는 첫 기준일에는 임의 추정 대신 '비교 대기'로 정직하게 표시합니다.",
    },
    {
        "term": "외국인 · 기관 · 개인 수급 및 상승·보합·하락",
        "badge": "시장 체온",
        "desc": "네이버 금융 경유 KRX 시장 데이터 기준으로 외국인·기관·개인 순매수와 상승·보합(전일 종가 대비 0%)·하락 종목 수를 보여줍니다. 국내 지수·외환·미국 지수는 각 시장별 관측 시각과 세션(마감/장중)을 분리 표기합니다.",
    },
]


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_snapshot() -> dict[str, Any]:
    return _load_json(
        LATEST_DIR / "snapshot.json",
        {
            "meta": {
                "generated_at": "아직 수집 전",
                "as_of_date": "-",
                "prev_compare_date": "-",
                "total_symbols_db": 0,
                "analyzed_count": 0,
                "corp_liquid_count": 0,
                "market_counts": {},
                "confirmed_5_5_count": 0,
                "fin_and_rebound_count": 0,
                "surge_warn_count": 0,
            },
            "macro": {"updated_at": "", "indices": [], "breadth": {}},
            "sectors": [],
            "tabs": {
                "top30": [],
                "weekly_changes": [],
                "top100": [],
                "watch_candidates": [],
                "etf_rebound": [],
            },
        },
    )


def load_stocks_index() -> dict[str, Any]:
    return _load_json(LATEST_DIR / "stocks_index.json", {"as_of_date": "-", "count": 0, "items": []})


def load_featured_details() -> dict[str, Any]:
    return _load_json(LATEST_DIR / "featured_details.json", {})


def load_briefing(target_date: str | None = None) -> dict[str, Any]:
    """P0-6: 날짜별 만화·브리핑·Codex 교차검수를 단일 날짜 묶음으로 정합 조회."""
    raw_archive = comic_pipeline.list_comic_archive()
    archive = [a for a in raw_archive if a.get("sheet_image")]
    by_date = {a.get("date"): a for a in archive}

    briefing: dict[str, Any] | None = None
    if target_date:
        day_brief = COMICS_DIR / target_date / f"briefing_{target_date}.json"
        if day_brief.exists():
            briefing = _load_json(day_brief, None)

    if briefing is None:
        briefing = _load_json(
            LATEST_DIR / "briefing.json",
            {
                "date": "-",
                "generated_at": "-",
                "market_line": "",
                "hot_topics": [],
                "news": [],
                "youtube": [],
                "comic": None,
            },
        )

    # Bind matching comic manifest for the active briefing date (never mix dates!)
    selected_date = target_date or briefing.get("date")
    if selected_date in by_date:
        briefing["comic"] = by_date[selected_date]
    elif archive and not (briefing.get("comic") or {}).get("sheet_image"):
        fallback_date = archive[0].get("date")
        fb_brief = COMICS_DIR / str(fallback_date) / f"briefing_{fallback_date}.json"
        if fb_brief.exists():
            briefing = _load_json(fb_brief, briefing)
        briefing["comic"] = archive[0]

    briefing["archive"] = archive
    active_date = (briefing.get("comic") or {}).get("date") or briefing.get("date")
    briefing["date_consistent"] = bool(
        active_date and briefing.get("date") and active_date == briefing.get("date")
    )

    # Attach Codex cross-review JSON ONLY for the matching active_date
    codex_review = None
    if active_date and active_date != "-":
        cr_path = COMICS_DIR / active_date / f"codex_review_{active_date}.json"
        if cr_path.exists():
            codex_review = _load_json(cr_path, None)
    briefing["codex_review"] = codex_review
    return briefing


def load_detail_shard(bucket: str) -> dict[str, Any]:
    if not bucket or len(bucket) != 2 or not bucket.isdigit():
        return {}
    return _load_json(LATEST_DIR / "details" / f"{bucket}.json", {})


def sparkline_svg_points(values: list[float], width: int = 120, height: int = 34, pad: int = 3) -> str:
    """서버 계산 SVG polyline 좌표 (JS 없이도 홈 지수 차트 즉시 렌더)."""
    if not values or len(values) < 2:
        return ""
    lo = min(values)
    hi = max(values)
    span = (hi - lo) or 1.0
    step = (width - pad * 2) / (len(values) - 1)
    pts = []
    for i, v in enumerate(values):
        x = pad + i * step
        y = height - pad - ((v - lo) / span) * (height - pad * 2)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def sector_heat_level(pct: float) -> str:
    """lottery.css의 9단계 OKLab 발산형 토큰 클래스 매핑 (주간 업종 변동폭 기준 세밀한 그라데이션)."""
    if pct >= 16.0:
        return "hm-p4"
    if pct >= 10.5:
        return "hm-p3"
    if pct >= 5.5:
        return "hm-p2"
    if pct >= 1.2:
        return "hm-p1"
    if pct <= -16.0:
        return "hm-n4"
    if pct <= -10.5:
        return "hm-n3"
    if pct <= -5.5:
        return "hm-n2"
    if pct <= -1.2:
        return "hm-n1"
    return "hm-0"


def fmt_int(val: Any) -> str:
    if val is None or val == "":
        return "—"
    try:
        return f"{int(round(float(val))):,}"
    except Exception:
        return str(val)


def fmt_pct(val: Any, sign: bool = False, decimals: int = 0) -> str:
    if val is None or val == "":
        return "—"
    try:
        num = float(val)
        if decimals == 0:
            r = int(round(num))
            if r == 0:
                return "0%"
            return f"{r:+}%" if sign else f"{r}%"
        return f"{num:+.{decimals}f}%" if sign else f"{num:.{decimals}f}%"
    except Exception:
        return "—"


def fmt_eok(val: Any) -> str:
    """억 원 단위 숫자를 '1조 2,340억' 또는 '5,420억' 형태로 읽기 쉽게 변환."""
    if val is None:
        return "—"
    try:
        v = int(round(float(val)))
    except Exception:
        return "—"
    sign = "+" if v > 0 else ("-" if v < 0 else "")
    av = abs(v)
    if av >= 10_000:
        jo = av // 10_000
        rem = av % 10_000
        return f"{sign}{jo:,}조 {rem:,}억" if rem else f"{sign}{jo:,}조"
    return f"{sign}{av:,}억"


def palette_items(snapshot: dict[str, Any], stocks_idx: dict[str, Any]) -> list[dict[str, str]]:
    """⌘K 빠른 검색 팔레트 항목 (페이지 + 섹터 + 상위 종목)."""
    items = [
        {"kind": "화면", "title": "모닝 브리핑 (홈)", "sub": "지수 · 수급 · 업종 히트맵 · 상위 종목 · 오늘의 국장", "href": "/"},
        {"kind": "화면", "title": "반등 신호 스크리너 (TOP 30 / 100 / 전종목)", "sub": "4,300+ 종목 재무·기술 조건 분석표", "href": "/screener"},
        {"kind": "화면", "title": "💬 오늘의 국장 · 핫이슈 · 유튜브", "sub": "오늘의 6컷 시황 만화와 팩트체크 핫이슈", "href": "/comic"},
        {"kind": "화면", "title": "초보자 가이드 · 분석 기준", "sub": "재무 4/4 · 기술 조건 5/5 · 주의사항", "href": "/guide"},
        {"kind": "화면", "title": "F&Q · 불편·질문·제안 게시판", "sub": "쓰다가 걸린 점·궁금한 것·기능 제안 남기기", "href": "/faq"},
    ]
    for sec in snapshot.get("sectors", [])[:15]:
        items.append({
            "kind": "업종",
            "title": sec["sector"],
            "sub": f"1주 {sec['avg_1w']:+.1f}% · 5/5 충족 {sec['confirmed_count']}종목",
            "href": f"/screener?sector={sec['sector']}",
        })
    return items


def recent_run_logs() -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        return db.get_recent_runs(limit=8, db_path=DB_PATH)
    except Exception:
        return []


def schedule_summary() -> str:
    return f"매일 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} KST (Asia/Seoul)"


FILTERS = {
    "fmt_int": fmt_int,
    "fmt_pct": fmt_pct,
    "fmt_eok": fmt_eok,
    "sparkline_pts": sparkline_svg_points,
    "heat_cls": sector_heat_level,
}
