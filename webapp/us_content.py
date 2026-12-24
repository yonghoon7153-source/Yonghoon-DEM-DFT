"""us_content.py — 미장 반등 데스크 웹앱 뷰 모델 · 스냅샷/샤드/만화 아카이브 로더 · 초보자 가이드 (stdlib only)."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from us_desk import db as us_db
from us_desk.config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, RELEASES_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE

US_NAV_ITEMS = [
    ("home", "/us/", "모닝 브리핑", "i-home"),
    ("screener", "/us/screener", "반등 스크리너", "i-chart"),
    ("comic", "/us/comic", "오늘의 미장", "i-comic"),
    ("guide", "/us/guide", "초보자 가이드", "i-book"),
]

US_BEGINNER_GLOSSARY = [
    {
        "term": "고점 대비 낙폭 (5Y · 1Y · 6M · 3M · 1M)",
        "badge": "가격 위치",
        "desc": "미국 주식(NASDAQ·NYSE·AMEX) 및 US ETF의 5년~1개월 액면분할 수정주가 고점 대비 현재 주가 위치를 %로 표시합니다. 상장 5년 미만 종목은 실제 관측 봉 수를 상세 화면에 병기합니다.",
    },
    {
        "term": "미장 재무 점수 (0/4 ~ 4/4 · SEC EDGAR 결합)",
        "badge": "기업 체력",
        "desc": "① 흑자 경영(EBIT·순이익 흑자), ② 실적 성장(매출 YoY 증가 또는 영업이익 증가), ③ 자본 효율(SEC 10-K GAAP ROE ≥ 5% 또는 ROA ≥ 5%, 자본잠식 제외), ④ 안정·밸류(검증된 SEC 부채비율 0~250% & 적정 PER/PBR) 4가지 기준입니다. 부채비율 미수집 종목은 4/4 만점을 부여하지 않고 미확인으로 분리 표기합니다.",
    },
    {
        "term": "기술 조건 (0/5 ~ 5/5 충족 · 유동성 $5M 기준)",
        "badge": "스크리닝 체크",
        "desc": "① 20일 이평선 상회, ② MACD 모멘텀 개선, ③ 일봉 RSI(14) 38~74 구간, ④ 5일/20일 평균 거래량 비율 1.05배 이상, ⑤ 저점 높이기 또는 1M 고점 근접 5가지 조건입니다. 유동성 기준은 20일 중앙 거래대금 $5M 이상·주가 $2 이상입니다.",
    },
    {
        "term": "월가 애널리스트 컨센서스 & SEC 공시",
        "badge": "월가·공시",
        "desc": "종목 상세에서 월가 애널리스트 평균·최고·최저 목표주가와 투자의견 점수를 함께 제공하며, 미국 증권거래위원회(SEC EDGAR) 공식 10-K/10-Q 공시 페이지로 원클릭 연결됩니다.",
    },
    {
        "term": "CNN 공포·탐욕 지수 & VIX · 미 10년 국채금리",
        "badge": "시장 체온",
        "desc": "S&P 500·나스닥·SOX 반도체 지수와 함께 CNN Fear & Greed(0~100), VIX 변동성 지수, 미 10년물 국채금리(US10Y), 달러 인덱스(DXY), NYSE·NASDAQ 등락 종목 수를 한눈에 확인합니다.",
    },
    {
        "term": "미국장 거래시간 & 차트 제공 범위 (KST 기준)",
        "badge": "거래 시간",
        "desc": "미국 정규장은 서머타임(3~11월) 22:30~05:00 KST, 동절기(11~3월) 23:30~06:00 KST입니다. 정적 공개 웹은 60일 일봉·주봉 차트를 제공하며, 로컬 데스크 실행 시 프리마켓·애프터마켓 포함 1분~60분 분봉 차트를 함께 조회합니다.",
    },
]

US_TERM_DICT_CATEGORIES = [
    {"id": "trade", "label": "기본·거래시간", "icon": "🌎"},
    {"id": "macro", "label": "지수·거시", "icon": "🏛️"},
    {"id": "fin", "label": "실적·SEC", "icon": "🧾"},
    {"id": "tech", "label": "차트·수급", "icon": "📈"},
    {"id": "etf", "label": "ETF·배당", "icon": "🧺"},
    {"id": "tax", "label": "세금·리스크", "icon": "🛡️"},
]

US_TERM_QUICK_KWS = ["티커", "프리마켓", "SOX", "FOMC", "PCE", "가이던스", "10-K", "SPY", "양도세", "환율"]

US_TERM_DICTIONARY = [
    # 1. 기본·거래시간 (7)
    {
        "id": "ticker_exchanges",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "티커 (Ticker) · NASDAQ · NYSE · AMEX",
        "alias": "영문 종목코드 · 미국 3대 거래소",
        "short": "미국 주식은 숫자 대신 AAPL·NVDA·TSLA 같은 영문 약자(티커)로 식별하며, 나스닥·뉴욕증권거래소 등에 상장됩니다.",
        "desc": "NASDAQ(나스닥)은 애플·엔비디아·마이크로소프트 등 빅테크·성장주 중심이고, NYSE(뉴욕증권거래소)는 버크셔·JP모건·코카콜라 등 전통 대형 우량주가 많습니다. AMEX는 ETF·중소형주 비중이 높습니다.",
        "tip": "같은 회사라도 의결권이 다른 클래스(예: 알파벳 GOOGL vs GOOG, 버크셔 BRK.B)는 티커가 다르니 주문 전 꼭 확인하세요.",
        "keywords": "티커 Ticker 나스닥 뉴욕증시 NASDAQ NYSE AMEX 종목코드",
    },
    {
        "id": "us_hours",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "정규장 · 프리마켓 · 애프터마켓 · 서머타임",
        "alias": "한국시간(KST) 미국장 시간표",
        "short": "한국시간 기준 정규장은 서머타임(3~11월) 22:30~05:00, 동절기(11~3월) 23:30~06:00에 열립니다.",
        "desc": "정규장 전(프리마켓: 동절기 18:00~23:30)과 마감 후(애프터마켓: 06:00~10:00)에도 거래가 가능해 주요 기업 실적 발표(주로 장 시작 전·마감 직후)에 주가가 즉각 움직입니다. 일부 증권사는 낮 시간 데이마켓도 지원합니다.",
        "tip": "프리·애프터마켓은 호가가 얇아 급등락이 과장되기 쉬우므로 지정가 주문으로 신중히 대응하세요.",
        "keywords": "거래시간 정규장 프리마켓 애프터마켓 데이마켓 서머타임 동절기",
    },
    {
        "id": "no_limit_cb",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "가격제한폭 없음 · 서킷브레이커 · LULD",
        "alias": "상·하한가 없는 시장 · 급변 일시정지",
        "short": "미국 주식은 한국(±30%)과 달리 하루 상·하한가 제한이 없어 하루에 +100% 급등이나 -60% 급락도 가능합니다.",
        "desc": "대신 시장 전체가 폭락하면 S&P 500 -7%·-13%(15분 정지)·-20%(당일 종료) 단계로 서킷브레이커가 발동됩니다. 개별 종목이 짧은 시간에 과도하게 급등락하면 LULD(가격변동제한)로 5분간 거래가 일시 중단됩니다.",
        "tip": "실적 발표 직후 하루 만에 -20% 이상 급락할 수도 있으므로 변동성이 큰 중소형·실적주 몰빵은 금물입니다.",
        "keywords": "상한가 하한가 가격제한폭 서킷브레이커 LULD 급락 급등",
    },
    {
        "id": "fractional_fx",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "소수점 거래 · 원화주문 · 환전 우대",
        "alias": "천 원부터 미장 투자 · 환전 수수료",
        "short": "1주가 비싼 미국 주식을 0.01주처럼 쪼개 사는 것이 소수점 거래, 달러 환전 없이 원화로 바로 사는 것이 원화주문입니다.",
        "desc": "소수점 거래는 소액 적립식 투자에 유용하지만 증권사별 실시간 체결 지원 여부와 매매 수수료를 확인해야 합니다. 원화주문(통합증거금)은 편리하지만 익일 자동 환전 시 적용 환율과 우대율을 체크하는 것이 좋습니다.",
        "tip": "증권사 이벤트로 환전 우대(90~95%+)와 온라인 거래수수료 우대를 먼저 신청하면 장기 비용을 크게 아낄 수 있습니다.",
        "keywords": "소수점거래 원화주문 통합증거금 환전우대 수수료 달러환전",
    },
    {
        "id": "us_orders",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "지정가 · 시장가 · 로스컷 (Stop-Loss) · LOC",
        "alias": "야간 미장 자동 주문 활용법",
        "short": "잠자는 사이 급락을 막아주는 예약 손절 주문이 스톱로스(로스컷), 장 마감 가격에 체결을 노리는 주문이 LOC입니다.",
        "desc": "미국 정규장은 한국 심야 시간이라 화면을 계속 보기 어렵습니다. 지정가(Limit)로 원하는 매수·매도 가격을 걸어두거나, 일정 가격 이하로 떨어지면 자동 매도되는 스톱(Stop) 주문을 활용하면 수면 중 리스크를 줄일 수 있습니다.",
        "tip": "LOC(Limit On Close) 주문은 종가가 내 지정가보다 유리할 때만 종가로 체결되므로 적립식 매수에 자주 쓰입니다.",
        "keywords": "매수 매도 지정가 시장가 로스컷 스톱로스 LOC 예약주문",
    },
    {
        "id": "adr",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "ADR (미국예탁증서)",
        "alias": "TSM · ASML · 미국 상장 글로벌 기업",
        "short": "대만·유럽·한국 등 해외 기업이 미국 거래소에서 달러로 거래되도록 발행한 주식 증서입니다.",
        "desc": "대만 TSMC(TSM), 네덜란드 ASML(ASML), 영국 ARM(ARM) 등이 대표적입니다. 미국 주식과 똑같이 달러로 사고팔 수 있지만, 배당 시 해당 기업 본국의 원천징수 세율과 소액의 ADR 보관수수료가 적용될 수 있습니다.",
        "tip": "ADR 종목은 본국 거래소 시세와 미국장 시세 사이에 시차·환율 영향이 반영되므로 본국 뉴스도 함께 확인하세요.",
        "keywords": "ADR 미국예탁증서 TSM ASML ARM 보관수수료 해외기업",
    },
    {
        "id": "t_plus_1",
        "cat": "trade",
        "cat_label": "기본·거래시간",
        "term": "결제일 (T+1) · 배당 기준일",
        "alias": "미국 1영업일 결제 · 빠른 현금화",
        "short": "미국 증시는 한국(T+2)보다 하루 빠른 T+1 결제 제도를 적용해 매도 다음 영업일에 결제가 완료됩니다.",
        "desc": "2024년 5월부터 미국 증시가 T+1로 단축되면서 주식을 판 뒤 달러가 결제되는 속도와 배당락일·배당기준일 간격이 짧아졌습니다. 단, 한국 공휴일과 미국 휴장일이 다르면 실제 출금 가능일이 하루 더 걸릴 수 있습니다.",
        "tip": "미국 휴장일(독립기념일·추수감사절·크리스마스 등)과 조기 폐장일(ET 13:00 마감)을 미리 달력에 체크해 두세요.",
        "keywords": "T+1 결제일 출금 휴장일 조기폐장 크리스마스",
    },
    # 2. 지수·거시 (7)
    {
        "id": "us_indices",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "S&P 500 · 나스닥 · 다우존스 · 러셀 2000",
        "alias": "미국 4대 핵심 주가지수",
        "short": "S&P 500은 미국 대표 500대 기업, 나스닥은 기술주, 다우는 전통 우량 30개, 러셀 2000은 중소형 2,000개 지수입니다.",
        "desc": "글로벌 기관이 가장 표준 벤치마크로 삼는 지수는 'S&P 500'입니다. 금리가 내릴 때는 중소형주 비중이 큰 러셀 2000과 성장주 중심 나스닥이 민감하게 반응하고, 경기 방어 국면에서는 다우존스가 상대적으로 견조합니다.",
        "tip": "나스닥만 오르고 러셀 2000이 빠진다면 일부 초대형 빅테크만 시장을 끌어올리는 '쏠림 장세' 신호입니다.",
        "keywords": "S&P500 나스닥 다우 러셀2000 지수 SPX IXIC DJI RUT",
    },
    {
        "id": "sox",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "필라델피아 반도체지수 (SOX)",
        "alias": "글로벌 반도체·AI 풍향계 · SOXX",
        "short": "엔비디아·브로드컴·TSMC·AMD·ASML 등 미국 상장 핵심 반도체 기업 30곳의 흐름을 묶은 지수입니다.",
        "desc": "AI 서버·GPU·메모리·노광장비 등 반도체 업황과 수출 규제 뉴스에 가장 민감하게 반응합니다. 한국 증시의 삼성전자·SK하이닉스 주가와도 다음 날 아침 가장 높은 상관관계를 보입니다.",
        "tip": "국장 개장 전 미장 SOX 등락률과 엔비디아·마이크론 마감가를 확인하면 국내 반도체 흐름을 읽는 데 큰 도움이 됩니다.",
        "keywords": "SOX 필라델피아반도체 반도체지수 SOXX 엔비디아 브로드컴 마이크론",
    },
    {
        "id": "fed_fomc",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "연준 (Fed) · FOMC · 기준금리 · 점도표",
        "alias": "미국 중앙은행 · 통화정책 회의",
        "short": "연준(Fed)이 연 8회 FOMC 회의를 열어 미국 기준금리를 결정하고, 위원들의 향후 금리 전망을 점으로 찍은 것이 점도표입니다.",
        "desc": "금리 인하 기대가 커지면 기업 자금 조달 비용이 낮아지고 성장주 밸류에이션에 우호적입니다. 반대로 물가가 안 잡혀 금리 동결·인상 신호(매파적 발언)가 나오면 증시 전반이 흔들립니다.",
        "tip": "FOMC 결과 자체보다 연준 의장의 기자회견 발언 톤(매파=긴축 vs 비둘기파=완화)과 점도표 중간값 변화가 시장을 움직입니다.",
        "keywords": "연준 Fed FOMC 기준금리 점도표 매파 비둘기파 파월 금리인하 금리인상",
    },
    {
        "id": "cpi_pce_nfp",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "CPI · PCE (근원물가) · 비농업고용 (NFP)",
        "alias": "미장을 흔드는 3대 거시경제 지표",
        "short": "CPI·PCE는 물가 상승률, 비농업고용(NFP)은 일자리 증감으로 연준의 금리 결정을 좌우하는 핵심 성적표입니다.",
        "desc": "CPI(소비자물가지수)는 시장 주목도가 가장 높고, PCE(개인소비지출 물가)는 연준이 실제로 가장 중시하는 지표입니다. 변동이 큰 식료품·에너지를 뺀 '근원(Core) 물가'가 2% 목표에 가까워지는지가 핵심입니다.",
        "tip": "지표 발표 시각(한국시간 보통 21:30 또는 22:30) 전후로는 지수 선물과 국채금리가 수 초 만에 크게 출렁입니다.",
        "keywords": "CPI PCE 근원물가 인플레이션 비농업고용 NFP 실업률 거시지표",
    },
    {
        "id": "us10y",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "미 10년물 국채금리 (US10Y) · 장단기 금리차",
        "alias": "글로벌 자산 가격의 중력",
        "short": "미국 정부에 10년간 돈을 빌려줄 때 받는 무위험 이자율로, 전 세계 주식·부동산·대출 금리의 기준점입니다.",
        "desc": "10년물 국채금리가 4.5~5% 이상으로 급등하면 안전한 국채 매력이 커져 미래 이익 비중이 높은 기술주·성장주 주가에 하방 압력(중력)이 가해집니다. 10년물에서 2년물을 뺀 '장단기 금리차'는 경기 침체 선행 신호로 봅니다.",
        "tip": "미장 모닝 브리핑에서 나스닥과 함께 US10Y(미 10년 국채)가 급등하는지 꼭 나란히 확인하세요.",
        "keywords": "국채금리 10년물 US10Y TNX 채권 장단기금리차 TLT",
    },
    {
        "id": "vix_fg",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "VIX (공포지수) · CNN 공포·탐욕 지수",
        "alias": "월가 변동성·심리 체온계",
        "short": "VIX는 향후 30일간 S&P 500 예상 변동성을, CNN 공포·탐욕 지수는 시장 심리를 0(극도 공포)~100(극도 탐욕)으로 표시합니다.",
        "desc": "VIX는 보통 12~18이면 평온, 20 이상이면 경계, 30 이상이면 패닉 장세를 뜻합니다. CNN 공포·탐욕 지수는 모멘텀·주가폭·풋/콜 비율 등 7가지 지표를 종합해 시장이 너무 겁먹었는지 과열됐는지 보여줍니다.",
        "tip": "역사적으로 VIX 급등(30+)과 '극도 공포' 구간은 단기 충격이 크지만 중장기 분할 매수 기회가 되기도 합니다.",
        "keywords": "VIX 공포지수 변동성 CNN 공포탐욕 Fear Greed 심리",
    },
    {
        "id": "dxy_fx",
        "cat": "macro",
        "cat_label": "지수·거시",
        "term": "달러 인덱스 (DXY) · 원/달러 환율 · 환노출/환헤지",
        "alias": "서학개미의 환차익·환차손",
        "short": "미장은 주가 수익률에 더해 원/달러 환율 변동까지 최종 원화 수익률에 합산됩니다.",
        "desc": "달러 인덱스(DXY)는 유로·엔 등 주요 6개국 통화 대비 달러의 힘을 뜻합니다. 미국 주식을 환노출로 보유하면 주가가 그대로여도 원/달러 환율이 오르면 원화 평가액이 늘고, 환율이 급락하면 환차손이 발생합니다. 환헤지(H) 상품은 환율 변동을 차단하는 대신 헤지 비용이 듭니다.",
        "tip": "원/달러 환율이 역사적 고점권일 때는 한꺼번에 환전하기보다 매달 나눠 환전·적립하면 환율 리스크가 분산됩니다.",
        "keywords": "달러인덱스 DXY 환율 원달러 환차익 환차손 환노출 환헤지",
    },
    # 3. 실적·SEC (7)
    {
        "id": "earnings_guidance",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "어닝 시즌 · 가이던스 (Guidance)",
        "alias": "분기 실적 발표 · 다음 분기 전망치",
        "short": "어닝 시즌은 상장사들이 분기 성적표를 발표하는 기간이며, 기업 경영진이 직접 제시하는 다음 분기·연간 예상치가 가이던스입니다.",
        "desc": "미국 주식은 지난 분기 실적이 아무리 좋아도(어닝 비트) 경영진이 제시한 다음 분기 '가이던스'가 월가 기대에 못 미치면 주가가 급락하는 경우가 흔합니다. 반대로 현재 실적은 부진해도 가이던스를 상향하면 주가가 급등합니다.",
        "tip": "보유 종목의 실적 발표일과 컨퍼런스콜(어닝콜) 핵심 가이던스 수치를 반드시 확인하세요.",
        "keywords": "어닝시즌 가이던스 Guidance 어닝콜 실적발표 분기실적",
    },
    {
        "id": "beat_miss",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "비트 (Beat) · 미스 (Miss) · 컨센서스",
        "alias": "월가 예상치 상회/하회",
        "short": "매출과 주당순이익(EPS)이 월가 애널리스트 평균 예상치(컨센서스)를 넘으면 비트, 못 미치면 미스라 합니다.",
        "desc": "매출과 EPS 모두 예상치를 넘으면 '더블 비트'라 부릅니다. 다만 빅테크처럼 기대치가 매우 높은 기업은 공식 컨센서스를 넘더라도 기관들 사이의 비공식 눈높이(위스퍼 넘버)에 못 미치면 주가가 조정받기도 합니다.",
        "tip": "단기 주가 반응보다 매출 성장률(YoY)이 가속되고 있는지, 영업이익률이 개선되고 있는지 본질을 보세요.",
        "keywords": "비트 미스 Beat Miss 컨센서스 EPS 매출 어닝서프라이즈",
    },
    {
        "id": "sec_filings",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "SEC EDGAR · 10-K · 10-Q · 8-K",
        "alias": "미국 공식 기업 공시 (미국판 DART)",
        "short": "SEC EDGAR는 미국 증권거래위원회 공식 공시 시스템으로, 10-K는 연간사업보고서, 10-Q는 분기보고서, 8-K는 수시 중요공시입니다.",
        "desc": "10-K에는 회계감사를 마친 공식 연간 재무제표·사업 리스크·부채 구조가 모두 담깁니다(외국 기업 ADR은 20-F). 본 데스크의 미장 재무 4/4 점수도 SEC EDGAR 공식 10-K GAAP 데이터를 결합해 검증합니다.",
        "tip": "종목 상세 화면의 'SEC EDGAR 공시 ↗' 버튼을 누르면 해당 기업의 공식 10-K·10-Q 원문으로 바로 이동합니다.",
        "keywords": "SEC EDGAR 10-K 10-Q 8-K 20-F 공시 사업보고서",
    },
    {
        "id": "gaap_nongaap",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "GAAP vs Non-GAAP (조정 실적)",
        "alias": "회계기준 순이익 · 주식보상비용(SBC)",
        "short": "GAAP은 미국 공식 회계기준 실적, Non-GAAP은 기업이 일회성 비용이나 직원 주식보상(SBC) 등을 빼고 보여주는 조정 실적입니다.",
        "desc": "실리콘밸리 테크 기업은 직원에게 주는 주식보상(SBC) 규모가 커서 Non-GAAP으로는 흑자인데 공식 GAAP으로는 적자인 경우가 많습니다. SBC는 결국 기존 주주 지분을 희석하는 실질 비용이므로 GAAP 흑자 전환 여부가 중요합니다.",
        "tip": "Non-GAAP과 GAAP 이익 격차가 지나치게 큰 성장주는 발행 주식 수 증가 추이를 함께 점검하세요.",
        "keywords": "GAAP Non-GAAP SBC 주식보상비용 조정EPS 회계기준",
    },
    {
        "id": "fwd_per_peg",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "Forward PER · PEG · EV/EBITDA",
        "alias": "미국 성장주 밸류에이션 3대 지표",
        "short": "Forward PER은 향후 12개월 예상 이익 기준 PER, PEG는 PER을 이익 성장률로 나눈 값입니다.",
        "desc": "빠르게 크는 미국 빅테크·AI 기업은 과거 실적(Trailing PER)보다 앞으로 1년간 벌 예상 이익(Forward PER)으로 평가합니다. PEG는 보통 1 이하면 성장 속도 대비 저평가, 2 이상이면 고평가로 봅니다.",
        "tip": "이익이 빠르게 늘면 현재 PER이 35배라도 1년 뒤 Forward PER은 25배로 낮아질 수 있어 성장률과 같이 봐야 합니다.",
        "keywords": "Forward PER 포워드PER PEG EV/EBITDA 밸류에이션 성장주",
    },
    {
        "id": "fcf_buyback",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "잉여현금흐름 (FCF) · 자사주 매입 (Buyback)",
        "alias": "진짜 현금 창출력 · 미국식 주주환원",
        "short": "영업으로 번 현금에서 설비투자(CapEx)를 빼고 진짜 손에 남는 현금이 FCF이며, 미국 대기업은 이 돈으로 대규모 자사주 매입·소각을 합니다.",
        "desc": "회계상 순이익은 흑자여도 현금이 안 들어오면 위험하지만, FCF가 탄탄한 기업은 배당을 늘리고 자사주를 사서 소각할 여력이 큽니다. 애플·알파벳·메타 등 미국 빅테크의 주가 상승을 이끄는 핵심 엔진입니다.",
        "tip": "AI 데이터센터 투자(CapEx)가 급증하는 시기에는 매출 성장뿐 아니라 FCF 마진이 유지되는지 함께 체크하세요.",
        "keywords": "FCF 잉여현금흐름 CapEx 자사주매입 Buyback 주주환원",
    },
    {
        "id": "wallst_pt",
        "cat": "fin",
        "cat_label": "실적·SEC",
        "term": "월가 투자의견 · 목표주가 (Price Target)",
        "alias": "Strong Buy · Overweight · IB 리포트",
        "short": "골드만삭스·모건스탠리 등 월가 투자은행(IB) 애널리스트들이 매긴 12개월 목표주가와 매수/보유/매도 의견 집계입니다.",
        "desc": "월가에서는 Buy/Overweight(매수·비중확대), Hold/Neutral(중립), Sell/Underweight(매도·비중축소)로 의견을 나눕니다. 종목 상세의 최고·평균·최저 목표주가 분포를 보면 월가 내 이견이 얼마나 큰지 한눈에 알 수 있습니다.",
        "tip": "목표주가 괴리율(현재가 대비 상승 여력)만 보고 매수하기보다 최근 투자의견 상향/하향 사유를 뉴스로 교차 확인하세요.",
        "keywords": "목표주가 투자의견 컨센서스 Buy Overweight IB 월가 리포트",
    },
    # 4. 차트·수급 (5)
    {
        "id": "us_ma",
        "cat": "tech",
        "cat_label": "차트·수급",
        "term": "20일 · 50일 · 200일 이동평균선",
        "alias": "월가 기관의 기준선",
        "short": "월가 트레이더와 알고리즘은 50일선(중기 추세)과 200일선(장기 강세/약세 경계선)을 가장 중요하게 봅니다.",
        "desc": "한국에서는 20일·60일·120일선을 많이 쓰지만, 미국에서는 50일선과 200일선의 골든크로스/데드크로스가 기관 매매 알고리즘의 핵심 트리거로 작동합니다. 200일선 위면 장기 강세장, 아래면 약세장 신호로 해석합니다.",
        "tip": "강한 주도주가 실적 발표 전후 50일선 부근에서 지지를 받으며 거래량이 붙는지 관찰하는 것이 정석입니다.",
        "keywords": "50일선 200일선 20일선 이동평균 골든크로스 데드크로스",
    },
    {
        "id": "us_tech_liq",
        "cat": "tech",
        "cat_label": "차트·수급",
        "term": "미장 기술 5/5 & 유동성 ($5M · $2 기준)",
        "alias": "RSI · MACD · 거래대금 필터",
        "short": "20일선 상회·MACD 개선·RSI 38~74·거래량 1.05배·저점 높이기 5가지 조건에 하루 거래대금 $5M 이상 유동성 기준을 적용합니다.",
        "desc": "미국 증시에는 상장 종목이 수천 개에 달하고 거래가 거의 없는 초소형주도 많습니다. 그래서 본 데스크는 20일 중앙 거래대금 500만 달러($5M) 이상·주가 $2 이상인 검증된 유동성 종목을 중심으로 스크리닝합니다.",
        "tip": "기술 5/5 조건은 단기 추세 점검 도구일 뿐이므로 SEC 재무 4/4 점수와 다가오는 실적 발표일을 반드시 함께 확인하세요.",
        "keywords": "기술조건 RSI MACD 거래대금 유동성 5M 스크리너",
    },
    {
        "id": "short_squeeze",
        "cat": "tech",
        "cat_label": "차트·수급",
        "term": "공매도 비율 (Short Interest) · 숏 스퀴즈",
        "alias": "하락 베팅 청산 · 폭발적 단기 급등",
        "short": "유통 주식 중 공매도된 비중이 높을 때 주가가 반등하면 공매도 투자자들이 손절 매수에 몰려 주가가 폭등하는 현상입니다.",
        "desc": "공매도 비율이 15~20%를 넘기는 종목은 펀더멘털에 의구심이 크다는 뜻이기도 하지만, 깜짝 호재나 개인 매수세가 쏠리면 단기간에 극심한 숏 스퀴즈가 발생할 수 있습니다.",
        "tip": "숏 스퀴즈 급등주는 재료가 소멸되면 원래 가격으로 더 빠르게 되돌아가므로 초보자는 추격 매수를 피하세요.",
        "keywords": "공매도 숏스퀴즈 Short Interest 밈주식 급등",
    },
    {
        "id": "options_quad",
        "cat": "tech",
        "cat_label": "차트·수급",
        "term": "콜옵션 · 풋옵션 · 네 마녀의 날",
        "alias": "미국 옵션 만기 · 0DTE 변동성",
        "short": "살 권리가 콜옵션(상승 베팅), 팔 권리가 풋옵션(하락 베팅·헤지)이며, 매월 셋째 주 금요일과 분기 만기에 변동성이 커집니다.",
        "desc": "미국 시장은 개인·기관의 옵션 거래 비중이 매우 커서 옵션 만기일이나 3·6·9·12월 셋째 주 금요일(네 마녀의 날, Quadruple Witching)에는 거래량이 폭증하고 대형주 주가가 특정 행사가 부근으로 끌리는 현상이 나타납니다.",
        "tip": "풋/콜 비율(Put/Call Ratio)이 급등하면 하락 헤지 심리가 커졌다는 뜻이며, 극단적 공포 후 반등 신호로도 참고합니다.",
        "keywords": "옵션 콜옵션 풋옵션 네마녀의날 만기일 Quadruple Witching",
    },
    {
        "id": "stock_split",
        "cat": "tech",
        "cat_label": "차트·수급",
        "term": "액면분할 (Stock Split) · 역분할 (Reverse Split)",
        "alias": "10:1 분할 · 상폐 회피 역분할",
        "short": "1주를 10주 등으로 쪼개 주당 가격을 낮추는 것이 액면분할, 반대로 여러 주를 1주로 합치는 것이 역분할입니다.",
        "desc": "엔비디아·애플처럼 주가가 크게 오른 우량 기업의 액면분할은 개인 접근성과 옵션 거래 편의성을 높여 긍정적으로 받아들여집니다. 반면 주가 $1 미만 퇴출을 피하려고 하는 '역분할'은 대부분 재무 부실 신호로 악재 취급됩니다.",
        "tip": "역분할 공시가 잦은 저가주·테마주는 주가가 높아진 직후 추가 하락하는 경우가 많으니 각별히 주의하세요.",
        "keywords": "액면분할 역분할 Stock Split Reverse Split 병합",
    },
    # 5. ETF·배당 (5)
    {
        "id": "us_core_etf",
        "cat": "etf",
        "cat_label": "ETF·배당",
        "term": "SPY · VOO · QQQ · SCHD (대표 미국 ETF)",
        "alias": "미국 지수·배당성장 핵심 ETF",
        "short": "SPY·VOO는 S&P 500 전체에, QQQ는 나스닥 100 기술주에, SCHD는 미국 우량 배당성장주 100개에 분산 투자합니다.",
        "desc": "개별 종목을 고르기 어려운 입문자라면 미국 대표 지수 ETF 1주만 사도 수백 개 초일류 기업에 자동 분산 투자하는 효과를 얻습니다. VOO·IVV·SPLG는 SPY와 같은 S&P 500을 추종하면서 운용보수가 더 저렴해 장기 적립식에 인기입니다.",
        "tip": "종목 선정에 자신이 없다면 포트폴리오의 코어(중심)를 S&P 500·나스닥 100 ETF로 두고 일부만 개별주로 운용하세요.",
        "keywords": "SPY VOO QQQ QQQM SCHD IVV SPLG 미국ETF 지수ETF",
    },
    {
        "id": "us_3x_etf",
        "cat": "etf",
        "cat_label": "ETF·배당",
        "term": "TQQQ · SOXL (3배 레버리지) · SQQQ (인버스)",
        "alias": "초고위험 일간 3배 추종 ETF",
        "short": "나스닥 100(TQQQ)·반도체(SOXL)의 하루 등락을 3배로 증폭하거나 반대로 3배(SQQQ) 움직이는 파생 ETF입니다.",
        "desc": "상승장에서는 폭발적인 수익이 나지만, 지수가 -20%만 조정받아도 3배 레버리지는 -50% 이상 급락할 수 있으며 횡보장에서는 일간 복리 구조 때문에 원금이 서서히 녹아내립니다(변동성 끌림).",
        "tip": "3배 레버리지 ETF는 초보자의 장기 거치식 투자에 매우 위험하므로 비중을 소액으로 엄격히 제한하세요.",
        "keywords": "TQQQ SOXL SQQQ SOXS 3배 레버리지 인버스 변동성끌림",
    },
    {
        "id": "us_dividend",
        "cat": "etf",
        "cat_label": "ETF·배당",
        "term": "분기배당 · 월배당 · 배당락일 (Ex-Dividend)",
        "alias": "배당귀족주 · 배당킹 · 현금흐름",
        "short": "미국 기업은 연 4회(분기배당)나 매달(월배당) 배당금을 주는 곳이 많으며, 배당락일 전날까지 보유해야 배당을 받습니다.",
        "desc": "25년 이상 매년 배당을 늘려온 기업을 '배당귀족주', 50년 이상 늘려온 기업을 '배당킹'(코카콜라·존슨앤존슨 등)이라 부릅니다. 커버드콜 월배당 ETF(JEPI 등)는 분배율이 높은 대신 상승장 주가 상승 폭이 제한됩니다.",
        "tip": "T+1 결제 도입으로 배당락일(Ex-Date)과 배당기준일(Record Date)이 같은 날이 됐으므로 반드시 배당락일 전 영업일까지 매수하세요.",
        "keywords": "월배당 분기배당 배당락일 Ex-Dividend 배당귀족 커버드콜 JEPI 리얼티인컴",
    },
    {
        "id": "expense_ratio",
        "cat": "etf",
        "cat_label": "ETF·배당",
        "term": "운용보수 (Expense Ratio) · 추적오차",
        "alias": "ETF 연간 수수료 · 장기 복리 비용",
        "short": "ETF를 굴리는 자산운용사에 매년 지불하는 보수로, 주가(기준가)에서 매일 조금씩 자동 차감됩니다.",
        "desc": "예컨대 VOO의 연 보수는 0.03% 수준이지만 액티브·테마·레버리지 ETF는 0.65%~0.95%에 달합니다. 10~20년 장기 투자할수록 운용보수 차이와 지수 대비 수익률 오차(추적오차)가 복리로 크게 벌어집니다.",
        "tip": "같은 지수를 추종하는 ETF라면 거래대금(유동성)이 충분하면서 운용보수가 낮은 상품(예: QQQ vs QQQM)을 고르는 게 유리합니다.",
        "keywords": "운용보수 Expense Ratio 보수 수수료 추적오차 QQQM VOO",
    },
    {
        "id": "m7_ai",
        "cat": "etf",
        "cat_label": "ETF·배당",
        "term": "매그니피센트 7 (M7) · 빅테크 · AI 인프라",
        "alias": "미국 증시 시총 최상위 주도주",
        "short": "애플·마이크로소프트·엔비디아·알파벳·아마존·메타·테슬라 등 S&P 500 시가총액 비중이 압도적인 초대형 기술주 그룹입니다.",
        "desc": "이 7개 기업과 AI 데이터센터·반도체·전력 인프라 밸류체인이 미국 증시 이익 성장과 지수 등락의 상당 부분을 좌우합니다. M7 실적이나 AI 설비투자(CapEx) 전망 변화는 나스닥과 한국 반도체 주가에 즉각 파급됩니다.",
        "tip": "S&P 500이나 나스닥 100 ETF를 이미 보유하고 있다면 M7 비중이 크므로, 개별주 추가 매수 시 중복 편중을 점검하세요.",
        "keywords": "매그니피센트7 M7 빅테크 AI 엔비디아 애플 마이크로소프트 테슬라 아마존 메타 알파벳",
    },
    # 6. 세금·리스크 (5)
    {
        "id": "us_cap_tax",
        "cat": "tax",
        "cat_label": "세금·리스크",
        "term": "해외주식 양도소득세 (250만 원 공제 · 22%)",
        "alias": "매년 5월 신고 · 서학개미 필수 세금",
        "short": "한 해(1/1~12/31 결제 기준) 해외주식 매도 순이익에서 250만 원을 뺀 나머지 금액에 22%(지방세 포함)를 과세합니다.",
        "desc": "팔지 않고 들고만 있는 평가이익(미실현 수익)에는 세금이 없고, 실제 매도해 확정된 차익에만 부과됩니다. 다음 해 5월 종합소득세 신고 기간에 홈택스 또는 증권사 무료 대행 서비스로 신고·납부합니다.",
        "tip": "연간 양도차익이 100만 원을 넘으면 연말정산 부양가족(배우자·자녀 등) 인적공제 대상에서 제외될 수 있으니 가족 계좌 관리 시 꼭 확인하세요.",
        "keywords": "양도소득세 양도세 250만원 22% 5월신고 해외주식세금 부양가족",
    },
    {
        "id": "tax_loss_harvest",
        "cat": "tax",
        "cat_label": "세금·리스크",
        "term": "손익통산 · 연말 절세 매도",
        "alias": "수익·손실 상계 · 12월 말 결제일 주의",
        "short": "같은 해에 수익 난 종목과 손실 중인 종목을 함께 매도하면 이익과 손실을 합산(통산)해 세금을 줄일 수 있습니다.",
        "desc": "예컨대 A종목에서 +800만 원 벌고 B종목이 -300만 원 손실 상태라면, 연말에 B종목을 매도해 손실을 확정하면 순이익이 500만 원으로 줄어 250만 원 공제 후 250만 원에 대해서만 22%(55만 원) 세금을 냅니다.",
        "tip": "미국장 결제일(T+1)과 12월 말 휴장일을 감안해 연말 절세 매도는 최소 12월 29~30일 전에 여유 있게 체결시켜야 해당 연도에 반영됩니다.",
        "keywords": "손익통산 절세 연말매도 손실확정 세금절약",
    },
    {
        "id": "us_div_tax",
        "cat": "tax",
        "cat_label": "세금·리스크",
        "term": "미국 배당소득세 (15% 원천징수)",
        "alias": "달러 배당 세금 · 금융소득종합과세",
        "short": "미국 주식·ETF 배당금은 입금될 때 미국에서 15% 세금을 먼저 떼고(원천징수) 나머지 85%가 계좌로 들어옵니다.",
        "desc": "한국 배당소득세율(14%+지방세 1.4%=15.4%)보다 미국 현지 세율(15%)이 높아 보통 추가 원천징수는 없지만, 국내·해외 이자 및 배당소득 합계가 연 2,000만 원을 넘으면 다음 해 5월 금융소득종합과세 신고 대상이 됩니다.",
        "tip": "PTP(원자재·에너지 합자조합) 종목은 매도 금액의 10%가 원천징수되는 특수 규정이 있으니 매수 전 PTP 여부를 확인하세요.",
        "keywords": "배당소득세 15% 원천징수 금융소득종합과세 2000만원 PTP",
    },
    {
        "id": "fifo_avg",
        "cat": "tax",
        "cat_label": "세금·리스크",
        "term": "선입선출법 vs 이동평균법 (취득가 산정)",
        "alias": "증권사별 해외주식 양도세 계산 방식",
        "short": "같은 종목을 여러 번 나눠 샀다가 일부만 팔 때, 먼저 산 주식부터 판 것으로 볼지(선입선출) 평균 단가로 볼지(이동평균) 정하는 기준입니다.",
        "desc": "예전에 싸게 샀던 주식을 최근 비싸게 추가 매수한 뒤 일부만 팔면, 선입선출법은 옛날 싼 매입가 기준으로 계산돼 양도차익(세금)이 더 크게 잡힐 수 있습니다. 증권사마다 적용 방식이 다르므로 미리 확인해야 합니다.",
        "tip": "증권사 앱의 '해외주식 양도세 조회' 메뉴에서 현재까지 확정된 예상 세액을 수시로 확인하면 연말 세금 폭탄을 막을 수 있습니다.",
        "keywords": "선입선출 이동평균 취득가액 양도세계산 평단가",
    },
    {
        "id": "penny_delist",
        "cat": "tax",
        "cat_label": "세금·리스크",
        "term": "페니스톡 (Penny Stock) · $1 미만 상장폐지 경고",
        "alias": "동전주 주의 · 장외시장(OTC) 퇴출",
        "short": "주가 $1~$5 미만의 초저가 소형주를 페니스톡이라 하며, $1 미만 상태가 장기 지속되면 나스닥·NYSE에서 상장폐지 경고를 받습니다.",
        "desc": "나스닥은 종가 $1 미만이 30거래일 연속 이어지면 상장유지 미달 경고를 보내며, 기한 내 회복하지 못하면 장외시장(OTC)으로 밀려나 한국 증권사에서 정상 매도가 매우 어려워집니다.",
        "tip": "본 데스크가 $2 미만·거래대금 $5M 미만 종목을 기본 필터에서 제외하는 이유도 바로 페니스톡·유동성 리스크 차단 때문입니다.",
        "keywords": "페니스톡 동전주 1달러 상장폐지 OTC 장외시장 리스크",
    },
]

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")
_REL_TAG_RE = re.compile(r"^[A-Za-z0-9_.-]+\Z")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_release_manifest(rel_dir: Path, check_hashes: bool = True) -> tuple[bool, int | None, str]:
    """P0-07: US 릴리스 매니페스트(release.json)·4대 JSON·64개 샤드 SHA-256 무결성 검증."""
    man_path = rel_dir / "release.json"
    if not man_path.is_file():
        return False, None, f"missing_release_json:{man_path}"
    if (rel_dir / ".uncommitted").exists():
        return False, None, f"uncommitted_release:{rel_dir.name}"
    man = _load_json(man_path, None)
    if not isinstance(man, dict):
        return False, None, "release_json_not_dict"
    rid = man.get("run_id")
    if type(rid) is not int or rid <= 0:
        return False, None, f"invalid_run_id:{rid!r}"
    checksums = man.get("checksums")
    shard_checksums = man.get("shard_checksums")
    if not isinstance(checksums, dict) or not isinstance(shard_checksums, dict):
        return False, rid, "missing_checksum_maps"
    for fname in ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json"):
        p = rel_dir / fname
        if not p.is_file():
            return False, rid, f"missing_core_file:{fname}"
        exp_h = checksums.get(fname)
        if check_hashes and (not isinstance(exp_h, str) or _sha256_file(p) != exp_h):
            return False, rid, f"checksum_mismatch:{fname}"
    for b_idx in range(64):
        bk = f"{b_idx:02d}"
        sp = rel_dir / "details" / f"{bk}.json"
        if not sp.is_file():
            return False, rid, f"missing_shard:{bk}"
        exp_sh = shard_checksums.get(bk)
        if check_hashes and (not isinstance(exp_sh, str) or _sha256_file(sp) != exp_sh):
            return False, rid, f"shard_checksum_mismatch:{bk}"
    return True, rid, "ok"


def schedule_summary() -> str:
    return f"매일 {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} KST (미장 마감 후)"


def _load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


_PINNED_RELEASE_DIR: ContextVar[Path | None] = ContextVar("us_pinned_release_dir", default=None)


@contextmanager
def pin_release_dir(rel_dir: Path | None):
    """P0-G: 빌드·요청 단위 단일 US 릴리스 디렉터리 스레드 안전 고정 컨텍스트(ContextVar)."""
    token = _PINNED_RELEASE_DIR.set(rel_dir)
    try:
        yield rel_dir
    finally:
        _PINNED_RELEASE_DIR.reset(token)


def active_release_dir() -> Path:
    pinned = _PINNED_RELEASE_DIR.get()
    if pinned is not None:
        return pinned
    return us_db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)


def resolve_release_dir_for_tag(tag: str | None) -> Path | None:
    """P0-G & P0-D: ?r=<release_tag> 요청 시 승격 완료(release.json 존재 & .uncommitted 없음) 불변 릴리스만 반환."""
    raw = str(tag or "").strip()
    if not raw:
        return active_release_dir()
    if not _REL_TAG_RE.match(raw):
        return None
    # P0-G: Search immutable RELEASES_DIR FIRST so ?r= never binds to mutable LATEST_DIR during promotion swap!
    m = re.match(r"^run(\d+)_", raw)
    if m and RELEASES_DIR.is_dir():
        rid_prefix = f"run_{int(m.group(1))}_"
        for d in sorted(RELEASES_DIR.iterdir(), reverse=True):
            if (
                d.is_dir()
                and d.name.startswith(rid_prefix)
                and not (d / ".uncommitted").exists()
                and (d / "release.json").is_file()
            ):
                s = _load_json(d / "snapshot.json", None)
                if isinstance(s, dict) and str((s.get("meta") or {}).get("release_tag") or "") == raw:
                    return d
    cur_dir = active_release_dir()
    if not (cur_dir / ".uncommitted").exists() and (cur_dir / "release.json").is_file():
        cur_snap = _load_json(cur_dir / "snapshot.json", None)
        if isinstance(cur_snap, dict) and str((cur_snap.get("meta") or {}).get("release_tag") or "") == raw:
            return cur_dir
    return None


def _empty_snapshot() -> dict[str, Any]:
    return {
        "meta": {
            "market_desk": "us",
            "currency": "USD",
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
        "macro": {"updated_at": "", "indices": [], "breadth": {}, "fear_greed": {}},
        "sectors": [],
        "tabs": {
            "top30": [],
            "weekly_surge": [],
            "weekly_changes": [],
            "top100": [],
            "watch_candidates": [],
            "etf_rebound": [],
        },
    }


def has_release_artifacts() -> bool:
    for p in (DATA_DIR / "current_release.json", LATEST_DIR / "snapshot.json"):
        if p.exists():
            return True
    return False


def load_snapshot(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "snapshot.json", None)
    return obj if isinstance(obj, dict) else _empty_snapshot()


def load_stocks_index(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "stocks_index.json", None)
    return obj if isinstance(obj, dict) else {"as_of_date": "-", "count": 0, "items": []}


def load_featured_details(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "featured_details.json", None)
    return obj if isinstance(obj, dict) else {}


def load_detail_shard(bucket: str, rel_dir: Path | None = None) -> dict[str, Any]:
    if not re.match(r"^\d{2}\Z", bucket):
        return {}
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "details" / f"{bucket}.json", None)
    return obj if isinstance(obj, dict) else {}


def load_release_meta(rel_dir: Path | None = None) -> dict[str, Any]:
    rel = rel_dir if rel_dir is not None else active_release_dir()
    obj = _load_json(rel / "release.json", None)
    if not isinstance(obj, dict):
        obj = {}
    return {
        "run_id": obj.get("run_id"),
        "as_of_date": obj.get("as_of_date", ""),
        "promoted_at": obj.get("promoted_at", ""),
        "analyzed_count": obj.get("analyzed_count", 0),
        "shard_count": obj.get("shard_count", 64),
    }


def list_comic_archive() -> list[dict[str, Any]]:
    if not COMICS_DIR.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for d in sorted(COMICS_DIR.iterdir(), key=lambda p: p.name, reverse=True):
        if not d.is_dir() or not _ISO_DATE_RE.match(d.name):
            continue
        sheet_file = None
        for ext in ("sheet.jpg", "sheet.jpeg", "sheet.png", "sheet.webp"):
            cand = d / ext
            if cand.is_file():
                sheet_file = cand
                break
        if sheet_file is None:
            continue
        man = _load_json(d / "manifest.json", {})
        if not isinstance(man, dict):
            man = {}
        try:
            sv = hashlib.sha256(sheet_file.read_bytes()).hexdigest()[:10]
        except Exception:
            sv = ""
        out.append({
            "date": d.name,
            "title": str(man.get("title") or f"{d.name} 오늘의 미장 6컷"),
            "subtitle": str(man.get("subtitle") or ""),
            "topic": str(man.get("topic") or "미국증시"),
            "panel_count": int(man.get("panel_count") or 6),
            "sheet_image": f"/us/comics/{d.name}/{sheet_file.name}",
            "sheet_v": sv,
        })
    return out


def load_briefing(
    target_date: str | None = None,
    rel_dir: Path | None = None,
    strict_release: bool = False,
) -> dict[str, Any] | None:
    archive = list_comic_archive()
    rel = rel_dir if rel_dir is not None else active_release_dir()
    raw = None
    if target_date:
        if not _ISO_DATE_RE.match(target_date):
            return None
        # P0-G: ALWAYS prioritize the pinned/active release's immutable briefing.json when its date matches target_date
        # so HTML cards and /api/us/briefing/<date>.json NEVER mix generations even if shared comic archive changes!
        cands = (
            (rel / "briefing.json", COMICS_DIR / target_date / f"briefing_{target_date}.json")
            if strict_release
            else (
                rel / "briefing.json",
                COMICS_DIR / target_date / f"briefing_{target_date}.json",
                LATEST_DIR / "briefing.json",
            )
        )
        for cand in cands:
            obj = _load_json(cand, None)
            if isinstance(obj, dict) and str(obj.get("date") or "") == target_date:
                raw = obj
                break
        selected_comic = next((a for a in archive if a["date"] == target_date), None)
        if raw is None and selected_comic is None:
            return None
        if raw is None:
            raw = {"date": target_date, "generated_at": "", "market_line": "", "hot_topics": [], "news": [], "youtube": []}
    else:
        raw = _load_json(rel / "briefing.json", None)
        if not isinstance(raw, dict):
            raw = {"date": "-", "generated_at": "", "market_line": "", "hot_topics": [], "news": [], "youtube": []}
        bdate = str(raw.get("date") or "")
        selected_comic = next((a for a in archive if a["date"] == bdate), None) or (archive[0] if archive else None)

    out = dict(raw)
    out["comic"] = selected_comic
    out["archive"] = archive
    out["date_consistent"] = bool(selected_comic and selected_comic.get("date") == out.get("date"))
    return out


def palette_items(snap: dict[str, Any], idx_payload: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = [
        {"kind": "페이지", "title": "미장 모닝 브리핑", "sub": "S&P500 · 나스닥 · 공포·탐욕 · 6컷 미장 만화", "href": "/us/"},
        {"kind": "페이지", "title": "미장 반등 스크리너", "sub": "NASDAQ · NYSE · AMEX · US ETF 전종목 필터", "href": "/us/screener"},
        {"kind": "페이지", "title": "오늘의 미장 6컷 만화", "sub": "미국 증시 핫이슈 · CNBC/서학개미 유튜브", "href": "/us/comic"},
        {"kind": "페이지", "title": "미장 초보자 가이드", "sub": "SEC 재무 4/4 · 기술 5/5 · 프리/애프터마켓 안내", "href": "/us/guide"},
        {"kind": "전환", "title": "국장 반등 데스크로 전환", "sub": "KOSPI · KOSDAQ · 국내 ETF 데스크", "href": "/"},
    ]
    for sec in (snap.get("sectors") or [])[:16]:
        items.append({
            "kind": "업종",
            "title": f"미장 업종: {sec['sector']}",
            "sub": f"{sec['count']}종목 · 1주 {sec['avg_1w']:+.1f}% · 5/5 {sec['confirmed_count']}개",
            "href": f"/us/screener?sector={sec['sector']}",
        })
    return items


def recent_run_logs(limit: int = 12) -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return []
    try:
        with us_db.get_conn(DB_PATH) as conn:
            rows = conn.execute(
                "SELECT id, started_at, finished_at, status, symbols_count, analyzed_count, message FROM run_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
