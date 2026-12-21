"""news_youtube.py — 수도권 부동산 뉴스 RSS · 유튜브 Atom 피드 · Codex Dots Drive 인박스 수집기 + PII 이중 검증 (stdlib only)."""
from __future__ import annotations

import html
import json
import re
import ssl
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

from re_desk.config import DRIVE_INBOX_CANDIDATES, INBOX_DIR, POLICY_RULES

RE_NEWS_RSS: list[tuple[str, str]] = [
    ("매일경제 부동산", "https://www.mk.co.kr/rss/50300009/"),
    ("조선일보 경제", "https://www.chosun.com/arc/outboundfeeds/rss/category/economy/?outputType=xml"),
    (
        "구글뉴스 부동산",
        "https://news.google.com/rss/search?q=%EC%84%9C%EC%9A%B8+%EC%95%84%ED%8C%8C%ED%8A%B8+%EB%B6%80%EB%8F%99%EC%82%B0+%EC%A3%BC%EB%8B%B4%EB%8C%80&hl=ko&gl=KR&ceid=KR:ko",
    ),
]

RE_YOUTUBE_CHANNELS: list[tuple[str, str, str]] = [
    ("부읽남TV", "UC2QeHNJFfuQWB4cy3M-745g", "거시·시장 분석"),
    ("월급쟁이부자들TV", "UCDSj40X9FFUAnx1nv7gQhcA", "실전 내집마련"),
    ("집코노미", "UCAVdqlngIAxHtwlCA2hjv3A", "한국경제 부동산"),
    ("땅집고", "UCFhF5oooL5ugxHKvTxBD75Q", "조선일보 현장·임장"),
    ("빠숑의세상답사기", "UC4VGD9xFfwZnPc5OypM0OuQ", "입지·재건축"),
]

_RE_KEYWORDS = (
    "아파트", "부동산", "집값", "전세", "월세", "매매", "분양", "청약", "재건축", "재개발",
    "주담대", "대출", "DSR", "LTV", "코픽스", "COFIX", "금리", "기준금리", "토지거래허가",
    "강남", "서초", "송파", "마용성", "분당", "과천", "동탄", "광교", "선도지구", "GTX",
    "입주", "미분양", "양도세", "종부세", "보유세", "신도시", "임대차", "전세가율",
)

_PII_PATTERNS = [
    re.compile(r"01[016789]-?\d{3,4}-?\d{4}"),
    re.compile(r"\b\d{6}-?[1-4]\d{6}\b"),  # 주민등록번호 형태
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"\[[^\]]{1,24}\]\s*\[(?:오전|오후)\s*\d{1,2}:\d{2}\]"),
    re.compile(r"(?:카카오톡|오픈채팅|단톡방)\s*[:：]?\s*\S+"),
]

_TAG_RE = re.compile(r"<[^>]+>")


def safe_http_url(url: Any) -> str:
    if not isinstance(url, str):
        return ""
    u = url.strip()
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme.lower() in ("http", "https") and parsed.netloc:
        return u
    return ""


def scrub_pii(text: Any, max_len: int = 240) -> str:
    if not isinstance(text, str):
        return ""
    t = html.unescape(_TAG_RE.sub("", text))
    t = re.sub(r"\s+", " ", t).strip()
    for pat in _PII_PATTERNS:
        t = pat.sub("", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:max_len]


