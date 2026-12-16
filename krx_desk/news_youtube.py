"""news_youtube.py — API 키 없이 국내 증시 핫뉴스 + 경제 유튜브 공식 RSS 수집 및 핵심 이슈 요약."""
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
except ImportError:  # pragma: no cover - clean Cloudflare Pages CI (Flask + stdlib only)
    feedparser = None  # type: ignore

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - clean Cloudflare Pages CI (Flask + stdlib only)
    requests = None  # type: ignore

from .config import HTTP_HEADERS, YOUTUBE_CHANNELS

KST = timezone(timedelta(hours=9))
logger = logging.getLogger(__name__)

# Noise filter so shopping promos / non-market clips don't pollute the briefing
NOISE_KEYWORDS = (
    "mall", "쇼핑", "특가", "닭도리탕", "맛집", "레시피", "쿠폰", "할인", "공동구매",
    "구독자 이벤트", "경품", "로또", "운세", "날씨", "연예",
)

# Domain topic buckets for clustering & beginner-friendly theme tagging
# Specific macro/global/sector rules run BEFORE broad tech/index terms so US market,
# Bitcoin, FX, Power ETF, and Inverse ETF articles don't collapse into 반도체·AI.
TOPIC_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("AI 보안·양자컴·비트코인", ("양자컴", "양자암호", "양자내성", "보안주", "사이버 보안", "암호체계", "비트코인", "가상자산", "크립토", "라닉스", "엑스게이트")),
    ("미국증시·글로벌", ("뉴욕증시", "나스닥", "S&P", "다우", "월가", "워런 버핏", "버핏", "트럼프", "관세", "앤트로픽")),
    ("환율·금리·거시", ("환율", "원/달러", "금리", "연준", "FOMC", "Fed", "파월", "한은", "인플레", "CPI", "국채", "달러", "증안펀드", "증권사")),
    ("조선·방산·전력", ("조선", "방산", "전력", "변압기", "해저케이블", "대한전선", "원전", "원자력", "효성중공업", "HD현대일렉트릭", "두산에너빌리티")),
    ("2차전지·자동차", ("2차전지", "배터리", "전기차", "테슬라", "현대차", "기아", "에코프로", "LG에너지", "LG화학")),
    ("바이오·헬스케어", ("바이오", "제약", "신약", "임상", "알테오젠", "셀트리온", "FDA", "기술수출")),
    ("화장품·소비·실적", ("화장품", "뷰티", "실적", "어닝", "배당", "밸류업", "자사주", "상법")),
    ("반도체·AI", ("반도체", "삼성전자", "삼전닉스", "하이닉스", "엔비디아", "AI", "HBM", "TSMC", "파운드리", "필라델피아")),
    ("코스피·코스닥 지수", ("곱버스", "인버스", "코스피", "코스닥", "증시", "장중", "외국인", "기관", "수급", "신고가", "강세장")),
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
    for topic, kws in TOPIC_RULES:
        if any(kw.lower() in low for kw in kws):
            return topic
    return "기타 증시"


def _fmt_dt_naver(raw: str) -> str:
    if len(raw) >= 12 and raw[:12].isdigit():
        return f"{raw[:4]}-{raw[4:6]}-{raw[6:8]} {raw[8:10]}:{raw[10:12]}"
    return raw


def _parse_kst_minute(ts_str: str) -> datetime | None:
    s = str(ts_str or "").replace(" KST", "").strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})", s)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M").replace(tzinfo=KST)
    except ValueError:
        return None


