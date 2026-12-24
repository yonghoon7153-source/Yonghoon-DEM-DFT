"""news_youtube.py — 미국 증시(CNBC·MarketWatch·연합인포맥스·매일경제·Google News KR) + 글로벌/서학개미 유튜브 RSS 수집기."""
from __future__ import annotations

import calendar
import email.utils
import html
import logging
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

try:
    import feedparser  # type: ignore
except ImportError:  # pragma: no cover - clean Cloudflare Pages CI
    feedparser = None  # type: ignore

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - clean Cloudflare Pages CI
    requests = None  # type: ignore

from .config import HTTP_HEADERS, US_YOUTUBE_CHANNELS

KST = timezone(timedelta(hours=9))
logger = logging.getLogger(__name__)

NOISE_KEYWORDS = (
    "쇼핑", "특가", "맛집", "레시피", "쿠폰", "할인", "공동구매", "로또", "운세",
    "weather", "horoscope", "recipe", "celebrity", "sports", "nfl", "nba",
    # MarketWatch personal-finance family drama / advice columns (non-market noise)
    "my brother", "my sister", "my wife", "my husband", "my parents", "my son ", "my daughter",
    "am i selfish", "do i say yes", "i retired at", "christmas gifts", "bookmarked: news stories",
    "holiday gifts", "529 plan", "travel hack", "spring-break", "국립공원", "미국 관광",
    "조던 카드", "낙찰", "신규 상장", "22일 상장",
)

_US_INDEX_RECAP_RE = re.compile(
    r"(오전\s*브리핑|1분\s*시황|이슈인사이드|주요\s*3대\s*지수|s&p\s*500.*상승|나스닥\s*[0-9.]+%|"
    r"christmas\s+miracle|correction\s+territory|wild\s+week\s+in\s+stocks|daily\s+briefing)",
    re.I,
)

# 한국어 피드에서 국내 증시 전용 기사(코스피·코스닥·국내증권사 내부 등)가 미장 브리핑에 혼입되지 않도록 차단
KR_DOMESTIC_ONLY_KWS = (
    "코스피", "코스닥", "메리츠증권", "삼성액티브자산운용", "키움증권", "미래에셋증권",
    "하나증권", "신한투자증권", "한국투자증권", "nh투자증권", "kb증권", "은행채", "lcr의 덫",
    "한국거래소", "국민연금", "금융감독원", "한국은행", "국내 증시", "국장",
)

# 한국어 채널(한경TV/삼프로/슈카)에서 미국 증시 관련 영상만 선별하는 키워드
KO_US_FILTER_KWS = (
    "미국", "미장", "뉴욕", "월가", "나스닥", "s&p", "다우", "연준", "fed", "fomc",
    "파월", "트럼프", "관세", "엔비디아", "테슬라", "애플", "마이크로소프트", "아마존",
    "구글", "메타", "브로드컴", "빅테크", "반도체", "ai", "달러", "국채", "금리", "서학",
    "비트코인", "글로벌", "팔란티어", "오픈ai", "인플레", "cpi", "pce", "고용",
)

US_TOPIC_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("워싱턴·AI 규제·지정학", (
        "수출통제", "export control", "밀반출", "scandal", "waico", "내각", "상원", "senate",
        "하원", "congress", "관세", "tariff", "트럼프", "trump", "제재", "군비", "해병대", "지정학",
    )),
    ("실리콘밸리·AI 빅테크", (
        "앤트로픽", "anthropic", "클로드", "claude", "오픈ai", "openai", "애플", "apple",
        "구글", "alphabet", "메타", "meta", "아마존", "amazon", "팔란티어", "palantir",
        "gta", "빅테크", "ai 투자 2차",
    )),
    ("반도체·메모리·공급망", (
        "마이크론", "micron", "엔비디아", "nvidia", "nvda", "반도체", "chip", "semiconductor",
        "d램", "hbm", "브로드컴", "broadcom", "amd", "tsmc",
    )),
    ("보안·양자·크립토", (
        "quantum", "양자", "cryptography", "암호", "nsa", "rogue ai", "해킹", "보안",
        "비트코인", "bitcoin", "btc", "크립토", "crypto", "가상자산", "이더리움",
    )),
    ("원전·우주·월가 머니무브", (
        "스페이스x", "spacex", "스타십", "starship", "로켓", "테슬라", "tesla", "tsla",
        "nuclear", "smr", "원전", "우라늄", "주차비", "인프라 투자", "스매시 키친", "캡틴 아메리카",
        "인수", "합병", "m&a", "보잉", "boeing", "유가", "oil", "wti", "gold",
    )),
    ("연준·금리·국채", (
        "연준", "fed", "fomc", "파월", "powell", "금리", "rate", "국채", "treasury", "yield",
        "인플레", "inflation", "cpi", "pce", "고용", "jobs", "payroll", "gdp", "달러",
    )),
    ("실적·어닝·월가", (
        "실적", "어닝", "earnings", "매출", "revenue", "가이던스", "guidance", "배당", "자사주",
        "목표가", "투자의견", "월가", "wall street", "ipo",
    )),
    ("뉴욕증시·지수", (
        "뉴욕증시", "나스닥", "nasdaq", "s&p", "다우", "dow", "러셀", "russell", "vix",
        "산타랠리", "랠리", "rally", "증시", "stocks", "market", "선물", "futures",
    )),
]

