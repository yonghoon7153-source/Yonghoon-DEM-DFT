"""content.py — 웹앱 뷰 모델 · 스냅샷 로더 · 서버 계산 SVG 스파크라인 · 초보자 용어집."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from krx_desk import comic_pipeline, db, news_youtube
from krx_desk.config import COMICS_DIR, DATA_DIR, DB_PATH, LATEST_DIR, SCHEDULE_HOUR, SCHEDULE_MINUTE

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
        "desc": "해당 기간 중 가장 비쌌던 고점 대비 현재 주가가 몇 % 내려와 있는지 보여줍니다. 상장 기간이 5년(1,250봉) 또는 1년(250봉) 미만인 종목은 상세 화면에 실제 관측 봉 수(상장 N봉)를 함께 표시합니다.",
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

KR_TERM_DICT_CATEGORIES = [
    {"id": "trade", "label": "기본·매매", "icon": "💹"},
    {"id": "tech", "label": "차트·지표", "icon": "📈"},
    {"id": "fin", "label": "재무·밸류", "icon": "🧾"},
    {"id": "flow", "label": "수급·시장", "icon": "🌊"},
    {"id": "corp", "label": "공시·이벤트", "icon": "📢"},
    {"id": "etf_tax", "label": "ETF·세금", "icon": "🛡️"},
]

KR_TERM_QUICK_KWS = ["매수", "시가", "PER", "PBR", "ROE", "RSI", "공매도", "유상증자", "배당락", "ISA"]

KR_TERM_DICTIONARY = [
    # 1. 기본·매매 (7)
    {
        "id": "buy_sell",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "매수 · 매도 · 체결",
        "alias": "주식 사기·팔기 · 주문 완료",
        "short": "주식을 사는 것이 매수, 파는 것이 매도이며, 사려는 가격과 팔려는 가격이 맞아 거래가 성사되면 체결이라 합니다.",
        "desc": "주문을 넣었다고 바로 내 주식이 되는 것이 아니라, 상대방과 가격·수량이 일치해 '체결'이 완료돼야 보유 잔고에 들어옵니다. 국내 주식은 매도 체결 후 2영업일(T+2) 뒤에 현금 출금이 가능합니다.",
        "tip": "급등할 때 시장가로 추격 매수하기보다 호가창을 보고 원하는 가격에 지정가로 분할 매수하는 습관이 안전합니다.",
        "keywords": "매수 매도 체결 매매 주문 잔고 T+2 결제",
    },
    {
        "id": "ohlc",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "시가 · 고가 · 저가 · 종가",
        "alias": "OHLC · 하루 주가의 4가지 기준",
        "short": "장이 시작할 때 첫 가격이 시가, 장중 최고·최저가 고가·저가, 장이 닫힐 때 마지막 가격이 종가입니다.",
        "desc": "차트의 일봉(캔들) 하나에는 이 4가지 가격이 모두 담깁니다. 종가가 시가보다 높으면 양봉(빨강), 낮으면 음봉(파랑)으로 표시됩니다. 기관·외국인과 기술적 지표 대부분은 '종가'를 최종 기준 가격으로 삼습니다.",
        "tip": "장중에 잠깐 급등했다가 종가에 밀려 긴 윗꼬리가 달리면 매도 압력이 강했다는 신호일 수 있습니다.",
        "keywords": "시가 종가 고가 저가 OHLC 캔들 윗꼬리 아래꼬리",
    },
    {
        "id": "orderbook",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "호가창 · 지정가 · 시장가",
        "alias": "매도호가 · 매수호가 · 주문 유형",
        "short": "호가창은 사려는 가격(아래)과 팔려는 가격(위)이 줄 서 있는 주문판이며, 지정가는 가격 지정, 시장가는 즉시 체결 주문입니다.",
        "desc": "지정가는 내가 정한 가격 이하(매수) 또는 이상(매도)에서만 체결돼 가격 통제가 가능합니다. 반면 시장가는 현재 호가창에 쌓인 물량을 가격 불문 즉시 긁어 체결하므로 거래량이 얇은 종목에서는 예상보다 비싸게 살 수 있습니다.",
        "tip": "거래대금이 작은 중소형주나 프리·애프터마켓은 호가 공백이 넓으므로 반드시 지정가 주문을 사용하세요.",
        "keywords": "호가 호가창 지정가 시장가 슬리피지 스프레드",
    },
    {
        "id": "volume_liq",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "거래량 · 거래대금 · 유동성",
        "alias": "거래 활발도 · 환금성",
        "short": "거래량은 주고받은 주식 수, 거래대금은 거래량×주가로 계산한 총 거래 금액입니다.",
        "desc": "주가가 1,000원인 종목 10만 주 거래(1억 원)와 10만 원인 종목 1만 주 거래(10억 원)는 시장 관심도가 전혀 다릅니다. 그래서 실전에서는 거래량보다 '거래대금(원)'으로 유동성을 판단합니다.",
        "tip": "하루 거래대금이 너무 적은 종목은 원할 때 제값에 팔기 어렵고 소수 물량에 급등락하므로 유동성 필터를 꼭 보세요.",
        "keywords": "거래량 거래대금 유동성 환금성 회전율",
    },
    {
        "id": "market_cap",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "시가총액 · 대형주 · 중소형주",
        "alias": "기업 몸집 · 주가 × 상장주식수",
        "short": "주가에 전체 발행 주식 수를 곱한 값으로, 그 기업을 통째로 살 때 필요한 시장 평가 금액입니다.",
        "desc": "주가가 5만 원이라고 5천 원짜리 주식보다 10배 큰 회사가 아닙니다. 발행 주식 수가 다를 수 있기 때문입니다. 진짜 기업 크기 비교는 반드시 '시가총액'으로 해야 합니다.",
        "tip": "대형주는 변동성이 상대적으로 안정적이고 기관·외국인 수급 비중이 높으며, 중소형주는 변동 폭이 큽니다.",
        "keywords": "시총 시가총액 대형주 중형주 소형주 주식수",
    },
    {
        "id": "price_limit_vi",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "상한가 · 하한가 · VI (변동성완화장치)",
        "alias": "±30% 가격제한폭 · 정적/동적 VI",
        "short": "국내 주식은 하루 최대 +30%(상한가) ~ -30%(하한가)까지만 움직이며, 급변 시 2분간 VI가 발동됩니다.",
        "desc": "전일 종가 대비 ±30%에 도달하면 더 이상 가격이 오르거나 내리지 않습니다. 또한 장중 주가가 직전 체결가 대비 2~3%(동적) 또는 시가 대비 10%(정적) 급변하면 2분간 단일가 매매(VI)로 전환해 과열을 식힙니다.",
        "tip": "상한가 직전 추격 매수는 다음 날 갭하락(시초가 급락) 위험이 크므로 재료의 지속성을 먼저 따져보세요.",
        "keywords": "상한가 하한가 따상 가격제한폭 VI 변동성완화장치 단일가",
    },
    {
        "id": "krx_hours",
        "cat": "trade",
        "cat_label": "기본·매매",
        "term": "정규장 · 프리마켓 · 애프터마켓 · 동시호가",
        "alias": "KRX 09:00~15:30 · 넥스트레이드(NXT)",
        "short": "KRX 정규장은 09:00~15:30이며, 대체거래소 넥스트레이드(NXT)에서 프리(08:00~08:50)·애프터(15:40~20:00) 거래가 열립니다.",
        "desc": "정규장 시작 전(08:30~09:00)과 마감 전(15:20~15:30)에는 주문을 모아 한 가격으로 체결하는 '동시호가'가 진행됩니다. 프리·애프터마켓은 해외 시황이나 장 마감 후 공시에 즉각 반응하지만 정규장보다 유동성이 얇습니다.",
        "tip": "프리마켓(08:00~08:50)의 급등락 가격은 정규장 개장 직후(09:00) 대량 수급이 들어오며 크게 바뀔 수 있습니다.",
        "keywords": "거래시간 정규장 프리장 애프터장 넥스트레이드 NXT 동시호가 시간외",
    },
    # 2. 차트·지표 (7)
    {
        "id": "candle",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "양봉 · 음봉 · 캔들차트",
        "alias": "봉차트 · 빨강 상승 · 파랑 하락",
        "short": "한국 증시는 시가보다 올라 끝나면 빨간색 양봉, 내려 끝나면 파란색 음봉으로 표시합니다.",
        "desc": "캔들의 두꺼운 몸통은 시가와 종가의 차이를, 위아래로 뻗은 가는 심지(꼬리)는 장중 찍었던 고가와 저가를 뜻합니다. 미국·해외 차트는 반대로 상승=초록, 하락=빨강을 쓰는 경우가 많으니 색상에 주의하세요.",
        "tip": "하락 추세 끝자락에서 거래량이 실린 긴 아래꼬리 양봉이 나오면 저가 매수세 유입 신호로 주목받습니다.",
        "keywords": "양봉 음봉 캔들 봉차트 도지 윗꼬리 아래꼬리",
    },
    {
        "id": "moving_avg",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "이동평균선 (5일 · 20일 · 60일 · 120일선)",
        "alias": "이평선 · MA · 생명선 · 수급선",
        "short": "최근 N거래일 동안의 종가 평균을 이어 그린 선으로, 주가의 평균 매입 단가와 추세를 보여줍니다.",
        "desc": "5일선은 단기 심리선, 20일선은 한 달 평균(생명선·세력선), 60일선은 분기 수급선, 120일선은 반기 경기선으로 불립니다. 주가가 20일선 위에 안착해 있으면 단기 매수세가 우위에 있다는 뜻입니다.",
        "tip": "본 데스크의 기술 조건 ①번은 '종가가 20일 이평선 위'에 있는지를 확인해 추세 복귀 여부를 가립니다.",
        "keywords": "이평선 이동평균 MA 5일선 20일선 60일선 120일선",
    },
    {
        "id": "cross_align",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "골든크로스 · 데드크로스 · 정배열",
        "alias": "이평선 교차 · 상승/하락 추세",
        "short": "단기 이평선이 장기 이평선을 아래에서 위로 뚫으면 골든크로스, 위에서 아래로 내려오면 데드크로스입니다.",
        "desc": "주가 > 5일선 > 20일선 > 60일선 > 120일선 순으로 나란히 놓인 상태를 '정배열'(건강한 상승 추세), 반대로 장기선이 위에 쌓여 있으면 '역배열'(하락 추세)이라 부릅니다.",
        "tip": "골든크로스는 후행 지표이므로 거래량 증가와 실적 개선이 동반되는지 함께 확인해야 속임수(페이크)를 피합니다.",
        "keywords": "골든크로스 데드크로스 정배열 역배열 추세전환",
    },
    {
        "id": "rsi",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "RSI (상대강도지수)",
        "alias": "과매수 70+ · 과매도 30−",
        "short": "최근 14일간 상승 폭과 하락 폭의 비중을 0~100 점수로 환산해 주가가 과열인지 침체인지 알려주는 지표입니다.",
        "desc": "보통 70 이상이면 단기 과열(과매수), 30 이하이면 과도한 투매(과매도) 구간으로 해석합니다. 본 데스크에서는 너무 식지도, 과열되지도 않은 RSI 38~74 구간을 건강한 반등 범위로 체크합니다.",
        "tip": "강한 하락장에서는 RSI 30 이하에서도 계속 떨어질 수 있으므로 '30 아래'만으로 성급히 물타기하면 위험합니다.",
        "keywords": "RSI 상대강도지수 과매수 과매도 모멘텀 오실레이터",
    },
    {
        "id": "macd",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "MACD · 시그널 · 히스토그램",
        "alias": "추세 가속도 지표",
        "short": "단기(12일)와 장기(26일) 지수이동평균의 차이를 이용해 상승·하락 힘의 방향과 가속도를 측정합니다.",
        "desc": "MACD 선이 시그널(9일) 선을 상향 돌파하거나, 막대그래프(히스토그램)가 마이너스에서 플러스로 커질 때 모멘텀이 살아난다고 봅니다. 방향 전환을 이평선보다 조금 더 빨리 포착하는 장점이 있습니다.",
        "tip": "박스권(횡보장)에서는 MACD 신호가 잦게 바뀌므로 지지선·거래량과 함께 보는 것이 정확합니다.",
        "keywords": "MACD 시그널 히스토그램 모멘텀 다이버전스",
    },
    {
        "id": "bollinger_sr",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "볼린저밴드 · 지지선 · 저항선",
        "alias": "변동성 채널 · 매물대",
        "short": "볼린저밴드는 20일선 위아래로 주가 변동 범위를 그린 통로이고, 지지선·저항선은 매수·매도가 몰리는 가격 벽입니다.",
        "desc": "밴드 폭이 좁아졌다가(스퀴즈) 상단으로 거래량과 함께 터져 나오면 큰 방향성이 나오는 경우가 많습니다. 과거 여러 번 반등한 자리는 '지지선', 번번이 막혔던 고점은 '저항선(매물대)' 역할을 합니다.",
        "tip": "저항선을 강한 거래량으로 뚫고 안착하면 기존 저항선이 새로운 지지선으로 바뀌는 경우가 많습니다.",
        "keywords": "볼린저밴드 지지선 저항선 매물대 스퀴즈 돌파",
    },
    {
        "id": "mdd_hl",
        "cat": "tech",
        "cat_label": "차트·지표",
        "term": "고점 대비 낙폭 (MDD) · 저점 높이기",
        "alias": "Drawdown · Higher Low · 쌍바닥",
        "short": "고점 대비 얼마나 빠져 있는지(낙폭)와 최근 바닥이 직전 바닥보다 높아졌는지(저점 높이기) 확인하는 개념입니다.",
        "desc": "고점에서 -50% 빠진 종목이 본전을 찾으려면 +100% 올라야 합니다. 떨어지는 칼날을 잡지 않으려면 첫 반등 후 눌림목에서 직전 저점을 깨지 않고 돌려 세우는 '저점 높이기(Higher Low)'를 확인하는 것이 안전합니다.",
        "tip": "본 데스크 상세 화면의 5Y·1Y·6M·3M·1M 낙폭과 기술 5/5 조건을 함께 보면 '싸면서 돌아서는 구간'을 가려내기 쉽습니다.",
        "keywords": "낙폭 MDD 고점대비 저점높이기 쌍바닥 눌림목 반등",
    },
    # 3. 재무·밸류 (7)
    {
        "id": "rev_op_ni",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "매출액 · 영업이익 · 당기순이익",
        "alias": "손익계산서 핵심 3줄",
        "short": "매출액은 총 판매액, 영업이익은 본업에서 남긴 돈, 당기순이익은 이자·세금까지 뗀 최종 순수익입니다.",
        "desc": "부동산 매각 같은 일회성 이익으로 순이익만 튈 수 있기 때문에, 기업 본업의 진짜 실력은 '영업이익'으로 봅니다. 매출이 늘어도 영업이익이 줄면 원가 상승이나 출혈 경쟁 신호입니다.",
        "tip": "본 데스크 재무 점검에서 '매출↑·영업이익↓' 경고 배지가 뜨면 수익성 악화 원인을 꼭 확인하세요.",
        "keywords": "매출 영업이익 당기순이익 흑자 적자 손익계산서 재무제표",
    },
    {
        "id": "opm_surprise",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "영업이익률 · 어닝 서프라이즈 / 쇼크",
        "alias": "마진율 · 실적 깜짝 호조/부진",
        "short": "영업이익률은 매출 중 본업 이익이 남는 비율이며, 증권사 예상치를 크게 웃돌면 어닝 서프라이즈라 부릅니다.",
        "desc": "'영업이익 ÷ 매출액 × 100'으로 계산합니다. 같은 업종 경쟁사보다 영업이익률이 높다면 기술력이나 브랜드 가격결정력이 강하다는 증거입니다. 주가는 실적 숫자 자체보다 '시장 기대치 대비 차이'에 더 민감하게 반응합니다.",
        "tip": "실적이 좋아도 이미 주가에 선반영됐다면 발표 직후 차익 매물이 쏟아지는 '셀 온 뉴스'가 나올 수 있습니다.",
        "keywords": "영업이익률 OPM 마진 어닝서프라이즈 어닝쇼크 실적발표",
    },
    {
        "id": "per",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "PER (주가수익비율)",
        "alias": "Price / Earnings · 이익 대비 몇 배",
        "short": "현재 주가가 1년간 벌어들이는 주당순이익(EPS)의 몇 배인지 나타내는 대표 밸류에이션 지표입니다.",
        "desc": "'시가총액 ÷ 순이익'(또는 '주가 ÷ EPS')으로 계산합니다. PER 10배라면 지금 이익 수준으로 10년 벌면 시가총액만큼 회수된다는 뜻입니다. 업종마다 적정 PER이 다르므로(반도체·바이오 vs 은행·유틸리티) 동종 업계와 비교해야 합니다.",
        "tip": "일회성 이익 때문에 PER이 일시적으로 낮아 보이는 '저PER 함정'을 피하려면 영업이익 추이를 함께 보세요.",
        "keywords": "PER 주가수익비율 저PER 고PER 밸류에이션 멀티플",
    },
    {
        "id": "pbr",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "PBR (주가순자산비율) · BPS",
        "alias": "청산가치 대비 주가 · 저PBR 밸류업",
        "short": "기업이 가진 순자산(자본총계) 대비 주가가 몇 배로 거래되는지 보여줍니다.",
        "desc": "PBR 1배 미만이면 이론상 회사를 청산해 자산을 나눠 가지는 가치보다 주가가 싸다는 뜻입니다. 다만 돈을 못 벌거나(저ROE) 주주환원에 인색한 기업은 만년 저PBR에 머물 수 있어 ROE와 자사주·배당 정책을 같이 봐야 합니다.",
        "tip": "PBR이 낮으면서 ROE가 개선되고 자사주 소각·배당을 늘리는 기업이 밸류업 재평가 후보가 됩니다.",
        "keywords": "PBR 주가순자산비율 BPS 순자산 저PBR 밸류업 가치주",
    },
    {
        "id": "roe_roa",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "ROE (자기자본이익률) · ROA",
        "alias": "자본 효율성 · 워런 버핏 핵심 지표",
        "short": "주주 돈(자기자본)을 굴려 1년에 몇 %의 순이익을 만들어냈는지 보여주는 수익성 지표입니다.",
        "desc": "'당기순이익 ÷ 자기자본 × 100'으로 계산합니다. ROE 15%라면 자본 100억으로 1년에 15억을 번다는 뜻입니다. ROA는 빚(부채)까지 합친 총자산 대비 수익률이므로, 부채를 과도하게 써서 ROE만 높인 기업을 걸러낼 때 함께 봅니다.",
        "tip": "본 데스크 재무 점수에서는 ROE 5% 이상을 자본 효율 최소 기준으로 점검합니다(장기 우량주는 보통 10~15%+).",
        "keywords": "ROE ROA 자기자본이익률 총자산이익률 수익성",
    },
    {
        "id": "debt_ratio",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "부채비율 · 유보율 · 자본잠식",
        "alias": "재무 건전성 · 파산 위험 체크",
        "short": "부채비율은 자기자본 대비 빚의 비율이며, 적자가 쌓여 자본금이 깎여 나가면 자본잠식이라 합니다.",
        "desc": "'부채총계 ÷ 자기자본 × 100'으로 계산합니다. 제조·일반 기업은 100~200% 이하가 안정적이며(은행·금융업은 업종 특성상 예외), 자본잠식률 50% 이상이 되면 관리종목 지정·상장폐지 위험이 크게 높아집니다.",
        "tip": "고금리 시기에는 부채비율이 높고 이자보상배율이 1 미만인 한계기업은 주가가 싸 보여도 피하는 것이 상책입니다.",
        "keywords": "부채비율 유보율 자본잠식 재무건전성 이자보상배율",
    },
    {
        "id": "eps_consensus",
        "cat": "fin",
        "cat_label": "재무·밸류",
        "term": "EPS (주당순이익) · 컨센서스 · 목표주가",
        "alias": "증권사 실적 추정치 평균",
        "short": "EPS는 주식 1주가 1년간 번 순이익이며, 컨센서스는 여러 증권사 애널리스트 추정치의 평균값입니다.",
        "desc": "기업이 주당순이익(EPS)을 꾸준히 늘려야 주가도 장기 우상향합니다. 컨센서스(예상 매출·영업이익·목표주가)는 시장의 눈높이를 파악하는 기준선 역할을 합니다.",
        "tip": "증권사 목표주가는 낙관 편향이 있는 경우가 많으므로 절대 가격보다 '최근 1~3개월간 목표주가가 상향 중인지 하향 중인지' 추세를 보세요.",
        "keywords": "EPS 주당순이익 컨센서스 목표주가 리포트 애널리스트",
    },
    # 4. 수급·시장 (5)
    {
        "id": "kospi_kosdaq",
        "cat": "flow",
        "cat_label": "수급·시장",
        "term": "코스피 (KOSPI) · 코스닥 (KOSDAQ) · 코넥스",
        "alias": "국내 증시 시장 구분",
        "short": "코스피는 삼성전자·현대차 등 대형 우량주 중심 본시장, 코스닥은 IT·바이오·소부장 성장주 중심 시장입니다.",
        "desc": "코스피는 상장 요건이 까다롭고 배당·실적 기반 대기업이 많아 변동성이 상대적으로 완만합니다. 코스닥은 혁신 중소·벤처기업이 많아 성장 기대감에 탄력이 크지만 실적 변동성과 개인 비중도 높습니다. 코넥스는 초기 중소기업 전용 시장입니다.",
        "tip": "초보자라면 먼저 코스피 대형주·지수 ETF로 시장 흐름을 익힌 뒤 코스닥 개별주로 넓혀가는 편이 안전합니다.",
        "keywords": "코스피 코스닥 코넥스 KOSPI KOSDAQ KRX 유가증권시장",
    },
    {
        "id": "investor_flow",
        "cat": "flow",
        "cat_label": "수급·시장",
        "term": "외국인 · 기관 · 개인 수급 (순매수/순매도)",
        "alias": "쌍끌이 매수 · 주체별 매매동향",
        "short": "투자 주체별로 산 금액에서 판 금액을 뺀 값으로, 플러스면 순매수, 마이너스면 순매도입니다.",
        "desc": "국내 증시는 자금력이 큰 외국인과 기관(연기금·투신·사모·금융투자 등)의 연속 순매수가 들어올 때 추세가 강하게 형성됩니다. 외국인과 기관이 동시에 사는 것을 '쌍끌이 매수'라고 부릅니다.",
        "tip": "장중 수급은 잠정치라 오후 들어 방향이 바뀔 수 있으므로 15:30 마감 확정 수급과 5~20일 누적 흐름을 함께 보세요.",
        "keywords": "수급 외국인 기관 개인 연기금 금융투자 쌍끌이 순매수 순매도",
    },
    {
        "id": "short_selling",
        "cat": "flow",
        "cat_label": "수급·시장",
        "term": "공매도 · 대차잔고 · 숏커버링",
        "alias": "하락 베팅 · 되사기 급반등",
        "short": "공매도는 주식을 빌려 먼저 판 뒤 가격이 떨어지면 싸게 사서 갚는 기법이며, 급하게 다시 사들이면 숏커버링이라 합니다.",
        "desc": "대차잔고(빌려간 주식 수)가 늘어날수록 하락에 베팅하는 수요가 많다는 뜻이지만, 반대로 호재가 터져 주가가 급등하면 공매도 세력이 손실을 막기 위해 주식을 대거 되사면서 주가가 더 튀는 '숏커버링(숏 스퀴즈)'이 발생합니다.",
        "tip": "공매도 잔고 비중이 높은 종목은 악재엔 더 민감하고, 깜짝 호재엔 급반등하는 양날의 변동성을 보입니다.",
        "keywords": "공매도 대차잔고 숏커버링 숏스퀴즈 공매도잔고",
    },
    {
        "id": "program_quad",
        "cat": "flow",
        "cat_label": "수급·시장",
        "term": "프로그램 매매 · 선물·옵션 만기일",
        "alias": "네 마녀의 날 · 베이시스 · 차익거래",
        "short": "컴퓨터 알고리즘이 코스피200 등 여러 종목을 바스켓으로 대량 주문하는 것이 프로그램 매매입니다.",
        "desc": "선물과 현물 가격 차이(베이시스)를 노려 기계적으로 매수·매도가 쏟아집니다. 특히 3·6·9·12월 둘째 주 목요일은 주가지수 선물·옵션과 개별주식 선물·옵션 만기가 겹치는 '네 마녀의 날'로 장 마감 동시호가 변동성이 커집니다.",
        "tip": "만기일 동시호가에 대형주가 이유 없이 급등락했다면 기업 악재가 아니라 기계적 청산 물량인 경우가 많습니다.",
        "keywords": "프로그램매매 선물 옵션 만기일 네마녀의날 동시호가 차익거래",
    },
    {
        "id": "margin_forced",
        "cat": "flow",
        "cat_label": "수급·시장",
        "term": "신용융자 · 미수거래 · 반대매매",
        "alias": "빚투 · 담보비율 부족 강제 청산",
        "short": "증권사에서 돈을 빌려 주식을 사는 것이 신용융자·미수거래이며, 주가가 급락해 담보가 부족해지면 강제로 파는 것이 반대매매입니다.",
        "desc": "신용융자는 일정 담보비율(보통 140%)을 유지해야 하며, 미달 시 추가 현금을 넣지 않으면 다음 날 아침 동시호가에 증권사가 하한가 기준으로 강제 매도(반대매매)합니다. 신용잔고 비율이 지나치게 높은 종목은 하락장에서 투매가 연쇄적으로 터집니다.",
        "tip": "신용잔고 비율이 8~10% 이상으로 과열된 종목은 작은 악재에도 반대매매 폭탄이 나올 수 있으니 각별히 조심하세요.",
        "keywords": "신용융자 신용잔고 미수 반대매매 빚투 담보비율",
    },
    # 5. 공시·이벤트 (5)
    {
        "id": "dividend",
        "cat": "corp",
        "cat_label": "공시·이벤트",
        "term": "배당금 · 배당수익률 · 배당락일",
        "alias": "현금 배당 · 배당 기준일",
        "short": "기업이 번 이익을 주주에게 나눠주는 돈이 배당금이며, 배당 받을 권리가 사라지는 날을 배당락일이라 합니다.",
        "desc": "배당을 받으려면 배당기준일보다 최소 2영업일 전까지 주식을 매수(보유)해야 합니다. 배당락일에는 보통 배당수익률만큼 주가가 이론상 내려서 시작합니다. 최근에는 배당액을 먼저 확정하고 기준일을 정하는 '선배당 후투자' 기업도 늘었습니다.",
        "tip": "배당수익률이 높더라도 본업 이익이 줄어드는 회사라면 배당락 이후 주가가 회복되지 않을 수 있으니 실적과 배당성향을 함께 보세요.",
        "keywords": "배당 배당금 배당수익률 배당락 배당기준일 분기배당",
    },
    {
        "id": "buyback_cancel",
        "cat": "corp",
        "cat_label": "공시·이벤트",
        "term": "자사주 매입 · 자사주 소각",
        "alias": "주주환원 · 총주주수익률(TSR)",
        "short": "회사가 자기 주식을 사들이는 것이 자사주 매입, 아예 없애 발행 주식 수를 줄이는 것이 자사주 소각입니다.",
        "desc": "자사주를 사서 창고에 쌓아두기만 하면 언제든 다시 시장에 팔 수 있지만, '소각'까지 완료하면 전체 주식 수가 영구적으로 줄어들어 남은 주주 1주당 이익(EPS)과 지분 가치가 확실하게 올라갑니다.",
        "tip": "단순 '자사주 취득' 공시보다 '취득 후 소각' 일정이 명시된 공시가 시장에서 훨씬 강한 호재로 평가받습니다.",
        "keywords": "자사주 매입 소각 주주환원 밸류업 지분가치",
    },
    {
        "id": "rights_cb",
        "cat": "corp",
        "cat_label": "공시·이벤트",
        "term": "유상증자 · 무상증자 · 전환사채 (CB)",
        "alias": "주식 희석 · 자금 조달",
        "short": "유상증자는 새 주식을 찍어 돈을 받는 것, 무상증자는 공짜로 주식을 나눠주는 것, CB는 나중에 주식으로 바꿀 수 있는 채권입니다.",
        "desc": "유상증자와 CB 발행은 전체 주식 수가 늘어나 기존 주주 지분이 희석(오버행)되므로 단기 악재로 작용하는 경우가 많습니다(특히 운영자금·빚 상환 목적). 무상증자는 기업 가치 변화 없이 주식 수만 늘어나는 회계 이동입니다.",
        "tip": "유상증자 공시가 뜨면 '시설·신사업 투자'인지 '채무상환·운영자금'인지 자금 사용 목적과 할인율을 DART에서 바로 확인하세요.",
        "keywords": "유상증자 유증 무상증자 무증 전환사채 CB 신주인수권부사채 BW 오버행 희석",
    },
    {
        "id": "split_rights",
        "cat": "corp",
        "cat_label": "공시·이벤트",
        "term": "액면분할 · 액면병합 · 권리락",
        "alias": "주식 쪼개기/합치기 · 수정주가",
        "short": "1주를 여러 주로 쪼개 주가를 낮추는 것이 액면분할, 반대로 합치는 것이 액면병합, 신주 권리가 빠지는 날이 권리락입니다.",
        "desc": "예를 들어 10만 원짜리 주식 1주를 5:1 액면분할하면 2만 원짜리 5주가 됩니다. 시가총액은 그대로지만 접근성이 좋아져 거래가 활발해질 수 있습니다. 반대로 권리락일에는 주가가 크게 싸 보이는 '착시 효과'가 생기니 주의하세요.",
        "tip": "과거 차트를 볼 때는 분할·증자 이력이 자동 보정된 '수정주가' 기준인지 확인해야 고점 대비 낙폭을 오해하지 않습니다.",
        "keywords": "액면분할 액면병합 권리락 수정주가 착시",
    },
    {
        "id": "dart_delist",
        "cat": "corp",
        "cat_label": "공시·이벤트",
        "term": "DART 전자공시 · 관리종목 · 상장폐지",
        "alias": "금융감독원 공식 공시 · 퇴출 경고",
        "short": "DART는 상장사의 모든 공식 발표가 올라오는 원문 창구이며, 재무·감사 문제가 생기면 관리종목 지정 후 상장폐지될 수 있습니다.",
        "desc": "뉴스 기사나 커뮤니티 소문보다 가장 정확하고 빠른 정보는 금융감독원 DART(dart.fss.or.kr) 공시 원문입니다. 감사의견 비적정(한정·거절), 횡령·배임, 장기간 영업손실·자본잠식이 발생하면 거래정지·관리종목·상장폐지 절차에 들어갑니다.",
        "tip": "매수 전 종목명 옆에 '관리'·'환기'·'투자주의' 딱지가 붙어 있는지와 최근 3개월 DART 공시 목록을 1분만 훑어보세요.",
        "keywords": "DART 다트 공시 관리종목 투자주의환기종목 감사의견 거래정지 상장폐지",
    },
    # 6. ETF·세금 (5)
    {
        "id": "etf_nav",
        "cat": "etf_tax",
        "cat_label": "ETF·세금",
        "term": "ETF · 순자산가치 (NAV) · 괴리율",
        "alias": "상장지수펀드 · 분산투자 · 적정가",
        "short": "코스피200·반도체·미국 S&P500 같은 묶음에 주식처럼 1주 단위로 간편하게 분산 투자하는 상품입니다.",
        "desc": "NAV(순자산가치)는 ETF가 실제로 담고 있는 주식들의 진짜 가치입니다. 시장 거래가격이 NAV보다 얼마나 비싸거나 싼지를 나타내는 지표가 '괴리율'입니다. 괴리율이 과도하게 플러스(+)인 상태에서 사면 제값보다 비싸게 사는 셈입니다.",
        "tip": "장 시작 직후(09:00~09:05)는 유동성공급자(LP) 호가가 안정되기 전이라 괴리율이 튈 수 있으니 09:05 이후 주문이 유리합니다.",
        "keywords": "ETF NAV iNAV 괴리율 추적오차 LP 분산투자 지수추종",
    },
    {
        "id": "lev_inv_etf",
        "cat": "etf_tax",
        "cat_label": "ETF·세금",
        "term": "레버리지 (2배) · 인버스 (곱버스) ETF",
        "alias": "파생 ETF · 음의 복리(변동성 끌림)",
        "short": "지수의 하루 등락폭을 2배로 따라가는 것이 레버리지, 반대로 움직이는 것이 인버스(-1배)·곱버스(-2배)입니다.",
        "desc": "일간 수익률 기준 배수이기 때문에 지수가 오르내리며 횡보하기만 해도 원금이 서서히 녹는 '음의 복리(변동성 끌림)' 효과가 발생합니다. 국내 레버리지·인버스 ETF는 금융투자교육원 사전교육 이수 및 기본예탁금 요건이 필요합니다.",
        "tip": "레버리지·곱버스 ETF는 장기 적립식 보유에 부적합하며 단기 방향성 대응이나 헤지 용도로만 제한적으로 접근하세요.",
        "keywords": "레버리지 인버스 곱버스 음의복리 변동성끌림 2배",
    },
    {
        "id": "kr_stock_tax",
        "cat": "etf_tax",
        "cat_label": "ETF·세금",
        "term": "증권거래세 · 배당소득세 · 대주주 양도세",
        "alias": "국장 기본 세금 구조",
        "short": "국내 상장주식은 매도 시 소액의 증권거래세가 붙고, 일반 소액주주의 매매차익은 비과세이며 배당금에는 15.4%가 원천징수됩니다.",
        "desc": "국내 개별주 매매차익은 대주주 요건에 해당하지 않는 일반 소액주주에게 양도세가 부과되지 않습니다. 다만 배당금(이자 포함 연 2,000만 원 초과 시 금융소득종합과세)과 국내 상장 해외지수 ETF 매매차익에는 15.4% 배당소득세가 적용됩니다.",
        "tip": "국내 상장 해외 ETF나 고배당주는 일반 계좌보다 ISA·연금저축 계좌에서 굴리면 세금 부담을 크게 줄일 수 있습니다.",
        "keywords": "세금 증권거래세 배당소득세 15.4% 양도세 대주주 금융소득종합과세",
    },
    {
        "id": "isa_pension",
        "cat": "etf_tax",
        "cat_label": "ETF·세금",
        "term": "ISA · 연금저축 · IRP (절세 계좌 3총사)",
        "alias": "중개형 ISA · 세액공제 · 과세이연",
        "short": "투자 수익의 세금을 깎아주거나(비과세·분리과세) 연말정산 환급(세액공제)을 받을 수 있는 필수 절세 계좌입니다.",
        "desc": "중개형 ISA는 국내 주식·국내 상장 ETF의 손익을 통산해 순수익 200만 원(서민형 400만 원)까지 비과세, 초과분은 9.9% 저율 분리과세합니다(3년 유지). 연금저축·IRP는 합산 연 900만 원 한도로 세액공제를 받으며 과세이연 효과가 큽니다.",
        "tip": "주식 투자를 처음 시작한다면 일반 위탁계좌보다 먼저 중개형 ISA를 열어 비과세·손익통산 혜택을 챙기는 것이 정석입니다.",
        "keywords": "ISA 중개형ISA 연금저축 IRP 절세 비과세 세액공제 과세이연",
    },
    {
        "id": "risk_mgmt",
        "cat": "etf_tax",
        "cat_label": "ETF·세금",
        "term": "분할매수 · 물타기 · 불타기 · 손절",
        "alias": "초보자 리스크 관리 기본기",
        "short": "한 번에 몰빵하지 않고 나눠 사는 것이 분할매수, 미리 정한 기준을 깨면 손실을 끊고 나오는 것이 손절입니다.",
        "desc": "물타기는 주가가 내릴 때 추가 매수해 평균 단가를 낮추는 방식(기업 펀더멘털 훼손 시 손실 확대 위험), 불타기는 상승 추세가 확인될 때 비중을 늘리는 방식입니다. 핵심은 진입 전에 '어디까지 빠지면 손절할지' 기준을 먼저 정하는 것입니다.",
        "tip": "한 종목에 전체 자산의 10~20% 이상 과도하게 싣지 말고, 급등(🔥) 배지 종목은 추격 매수를 자제하세요.",
        "keywords": "분할매수 분할매도 물타기 불타기 손절 익절 평단가 비중조절",
    },
]


def _safe_exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        return False


def _safe_is_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


def _get_req_cache() -> dict[Any, Any] | None:
    """Per-request verification cache stored on flask.g (zero overhead, no hard Flask dependency outside requests)."""
    try:
        from flask import g, has_request_context
        if has_request_context():
            cache = getattr(g, "_krx_release_cache", None)
            if cache is None:
                cache = {}
                g._krx_release_cache = cache
            return cache
    except Exception:
        pass
    return None


def _load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _file_hashes(path: Path) -> tuple[str, str]:
    h_sha = hashlib.sha256()
    h_md5 = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h_sha.update(chunk)
            h_md5.update(chunk)
    return h_sha.hexdigest(), h_md5.hexdigest()


def active_release_dir() -> Path:
    """P0-3: 교체 대상 폴더 바깥(DATA_DIR/current_release.json)의 단일 포인터를 최우선 읽어
    latest 교체 중에도 동시 GET이 빈 응답 없이 직전 불변 세대를 그대로 반환하도록 보장합니다."""
    return db.resolve_active_release_dir(DATA_DIR, LATEST_DIR)


def load_release_meta() -> dict[str, Any]:
    rel_dir = active_release_dir()
    rel = _load_json(rel_dir / "release.json", None)
    if not isinstance(rel, dict):
        rel = _load_json(LATEST_DIR / "release.json", {})
    if not isinstance(rel, dict):
        rel = {}
    return {
        "run_id": rel.get("run_id"),
        "as_of_date": rel.get("as_of_date", ""),
        "promoted_at": rel.get("promoted_at", ""),
        "analyzed_count": rel.get("analyzed_count", 0),
        "shard_count": rel.get("shard_count", 64),
    }


_REL_TAG_RE = re.compile(r"^run([1-9]\d*)(?:_([0-9A-Za-z]+))?\Z")
_REL_DIR_RE = re.compile(r"^run_([1-9]\d*)(?:_|\Z)")


def _strict_pos_int(v: Any) -> int | None:
    """Strict positive integer check rejecting bool, float, inf/nan (e.g. JSON 1e999), and strings."""
    if type(v) is int and v > 0:
        return v
    return None


def _empty_snapshot() -> dict[str, Any]:
    return {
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
            "weekly_surge": [],
            "weekly_changes": [],
            "top100": [],
            "watch_candidates": [],
            "etf_rebound": [],
        },
    }


def _effective_latest_dir() -> Path:
    """Resolve active latest dir cleanly even when tests monkeypatch DATA_DIR without overriding LATEST_DIR."""
    try:
        if LATEST_DIR.resolve().parent == DATA_DIR.resolve():
            return LATEST_DIR
    except Exception:
        pass
    return DATA_DIR / "latest"


def has_release_artifacts() -> bool:
    """True whenever any release pointer, active/in-progress promotion marker, backup/staging swap dir,
    immutable release dir, or latest artifact exists on disk (or filesystem access raises OSError -> fail-closed 503)."""
    eff_lat = _effective_latest_dir()
    for p in (
        DATA_DIR / "current_release.json",
        DATA_DIR / ".release_promoting",
        eff_lat / "snapshot.json",
        eff_lat / "release.json",
        eff_lat / "current.json",
    ):
        try:
            if p.exists():
                return True
        except OSError:
            return True
    # Codex 6.3 R14/R22 P0-1 & P1-05: Detect active/interrupted rename swap dirs, existing immutable releases,
    # OR any stat()/iterdir() OSError so routes ALWAYS fail closed with HTTP 503 instead of empty-200 or 500!
    lat_parent = eff_lat.parent
    try:
        if lat_parent.is_dir():
            swap_prefixes = (
                f".{eff_lat.name}_backup_",
                f".{eff_lat.name}_staging_",
                f".{eff_lat.name}_rollback_",
            )
            for entry in lat_parent.iterdir():
                if entry.name.startswith(swap_prefixes) or entry.name == ".release_promoting":
                    return True
    except OSError:
        return True
    releases_root = DATA_DIR / "releases"
    try:
        if releases_root.is_dir():
            for entry in releases_root.iterdir():
                if entry.is_dir() and _REL_DIR_RE.match(entry.name):
                    return True
    except OSError:
        return True
    return False


_REQUIRED_CORE_FILES = ("snapshot.json", "stocks_index.json", "featured_details.json", "briefing.json")
_ISO_DATE_RE_CONTENT = re.compile(r"^\d{4}-\d{2}-\d{2}\Z")


def _read_external_pointer_full() -> dict[str, Any] | None:
    """Codex 6.3 R20 P0-1: Single unified 4-field strict external pointer reader (exact parity with db.py)."""
    ext_ptr_path = DATA_DIR / "current_release.json"
    if not _safe_exists(ext_ptr_path):
        return None
    ptr = _load_json(ext_ptr_path, None)
    if not isinstance(ptr, dict):
        return None
    rid = _strict_pos_int(ptr.get("run_id"))
    if rid is None:
        return None
    raw_rel = ptr.get("release_dir")
    raw_as_of = ptr.get("as_of_date")
    if (
        not isinstance(raw_rel, str)
        or not raw_rel
        or raw_rel != raw_rel.strip()
        or not re.match(r"^[A-Za-z0-9_.-]+\Z", raw_rel)
        or not isinstance(raw_as_of, str)
        or not raw_as_of
        or raw_as_of != raw_as_of.strip()
        or not _ISO_DATE_RE_CONTENT.match(raw_as_of)
    ):
        return None
    m_dir = _REL_DIR_RE.match(raw_rel)
    if m_dir and int(m_dir.group(1)) != rid:
        return None
    acnt = _strict_pos_int(ptr.get("analyzed_count"))
    if acnt is None:
        return None
    return {
        "run_id": rid,
        "release_dir": raw_rel,
        "as_of_date": raw_as_of,
        "analyzed_count": acnt,
    }


def _read_external_commit_pointer() -> tuple[int, str] | None:
    """Read & strictly validate DATA_DIR/current_release.json as the single atomic commit record."""
    full = _read_external_pointer_full()
    if full is None:
        return None
    return full["run_id"], full["release_dir"]


def _is_committed_by_external_pointer(rel_dir: Path) -> bool:
    """Codex 6.3 R16 P0-2: True ONLY when current_release.json ALREADY commits this exact release dir
    (prevents a post-commit crash or Windows AV file lock on .uncommitted from bricking a committed release,
    while keeping ALL pre-commit/uncommitted stages and locked rollbacks 100% blocked)."""
    ext = _read_external_commit_pointer()
    if ext is None:
        return False
    ptr_rid, ptr_rel_name = ext
    try:
        releases_root = (DATA_DIR / "releases").resolve()
        target_rel = (releases_root / ptr_rel_name).resolve()
        cand_resolved = rel_dir.resolve()
        if cand_resolved != target_rel and cand_resolved != _effective_latest_dir().resolve():
            return False
    except Exception:
        return False
    rel_obj = _load_json(rel_dir / "release.json", None)
    if not isinstance(rel_obj, dict):
        return False
    if _strict_pos_int(rel_obj.get("run_id")) != ptr_rid:
        return False
    if str(rel_obj.get("release_dir") or "").strip() != ptr_rel_name:
        return False
    return True


def verify_release_manifest_with_obj(
    rel_dir: Path, *, check_hashes: bool = False
) -> tuple[bool, int | None, str, dict[str, Any] | None]:
    """Codex 6.3 R11–R22 P0-1, P0-2 & P1-05: Validate committed release manifest safely (all OSError/PermissionError
    caught cleanly -> False/503) and return the parsed release.json dict so callers avoid redundant reads."""
    try:
        has_uncomm = (rel_dir / ".uncommitted").exists()
    except OSError:
        return False, None, "릴리스 접근 오류(.uncommitted)", None
    if has_uncomm and not _is_committed_by_external_pointer(rel_dir):
        return False, None, "미승격(.uncommitted) 릴리스", None
    cur_path = rel_dir / "current.json"
    rel_path = rel_dir / "release.json"
    cur_obj: dict[str, Any] | None = None
    rel_obj: dict[str, Any] | None = None
    cur_rid: int | None = None
    rel_rid: int | None = None
    cur_dir_name = ""
    rel_dir_name = ""

    try:
        cur_exists = cur_path.exists()
        rel_exists = rel_path.exists()
    except OSError:
        return False, None, "매니페스트 상태 조회 오류", None

    if cur_exists:
        loaded_cur = _load_json(cur_path, None)
        if not isinstance(loaded_cur, dict):
            return False, None, "current.json 손상", None
        cur_obj = loaded_cur
        cur_rid = _strict_pos_int(cur_obj.get("run_id"))
        if cur_rid is None:
            return False, None, "current.json run_id 오류", None
        if _strict_pos_int(cur_obj.get("analyzed_count")) is None:
            return False, None, "current.json analyzed_count 오류", None
        raw_cur_as_of = cur_obj.get("as_of_date")
        if not isinstance(raw_cur_as_of, str) or not raw_cur_as_of or raw_cur_as_of != raw_cur_as_of.strip():
            return False, None, "current.json as_of_date 오류", None
        raw_cur_dir = cur_obj.get("release_dir")
        if not isinstance(raw_cur_dir, str) or not raw_cur_dir or raw_cur_dir != raw_cur_dir.strip():
            return False, None, "current.json release_dir 누락", None
        cur_dir_name = raw_cur_dir
        m_cd = _REL_DIR_RE.match(cur_dir_name)
        if m_cd and int(m_cd.group(1)) != cur_rid:
            return False, None, f"current.json run_id({cur_rid}) != release_dir({cur_dir_name})", None

    if rel_exists:
        loaded_rel = _load_json(rel_path, None)
        if not isinstance(loaded_rel, dict):
            return False, None, "release.json 손상", None
        rel_obj = loaded_rel
        rel_rid = _strict_pos_int(rel_obj.get("run_id"))
        if rel_rid is None:
            return False, None, "release.json run_id 오류", None
        if _strict_pos_int(rel_obj.get("analyzed_count")) is None:
            return False, None, "release.json analyzed_count 오류", None
        if not str(rel_obj.get("as_of_date") or "").strip():
            return False, None, "release.json as_of_date 누락", None
        rel_dir_name = str(rel_obj.get("release_dir") or "").strip()
        if not rel_dir_name:
            return False, None, "release.json release_dir 누락", None
        m_rd = _REL_DIR_RE.match(rel_dir_name)
        if m_rd and int(m_rd.group(1)) != rel_rid:
            return False, None, f"release.json run_id({rel_rid}) != release_dir({rel_dir_name})", None
        checksums = rel_obj.get("checksums")
        shard_checksums = rel_obj.get("shard_checksums")
        if not isinstance(checksums, dict) or not isinstance(shard_checksums, dict):
            return False, None, "release.json checksums/shard_checksums 누락", None
        for fname in _REQUIRED_CORE_FILES:
            if not re.match(r"^[0-9a-fA-F]{64}$", str(checksums.get(fname) or "").strip()):
                return False, None, f"release.json 핵심 체크섬 누락/형식 오류: {fname}", None
        for b_idx in range(64):
            bname = f"{b_idx:02d}.json"
            if not re.match(r"^[0-9a-fA-F]{64}$", str(shard_checksums.get(bname) or "").strip()):
                return False, None, f"release.json 샤드 체크섬 누락/형식 오류: details/{bname}", None
    else:
        return False, None, "release.json 누락", None

    if cur_obj is not None and rel_obj is not None:
        if cur_rid != rel_rid or cur_dir_name != rel_dir_name:
            return False, None, f"current.json({cur_rid}/{cur_dir_name}) != release.json({rel_rid}/{rel_dir_name})", None
        if str(cur_obj.get("as_of_date") or "") != str(rel_obj.get("as_of_date") or ""):
            return False, None, "current.json != release.json as_of_date", None
        if cur_obj.get("analyzed_count") != rel_obj.get("analyzed_count"):
            return False, None, "current.json != release.json analyzed_count", None

    if check_hashes and rel_obj is not None:
        checksums = rel_obj["checksums"]
        shard_checksums = rel_obj["shard_checksums"]
        for fname in _REQUIRED_CORE_FILES:
            exp_sha = str(checksums[fname]).strip().lower()
            fpath = rel_dir / fname
            try:
                if not fpath.exists():
                    return False, None, f"핵심 파일 누락: {fname}", None
                act_sha, _ = _file_hashes(fpath)
            except OSError:
                return False, None, f"핵심 파일 읽기 오류: {fname}", None
            if act_sha != exp_sha:
                return False, None, f"SHA-256 불일치: {fname}", None
        details_dir = rel_dir / "details"
        for b_idx in range(64):
            bname = f"{b_idx:02d}.json"
            exp_sha = str(shard_checksums[bname]).strip().lower()
            fpath = details_dir / bname
            try:
                if not fpath.exists():
                    return False, None, f"샤드 파일 누락: details/{bname}", None
                act_sha, _ = _file_hashes(fpath)
            except OSError:
                return False, None, f"샤드 파일 읽기 오류: details/{bname}", None
            if act_sha != exp_sha:
                return False, None, f"SHA-256 불일치: details/{bname}", None

    expected_rid = rel_rid if rel_rid is not None else cur_rid
    return True, expected_rid, "ok", rel_obj


def verify_release_manifest(rel_dir: Path, *, check_hashes: bool = False) -> tuple[bool, int | None, str]:
    ok, rid, msg, _ = verify_release_manifest_with_obj(rel_dir, check_hashes=check_hashes)
    return ok, rid, msg


def verify_release_file_hash(rel_dir: Path, rel_key: str, *, is_shard: bool = False) -> bool:
    """Codex 6.3 R12/R13/R21/R22 P0-2 & P1-05: Mandatory per-file SHA-256 check against release.json for ALL 68 artifacts.
    Catches ALL OSError/PermissionError (including stat/exists) cleanly so callers always return HTTP 503."""
    ok_man, _, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
    if not ok_man or not isinstance(rel_obj, dict):
        return False
    tbl = rel_obj.get("shard_checksums") if is_shard else rel_obj.get("checksums")
    if not isinstance(tbl, dict):
        return False
    exp_sha = str(tbl.get(rel_key) or "").strip().lower()
    if not re.match(r"^[0-9a-f]{64}$", exp_sha):
        return False
    fpath = (rel_dir / "details" / rel_key) if is_shard else (rel_dir / rel_key)
    try:
        act_sha, _ = _file_hashes(fpath)
    except OSError:
        return False
    return act_sha == exp_sha


def _read_verified_release_json_once(
    rel_dir: Path,
    rel_key: str,
    *,
    is_shard: bool = False,
    manifest_obj: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Codex 6.3 R21/R22 P1-04 & P1-05: Read artifact bytes ONCE via read_bytes() (no separate stat/exists,
    zero TOCTOU between SHA-256 check and JSON parsing!). Any OSError/PermissionError/hash-mismatch/parse-error
    returns None cleanly (HTTP 503, NEVER HTTP 500 or double-read!)."""
    rel_obj = manifest_obj
    if rel_obj is None:
        ok_man, _, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
        if not ok_man or not isinstance(rel_obj, dict):
            return None
    tbl = rel_obj.get("shard_checksums") if is_shard else rel_obj.get("checksums")
    if not isinstance(tbl, dict):
        return None
    exp_sha = str(tbl.get(rel_key) or "").strip().lower()
    if not re.match(r"^[0-9a-f]{64}$", exp_sha):
        return None
    fpath = (rel_dir / "details" / rel_key) if is_shard else (rel_dir / rel_key)
    try:
        raw_bytes = fpath.read_bytes()
    except OSError:
        return None
    if hashlib.sha256(raw_bytes).hexdigest() != exp_sha:
        return None
    try:
        parsed = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        return None
    return parsed if isinstance(parsed, dict) else None