def _fmt_parsed_time(entry: Any, *, now_kst: datetime | None = None) -> str:
    """RSS/Atom 발행 시각을 정확히 KST(UTC+9)로 변환.

    - 매일경제 등 국내 RSS의 비표준 RFC-2822 콜론 오프셋(`+09:00`)을 `+0900`으로 정규화해
      이중 +9시간 가산 버그를 원천 차단합니다.
    - 파싱 결과가 현재 시각(now_kst)보다 10분 이상 미래인 경우(발행사 UTC 오표기 등)를
      감지해 -9h 보정이 합리적인지 검증하고 경고 로그를 남깁니다.
    """
    raw = str(entry.get("published", "") or entry.get("updated", "")).strip()
    ref_now = now_kst if now_kst is not None else datetime.now(KST)
    dt_kst: datetime | None = None
    explicit_non_utc_tz = False

    if raw:
        # Normalize RFC-2822 colon timezone offsets like 'Fri, 04 Dec 2026 11:14:33 +09:00' -> '+0900'
        rfc_norm = re.sub(r"([+-]\d{2}):(\d{2})\s*$", r"\1\2", raw)
        try:
            dt = email.utils.parsedate_to_datetime(rfc_norm)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                off = dt.utcoffset()
                explicit_non_utc_tz = off is not None and off != timedelta(0)
            dt_kst = dt.astimezone(KST)
        except Exception:
            try:
                dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                else:
                    off = dt.utcoffset()
                    explicit_non_utc_tz = off is not None and off != timedelta(0)
                dt_kst = dt.astimezone(KST)
            except Exception:
                dt_kst = None

    if dt_kst is None:
        tp = entry.get("published_parsed") or entry.get("updated_parsed")
        if tp:
            try:
                ts = calendar.timegm(tp)
                dt_kst = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone(KST)
            except Exception:
                dt_kst = None

    if dt_kst is None:
        return raw[:16]

    # Sanity guard: ONLY apply -9h recovery when tz was missing/UTC/GMT (e.g. KST mislabeled as GMT).
    # If publisher explicitly specified a non-UTC offset (like +09:00) and the clock is ahead of ref_now
    # (e.g. 13:25 vs 13:10), preserve the publisher's timestamp instead of corrupting it to 04:25 so
    # downstream validators (validate_briefing_timestamps / freeze.py) can flag it honestly!
    if dt_kst > ref_now + timedelta(minutes=10):
        if not explicit_non_utc_tz:
            shifted = dt_kst - timedelta(hours=9)
            if ref_now - timedelta(days=7) <= shifted <= ref_now + timedelta(minutes=10):
                logger.warning("RSS 미래 시각 감지(%s > %s, UTC/무표기) → -9h KST 정규화(%s)", dt_kst.isoformat(), ref_now.isoformat(), shifted.isoformat())
                dt_kst = shifted
        else:
            logger.warning("RSS 명시적 오프셋 미래 시각 감지(%s > %s) → 원문 시각 보존(검증 대기)", dt_kst.isoformat(), ref_now.isoformat())

    return dt_kst.strftime("%Y-%m-%d %H:%M")


def validate_briefing_timestamps(briefing: dict[str, Any], *, tolerance_minutes: int = 0) -> list[dict[str, Any]]:
    """브리핑 생성 시각(generated_at)보다 미래로 표기된 뉴스/유튜브 항목을 찾아 반환합니다 (기본 허용 오차 0분)."""
    gen_dt = _parse_kst_minute(str(briefing.get("generated_at") or ""))
    if gen_dt is None:
        return []
    cutoff = gen_dt + timedelta(minutes=tolerance_minutes)
    anomalies: list[dict[str, Any]] = []
    for kind, key in (("news", "news"), ("youtube", "youtube")):
        for idx, item in enumerate(briefing.get(key) or [], start=1):
            pub_raw = str(item.get("published") or "")
            pub_dt = _parse_kst_minute(pub_raw)
            if pub_dt is not None and pub_dt > cutoff:
                anomalies.append({
                    "kind": kind,
                    "index": idx,
                    "published": pub_raw,
                    "generated_at": str(briefing.get("generated_at") or ""),
                    "title": str(item.get("title") or "")[:60],
                    "url": str(item.get("url") or ""),
                })
    return anomalies


