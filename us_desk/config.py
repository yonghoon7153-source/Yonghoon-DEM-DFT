"""config.py — 미장 반등 데스크 경로, API 헤더, ETF 목록, 유튜브 채널, 유동성·일정 설정."""
from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data" / "us"
DB_PATH = DATA_DIR / "us_market.db"
LATEST_DIR = DATA_DIR / "latest"
RELEASES_DIR = DATA_DIR / "releases"
COMICS_DIR = DATA_DIR / "comics"
ARCHIVE_DIR = DATA_DIR / "archive"
LOG_DIR = DATA_DIR / "logs"

TIMEZONE = "Asia/Seoul"
SCHEDULE_HOUR = int(os.environ.get("US_SCHEDULE_HOUR", "7"))
SCHEDULE_MINUTE = int(os.environ.get("US_SCHEDULE_MINUTE", "30"))

# 미국 증시 유동성·급등 기준 (20일 중앙 일거래대금 $5M 이상 & 종가 $2 이상)
MIN_AVG_TRADING_VALUE_USD = 5_000_000.0
MIN_LIQUID_PRICE_USD = 2.0
SURGE_1W_PCT = 15.0

# 유니버스 수집 상한 (NASDAQ 시총 상위 900 + NYSE 상위 900 + AMEX 상위 120 + 주요 US ETF ~75 = ~2,000종목)
NASDAQ_TOP_LIMIT = int(os.environ.get("US_NASDAQ_LIMIT", "900"))
NYSE_TOP_LIMIT = int(os.environ.get("US_NYSE_LIMIT", "900"))
AMEX_TOP_LIMIT = int(os.environ.get("US_AMEX_LIMIT", "120"))

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

SEC_HEADERS = {
    "User-Agent": "TodayKospiUSDesk/1.0 (contact@bmlwork.kr)",
    "Accept": "application/json",
    "Accept-Encoding": "identity",
}

CNN_HEADERS = {
    "User-Agent": HTTP_HEADERS["User-Agent"],
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://edition.cnn.com",
    "Referer": "https://edition.cnn.com/markets/fear-and-greed",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "cross-site",
}