def _read_verified_snapshot_once(rel_dir: Path, manifest_obj: dict[str, Any] | None = None) -> dict[str, Any] | None:
    return _read_verified_release_json_once(rel_dir, "snapshot.json", manifest_obj=manifest_obj)


def load_snapshot_strict_with_context() -> tuple[dict[str, Any], Path, str, dict[str, Any]] | None:
    """Codex 6.3 R8–R22 P0-1, P0-2 & P1-05: Request-scoped single-read strict loader returning
    (snapshot, rel_dir, raw_release_tag, manifest_obj) or None (HTTP 503).
    - Reads snapshot.json AT MOST ONCE per HTTP request (shared across route handler, context_processor, palette, APIs).
    - Catches ALL OSError/PermissionError (exists/stat/resolve/read_bytes) cleanly -> None (HTTP 503).
    - Enforces canonical db.validate_snapshot_structure (meta, macro, sectors, mandatory tabs)."""
    cache = _get_req_cache()
    cache_key = ("active_snap_ctx", str(DATA_DIR), str(LATEST_DIR))
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    def _store(val: tuple[dict[str, Any], Path, str, dict[str, Any]] | None):
        if cache is not None:
            cache[cache_key] = val
        return val

    ext_ptr_path = DATA_DIR / "current_release.json"
    ptr_run_id: int | None = None
    ext_ptr_as_of = ""
    ext_ptr_acnt: int | None = None
    try:
        ext_ptr_exists = ext_ptr_path.exists()
    except OSError:
        return _store(None)

    if ext_ptr_exists:
        ptr_full = _read_external_pointer_full()
        if ptr_full is None:
            return _store(None)
        rel_name = ptr_full["release_dir"]
        ptr_run_id = ptr_full["run_id"]
        ext_ptr_as_of = ptr_full["as_of_date"]
        ext_ptr_acnt = ptr_full["analyzed_count"]
        try:
            releases_root = (DATA_DIR / "releases").resolve()
            rel_dir = (releases_root / rel_name).resolve()
        except OSError:
            return _store(None)
        if rel_dir.parent != releases_root:
            return _store(None)
    else:
        eff_lat = _effective_latest_dir()
        try:
            if (DATA_DIR / ".release_promoting").exists() or (eff_lat.parent / ".release_promoting").exists():
                return _store(None)
        except OSError:
            return _store(None)
        ok_lat, lat_rid, _, _ = verify_release_manifest_with_obj(eff_lat, check_hashes=False)
        if not ok_lat:
            return _store(None)
        rel_dir = active_release_dir()
        if lat_rid is not None:
            ptr_run_id = lat_rid

    ok_man, manifest_rid, _, rel_obj = verify_release_manifest_with_obj(rel_dir, check_hashes=False)
    if not ok_man or not isinstance(rel_obj, dict):
        return _store(None)
    if ptr_run_id is not None and manifest_rid is not None and ptr_run_id != manifest_rid:
        return _store(None)

    m_active_dir = _REL_DIR_RE.match(rel_dir.name)
    active_dir_rid = int(m_active_dir.group(1)) if m_active_dir else None
    if active_dir_rid is not None:
        if ptr_run_id is not None and ptr_run_id != active_dir_rid:
            return _store(None)
        if manifest_rid is not None and manifest_rid != active_dir_rid:
            return _store(None)

    expected_run_id = (
        ptr_run_id
        if ptr_run_id is not None
        else (manifest_rid if manifest_rid is not None else active_dir_rid)
    )

    raw = _read_verified_snapshot_once(rel_dir, manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return _store(None)
    ok_struct, _ = db.validate_snapshot_structure(
        raw,
        expected_run_id=expected_run_id,
        expected_as_of_date=(ext_ptr_as_of or None),
        expected_analyzed_count=ext_ptr_acnt,
    )
    if not ok_struct:
        return _store(None)
    meta = raw["meta"]
    analyzed_cnt = meta["analyzed_count"]
    as_of = meta["as_of_date"]
    rel_tag = meta["release_tag"]

    if _strict_pos_int(rel_obj.get("analyzed_count")) != analyzed_cnt:
        return _store(None)
    if str(rel_obj.get("as_of_date") or "").strip() != as_of:
        return _store(None)

    return _store((raw, rel_dir, rel_tag, rel_obj))


def load_snapshot_strict() -> dict[str, Any] | None:
    ctx = load_snapshot_strict_with_context()
    return ctx[0] if ctx is not None else None


def load_snapshot() -> dict[str, Any]:
    """Codex 6.3 R11/R22 P0-1 & P1-05: Always enforce strict generation/manifest validation (cached per request)."""
    strict = load_snapshot_strict()
    if strict is not None:
        return strict
    return _empty_snapshot()


def resolve_release_dir_for_tag(release_tag: str | None = None) -> Path:
    """Codex 6.3 R5 P0-C: ?r=run<N>_... 요청이 보관 중인 불변 릴리스 세대와 일치하면 해당 세대 디렉터리를 직접 반환."""
    tag = str(release_tag or "").strip()
    if tag:
        m = _REL_TAG_RE.match(tag)
        if m:
            rid = int(m.group(1))
            try:
                releases_root = (DATA_DIR / "releases").resolve()
                if releases_root.is_dir():
                    prefix = f"run_{rid}_"
                    exact = f"run_{rid}"
                    candidates = [
                        p for p in sorted(releases_root.iterdir(), key=lambda x: x.name, reverse=True)
                        if p.is_dir() and (p.name == exact or p.name.startswith(prefix))
                    ]
                    for cand_raw in candidates:
                        cand = cand_raw.resolve()
                        if cand.parent != releases_root or not (cand / "snapshot.json").exists():
                            continue
                        snap = _load_json(cand / "snapshot.json", None)
                        meta_tag = str(((snap or {}).get("meta") or {}).get("release_tag") or "").strip()
                        if not meta_tag or meta_tag == tag or not m.group(2):
                            return cand
            except OSError:
                return active_release_dir()
    return active_release_dir()


def _resolve_verified_release_bundle(release_tag: str | None = None) -> tuple[Path, str, dict[str, Any]] | None:
    """Codex 6.3 R12–R22 P0-1, P0-2, P1-04 & P1-05: Request-cached single-read resolver returning
    (rel_dir, verified_raw_release_tag, manifest_obj) or None (HTTP 503).
    Zero OSError->500 leaks on iterdir()/stat()/resolve(), zero redundant snapshot reads!"""
    cache = _get_req_cache()
    cache_key = ("rel_bundle", release_tag, str(DATA_DIR), str(LATEST_DIR))
    if cache is not None and cache_key in cache:
        return cache[cache_key]

    def _store(val: tuple[Path, str, dict[str, Any]] | None):
        if cache is not None:
            cache[cache_key] = val
        return val

    if release_tag is not None:
        tag = str(release_tag)
        if not tag or tag != tag.strip():
            return _store(None)
        m = _REL_TAG_RE.match(tag)
        if not m:
            return _store(None)
        rid = int(m.group(1))
        ext_committed = _read_external_commit_pointer()
        for pm_path in (DATA_DIR / ".release_promoting", _effective_latest_dir().parent / ".release_promoting"):
            try:
                pm_exists = pm_path.exists()
            except OSError:
                return _store(None)
            if pm_exists:
                pm_obj = _load_json(pm_path, None)
                if isinstance(pm_obj, dict) and pm_obj.get("run_id") == rid:
                    pm_dir = str(pm_obj.get("release_dir") or "").strip()
                    already_committed = (
                        ext_committed is not None
                        and ext_committed[0] == rid
                        and (not pm_dir or ext_committed[1] == pm_dir)
                    )
                    if not already_committed:
                        return _store(None)
        saw_matching_release_dir = False
        try:
            releases_root = (DATA_DIR / "releases").resolve()
            releases_is_dir = releases_root.is_dir()
            if releases_is_dir:
                prefix = f"run_{rid}_"
                exact = f"run_{rid}"
                candidates = [
                    p for p in sorted(releases_root.iterdir(), key=lambda x: x.name, reverse=True)
                    if p.is_dir() and (p.name == exact or p.name.startswith(prefix))
                ]
            else:
                candidates = []
        except OSError:
            return _store(None)

        for cand_raw in candidates:
            try:
                cand = cand_raw.resolve()
                if cand.parent != releases_root:
                    continue
                if not (cand / "snapshot.json").exists():
                    continue
                saw_matching_release_dir = True
                if (cand / ".uncommitted").exists() and not _is_committed_by_external_pointer(cand):
                    return _store(None)
            except OSError:
                return _store(None)
            ok_m, _, _, rel_obj = verify_release_manifest_with_obj(cand, check_hashes=False)
            if not ok_m or not isinstance(rel_obj, dict):
                return _store(None)
            snap = _read_verified_snapshot_once(cand, manifest_obj=rel_obj)
            if snap is None:
                return _store(None)
            ok_s, _ = db.validate_snapshot_structure(snap, expected_run_id=rid)
            if not ok_s:
                return _store(None)
            meta = snap["meta"]
            if _strict_pos_int(rel_obj.get("analyzed_count")) != meta["analyzed_count"]:
                return _store(None)
            if str(rel_obj.get("as_of_date") or "").strip() != meta["as_of_date"]:
                return _store(None)
            meta_tag = meta["release_tag"]
            short_ok = (not m.group(2)) and (meta_tag == f"run{rid}" or meta_tag.startswith(f"run{rid}_"))
            if meta_tag == tag or short_ok:
                return _store((cand, meta_tag, rel_obj))

        if saw_matching_release_dir:
            return _store(None)
        # Fallback ONLY when no matching releases/ directory exists (e.g., latest-only checkout without releases/)
        act_ctx = load_snapshot_strict_with_context()
        if act_ctx is not None:
            act_snap, act_dir, act_tag, act_man = act_ctx
            act_rid = act_snap["meta"]["run_id"]
            short_ok = (not m.group(2)) and (act_tag == f"run{rid}" or act_tag.startswith(f"run{rid}_"))
            if act_rid == rid and (act_tag == tag or short_ok):
                return _store((act_dir, act_tag, act_man))
        return _store(None)

    cur_ctx = load_snapshot_strict_with_context()
    if cur_ctx is None:
        return _store(None)
    _, cur_dir, cur_tag, cur_man = cur_ctx
    return _store((cur_dir, cur_tag, cur_man))


def _resolve_verified_release_context(release_tag: str | None = None) -> tuple[Path, str] | None:
    b = _resolve_verified_release_bundle(release_tag)
    return (b[0], b[1]) if b is not None else None


def resolve_verified_release_dir(release_tag: str | None = None) -> Path | None:
    b = _resolve_verified_release_bundle(release_tag)
    return b[0] if b is not None else None


def load_verified_release_briefing_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    """Codex 6.3 R22 P0-01, P0-02 & P1-05: Single byte-once SHA-256 + JSON parse + canonical structure validation
    for release briefing.json (zero TOCTOU, rejects hot_topics=[null] with HTTP 503)."""
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, _, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "briefing.json", manifest_obj=rel_obj)
    if raw is None:
        return None
    ok_b, _ = db.validate_briefing_structure(raw)
    if not ok_b:
        return None
    if release_tag is None:
        cache = _get_req_cache()
        if cache is not None:
            cache["verified_release_briefing"] = raw
    return raw


