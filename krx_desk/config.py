"""config.py — 경로, 스케줄, 분석 기준, 뉴스·유튜브 피드 설정."""
from __future__ import annotations

import os
from pathlib import Path
try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_args, **_kwargs) -> bool:  # type: ignore[misc]
        return False

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "").strip()
PUBLIC_SITE_URL = os.environ.get("PUBLIC_SITE_URL", "https://todaykospi.bmlwork.kr").strip()

DATA_DIR = ROOT_DIR / "data"
LATEST_DIR = DATA_DIR / "latest"
COMICS_DIR = DATA_DIR / "comics"
WEBAPP_DIR = ROOT_DIR / "webapp"
DB_PATH = DATA_DIR / "market.db"

# Ensure base runtime directories exist when imported
for _d in (DATA_DIR, LATEST_DIR, COMICS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Server & Scheduler
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5380"))
SCHEDULE_HOUR = int(os.environ.get("SCHEDULE_HOUR", "9"))
SCHEDULE_MINUTE = int(os.environ.get("SCHEDULE_MINUTE", "0"))
ENABLE_SCHEDULER = os.environ.get("ENABLE_SCHEDULER", "1") == "1"
TIMEZONE = "Asia/Seoul"

# Optional API keys (all core market/news features work without them)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_TEXT_MODEL = os.environ.get("GEMINI_TEXT_MODEL", "gemini-2.5-flash").strip()
GEMINI_IMAGE_MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image").strip()
OPENDART_API_KEY = os.environ.get("OPENDART_API_KEY", "").strip()

# HTTP defaults
HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Rebound & Surge thresholds (transparent & beginner-friendly)
SURGE_1W_PCT = 15.0        # 최근 1주 +15% 이상 급등 시 🔥 급등 주의
DEEP_DRAWDOWN_1Y_PCT = -20.0  # 1년 고점 대비 -20% 이상 하락한 낙폭과대 기준
MIN_AVG_TRADING_VALUE_KRW = 100_000_000  # 일평균 거래대금 1억 원 이상(초저유동성 필터링용)

# Korean Finance News RSS (free, no API key)
NEWS_RSS_FEEDS = [
    {
        "source": "한국경제 증권",
        "category": "국내증시",
        "url": "https://www.hankyung.com/feed/finance",
    },
    {
        "source": "매일경제 증권",
        "category": "국내증시",
        "url": "https://www.mk.co.kr/rss/50200011/",
    },
    {
        "source": "연합뉴스 경제",
        "category": "거시·경제",
        "url": "https://www.yna.co.kr/rss/economy.xml",
    },
    {
        "source": "구글뉴스 국내증시",
        "category": "핫이슈",
        "url": (
            "https://news.google.com/rss/search?"
            "q=%EC%BD%94%EC%8A%A4%ED%94%BC+OR+%EC%BD%94%EC%8A%A4%EB%8B%A5+OR+%ED%8A%B9%EC%A7%95%EC%A3%BC+when:1d"
            "&hl=ko&gl=KR&ceid=KR:ko"
        ),
    },
    {
        "source": "구글뉴스 글로벌·반도체",
        "category": "해외·섹터",
        "url": (
            "https://news.google.com/rss/search?"
            "q=%EB%82%98%EC%8A%A4%EB%8B%A5+OR+%EC%97%94%EB%B9%84%EB%94%94%EC%95%84+OR+%EC%82%BC%EC%84%B1%EC%A0%84%EC%9E%90+OR+%ED%99%98%EC%9C%A8+when:1d"
            "&hl=ko&gl=KR&ceid=KR:ko"
        ),
    },
]

# Korean Finance / Stock YouTube Official Atom RSS Feeds (free, no API key)
# YouTube official channel feed format: https://www.youtube.com/feeds/videos.xml?channel_id=<ID>
YOUTUBE_CHANNELS = [
    {"name": "한국경제TV", "channel_id": "UCF8AeLlUbEpKju6v1H6p8Eg", "tag": "시황·속보"},
    {"name": "삼프로TV", "channel_id": "UChlv4GSd7OQl3js-jkLOnFA", "tag": "심층분석"},
    {"name": "슈카월드", "channel_id": "UCsJ6RuBiTVWRX156FVbeaGg", "tag": "경제해설"},
    {"name": "MTN 머니투데이방송", "channel_id": "UClErHbdZKUnD1NyIUeQWvuQ", "tag": "증시뉴스"},
    {"name": "SBS Biz", "channel_id": "UCbMjg2EvXs_RUGW-KrdM3pw", "tag": "경제뉴스"},
    {"name": "매일경제TV", "channel_id": "UC2q2i0W2e3wY1J9g1p9m6fA", "tag": "증시브리핑"},
]

# Global & Domestic Macro Indices (Naver Stock API)
MACRO_TARGETS = [
    {"id": "KOSPI", "name": "코스피", "kind": "kr_index", "symbol": "KOSPI", "unit": "pt"},
    {"id": "KOSDAQ", "name": "코스닥", "kind": "kr_index", "symbol": "KOSDAQ", "unit": "pt"},
    {"id": "USDKRW", "name": "원/달러", "kind": "fx", "symbol": "FX_USDKRW", "unit": "원"},
    {"id": "IXIC", "name": "나스닥", "kind": "world_index", "symbol": ".IXIC", "unit": "pt"},
    {"id": "INX", "name": "S&P 500", "kind": "world_index", "symbol": ".INX", "unit": "pt"},
    {"id": "SOX", "name": "필라델피아 반도체", "kind": "world_index", "symbol": ".SOX", "unit": "pt"},
]