# 미국 주요 대표 ETF (Naver reutersCode, 티커, 한글 별칭, 세부 카테고리)
US_MAJOR_ETFS: list[tuple[str, str, str, str]] = [
    # 지수 추종
    ("SPY", "SPY", "SPDR S&P 500 ETF", "ETF·미국지수"),
    ("VOO", "VOO", "Vanguard S&P 500 ETF", "ETF·미국지수"),
    ("IVV", "IVV", "iShares Core S&P 500 ETF", "ETF·미국지수"),
    ("SPLG.K", "SPLG", "SPDR Portfolio S&P 500", "ETF·미국지수"),
    ("QQQ.O", "QQQ", "Invesco QQQ (나스닥100)", "ETF·미국지수"),
    ("QQQM.O", "QQQM", "Invesco 나스닥100 미니", "ETF·미국지수"),
    ("DIA", "DIA", "SPDR 다우존스 산업평균", "ETF·미국지수"),
    ("IWM", "IWM", "iShares 러셀2000 중소형주", "ETF·미국지수"),
    ("VTI", "VTI", "Vanguard 미국 전체증시", "ETF·미국지수"),
    ("RSP", "RSP", "Invesco S&P500 동일가중", "ETF·미국지수"),
    ("MDY", "MDY", "SPDR S&P 중형주 400", "ETF·미국지수"),
    # 반도체·AI·기술 섹터
    ("SOXX.O", "SOXX", "iShares 필라델피아 반도체", "ETF·반도체·AI"),
    ("SMH.O", "SMH", "VanEck 반도체 ETF", "ETF·반도체·AI"),
    ("XLK", "XLK", "기술 섹터 SPDR", "ETF·반도체·AI"),
    ("ARKK.K", "ARKK", "ARK 혁신 성장주 ETF", "ETF·반도체·AI"),
    ("BOTZ.O", "BOTZ", "Global X 로보틱스·AI", "ETF·반도체·AI"),
    ("AIQ.O", "AIQ", "Global X AI·빅데이터", "ETF·반도체·AI"),
    ("CLOU.O", "CLOU", "Global X 클라우드 컴퓨팅", "ETF·반도체·AI"),
    ("CIBR.O", "CIBR", "First Trust 사이버보안", "ETF·반도체·AI"),
    ("HACK", "HACK", "Amplify 사이버보안 ETF", "ETF·반도체·AI"),
    # 11대 GICS 섹터 & 테마
    ("XLF", "XLF", "금융 섹터 SPDR", "ETF·섹터"),
    ("XLE", "XLE", "에너지 섹터 SPDR", "ETF·섹터"),
    ("XLV", "XLV", "헬스케어 섹터 SPDR", "ETF·섹터"),
    ("XLI", "XLI", "산업재 섹터 SPDR", "ETF·섹터"),
    ("XLY", "XLY", "경기소비재 섹터 SPDR", "ETF·섹터"),
    ("XLP", "XLP", "필수소비재 섹터 SPDR", "ETF·섹터"),
    ("XLU", "XLU", "유틸리티 섹터 SPDR", "ETF·섹터"),
    ("XLB", "XLB", "소재 섹터 SPDR", "ETF·섹터"),
    ("XLRE", "XLRE", "부동산 리츠 SPDR", "ETF·섹터"),
    ("XLC", "XLC", "커뮤니케이션 서비스 SPDR", "ETF·섹터"),
    ("XBI", "XBI", "SPDR 바이오테크 ETF", "ETF·섹터"),
    ("IBB.O", "IBB", "iShares 바이오테크 ETF", "ETF·섹터"),
    ("KRE", "KRE", "SPDR 미국 지역은행", "ETF·섹터"),
    ("ITA", "ITA", "iShares 미국 우주·방산", "ETF·섹터"),
    ("XHB", "XHB", "SPDR 미국 주택건설", "ETF·섹터"),
    ("ITB", "ITB", "iShares 미국 주택건설", "ETF·섹터"),
    ("URA", "URA", "Global X 우라늄·원전", "ETF·섹터"),
    ("TAN", "TAN", "Invesco 태양광 ETF", "ETF·섹터"),
    ("ICLN.O", "ICLN", "iShares 글로벌 클린에너지", "ETF·섹터"),
    # 배당·인컴
    ("SCHD.K", "SCHD", "Schwab 미국 배당다우존스", "ETF·배당"),
    ("JEPI.K", "JEPI", "JPMorgan 커버드콜 S&P500", "ETF·배당"),
    ("JEPQ.O", "JEPQ", "JPMorgan 커버드콜 나스닥", "ETF·배당"),
    ("VYM", "VYM", "Vanguard 고배당 ETF", "ETF·배당"),
    ("VIG", "VIG", "Vanguard 배당성장 ETF", "ETF·배당"),
    # 채권·금리
    ("TLT.O", "TLT", "iShares 미국 20년+ 장기채", "ETF·채권"),
    ("IEF.O", "IEF", "iShares 미국 7-10년 중기채", "ETF·채권"),
    ("SHY.O", "SHY", "iShares 미국 1-3년 단기채", "ETF·채권"),
    ("HYG", "HYG", "iShares 하이일드 회사채", "ETF·채권"),
    ("LQD", "LQD", "iShares 투자등급 회사채", "ETF·채권"),
    ("BND.O", "BND", "Vanguard 미국 종합채권", "ETF·채권"),
    ("AGG", "AGG", "iShares 미국 종합채권", "ETF·채권"),
    # 원자재·크립토
    ("GLD", "GLD", "SPDR 골드 트러스트 (금)", "ETF·원자재·크립토"),
    ("SLV", "SLV", "iShares 실버 트러스트 (은)", "ETF·원자재·크립토"),
    ("GDX", "GDX", "VanEck 금광기업 ETF", "ETF·원자재·크립토"),
    ("COPX", "COPX", "Global X 구리 광산 ETF", "ETF·원자재·크립토"),
    ("USO", "USO", "US 원유(WTI) 펀드", "ETF·원자재·크립토"),
    ("UNG", "UNG", "US 천연가스 펀드", "ETF·원자재·크립토"),
    ("IBIT.O", "IBIT", "iShares 비트코인 현물 ETF", "ETF·원자재·크립토"),
    ("FBTC.K", "FBTC", "Fidelity 비트코인 현물 ETF", "ETF·원자재·크립토"),
    # 레버리지·인버스 (서학개미 인기)
    ("TQQQ.O", "TQQQ", "ProShares 나스닥100 3배", "ETF·레버리지"),
    ("SQQQ.O", "SQQQ", "ProShares 나스닥100 -3배", "ETF·레버리지"),
    ("SOXL.K", "SOXL", "Direxion 반도체 3배", "ETF·레버리지"),
    ("SOXS.K", "SOXS", "Direxion 반도체 -3배", "ETF·레버리지"),
    ("NVDL.O", "NVDL", "GraniteShares 엔비디아 2배", "ETF·레버리지"),
    ("TSLL.O", "TSLL", "Direxion 테슬라 2배", "ETF·레버리지"),
    # 글로벌·국가
    ("EWY", "EWY", "iShares MSCI 한국 ETF", "ETF·글로벌"),
    ("KWEB.K", "KWEB", "KraneShares 중국 인터넷", "ETF·글로벌"),
    ("FXI", "FXI", "iShares 중국 대형주", "ETF·글로벌"),
    ("EWJ", "EWJ", "iShares MSCI 일본", "ETF·글로벌"),
    ("INDA", "INDA", "iShares MSCI 인도", "ETF·글로벌"),
    ("EEM", "EEM", "iShares 신흥국 ETF", "ETF·글로벌"),
    ("VXUS.O", "VXUS", "Vanguard 미국 제외 글로벌", "ETF·글로벌"),
]