def sync_hot_topic_sources(briefing: dict[str, Any]) -> dict[str, Any]:
    """각 핫이슈 카드의 news_urls/video_ids와 예고 건수(news_count/video_count)를 수록 원문과 1:1 동기화합니다.
    레거시 브리핑 카드에 news_urls/video_ids 배열이 누락된 경우에도 동일 topic의 수록 원문에서 결정적으로 채워 넣습니다."""
    if not isinstance(briefing, dict):
        return briefing
    news_list = [n for n in (briefing.get("news") or []) if isinstance(n, dict) and n.get("url")]
    yt_list = [v for v in (briefing.get("youtube") or []) if isinstance(v, dict) and v.get("video_id")]
    news_urls_set = {str(n.get("url") or "").strip() for n in news_list}
    vid_ids_set = {str(v.get("video_id") or "").strip() for v in yt_list}
    for tp in briefing.get("hot_topics") or []:
        if not isinstance(tp, dict):
            continue
        topic_name = str(tp.get("topic") or "").strip()
        if isinstance(tp.get("news_urls"), list):
            clean_urls: list[str] = []
            seen_u: set[str] = set()
            for u in tp["news_urls"]:
                us = str(u or "").strip()
                if us and us in news_urls_set and us not in seen_u:
                    seen_u.add(us)
                    clean_urls.append(us)
            tp["news_urls"] = clean_urls
            tp["news_count"] = len(clean_urls)
        else:
            derived_urls: list[str] = []
            seen_du: set[str] = set()
            for n in news_list:
                if str(n.get("topic") or "").strip() == topic_name:
                    us = str(n.get("url") or "").strip()
                    if us and us not in seen_du:
                        seen_du.add(us)
                        derived_urls.append(us)
            tp["news_urls"] = derived_urls
            tp["news_count"] = len(derived_urls)
        if isinstance(tp.get("video_ids"), list):
            clean_vids: list[str] = []
            seen_v: set[str] = set()
            for vid in tp["video_ids"]:
                vs = str(vid or "").strip()
                if vs and vs in vid_ids_set and vs not in seen_v:
                    seen_v.add(vs)
                    clean_vids.append(vs)
            tp["video_ids"] = clean_vids
            tp["video_count"] = len(clean_vids)
        else:
            derived_vids: list[str] = []
            seen_dv: set[str] = set()
            for v in yt_list:
                if str(v.get("topic") or "").strip() == topic_name:
                    vs = str(v.get("video_id") or "").strip()
                    if vs and vs not in seen_dv:
                        seen_dv.add(vs)
                        derived_vids.append(vs)
            tp["video_ids"] = derived_vids
            tp["video_count"] = len(derived_vids)
    return briefing


def fetch_naver_main_news(session: Any, limit: int = 20) -> list[dict[str, Any]]:
    url = f"https://m.stock.naver.com/api/news/list?category=mainnews&pageSize={limit}&page=1"
    out: list[dict[str, Any]] = []
    try:
        r = session.get(url, timeout=10)
        r.raise_for_status()
        for it in r.json():
            title = _clean_text(it.get("tit", ""))
            if not title or _is_noise(title):
                continue
            oid = str(it.get("oid", ""))
            aid = str(it.get("aid", ""))
            link = f"https://n.news.naver.com/mnews/article/{oid}/{aid}" if oid and aid else ""
            summary = _clean_text(it.get("subcontent", ""))
            out.append({
                "title": title,
                "summary": summary[:160],
                "source": str(it.get("ohnm", "네이버금융")),
                "published": _fmt_dt_naver(str(it.get("dt", ""))),
                "url": link,
                "topic": _detect_topic(title + " " + summary),
                "origin": "naver_main",
            })
    except Exception as exc:
        logger.warning("네이버 주요 뉴스 수집 실패: %s", exc)
    return out