_US_LOW_STORY_TOPICS = {"뉴욕증시·지수", "미국증시·글로벌"}

US_NEWS_RSS_FEEDS: list[tuple[str, str, str]] = [
    ("연합인포맥스", "https://news.einfomax.co.kr/rss/S1N2.xml", "ko"),
    ("매일경제 국제", "https://www.mk.co.kr/rss/30300018/", "ko"),
    ("Google뉴스 미장", "https://news.google.com/rss/search?q=%EB%AF%B8%EA%B5%AD+%EC%A6%9D%EC%8B%9C+OR+%EB%82%98%EC%8A%A4%EB%8B%A5+OR+S%26P500+OR+%EC%97%94%EB%B9%84%EB%94%94%EC%95%84&hl=ko&gl=KR&ceid=KR:ko", "ko"),
    ("CNBC Markets", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258", "en"),
    ("CNBC Tech", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=19854910", "en"),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories", "en"),
]


def _clean_text(text: str) -> str:
    s = html.unescape(text or "")
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _is_noise(title: str) -> bool:
    low = title.lower()
    return any(k in low for k in NOISE_KEYWORDS)


def _detect_topic(text: str) -> str:
    low = text.lower()
    for topic, kws in US_TOPIC_RULES:
        if any(kw.lower() in low for kw in kws):
            return topic
    return "미국증시·글로벌"


def _fmt_parsed_time(entry: Any, *, now_kst: datetime | None = None) -> str:
    raw = str(entry.get("published", "") or entry.get("updated", "")).strip()
    ref_now = now_kst if now_kst is not None else datetime.now(KST)
    dt_kst: datetime | None = None
    if raw:
        norm = re.sub(r"([+-]\d{2}):(\d{2})\s*$", r"\1\2", raw)
        try:
            dt = email.utils.parsedate_to_datetime(norm)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            dt_kst = dt.astimezone(KST)
        except Exception:
            try:
                dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                dt_kst = dt.astimezone(KST)
            except Exception:
                dt_kst = None
    if dt_kst is None:
        st = entry.get("published_parsed") or entry.get("updated_parsed")
        if st:
            try:
                ts = calendar.timegm(st)
                dt_kst = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone(KST)
            except Exception:
                dt_kst = None
    if dt_kst is not None:
        # P1-13: Strict future-timestamp cap aligned with freeze.py (tolerance_minutes=0)
        if dt_kst > ref_now:
            dt_kst = ref_now
        return dt_kst.strftime("%Y-%m-%d %H:%M")
    return raw[:16]


def fetch_us_market_news(max_items: int = 30) -> list[dict[str, Any]]:
    if feedparser is None or requests is None:
        return []
    out: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for source_name, url, lang in US_NEWS_RSS_FEEDS:
        try:
            r = requests.get(url, headers=HTTP_HEADERS, timeout=10)
            r.raise_for_status()
            feed = feedparser.parse(r.content)
        except Exception as exc:
            logger.debug("US 뉴스 RSS 실패(%s): %s", source_name, exc)
            continue
        per_feed = 0
        for entry in getattr(feed, "entries", [])[:14]:
            title = _clean_text(entry.get("title", ""))
            link = str(entry.get("link", "") or "").strip()
            if not title or not link or _is_noise(title):
                continue
            if lang == "ko":
                low_ko = f"{title} {entry.get('summary', '')}".lower()
                if any(dk in low_ko for dk in KR_DOMESTIC_ONLY_KWS):
                    continue
                if not any(uk in low_ko for uk in KO_US_FILTER_KWS):
                    continue
            # Google News title suffix cleanup ("제목 - 언론사")
            press = source_name
            if source_name == "Google뉴스 미장" and " - " in title:
                parts = title.rsplit(" - ", 1)
                if len(parts[0]) >= 10:
                    title, press = parts[0].strip(), parts[1].strip()
            norm_k = re.sub(r"[^0-9a-zA-Z가-힣]", "", title.lower())[:42]
            if not norm_k or norm_k in seen_titles:
                continue
            seen_titles.add(norm_k)
            summary = _clean_text(entry.get("summary", ""))[:180]
            pub_str = _fmt_parsed_time(entry)
            topic = _detect_topic(f"{title} {summary}")
            out.append({
                "title": title,
                "url": link,
                "source": press,
                "published": pub_str,
                "summary": summary,
                "topic": topic,
                "lang": lang,
            })
            per_feed += 1
            if per_feed >= 8:
                break
    # Sort Korean articles slightly ahead within same hour while keeping fresh timestamps at top
    out.sort(key=lambda x: (x.get("published", ""), 1 if x.get("lang") == "ko" else 0), reverse=True)
    return out[:max_items]


def fetch_us_youtube_videos(max_per_channel: int = 4, max_total: int = 18) -> list[dict[str, Any]]:
    if feedparser is None or requests is None:
        return []
    out: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    cutoff = datetime.now(KST) - timedelta(days=5)
    for ch in US_YOUTUBE_CHANNELS:
        cid = ch["channel_id"]
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
        try:
            r = requests.get(url, headers=HTTP_HEADERS, timeout=10)
            r.raise_for_status()
            feed = feedparser.parse(r.content)
        except Exception as exc:
            logger.debug("US 유튜브 RSS 실패(%s): %s", ch["name"], exc)
            continue
        added = 0
        for entry in getattr(feed, "entries", [])[:12]:
            title = _clean_text(entry.get("title", ""))
            link = str(entry.get("link", "") or "").strip()
            vid = str(entry.get("yt_videoid", "") or "").strip()
            if not title or not link or _is_noise(title):
                continue
            # Filter Korean channels for US-market relevance so KR-only clips don't crowd the US desk
            if ch.get("lang") == "ko":
                low_t = title.lower()
                if any(dk in low_t for dk in KR_DOMESTIC_ONLY_KWS):
                    continue
                if not any(kw in low_t for kw in KO_US_FILTER_KWS):
                    continue
            if vid and vid in seen_ids:
                continue
            pub_str = _fmt_parsed_time(entry)
            try:
                if len(pub_str) >= 16:
                    dt_p = datetime.strptime(pub_str[:16], "%Y-%m-%d %H:%M").replace(tzinfo=KST)
                    if dt_p < cutoff:
                        continue
            except ValueError:
                pass
            if vid:
                seen_ids.add(vid)
            thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else ""
            out.append({
                "title": title,
                "url": link,
                "video_id": vid,
                "channel": ch["name"],
                "tag": ch.get("tag", "미국시황"),
                "published": pub_str,
                "thumbnail": thumb,
                "topic": _detect_topic(title),
            })
            added += 1
            if added >= max_per_channel:
                break
    out.sort(key=lambda x: x.get("published", ""), reverse=True)
    return out[:max_total]


def _format_us_market_line(snapshot: dict[str, Any] | None) -> str:
    if not snapshot:
        return "미국 증시(S&P 500 · 나스닥 · 다우) 최신 기준 스냅샷"
    macro = snapshot.get("macro") or {}
    indices = {i.get("id"): i for i in (macro.get("indices") or []) if isinstance(i, dict)}
    parts = []
    for key, label, unit in (
        ("SPX", "S&P500", "pt"),
        ("IXIC", "나스닥", "pt"),
        ("SOX", "SOX", "pt"),
        ("US10Y", "미10년", "%"),
        ("VIX", "VIX", "pt"),
    ):
        idx = indices.get(key)
        if idx and idx.get("close") is not None:
            cl = float(idx["close"])
            chg = idx.get("change_pct")
            val_s = f"{cl:,.2f}%" if unit == "%" else f"{cl:,.2f}"
            chg_s = f" ({chg:+.2f}%)" if chg is not None else ""
            parts.append(f"{label} {val_s}{chg_s}")
    fg = macro.get("fear_greed") or {}
    if fg.get("score") is not None:
        parts.append(f"공포·탐욕 {fg['score']:.0f}({fg.get('rating_ko') or fg.get('rating', '')})")
    meta = snapshot.get("meta") or {}
    conf = meta.get("confirmed_5_5_count")
    if conf is not None:
        parts.append(f"기술 5/5 충족 {int(conf):,}종목")
    return " · ".join(parts) if parts else "미국 증시 최신 시황"


def _build_us_hot_topics(news: list[dict[str, Any]], videos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_topic: dict[str, list[dict[str, Any]]] = {}
    for n in news:
        by_topic.setdefault(n.get("topic") or "미국증시·글로벌", []).append(n)
    v_by_topic: dict[str, list[dict[str, Any]]] = {}
    for v in videos:
        v_by_topic.setdefault(v.get("topic") or "미국증시·글로벌", []).append(v)

    def _topic_weight(kv: tuple[str, list[dict[str, Any]]]) -> tuple[float, str]:
        tp_k, items = kv
        base = sum(0.6 if _US_INDEX_RECAP_RE.search(it.get("title", "")) else 2.2 for it in items)
        base += sum(0.5 if _US_INDEX_RECAP_RE.search(v.get("title", "")) else 1.4 for v in v_by_topic.get(tp_k, []))
        if tp_k in _US_LOW_STORY_TOPICS:
            base *= 0.4
        return (base, items[0].get("published", "") if items else "")

    ranked = sorted(by_topic.items(), key=_topic_weight, reverse=True)
    hot: list[dict[str, Any]] = []
    for topic, items in ranked[:5]:
        items_sorted = sorted(
            items,
            key=lambda x: (0 if _US_INDEX_RECAP_RE.search(x.get("title", "")) else 1, 1 if x.get("lang") == "ko" else 0, x.get("published", "")),
            reverse=True,
        )
        ko_items = [x for x in items_sorted if x.get("lang") == "ko"]
        lead = items_sorted[0]
        rel_v = v_by_topic.get(topic, [])[:3]
        news_urls = [str(it.get("url") or "").strip() for it in items_sorted if it.get("url")]
        video_ids = [str(v.get("video_id") or "").strip() for v in rel_v if v.get("video_id")]
        sources = [
            {"source": it.get("source", ""), "title": it.get("title", ""), "url": it.get("url", "")}
            for it in (ko_items[:2] + [x for x in items_sorted if x not in ko_items[:2]])[:3]
        ]
        summary_txt = lead.get("summary") or f"{topic} 관련 주요 외신·국내 보도 {len(news_urls)}건 집계"
        hot.append({
            "topic": topic,
            "headline": lead.get("title", ""),
            "hook": summary_txt[:140],
            "summary": summary_txt,
            "news_count": len(news_urls),
            "video_count": len(video_ids),
            "news_urls": news_urls,
            "video_ids": video_ids,
            "lead_url": lead.get("url", ""),
            "lead_source": lead.get("source", ""),
            "published": lead.get("published", ""),
            "sources": sources,
            "videos": [{"channel": v["channel"], "title": v["title"], "url": v["url"], "video_id": v["video_id"]} for v in rel_v],
        })
    return hot


def _build_us_market_flow(snapshot: dict[str, Any] | None) -> dict[str, Any]:
    now_kst = datetime.now(KST)
    macro = (snapshot or {}).get("macro") or {}
    as_of = ((snapshot or {}).get("meta") or {}).get("as_of_date", now_kst.strftime("%Y-%m-%d"))
    return {
        "source": "Yahoo Finance · CNN Fear & Greed · Naver 해외주식",
        "as_of_date": as_of,
        "updated_at": macro.get("updated_at", ""),
        "indices": [
            {
                "id": i.get("id"),
                "name": i.get("name"),
                "close": i.get("close"),
                "change_pct": i.get("change_pct"),
                "trade_date": i.get("trade_date", ""),
                "observed_at": i.get("observed_at", ""),
                "session": i.get("session", ""),
            }
            for i in (macro.get("indices") or [])
        ],
        "breadth": macro.get("breadth") or {},
        "fear_greed": macro.get("fear_greed") or {},
    }


def collect_us_morning_briefing(snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
    news = fetch_us_market_news(max_items=30)
    videos = fetch_us_youtube_videos(max_per_channel=4, max_total=18)
    # P1-13: Record generated_at AFTER RSS collection finishes so fresh articles are never > generated_at
    now_kst = datetime.now(KST)
    hot_topics = _build_us_hot_topics(news, videos)
    as_of = ((snapshot or {}).get("meta") or {}).get("as_of_date", now_kst.strftime("%Y-%m-%d"))
    return {
        "date": now_kst.strftime("%Y-%m-%d"),
        "as_of_date": as_of,
        "generated_at": now_kst.strftime("%Y-%m-%d %H:%M KST"),
        "market_line": _format_us_market_line(snapshot),
        "market_flow": _build_us_market_flow(snapshot),
        "hot_topics": hot_topics,
        "news": news,
        "youtube": videos,
    }