# 미국 증시·글로벌 경제 유튜브 공식 RSS 채널 (전원 HTTP 200 검증 완료)
US_YOUTUBE_CHANNELS: list[dict[str, str]] = [
    {"name": "CNBC Television", "channel_id": "UCrp_UI8XtuYfpiqluWLD7Lw", "tag": "월가속보", "lang": "en"},
    {"name": "Yahoo Finance", "channel_id": "UCEAZeUIeJs0IjQiqTCdVSIg", "tag": "미국시황", "lang": "en"},
    {"name": "Bloomberg Television", "channel_id": "UCIALMKvObZNtJ6AmdCLP7Lg", "tag": "글로벌매크로", "lang": "en"},
    {"name": "한국경제TV", "channel_id": "UCF8AeLlUbEpKju6v1H6p8Eg", "tag": "한글해설", "lang": "ko"},
    {"name": "삼프로TV", "channel_id": "UChlv4GSd7OQl3js-jkLOnFA", "tag": "심층분석", "lang": "ko"},
    {"name": "슈카월드", "channel_id": "UCsJ6RuBiTVWRX156FVbeaGg", "tag": "글로벌경제", "lang": "ko"},
]

# Naver 한글 산업분류 → 11대 미장 한국어 섹터 매핑
US_SECTOR_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("반도체·AI", ("반도체", "semiconductor", "웨이퍼", "전자부품")),
    ("소프트웨어·클라우드", ("소프트웨어", "IT 서비스", "인터넷", "클라우드", "데이터", "사이버", "블록체인")),
    ("빅테크·하드웨어", ("전화 및 소형 장치", "컴퓨터", "하드웨어", "전자장비", "통신장비", "사무기기", "가전")),
    ("바이오·헬스케어", ("제약", "바이오", "생명공학", "의료", "헬스케어", "병원", "진단", "건강")),
    ("금융·결제", ("은행", "금융", "보험", "투자", "증권", "자산운용", "결제", "핀테크", "신용", "소비자 대출")),
    ("자동차·모빌리티", ("자동차", "차량", "타이어", "운송", "항공", "해운", "철도", "물류", "택배")),
    ("에너지·원자재", ("석유", "가스", "정유", "에너지", "광업", "금속", "철강", "화학", "원자재", "구리", "금", "석탄", "신재생")),
    ("산업재·방산·우주", ("항공우주", "방위", "방산", "기계", "건설", "엔지니어링", "전기장비", "산업", "중공업", "환경")),
    ("소비재·리테일", ("소매", "백화점", "식품", "음료", "의류", "호텔", "레스토랑", "레저", "유통", "생활용품", "담배", "화장품", "가정용")),
    ("통신·미디어·엔터", ("통신", "미디어", "방송", "엔터테인먼트", "게임", "광고", "출판", "영화")),
    ("리츠·유틸리티", ("리츠", "부동산", "REIT", "전력", "수도", "가스 유틸리티", "유틸리티", "인프라")),
]


def map_us_sector(raw_industry: str, is_etf: bool = False, etf_cat: str = "") -> str:
    if is_etf:
        return etf_cat or "ETF·기타"
    s = str(raw_industry or "").strip()
    if not s:
        return "기타"
    low = s.lower()
    for sec, kws in US_SECTOR_RULES:
        if any(k.lower() in low for k in kws):
            return sec
    return "기타"


def canonical_us_ticker(raw: str) -> str:
    """미국 주식·ETF 티커를 내부 표준 코드로 정규화 (예: 'BRK B', 'BRK-B', 'BRK.B' -> 'BRK.B').

    Reuters 거래소 접미사(.O/.K/.N 등)는 표시용 코드가 아닌 reuters_code 필드에 별도 보존합니다.
    """
    s = str(raw or "").strip().upper()
    if not s:
        return ""
    # Replace whitespace, hyphens, slashes, underscores with a single dot (BRK B / BRK-B / BRK/B -> BRK.B)
    parts = [p for p in s.replace("-", ".").replace("_", ".").replace("/", ".").split() if p]
    s = ".".join(parts)
    while ".." in s:
        s = s.replace("..", ".")
    return s.strip(".")


def ensure_dirs() -> None:
    for d in (DATA_DIR, LATEST_DIR, RELEASES_DIR, COMICS_DIR, ARCHIVE_DIR, LOG_DIR):
        d.mkdir(parents=True, exist_ok=True)