def fetch_rss_news(session: Any) -> list[dict[str, Any]]:
    if feedparser is None:
        raise RuntimeError("feedparser 패키지가 설치되어 있지 않습니다.")
    feeds = [
        ("매일경제 증권", "https://www.mk.co.kr/rss/50200011/"),
        ("연합뉴스 경제", "https://www.yna.co.kr/rss/economy.xml"),
        (
            "구글뉴스 국내증시",
            "https://news.google.com/rss/search?q=%EC%BD%94%EC%8A%A4%ED%94%BC+OR+%EC%BD%94%EC%8A%A4%EB%8B%A5+OR+%ED%8A%B9%EC%A7%95%EC%A3%BC+when:1d&hl=ko&gl=KR&ceid=KR:ko",
        ),
        (
            "구글뉴스 반도체·환율",
            "https://news.google.com/rss/search?q=%EC%82%BC%EC%84%B1%EC%A0%84%EC%9E%90+OR+%ED%95%98%EC%9D%B4%EB%8B%89%EC%8A%A4+OR+%EB%82%98%EC%8A%A4%EB%8B%A5+OR+%ED%99%98%EC%9C%A8+when:1d&hl=ko&gl=KR&ceid=KR:ko",
        ),
    ]
    out: list[dict[str, Any]] = []
    for label, url in feeds:
        try:
            r = session.get(url, timeout=10)
            if r.status_code != 200:
                continue
            fp = feedparser.parse(r.content)
            for entry in fp.entries[:18]:
                title = _clean_text(entry.get("title", ""))
                if not title or _is_noise(title):
                    continue
                summary = _clean_text(entry.get("summary", ""))
                # Strip duplicate trailing publisher from Google News titles
                source = label
                if " - " in title and "구글뉴스" in label:
                    parts = title.rsplit(" - ", 1)
                    if len(parts[1]) <= 20:
                        title, source = parts[0].strip(), parts[1].strip()
                out.append({
                    "title": title,
                    "summary": summary[:160] if summary != title else "",
                    "source": source,
                    "published": _fmt_parsed_time(entry),
                    "url": str(entry.get("link", "")),
                    "topic": _detect_topic(title + " " + summary),
                    "origin": label,
                })
        except Exception as exc:
            logger.warning("RSS %s 수집 실패: %s", label, exc)
    return out


def fetch_youtube_finance(session: Any, per_channel: int = 6) -> list[dict[str, Any]]:
    """경제·주식 유튜브 공식 Atom 피드 수집 (API 키 불필요)."""
    if feedparser is None:
        raise RuntimeError("feedparser 패키지가 설치되어 있지 않습니다.")
    videos: list[dict[str, Any]] = []
    for ch in YOUTUBE_CHANNELS:
        cid = ch["channel_id"]
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
        try:
            r = session.get(url, timeout=10)
            if r.status_code != 200:
                continue
            fp = feedparser.parse(r.content)
            kept = 0
            for entry in fp.entries:
                title = _clean_text(entry.get("title", ""))
                if not title or _is_noise(title):
                    continue
                vid = str(entry.get("yt_videoid", ""))
                link = str(entry.get("link", "")) or (f"https://www.youtube.com/watch?v={vid}" if vid else "")
                thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else ""
                topic = _detect_topic(title)
                # Prefer finance/market-relevant videos on general channels like MTN
                videos.append({
                    "title": title,
                    "channel": ch["name"],
                    "tag": ch["tag"],
                    "video_id": vid,
                    "published": _fmt_parsed_time(entry),
                    "url": link,
                    "thumbnail": thumb,
                    "topic": topic,
                })
                kept += 1
                if kept >= per_channel:
                    break
        except Exception as exc:
            logger.warning("유튜브 %s RSS 수집 실패: %s", ch["name"], exc)

    # Sort newest first
    videos.sort(key=lambda v: v.get("published", ""), reverse=True)
    return videos


