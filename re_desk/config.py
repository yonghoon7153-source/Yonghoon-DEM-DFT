"""config.py — 수도권 부동산 데스크 경로·스케줄·2026-12 공식 금융/규제 상수 설정 (stdlib only)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data" / "re"
RELEASES_DIR = DATA_DIR / "releases"
LATEST_DIR = DATA_DIR / "latest"
COMICS_DIR = DATA_DIR / "comics"
INBOX_DIR = DATA_DIR / "inbox"
DB_PATH = DATA_DIR / "re_market.db"
LOCK_PATH = DATA_DIR / "run_daily.lock"

STATIC_GEO_DIR = ROOT_DIR / "webapp" / "static" / "geo"
GEO_MAIN_PATH = STATIC_GEO_DIR / "capital_re.json"
GEO_SEOUL_DONGS_PATH = STATIC_GEO_DIR / "seoul_dongs.json"

DRIVE_INBOX_CANDIDATES = [
    Path(r"G:\내 드라이브\국장-반등데스크\RE\inbox"),
    Path(r"G:\My Drive\국장-반등데스크\RE\inbox"),
]

TIMEZONE = "Asia/Seoul"
SCHEDULE_HOUR = int(os.environ.get("RE_SCHEDULE_HOUR", "10"))
SCHEDULE_MINUTE = int(os.environ.get("RE_SCHEDULE_MINUTE", "10"))

# 2026년 12월 기준 공식 거시·금리·대출 정책 기준표 (버전·출처·확인일 명시)
DEFAULT_BOK_BASE_RATE = 3.25
DEFAULT_BOK_RATE_DATE = "2026-11-26"
DEFAULT_COFIX_NEW = 3.74
DEFAULT_COFIX_NEW_CHG_PP = 0.12
DEFAULT_COFIX_BAL = 3.38
DEFAULT_COFIX_NEW_BAL = 3.02
DEFAULT_COFIX_MONTH = "2026-11"

# 금융위 10·15 주택시장 안정화 대책 및 2026-12-10 가계부채 점검회의 기준
POLICY_RULES = {
    "version": "2026-12-18",
    "verified_date": "2026-12-18",
    "expires_after": "2027-03-31",
    "summary": "금융위 10·15 대책 및 2026-12 가계부채 관리방안 (수도권·규제지역 구입 목적 일반 은행 주담대)",
    "source_url": "https://www.fsc.go.kr/no010101/85432",
    "stress_dsr_capital_pp": 3.00,
    "stress_dsr_local_pp": 0.75,
    # 30년 만기 기준 상품별 스트레스 금리 반영 비율 (만기·고정기간에 따라 실제 은행 심사 변동 가능)
    "stress_ratio_periodic_5y_30y": 0.40,  # +1.20%p
    "stress_ratio_mixed_5y_30y": 0.80,     # +2.40%p
    "stress_ratio_variable": 1.00,         # +3.00%p
    "max_maturity_years": 30,
    "dsr_bank_cap": 0.40,
    "ltv_first_home_capital": 0.70,
    "ltv_non_regulated": 0.70,
    "ltv_regulated": 0.40,
    # 시가 구간별 수도권·규제지역 구입 목적 일반 주담대 총액 상한 (억 원)
    "price_tier_caps_eok": [
        {"max_price_eok": 15.0, "cap_eok": 6.0, "label": "시가 15억 이하: 최대 6억"},
        {"max_price_eok": 25.0, "cap_eok": 4.0, "label": "시가 15억 초과~25억 이하: 최대 4억"},
        {"max_price_eok": None, "cap_eok": 2.0, "label": "시가 25억 초과: 최대 2억"},
    ],
    "default_closing_cost_pct": 3.0,
    "kb_official_seoul_jeonse_ratio_pct": 50.4,
    "kb_official_seoul_jeonse_ratio_month": "2026-11",
}

# 2026-12-18 국토교통부 규제지역 유지 발표 공식 기준 코드셋 (catalog.py와 독립된 교차검증 기준)
OFFICIAL_REGULATED_2026_12_CODES: frozenset[str] = frozenset({
    # 서울 25개구 전역
    "1111000000", "1114000000", "1117000000", "1120000000", "1121500000",
    "1123000000", "1126000000", "1129000000", "1130500000", "1132000000",
    "1135000000", "1138000000", "1141000000", "1144000000", "1147000000",
    "1150000000", "1153000000", "1154500000", "1156000000", "1159000000",
    "1162000000", "1165000000", "1168000000", "1171000000", "1174000000",
    # 경기 14개 시·구 전역 (수원 장안·팔달·영통, 성남 수정·중원·분당, 용인 수지·기흥, 안양 동안, 과천·광명·하남·의왕·구리)
    "4111100000", "4111500000", "4111700000",
    "4113100000", "4113300000", "4113500000",
    "4146500000", "4146300000",
    "4117300000",
    "4129000000", "4121000000", "4145000000", "4143000000", "4131000000",
})
OFFICIAL_PARTIAL_2026_12_CODES: frozenset[str] = frozenset({"4159000000"})

# KB 10자리 지역코드별 공식 시·도 및 권역 기준표 (catalog.py와 독립된 교차검증 기준셋)
OFFICIAL_REGION_SIDO_ZONE: dict[str, tuple[str, str]] = {
    "1168000000": ("서울", "동남권"),
    "1165000000": ("서울", "동남권"),
    "1171000000": ("서울", "동남권"),
    "1174000000": ("서울", "동남권"),
    "1117000000": ("서울", "도심권"),
    "1120000000": ("서울", "동북권"),
    "1144000000": ("서울", "서북권"),
    "1111000000": ("서울", "도심권"),
    "1114000000": ("서울", "도심권"),
    "1147000000": ("서울", "서남권"),
    "1156000000": ("서울", "서남권"),
    "1159000000": ("서울", "서남권"),
    "1150000000": ("서울", "서남권"),
    "1153000000": ("서울", "서남권"),
    "1154500000": ("서울", "서남권"),
    "1162000000": ("서울", "서남권"),
    "1141000000": ("서울", "서북권"),
    "1138000000": ("서울", "서북권"),
    "1121500000": ("서울", "동북권"),
    "1123000000": ("서울", "동북권"),
    "1129000000": ("서울", "동북권"),
    "1126000000": ("서울", "동북권"),
    "1135000000": ("서울", "동북권"),
    "1130500000": ("서울", "동북권"),
    "1132000000": ("서울", "동북권"),
    "4129000000": ("경기", "경기 동남"),
    "4113500000": ("경기", "경기 동남"),
    "4113100000": ("경기", "경기 동남"),
    "4113300000": ("경기", "경기 동남"),
    "4145000000": ("경기", "경기 동남"),
    "4146500000": ("경기", "경기 동남"),
    "4111700000": ("경기", "경기 남부"),
    "4159000000": ("경기", "경기 남부"),
    "4117300000": ("경기", "경기 서남"),
    "4121000000": ("경기", "경기 서남"),
    "4128500000": ("경기", "경기 서북"),
    "4128100000": ("경기", "경기 서북"),
    "4128700000": ("경기", "경기 서북"),
    "4119000000": ("경기", "경기 서부"),
    "4131000000": ("경기", "경기 동북"),
    "4136000000": ("경기", "경기 동북"),
    "4157000000": ("경기", "경기 서부"),
    "4148000000": ("경기", "경기 서북"),
    "4111100000": ("경기", "경기 남부"),
    "4111300000": ("경기", "경기 남부"),
    "4111500000": ("경기", "경기 남부"),
    "4117100000": ("경기", "경기 서남"),
    "4143000000": ("경기", "경기 서남"),
    "4141000000": ("경기", "경기 서남"),
    "4127100000": ("경기", "경기 서남"),
    "4127300000": ("경기", "경기 서남"),
    "4139000000": ("경기", "경기 서남"),
    "4146300000": ("경기", "경기 남부"),
    "4146100000": ("경기", "경기 남부"),
    "4122000000": ("경기", "경기 남부"),
    "4137000000": ("경기", "경기 남부"),
    "4115000000": ("경기", "경기 북부"),
    "4161000000": ("경기", "경기 동남"),
    "4150000000": ("경기", "경기 동남"),
    "4163000000": ("경기", "경기 북부"),
    "4155000000": ("경기", "경기 남부"),
    "4125000000": ("경기", "경기 북부"),
    "4165000000": ("경기", "경기 북부"),
    "4167000000": ("경기", "경기 동남"),
    "4183000000": ("경기", "경기 동북"),
    "4182000000": ("경기", "경기 동북"),
    "4180000000": ("경기", "경기 북부"),
}

KB_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://data.kbland.kr/",
    "Origin": "https://data.kbland.kr",
    "Accept": "application/json",
}

NAVER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://m.stock.naver.com/",
    "Accept": "application/json",
}


def ensure_dirs() -> None:
    for d in (DATA_DIR, RELEASES_DIR, LATEST_DIR, COMICS_DIR, INBOX_DIR, STATIC_GEO_DIR):
        d.mkdir(parents=True, exist_ok=True)