def load_stocks_index_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "stocks_index.json", manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    idx_tag = raw.get("release_tag")
    if not isinstance(idx_tag, str) or idx_tag != exp_tag:
        return None
    items = raw.get("items")
    if not isinstance(items, list) or type(raw.get("count")) is not int or raw["count"] != len(items):
        return None
    return raw


def load_featured_details_strict(release_tag: str | None = None) -> dict[str, Any] | None:
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, "featured_details.json", manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    for f_obj in raw.values():
        if not isinstance(f_obj, dict):
            return None
        f_tag = f_obj.get("release_tag")
        if not isinstance(f_tag, str) or f_tag != exp_tag:
            return None
    return raw


def load_detail_shard_strict(bucket: str, release_tag: str | None = None) -> dict[str, Any] | None:
    if not bucket or len(bucket) != 2 or not bucket.isdigit():
        return None
    b = _resolve_verified_release_bundle(release_tag)
    if b is None:
        return None
    rel_dir, exp_tag, rel_obj = b
    raw = _read_verified_release_json_once(rel_dir, f"{bucket}.json", is_shard=True, manifest_obj=rel_obj)
    if not isinstance(raw, dict):
        return None
    for d_obj in raw.values():
        if not isinstance(d_obj, dict):
            return None
        d_tag = d_obj.get("release_tag")
        if not isinstance(d_tag, str) or d_tag != exp_tag:
            return None
    return raw