def _dedupe_news(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen_keys: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for it in items:
        norm = re.sub(r"[^가-힣a-zA-Z0-9]", "", it["title"])[:26].lower()
        if not norm or norm in seen_keys:
            continue
        seen_keys.add(norm)
        deduped.append(it)
    return deduped


def _dedupe_videos(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """같은 채널·같은 제목의 유튜브 쇼츠+본편 중복 제거 (본편 watch URL 우선 유지)."""
    seen: dict[str, int] = {}
    out: list[dict[str, Any]] = []
    for it in items:
        norm = re.sub(r"[^가-힣a-zA-Z0-9]", "", it.get("title", ""))[:28].lower()
        key = f"{it.get('channel','')}:{norm}"
        if not norm:
            continue
        if key in seen:
            idx = seen[key]
            # Prefer full watch video over /shorts/ duplicate
            if "/shorts/" in out[idx].get("url", "") and "/shorts/" not in it.get("url", ""):
                out[idx] = it
            continue
        seen[key] = len(out)
        out.append(it)
    return out


def _format_market_line(snapshot: dict[str, Any] | None) -> str:
    if not snapshot:
        return ""
    idxs = {i["id"]: i for i in snapshot.get("macro", {}).get("indices", [])}
    kp = idxs.get("KOSPI")
    kd = idxs.get("KOSDAQ")
    fx = idxs.get("USDKRW")
    parts = []
    if kp and kp.get("close") is not None:
        pct = f" ({kp['change_pct']:+.2f}%)" if kp.get("change_pct") is not None else ""
        parts.append(f"코스피 {kp['close']:,.2f}{pct}")
    if kd and kd.get("close") is not None:
        pct = f" ({kd['change_pct']:+.2f}%)" if kd.get("change_pct") is not None else ""
        parts.append(f"코스닥 {kd['close']:,.2f}{pct}")
    if fx and fx.get("close") is not None:
        parts.append(f"원/달러 {fx['close']:,.1f}원")
    meta = snapshot.get("meta", {})
    if meta.get("confirmed_5_5_count"):
        parts.append(f"기술 조건 5/5 충족 {meta['confirmed_5_5_count']}종목")
    return " · ".join(parts)


def collect_morning_briefing(snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
    """뉴스 + 유튜브 핫이슈를 수집하고 주제별로 묶어 초보자용 모닝 브리핑 구조 생성."""
    session = requests.Session()
    session.headers.update(HTTP_HEADERS)

    naver_news = fetch_naver_main_news(session, limit=20)
    rss_news = fetch_rss_news(session)
    all_news = _dedupe_news(naver_news + rss_news)
    # Sort by published desc, keeping Naver main news prioritized
    all_news.sort(key=lambda x: (1 if x["origin"] == "naver_main" else 0, x.get("published", "")), reverse=True)
    kept_news = all_news[:30]

    raw_videos = fetch_youtube_finance(session, per_channel=6)
    kept_videos = _dedupe_videos(raw_videos)[:20]

    # Count hot topics STRICTLY from the exact included news & video lists (prevents ghost citations!)
    topic_counter: Counter[str] = Counter()
    for n in kept_news:
        if n["topic"] != "기타 증시":
            topic_counter[n["topic"]] += 2
    for v in kept_videos:
        if v["topic"] != "기타 증시":
            topic_counter[v["topic"]] += 2

    hot_topics: list[dict[str, Any]] = []
    for topic, score in topic_counter.most_common(5):
        rel_news = [n for n in kept_news if n["topic"] == topic]
        rel_vids = [v for v in kept_videos if v["topic"] == topic]
        headline = rel_news[0]["title"] if rel_news else (rel_vids[0]["title"] if rel_vids else topic)
        bullets = [n["title"] for n in rel_news[:2]] + [f"[유튜브 · {v['channel']}] {v['title']}" for v in rel_vids[:1]]
        hot_topics.append({
            "topic": topic,
            "heat": score,
            "headline": headline,
            "bullets": bullets,
            "news_urls": [n["url"] for n in rel_news if n.get("url")],
            "video_ids": [v["video_id"] for v in rel_vids if v.get("video_id")],
            "news_count": len([n for n in rel_news if n.get("url")]),
            "video_count": len([v for v in rel_vids if v.get("video_id")]),
        })

    market_line = _format_market_line(snapshot)
    market_flow: dict[str, Any] = {}
    if snapshot:
        market_flow = {
            "source": "네이버 금융 경유 KRX 시장 데이터 (m.stock.naver.com/api/index/*/integration)",
            "as_of_date": snapshot.get("meta", {}).get("as_of_date", ""),
            "updated_at": snapshot.get("macro", {}).get("updated_at", ""),
            "indices": [
                {
                    "id": i["id"],
                    "name": i["name"],
                    "close": i.get("close"),
                    "change_pct": i.get("change_pct"),
                    "trade_date": i.get("trade_date", ""),
                    "observed_at": i.get("observed_at", ""),
                    "session": i.get("session", ""),
                }
                for i in snapshot.get("macro", {}).get("indices", [])
            ],
            "breadth_and_investor_flow_eok": snapshot.get("macro", {}).get("breadth", {}),
        }

    # Use today's KST calendar date for the morning briefing (market_flow.as_of_date preserves KRX last trading day)
    b_date = datetime.now(KST).strftime("%Y-%m-%d")
    return {
        "date": b_date,
        "generated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "market_line": market_line,
        "market_flow": market_flow,
        "hot_topics": hot_topics,
        "news": kept_news,
        "youtube": kept_videos,
    }