def find_pii_leaks(obj: Any, path: str = "$") -> list[str]:
    """P1-15: 공개 JSON/HTML에 전화번호·이메일·카톡 대화 헤더·비-HTTP URL이 잔존하는지 독립 전수 검사."""
    leaks: list[str] = []
    if isinstance(obj, str):
        for pat in _PII_PATTERNS:
            if pat.search(obj):
                leaks.append(f"{path}:pii_pattern")
                break
        if "C:\\Users\\" in obj or "G:\\내 드라이브" in obj:
            leaks.append(f"{path}:local_path")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("url", "link", "source_url") and isinstance(v, str) and v.strip():
                if not safe_http_url(v):
                    leaks.append(f"{path}.{k}:unsafe_url")
            leaks.extend(find_pii_leaks(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            leaks.extend(find_pii_leaks(item, f"{path}[{i}]"))
    return leaks


def _is_re_relevant(title: str) -> bool:
    return any(kw in title for kw in _RE_KEYWORDS)


def _fetch_text(url: str, timeout: int = 10) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_re_news(limit: int = 24) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for source_name, rss_url in RE_NEWS_RSS:
        try:
            xml_txt = _fetch_text(rss_url, timeout=10)
            root = ET.fromstring(xml_txt)
            for node in root.findall(".//item"):
                title = scrub_pii(node.findtext("title") or "", max_len=140)
                link = safe_http_url(node.findtext("link") or "")
                pub = (node.findtext("pubDate") or "").strip()
                desc = scrub_pii(node.findtext("description") or "", max_len=180)
                if not title or not link:
                    continue
                if source_name == "조선일보 경제" and not _is_re_relevant(title):
                    continue
                norm = re.sub(r"[^가-힣A-Za-z0-9]", "", title)[:32]
                if norm in seen_titles:
                    continue
                seen_titles.add(norm)
                items.append({
                    "title": title,
                    "source": source_name,
                    "url": link,
                    "published": pub[:25],
                    "summary": desc if desc and desc != title else "",
                    "origin": "rss",
                })
                if len(items) >= limit:
                    break
        except Exception:
            continue
        if len(items) >= limit:
            break
    return items


def fetch_re_youtube(per_channel: int = 3) -> list[dict[str, Any]]:
    videos: list[dict[str, Any]] = []
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    for ch_name, ch_id, focus in RE_YOUTUBE_CHANNELS:
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch_id}"
        try:
            xml_txt = _fetch_text(url, timeout=10)
            root = ET.fromstring(xml_txt)
            entries = root.findall("a:entry", ns)
            added = 0
            for ent in entries:
                title = scrub_pii(ent.findtext("a:title", "", ns), max_len=120)
                vid = (ent.findtext("yt:videoId", "", ns) or "").strip()
                pub = (ent.findtext("a:published", "", ns) or "")[:10]
                if not title or not vid:
                    continue
                if not _is_re_relevant(title) and added == 0 and len(entries) > 3:
                    continue
                videos.append({
                    "channel": ch_name,
                    "focus": focus,
                    "title": title,
                    "video_id": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                    "published": pub,
                })
                added += 1
                if added >= per_channel:
                    break
        except Exception:
            continue
    videos.sort(key=lambda v: v.get("published", ""), reverse=True)
    return videos[:12]


def sanitize_kei_inbox_public(raw: Any) -> dict[str, Any] | None:
    """P1-15: 공개 가능한 화이트리스트 필드만 재구성하고 PII가 남아 있으면 차단."""
    if not isinstance(raw, dict):
        return None
    highlights: list[dict[str, Any]] = []
    for h in (raw.get("highlights") or [])[:8]:
        if not isinstance(h, dict):
            continue
        topic = scrub_pii(h.get("topic") or "", 80)
        summary = scrub_pii(h.get("summary") or "", 240)
        url = safe_http_url(h.get("url") or "")
        areas = [scrub_pii(a, 24) for a in (h.get("areas") or []) if isinstance(a, str) and scrub_pii(a, 24)][:4]
        if topic or summary:
            highlights.append({"topic": topic or "시장 포인트", "summary": summary, "areas": areas, "url": url})

    links: list[dict[str, str]] = []
    seen_u: set[str] = set()
    for lnk in (raw.get("reference_urls") or [])[:15]:
        if not isinstance(lnk, dict):
            continue
        u = safe_http_url(lnk.get("url") or "")
        if not u or u in seen_u:
            continue
        seen_u.add(u)
        links.append({
            "title": scrub_pii(lnk.get("title") or "참고 기사", 120) or "참고 기사",
            "url": u,
            "source": scrub_pii(lnk.get("source") or "큐레이션 참고", 40) or "큐레이션 참고",
        })

    if not highlights and not links:
        return None

    out = {
        "as_of_date": scrub_pii(raw.get("as_of_date") or "", 16),
        "source_label": "모닝 부동산 큐레이션 (Drive 자동 연동)",
        "collected_at": scrub_pii(raw.get("collected_at") or "", 32),
        "market_mood": scrub_pii(raw.get("market_mood") or "", 220),
        "highlights": highlights,
        "reference_urls": links,
        "keywords": [scrub_pii(k, 24) for k in (raw.get("keywords") or []) if isinstance(k, str) and scrub_pii(k, 24)][:8],
        "item_count": len(highlights) + len(links),
    }
    if find_pii_leaks(out):
        return None
    return out


def load_kei_drive_inbox(as_of_date: str) -> dict[str, Any] | None:
    """Codex Dots가 Google Drive RE/inbox/YYYY-MM-DD/kei_realestate_YYYY-MM-DD.json에 저장한
    당일 브리핑을 검증(날짜 정확 일치 + 항목 1건 이상 + PII 0건) 후 반환합니다."""
    candidates: list[Path] = []
    for drive_inbox in DRIVE_INBOX_CANDIDATES:
        candidates.append(drive_inbox / as_of_date / f"kei_realestate_{as_of_date}.json")
        candidates.append(drive_inbox / f"kei_realestate_{as_of_date}.json")
    candidates.append(INBOX_DIR / as_of_date / f"kei_realestate_{as_of_date}.json")

    found_path: Path | None = None
    for p in candidates:
        if p.is_file() and p.stat().st_size > 2:
            found_path = p
            break
    if found_path is None:
        return None

    try:
        raw = json.loads(found_path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None
    if not isinstance(raw, dict):
        return None

    # R2-P1-12: 파일 내부 as_of_date 필수(누락·공백·불일치 전부 거부!) + 수집일 불일치 거부!
    file_date = str(raw.get("as_of_date") or "").strip()
    if not file_date or file_date != as_of_date:
        return None
    collected_at_raw = str(raw.get("collected_at") or "").strip()
    if collected_at_raw:
        m_cd = re.match(r"^(\d{4}-\d{2}-\d{2})", collected_at_raw)
        if m_cd and m_cd.group(1) != as_of_date:
            return None

    norm_highlights: list[dict[str, Any]] = []
    for item in (raw.get("highlights") or raw.get("briefing_items") or [])[:8]:
        if isinstance(item, str):
            txt = scrub_pii(item, 220)
            if txt:
                norm_highlights.append({"topic": "시장 메모", "summary": txt, "areas": [], "url": ""})
        elif isinstance(item, dict):
            raw_topic = scrub_pii(item.get("topic") or item.get("title") or "", 80)
            raw_summary = scrub_pii(item.get("summary") or item.get("body") or "", 240)
            # R2-P1-12: 빈 객체({})가 기본 제목 "시장 포인트"로 채택되지 않도록 실질 텍스트 필수!
            if not raw_topic and not raw_summary:
                continue
            norm_highlights.append({
                "topic": raw_topic or "시장 포인트",
                "summary": raw_summary,
                "areas": item.get("areas") or item.get("regions") or [],
                "url": item.get("url") or item.get("link") or "",
            })

    norm_links: list[dict[str, str]] = []
    for link in (raw.get("reference_urls") or raw.get("links") or raw.get("articles") or [])[:15]:
        if isinstance(link, str):
            u = safe_http_url(link)
            if u:
                norm_links.append({"title": "참고 기사", "url": u, "source": "큐레이션 링크"})
        elif isinstance(link, dict):
            u = safe_http_url(link.get("url") or link.get("link") or "")
            if not u:
                continue
            norm_links.append({
                "title": link.get("title") or "참고 기사",
                "url": u,
                "source": link.get("source") or "큐레이션 참고",
            })

    if not norm_highlights and not norm_links:
        return None

    return sanitize_kei_inbox_public({
        "as_of_date": file_date,
        "collected_at": collected_at_raw or datetime.now().strftime("%Y-%m-%d 10:00"),
        "market_mood": raw.get("market_mood") or raw.get("summary") or "",
        "highlights": norm_highlights,
        "reference_urls": norm_links,
        "keywords": raw.get("keywords") or raw.get("tags") or [],
    })


def _match_news_for_topic(
    news_items: list[dict[str, Any]],
    strong_keywords: tuple[str, ...],
    context_keywords: tuple[str, ...] = (),
    exclude_keywords: tuple[str, ...] = (),
    fallback_url: str = "",
    fallback_source: str = "편집 데스크 해설",
) -> tuple[str, str]:
    """R2-P1-09: 일반 단어('서울','분당') 1건 우연 일치를 차단하고 구체적 주제·맥락 복합 점수(>=2)일 때만 기사 연결."""
    best_score = 0
    best_pair: tuple[str, str] | None = None
    for n in news_items:
        title = str(n.get("title") or "")
        summary = str(n.get("summary") or "")
        hay = f"{title} {summary}"
        if exclude_keywords and any(ex in hay for ex in exclude_keywords):
            continue
        strong_hits = sum(1 for kw in strong_keywords if kw in title) * 2 + sum(1 for kw in strong_keywords if kw in summary)
        if strong_hits <= 0:
            continue
        ctx_hits = sum(1 for kw in context_keywords if kw in hay) if context_keywords else 1
        if context_keywords and ctx_hits <= 0:
            continue
        score = strong_hits + ctx_hits
        u = safe_http_url(n.get("url") or "")
        if u and score >= 2 and score > best_score:
            best_score = score
            best_pair = (u, str(n.get("source") or "관련 기사"))
    if best_pair:
        return best_pair
    return fallback_url, fallback_source


def build_default_stories(
    as_of_date: str,
    rates: dict[str, Any],
    macro: dict[str, Any],
    top_gainers_gg: list[dict[str, Any]],
    inbox_data: dict[str, Any] | None,
    news_items: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """P1-11: 경기 스토리엔 경기 지역만, 기사 출처는 키워드 정합 매칭, 2026-12 공식 금융규정 반영."""
    seoul_avg = macro.get("seoul_avg_sale_eok")
    gg_avg = macro.get("gg_avg_sale_eok")
    kb_jr_off = POLICY_RULES["kb_official_seoul_jeonse_ratio_pct"]
    bok = rates.get("bok_base_rate", 3.25)
    cofix = rates.get("cofix_new", 3.74)
    kr5y = rates.get("kr5y", 3.61)
    stress_cap = POLICY_RULES["stress_dsr_capital_pp"]

    # R2-P0-03 (R4): 주간 변동률이 실제 존재하는 경기 상승 상위만 사용 (결측 시 가짜 상위권 생성 금지!)
    gg_only = [r for r in top_gainers_gg if r.get("sido") == "경기" and r.get("wow_sale_pct") is not None]
    top_areas = [r["name"] for r in gg_only[:3]]
    top_codes = [{"kb_code": r["kb_code"], "name": r["name"]} for r in gg_only[:3]]

    # R2-P1-09: 정책 주제는 공식 발표 우선, 입지 주제는 지역+핵심사건 복합 일치 시에만 RSS 기사 연결!
    s1_url, s1_src = _match_news_for_topic(
        news_items,
        strong_keywords=("스트레스 DSR", "DSR", "주담대", "주택담보대출", "코픽스", "COFIX", "보금자리론", "디딤돌"),
        context_keywords=("금리", "대출", "한도", "금융위", "은행"),
        fallback_url="https://www.fsc.go.kr/no010101/85432",
        fallback_source="금융위원회 공식 발표",
    )
    s2_url, s2_src = _match_news_for_topic(
        news_items,
        strong_keywords=("집값", "규제지역", "투기과열", "조정대상", "토지거래허가", "양극화", "매매가"),
        context_keywords=("서울", "강남", "강북", "아파트"),
        exclude_keywords=("미리내집", "장기전세", "공공임대", "행복주택", "전세 비상", "전셋값", "전세 대란", "전세난"),
        fallback_url="https://www.korea.kr/briefing/pressReleaseView.do?newsId=156794486",
        fallback_source="국토교통부 규제지역 발표",
    )
    s3_url, s3_src = _match_news_for_topic(
        news_items,
        strong_keywords=("반도체", "GTX", "클러스터", "동탄", "판교", "광교"),
        context_keywords=("경기", "용인", "화성", "수원", "성남"),
        exclude_keywords=("1기 신도시", "선도지구", "특별정비구역"),
        fallback_url="https://data.kbland.kr/",
        fallback_source="KB부동산 데이터허브 주간 시계열",
    )
    s4_url, s4_src = _match_news_for_topic(
        news_items,
        strong_keywords=("전세가율", "전세보증", "HUG", "전셋값", "전세 가격", "전세난"),
        context_keywords=("전세", "임대차", "보증", "서울", "수도권"),
        fallback_url="https://www.khug.or.kr/hug/web/ig/dr/igdr000001.jsp?tabMenu=Y",
        fallback_source="HUG 전세보증 공식 안내",
    )
    s5_url, s5_src = _match_news_for_topic(
        news_items,
        strong_keywords=("1기 신도시", "선도지구", "특별정비구역", "재건축", "분담금"),
        context_keywords=("분당", "평촌", "일산", "중동", "산본", "정비"),
        fallback_url="",
        fallback_source="편집 데스크 해설",
    )

    seoul_avg_txt = f"{seoul_avg:.2f}억" if isinstance(seoul_avg, (int, float)) else "집계 중"
    gg_avg_txt = f"{gg_avg:.2f}억" if isinstance(gg_avg, (int, float)) else "집계 중"
    gn_avg = macro.get("gangnam_avg_sale_eok")
    gb_avg = macro.get("gangbuk_avg_sale_eok")
    gn_gb_txt = (
        f"(강남11구 {gn_avg:.2f}억 · 강북14구 {gb_avg:.2f}억)"
        if isinstance(gn_avg, (int, float)) and isinstance(gb_avg, (int, float))
        else "(권역별 월간 집계 참고)"
    )
    simple_jr = macro.get("seoul_simple_price_ratio")
    simple_jr_txt = (
        f"평균가격 단순비율({simple_jr:.1f}%)과 산식 차이를 구분해 읽어야 합니다."
        if isinstance(simple_jr, (int, float))
        else "평균가격 단순비율(동일 기준월 집계 시 산출)과 산식 차이를 구분해 읽어야 합니다."
    )
    kb_jr_month = macro.get("seoul_kb_official_jeonse_ratio_month") or POLICY_RULES["kb_official_seoul_jeonse_ratio_month"]

    stories: list[dict[str, Any]] = [
        {
            "id": "story-rates-dsr",
            "tag": "금리·대출 규제",
            "headline": f"수도권 스트레스 DSR {stress_cap:.1f}%p·시가별 6·4·2억 한도 — 주담대 계산기가 달라졌다",
            "hook": f"기준금리 {bok:.2f}%·신규 COFIX {cofix:.2f}%·국고채 5년 {kr5y:.2f}% 환경에 수도권 3.00%p 스트레스 금리와 집값 구간별 대출 상한(15억↓ 6억 · 25억↓ 4억 · 25억↑ 2억)이 함께 작동합니다.",
            "story_arc": [
                {"step": "발단", "text": f"한국은행 기준금리 {bok:.2f}%와 COFIX {cofix:.2f}% 상승에 더해, 수도권·규제지역 구입 목적 주담대는 3.00%p 스트레스 하한과 만기 30년 이내 제한이 적용됩니다."},
                {"step": "전개", "text": "30년 만기 기준 5년 주기형(+1.20%p)과 변동형(+3.00%p) 간 한도 격차가 1억 원 가까이 벌어지며, 규제지역 무주택 LTV 40%(생애최초 70%) 적용 여부도 당락을 가릅니다."},
                {"step": "관전 포인트", "text": "홈 화면 시뮬레이터에서 현금·연소득·부대비용(집값 3% 가정)을 넣고 내 예산 내 등록 단지가 실제로 있는 지역부터 압축하세요."},
            ],
            "watch_areas": [
                {"kb_code": "1135000000", "name": "노원구"},
                {"kb_code": "1153000000", "name": "구로구"},
                {"kb_code": "4119000000", "name": "부천시"},
            ],
            "bull_vs_bear": "강세론: 5년 주기형·디딤돌(최대 2~3.2억)·신생아 특례(최대 4억) 등 실수요 자금이 중저가 단지를 지지 / 신중론: 15억·25억 대출 총액 상한으로 고가 갈아타기 속도 둔화",
            "beginner_tip": "수도권 30년 주담대는 변동형보다 '5년 주기형(가산 40%)'이 심사금리를 1.8%p 낮춰 한도 확보에 유리합니다.",
            "source_url": s1_url,
            "source_name": s1_src,
        },
        {
            "id": "story-seoul-bifurcation",
            "tag": "서울 규제·양극화",
            "headline": f"서울 25구 전역 규제 유지 속 평균 {seoul_avg_txt} — 고가 관망 vs 실수요 키 맞추기",
            "hook": "국토부가 2026년 12월 18일 서울 전역과 경기 15개 규제지역 유지를 확정하면서, 15억 이하 대출 한도(최대 6억) 안쪽 대단지로 실거주 수요가 집중되고 있습니다.",
            "story_arc": [
                {"step": "발단", "text": f"KB 월간 기준 서울 아파트 평균 매매가는 {seoul_avg_txt}{gn_gb_txt}로 권역 격차가 큽니다."},
                {"step": "전개", "text": "25억 초과 초고가 단지는 주담대 상한 2억 제한과 토허제 실거주 의무가 겹쳐 현금 부자 중심으로 재편되는 반면, 9억~14억 역세권 단지는 실수요 거래가 이어집니다."},
                {"step": "관전 포인트", "text": "서울 25구 모두 규제지역(일반 무주택 LTV 40%, 생애최초 70%)이므로 본인 자금 여건에 맞는 동별 대표 단지를 먼저 추려야 합니다."},
            ],
            "watch_areas": [
                {"kb_code": "1120000000", "name": "성동구"},
                {"kb_code": "1144000000", "name": "마포구"},
                {"kb_code": "1159000000", "name": "동작구"},
            ],
            "bull_vs_bear": "강세론: 입주 물량 감소와 직주근접 선호가 서울 역세권 하단을 지지 / 신중론: 규제지역 LTV 40%·DSR 3.0%p 이중 장벽으로 추격 매수 제한",
            "beginner_tip": "구 평균 추정가만 보지 말고, 상세 패널에서 동별 대표 단지의 실제 참고가격과 본인 예산의 차이를 꼭 대조하세요.",
            "source_url": s2_url,
            "source_name": s2_src,
        },
        {
            "id": "story-gg-semicon-gtx",
            "tag": "경기 남부·GTX",
            "headline": (
                f"경기 평균 {gg_avg_txt}인데 {', '.join(top_areas[:2])} 등 남부 핵심축만 강한 이유"
                if top_areas
                else f"경기 평균 {gg_avg_txt} — 규제지역(남부 핵심축) vs 비규제 외곽 온도차"
            ),
            "hook": "경기도 42개 시·구를 지도로 보면 규제지역(분당·영통·과천·동탄구·기흥·구리 등)과 비규제 외곽의 온도차가 극명합니다.",
            "story_arc": [
                {
                    "step": "발단",
                    "text": (
                        f"이번 주 KB 주간 매매지수 기준 경기도 상위권은 {', '.join(top_areas)} 등 일자리·철도 직결 지역이 차지했습니다."
                        if top_areas
                        else "이번 주는 직전 주 비교 관측 결측으로 경기도 주간 상승 순위가 미산출되었으며, 규제지역과 비규제 외곽의 입지 격차를 중심으로 점검합니다."
                    ),
                },
                {"step": "전개", "text": "판교 테크노밸리·삼성 반도체(수원·화성·기흥) 고소득 수요와 GTX-A·신분당선 체감이 맞물렸으며, 반대로 비규제 외곽(김포·파주·부천 등)은 LTV 70% 실속 수요를 흡수 중입니다."},
                {"step": "관전 포인트", "text": "화성시는 동탄구만 규제지역으로 부분 지정돼 있어, 같은 시라도 동·주소에 따라 LTV와 대출 상한이 달라집니다."},
            ],
            "watch_areas": top_codes,
            "bull_vs_bear": "강세론: 반도체 일자리·GTX-A 개통이 남부 핵심지 전세·매매를 동시 견인 / 신중론: 경기 15개 규제지역 확대 여파 및 일부 지역 공급 부담",
            "beginner_tip": "지도에서 '지하철 ON → 신분당선·GTX-A·수인분당선'을 켜고 규제/비규제 배지를 함께 비교해 보세요.",
            "source_url": s3_url,
            "source_name": s3_src,
        },
        {
            "id": "story-jeonse-squeeze",
            "tag": "전세·보증안전",
            "headline": f"KB 공식 서울 전세가율 {kb_jr_off:.1f}% — 전세 강세 속 HUG 보증 요건 먼저 점검",
            "hook": "매수 관망 수요가 전세로 머물면서 서울·경기 핵심지 주간 전세지수가 꾸준히 오르고 있습니다. 계약 전 보증보험 산정 기준을 정확히 알아야 합니다.",
            "story_arc": [
                {"step": "발단", "text": "대출 한도 축소로 매수를 미룬 무주택 실수요자들이 학군지·신축 대단지 전세로 몰리고 있습니다."},
                {"step": "전개", "text": f"KB 세대수가중 공식 서울 전세가율은 약 {kb_jr_off:.1f}%({kb_jr_month} 기준)이며, {simple_jr_txt}"},
                {"step": "관전 포인트", "text": "HUG 전세보증보험(아파트)은 KB·한국부동산원 시세 우선(시세 부재 시 공시가격×140%)으로 주택가격을 산정한 뒤, 보증한도(주택가격×90% − 선순위채권 = 공시가 기준 시 공시가×126% − 선순위채권)와 선순위채권 한도(주택가격 60% 이내)를 모두 충족해야 가입됩니다."},
            ],
            "watch_areas": [
                {"kb_code": "1174000000", "name": "강동구"},
                {"kb_code": "1147000000", "name": "양천구"},
                {"kb_code": "4146500000", "name": "용인시 수지구"},
            ],
            "bull_vs_bear": "강세론: 전세 강세가 매매 하단을 받치는 전형적 흐름 / 신중론: 전세대출 DSR 확대 및 보증 심사 강화로 전세가 상단도 제약",
            "beginner_tip": "전세 계약 전 HUG 공식 기준(선순위채권·주택유형·KB시세/공시가 산정 순서)을 반드시 직접 조회하고 특약을 넣으세요.",
            "source_url": s4_url,
            "source_name": s4_src,
        },
        {
            "id": "story-1st-newtown-rebuild",
            "tag": "1기 신도시·정비",
            "headline": "분당·평촌·일산 선도지구 이후 — 초보자가 꼭 따져야 할 '추가 분담금'",
            "hook": "1기 신도시 선도지구 통합 재건축이 속도를 내고 있지만, 공사비 상승기에는 용적률·대지지분과 인근 준신축 가격을 반드시 비교해야 합니다.",
            "story_arc": [
                {"step": "발단", "text": "분당·평촌·일산·중동·산본 1기 신도시 선도지구 추진으로 노후 대단지 관심이 커졌습니다."},
                {"step": "전개", "text": "일반분양가가 높게 형성되는 분당·평촌과 외곽 단지 간 사업성·추가 분담금 격차가 뚜렷하게 나타나고 있습니다."},
                {"step": "관전 포인트", "text": "비규제 1기 신도시(일산·중동·산본)와 규제지역(분당·평촌)은 LTV(70% vs 40%)와 조합원 지위 양도 제한도 다르니 유의하세요."},
            ],
            "watch_areas": [
                {"kb_code": "4113500000", "name": "성남시 분당구"},
                {"kb_code": "4117300000", "name": "안양시 동안구"},
                {"kb_code": "4128500000", "name": "고양시 일산동구"},
            ],
            "bull_vs_bear": "강세론: 특별법 용적률 인센티브로 사업 속도 개선 / 신중론: 공사비·이주비 대출 규제·조합원 지위 양도 제한 변수",
            "beginner_tip": "재건축 초보 공식: (구축 매수가 + 예상 분담금 + 금융비용) < (입주 시점 인근 신축 예상가)인지 먼저 계산하세요.",
            "source_url": s5_url,
            "source_name": s5_src,
        },
    ]

    if inbox_data and inbox_data.get("highlights"):
        h0 = inbox_data["highlights"][0]
        ref_url = h0.get("url") or (inbox_data["reference_urls"][0]["url"] if inbox_data.get("reference_urls") else "")
        stories[0] = {
            "id": "story-kei-inbox",
            "tag": "모닝 큐레이션",
            "headline": h0.get("topic") or stories[0]["headline"],
            "hook": inbox_data.get("market_mood") or h0.get("summary") or stories[0]["hook"],
            "story_arc": [
                {"step": "발단", "text": h0.get("summary") or stories[0]["story_arc"][0]["text"]},
                {
                    "step": "전개",
                    "text": inbox_data["highlights"][1]["summary"]
                    if len(inbox_data["highlights"]) > 1
                    else stories[0]["story_arc"][1]["text"],
                },
                {
                    "step": "관전 포인트",
                    "text": inbox_data["highlights"][2]["summary"]
                    if len(inbox_data["highlights"]) > 2
                    else stories[0]["story_arc"][2]["text"],
                },
            ],
            "watch_areas": stories[0]["watch_areas"],
            "bull_vs_bear": stories[0]["bull_vs_bear"],
            "beginner_tip": stories[0]["beginner_tip"],
            "source_url": ref_url,
            "source_name": inbox_data.get("source_label", "모닝 큐레이션"),
        }

    return stories