def load_stocks_index(release_tag: str | None = None) -> dict[str, Any]:
    strict = load_stocks_index_strict(release_tag)
    if strict is not None:
        return strict
    return {"as_of_date": "-", "count": 0, "items": []}


def load_featured_details(release_tag: str | None = None) -> dict[str, Any]:
    strict = load_featured_details_strict(release_tag)
    if strict is not None:
        return strict
    return {}


def load_briefing(target_date: str | None = None) -> dict[str, Any] | None:
    """P0-6: 날짜별 만화·브리핑·교차검수를 단일 날짜 묶음으로 정합 조회.

    target_date가 명시되었는데 해당 날짜의 완성된 브리핑/만화 묶음이 없으면 None을 반환해 404 처리합니다.
    """
    raw_archive = comic_pipeline.list_comic_archive()
    archive = [a for a in raw_archive if a.get("sheet_image")]
    by_date = {a.get("date"): a for a in archive}

    verified_release_briefing: dict[str, Any] | None = None
    if target_date is None:
        cache = _get_req_cache()
        if cache is not None:
            vb = cache.get("verified_release_briefing")
            if isinstance(vb, dict):
                verified_release_briefing = vb

    briefing: dict[str, Any] | None = None
    if target_date:
        day_brief = COMICS_DIR / target_date / f"briefing_{target_date}.json"
        if not _safe_exists(day_brief) or target_date not in by_date:
            return None
        briefing = _load_json(day_brief, None)
        if not isinstance(briefing, dict) or str(briefing.get("date") or "").strip() != target_date:
            return None
    elif verified_release_briefing is not None:
        briefing = dict(verified_release_briefing)
    else:
        rel_dir = active_release_dir()
        briefing = _load_json(
            rel_dir / "briefing.json",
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
    if not target_date and selected_date and selected_date != "-":
        cur_topics = briefing.get("hot_topics") or []
        cur_audited = bool(cur_topics) and all(bool(t.get("credibility")) for t in cur_topics)
        if not cur_audited:
            day_brief = COMICS_DIR / str(selected_date) / f"briefing_{selected_date}.json"
            if day_brief.exists():
                cand = _load_json(day_brief, None)
                cand_topics = (cand or {}).get("hot_topics") or []
                if (
                    isinstance(cand, dict)
                    and str(cand.get("date") or "").strip() == str(selected_date)
                    and cand_topics
                    and all(bool(t.get("credibility")) for t in cand_topics)
                ):
                    briefing["hot_topics"] = cand_topics
                    if cand.get("news"):
                        briefing["news"] = cand["news"]
                    if cand.get("youtube"):
                        briefing["youtube"] = cand["youtube"]
    if selected_date in by_date:
        briefing["comic"] = by_date[selected_date]
    elif not target_date and archive and not (briefing.get("comic") or {}).get("sheet_image"):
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

    # Attach Codex cross-review JSON ONLY when ready_for_codex.json AND codex_review BOTH exist,
    # match active_date + revision, AND BOTH verify matching SHA-256/MD5 hashes against disk files!
    codex_review = None
    if active_date and active_date != "-":
        day_dir = COMICS_DIR / active_date
        cr_path = day_dir / f"codex_review_{active_date}.json"
        ready_path = day_dir / "ready_for_codex.json"
        sheet_p = day_dir / "sheet.jpg"
        brief_p = day_dir / f"briefing_{active_date}.json"
        if cr_path.exists() and ready_path.exists() and sheet_p.exists() and brief_p.exists():
            cand = _load_json(cr_path, None)
            ready = _load_json(ready_path, None)
            if isinstance(cand, dict) and isinstance(ready, dict):
                valid = True
                # 1) Verify ready_for_codex.json AND codex_review handshake: date, revision, AND both SHA-256 hashes!
                ready_date = str(ready.get("date") or "").strip()
                cand_date = str(cand.get("date") or "").strip()
                if ready_date != active_date or cand_date != active_date:
                    valid = False
                r_rev = ready.get("revision")
                c_rev = cand.get("reviewed_revision") if cand.get("reviewed_revision") is not None else cand.get("revision")
                try:
                    if r_rev is None or c_rev is None or int(r_rev) != int(c_rev):
                        valid = False
                except (TypeError, ValueError):
                    valid = False

                if valid:
                    s_sha, s_md5 = _file_hashes(sheet_p)
                    b_sha, b_md5 = _file_hashes(brief_p)

                    # Require ready_for_codex.json to prove BOTH current SHA-256 hashes (broken/stale handshake -> unreviewed!)
                    ready_s_sha = str(ready.get("comic_sha256") or "").strip().lower()
                    ready_b_sha = str(ready.get("briefing_sha256") or "").strip().lower()
                    ready_s_md5 = str(ready.get("comic_md5") or "").strip().lower()
                    ready_b_md5 = str(ready.get("briefing_md5") or "").strip().lower()
                    if not ready_s_sha or not ready_b_sha:
                        valid = False
                    elif ready_s_sha != s_sha or ready_b_sha != b_sha:
                        valid = False
                    if ready_s_md5 and ready_s_md5 != s_md5:
                        valid = False
                    if ready_b_md5 and ready_b_md5 != b_md5:
                        valid = False

                    # 2) Verify codex_review's own hashes against current disk files
                    nested_sha = cand.get("source_sha256") if isinstance(cand.get("source_sha256"), dict) else {}
                    nested_md5 = cand.get("source_md5") if isinstance(cand.get("source_md5"), dict) else {}

                    rec_s_sha = cand.get("comic_sha256") or nested_sha.get("comic")
                    rec_b_sha = cand.get("briefing_sha256") or nested_sha.get("briefing")
                    rec_s_md5 = cand.get("comic_md5") or nested_md5.get("comic")
                    rec_b_md5 = cand.get("briefing_md5") or nested_md5.get("briefing")

                    has_comic_hash = bool(rec_s_sha or rec_s_md5)
                    has_brief_hash = bool(rec_b_sha or rec_b_md5)
                    if not (has_comic_hash and has_brief_hash):
                        valid = False
                    if rec_s_sha and str(rec_s_sha).lower() != s_sha:
                        valid = False
                    if rec_b_sha and str(rec_b_sha).lower() != b_sha:
                        valid = False
                    if rec_s_md5 and str(rec_s_md5).lower() != s_md5:
                        valid = False
                    if rec_b_md5 and str(rec_b_md5).lower() != b_md5:
                        valid = False
                if valid:
                    codex_review = cand
    briefing["codex_review"] = codex_review
    # Attach 10-char content hash for browser/CDN cache-busting on comic image revisions (never leaks internal revision!)
    comic_obj = briefing.get("comic")
    if isinstance(comic_obj, dict) and comic_obj.get("sheet_image") and active_date and active_date != "-":
        sheet_disk = COMICS_DIR / active_date / Path(str(comic_obj["sheet_image"])).name
        if sheet_disk.exists():
            try:
                comic_obj["sheet_v"] = _file_hashes(sheet_disk)[0][:10]
            except Exception:
                pass
    news_youtube.sync_hot_topic_sources(briefing)
    return briefing


def load_detail_shard(bucket: str, release_tag: str | None = None) -> dict[str, Any]:
    strict = load_detail_shard_strict(bucket, release_tag)
    if strict is not None:
        return strict
    return {}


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


def safe_url(val: Any) -> str:
    """서버 렌더 외부 링크의 허용 스킴(http/https)만 통과."""
    s = str(val or "").strip()
    if re.match(r"^https?://", s, re.IGNORECASE):
        return s
    return "#"


FILTERS = {
    "fmt_int": fmt_int,
    "fmt_pct": fmt_pct,
    "fmt_eok": fmt_eok,
    "sparkline_pts": sparkline_svg_points,
    "heat_cls": sector_heat_level,
    "safe_url": safe_url,
}
