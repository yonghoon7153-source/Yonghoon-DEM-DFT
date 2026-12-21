# 국장 · 미장 반등 데스크 — 매일 자동 발행 표준 절차 (SOP)

매일 평일 **07:30 KST (미장)** 및 **09:00 KST (국장)** 병렬 자동화 실행 시 본 문서와 [COMIC_QUALITY_RULES.md](data/comics/COMIC_QUALITY_RULES.md)를 최우선 기준으로 따릅니다.

---

## 0. 국장 · 미장 병렬 자동화 아키텍처
- **독립 DB·릴리스·스케줄러 격리**:
  - **국장 (`krx_desk`)**: `data/krx_market.db`, `data/releases/run_*`, `data/comics/YYYY-MM-DD/`, Windows 작업 스케줄러 `KRXReboundDesk_Daily0900` (`09:03 KST`), Flask APScheduler `daily_0900`.
  - **미장 (`us_desk`)**: `data/us/us_market.db`, `data/us/releases/run_*`, `data/us/comics/YYYY-MM-DD/`, Windows 작업 스케줄러 `KRXReboundDesk_US_Daily0730` (`07:30 KST`, `wscript.exe //B //NoLogo scripts\run_hidden.vbs` 무팝업 실행), Flask APScheduler `daily_us_0730`.
- **병렬 감시·동기화·배포 워커 (`KRXReboundDesk_AutoSyncPublish`, 5분 주기)**:
  - `scripts/auto_sync_and_publish_ready.ps1`가 **국장과 미장을 독립적으로 병렬 점검**합니다:
    1. 당일 07:30 이후 미장 활성 릴리스가 미갱신이면 `scripts\run_us_daily.ps1` 자동 실행.
    2. 당일 `data/comics/YYYY-MM-DD/ready_for_codex.json`(국장) 및 `data/us/comics/YYYY-MM-DD/ready_for_codex.json`(미장)의 SHA-256 변경을 각각 감지하여 불변 릴리스 승격(`run_daily.ps1 -Fast` / `run_us_daily.ps1 -Fast`) → Google Drive 동기화(`sync_drive.py --market kr|us --date YYYY-MM-DD`) → `publish_todaykospi.ps1` 통합 배포를 자동 수행합니다.
- **미장 6컷 웹툰·AI 브리핑 5건 병렬 제작 규칙**:
  - 국장 만화(`data/comics/YYYY-MM-DD/`)와 동일한 2단계 프로 제작 워크플로우(빈 화면 원화 + PCA 정렬 벡터 UI 합성 + 메이플스토리 Bold 19~24px 대형 말풍선 + 유명인사 시사만평 카메오·훈계 금지)로 `data/us/comics/YYYY-MM-DD/`에 **미장 중심** 6컷 만화(`sheet.jpg`, `2026-MM-DD_6cut_comic.jpg`, `manifest.json`, `briefing_YYYY-MM-DD.json`, `ready_for_codex.json`)를 제작합니다.
  - 미장 데이터 원천: Naver 해외주식(`NASDAQ/NYSE/AMEX/ETF` 1,990+ 종목 & 5년 일봉·재무·월가 컨센서스·기업개요), SEC EDGAR 공식 CIK·10-K XBRL, Yahoo Finance 10대 거시 지표(`S&P 500·나스닥·다우·SOX·러셀2000·VIX·미10년·달러·WTI·원/달러`) & 장중 분봉, CNN Fear & Greed 지수, CNBC·MarketWatch·매일경제 국제·연합인포맥스·서학개미 유튜브 RSS.

---

## 1. 전종목 분석 & 뉴스·유튜브 브리핑 수집
0. **호스트 수집 완료 확인 및 대기 규칙 (샌드박스 403 즉시 중단 금지)**:
   - 호스트에는 **3중 수집 장치**가 상시 가동 중입니다: ① Flask APScheduler (`09:03`, `misfire_grace_time=300`), ② Windows 작업 스케줄러 `KRXReboundDesk_Daily0900` (`09:03`, 서버 종료·재부팅 시에도 독립 실행), ③ 5분 주기 워커 `KRXReboundDesk_AutoSyncPublish` (`09:03+` 0억 수급·스테일 전일종가 보합 자동 재수집) + `krx_desk/collector.py` 일봉 교차 검증.
   - 09:00 자동화 실행 시점에 `data/latest/briefing.json`의 `date`가 아직 전일이고 샌드박스 네트워크 제한(`403`)으로 직접 `run_daily` 실행이 불가능하더라도 **즉시 중단하지 말고 2~3분 간격으로 최대 3회(약 09:09까지) 대기**해 호스트가 승격한 당일 `data/latest/briefing.json`을 확인한 뒤 2~4단계를 정상 진행합니다.
1. 배치 실행 (직접 실행 가능 환경일 때):
   ```powershell
   .\scripts\run_daily.ps1 -Fast
   ```
   - `krx_desk/news_youtube.py`의 `+09:00` 콜론 오프셋 정규화 및 미래 시각 방어 가드가 자동 적용됩니다.
   - `webapp/freeze.py`의 `validate_briefing_timestamps`가 브리핑 생성 시각 이후의 미래 기사가 1건이라도 있으면 발행을 차단합니다.
2. **AI 뉴스 스토리 카드 5건 정합성 & 스토리텔링 기준 (지수 단순 나열 금지!)**:
   - **지수·환율 단순 중계 카드 퇴출**: 지수는 상단 시장 체온판이 전담합니다. 뉴스 스토리 5건은 단순 지수 등락 반복 대신, **기업 사건·승계/지배구조·M&A·수주·정책 갈등·신기술·월가 머니무브 등 '발단→전개→관전 포인트'가 살아 있는 진짜 스토리**로 최소 4~5건을 구성합니다. (비증시 잡기사·가정사 상담·단순 제품 예고·보험 홍보 영상은 수록 목록에서 사전 배제)
   - **통합 스토리 스키마 (KR·US 동일)**: 모든 카드에 `topic`, `headline`, `hook`(1~2줄 흥미 리드문), `story_arc`(`[발단, 전개, 관전 포인트]` 3단계), `overview`, `facts`, `bull_vs_bear`, `watch_tickers`(클릭 시 종목 차트로 바로 연결), `beginner_tip`, `credibility`, `credibility_note`, 그리고 실제 인용한 `news_urls`·`video_ids` 배열을 1:1로 명시합니다.
   - 단일 보도·방송 의견은 `확정`으로 단정하지 않으며, 하락폭은 `14% 넘게 하락`(화살표 오독 금지), 원문 표현(`60% 넘게`) 및 관측 시각을 정확히 구분합니다.

---

## 2. 6컷 시황 웹툰 2단계 프로 제작 워크플로우
> 제작 전 반드시 [COMIC_QUALITY_RULES.md](data/comics/COMIC_QUALITY_RULES.md) 전체를 먼저 확인합니다.

1. **대본 구성 (단일 스토리 완결 · 지수 나열 금지 · 일상 고증 · 다채로운 변주 최우선)**:
   - **지수 나열·다중 토픽 몽타주 영구 금지**: "나스닥 +1.92% → VIX -14% → 상원 법안 → 로켓 누수 → 금리 4.98%"처럼 컷마다 다른 뉴스·지수를 나열하는 요약형 전개를 영구 금지합니다. 6컷 만화는 그날 뉴스 중 가장 흥미로운 **단 하나의 실제 사건·인물·갈등(예: 공개매수 0.02% 개미 반란, 앤트로픽 클로드 학습 빗장전)**을 골라 **기-승-전-결 단일 스토리**로 완결합니다. 지수 숫자는 이야기에 꼭 필요할 때만 배경 소품 1회 이내, 없어도 되는 스토리면 과감히 **0개**로 비웁니다.
   - **반복적인 Q&A 훈계·금융교육·억지 기승전결 포맷 금지** — 안경 신입·가디건 선배가 매일 사무실에 나오는 고정 포맷을 피하고, 사모펀드 회의실·실리콘밸리 레드카펫·의회 청문회·공장 현장·카페·방구석 등 **그날 스토리에 꼭 맞는 새로운 무대·캐릭터·실존 유명인사 시사만평 카메오**로 매 화 신선하게 변주합니다.
   - **브랜드 톤 고정**: `2026-12-03`의 따뜻하고 차분한 매트 크림(`#f6f4ee`)·베이지·네이비 팔레트와 깔끔한 검정 잉크 선화를 6컷 전체에 통일합니다.
2. **원화 생성 (`image-generator`)**:
   - **말풍선 & 핵심 화면(폰·TV·UI 콜아웃 카드) 모두 빈 공백으로 생성**: 말풍선 내부는 깨끗한 빈 흰색(검정 테두리·화자 꼬리만), 스마트폰·TV·확대 콜아웃 카드 내부도 깨끗한 빈 흰색/연크림 공백(검정 잉크 프레임만)으로 비워 둡니다. 인물 손·시선 물리를 지켜 **제3의 유령 손·뒷면 보고 놀라기**를 원천 차단합니다.
3. **후처리 식자 & 웹툰 화풍 벡터 화면 합성 (`scripts/letter_comic.py`)**:
   - **모든 말풍선(`weight="comic"`) — 모바일 대형 글씨 필수 (`19~24px` 목표, `17px+` 하한)**: 프로젝트 내장 **메이플스토리 Bold** (`assets/fonts/MaplestoryOTFBold.woff`, 넥슨 무료 상업 서체) + 따뜻한 차콜 잉크(`#1C1917`)로 일괄 식자합니다. 스마트폰에서 확대 없이 읽히도록 대사는 한 줄 6~9자 × 1~2줄로 압축하고 원화 빈 말풍선은 컷 상단 32~36%를 차지하는 넉넉한 타원으로 뽑아 모든 말풍선을 **`19~24px`(테두리 여백 `>= 7.5px`)**로 식자합니다.
   - **빈 화면 내부 벡터 UI·차트 합성(`screens` 엔진)**: 빈 폰/TV/콜아웃 화면 안쪽에 원화와 동일한 매트 잉크 팔레트·선 굵기·기울기(`angle`)로 벡터 한글(`NanumSquareRoundEB/B`), 벡터 캔들/라인 미니차트, 배지, 화살표를 100% 선명하게 합성합니다. (순수 한글만 사용, 한자·이모지 두부 깨짐 금지)
   - **프레임 밖 하단 고지문**: `NanumSquareRoundB.ttf`로 정확한 문구 `YYYY-MM-DD HH:MM 기준 · 투자 권유가 아닙니다.`(장중 실시간 지수 노출 시 `장중 기준`, 마감 시 `장 마감 기준`)를 우측 패널 외곽선에 맞춰 벡터 조판합니다.
4. **확대 검수 & 등록**:
   - 전체 시트 + 말풍선·소품·푸터 확대 검수 완료 후 등록:
     ```powershell
     .\.venv\Scripts\python.exe scripts\register_comic.py --date YYYY-MM-DD --sheet <final.jpg> --generator nano_banana_6cut_v1
     ```

---

## 3. Google Drive 동기화 & 교차검수 (Codex 토큰 소진 시 독자 검수 폴백)
1. **`ready_for_codex.json` 표준 해시 스키마 작성 및 Drive 동기화** (`2026-MM-DD_6cut_comic.jpg`, `briefing_YYYY-MM-DD.json`, `ready_for_codex.json`):
   - `ready_for_codex.json`에는 호스트 5분 자동 워커(`KRXReboundDesk_AutoSyncPublish`)가 샌드박스 밖에서도 자동 승격·Drive 동기화·Git 배포를 인계받을 수 있도록 반드시 **`date`, `revision`, `comic_file`, `comic_sha256`, `briefing_file`, `briefing_sha256`** 6개 필드를 정확히 기록합니다.
   ```powershell
   .\.venv\Scripts\python.exe scripts\sync_drive.py --date YYYY-MM-DD
   ```
2. **교차검수 실행 및 Codex 토큰 소진 시 독자 검수 규칙**:
   - 기본 검수 관점: 팩트·한글·꼬리 체크뿐 아니라 반드시 **인간 독자 관점 평가(재미/웃음·공감 포인트, 정보 과밀 감점, 직장인/주말 일상 고증, 전일 대비 신선함, 화면 글자·후처리 자연스러움)**를 함께 확인합니다.
   - **Codex 미가용 / 토큰 소진 폴백 — 내부 반박 리뷰 (필수)**: Codex CLI 토큰이 소진되었거나 할당량 초과·인증 오류·미응답 상태일 때는 **Codex 리뷰를 기다리거나 중단하지 않고, 즉시 Codex 단계를 생략한 뒤 자체 독립 `research` 서브에이전트에 '내부 반박 리뷰(Adversarial Rebuttal Review)'를 요청**해 끝까지 완주합니다.
     - 반박 리뷰어에게는 칭찬·요식 통과를 금지하고, ① **AI 브리핑 5건**의 원문 대조 반박(단일 보도 과장·수치 오기·관측 시각 혼동·출처 미일치·내부 모순 적발)과 ② **6컷 웹툰**의 적대적 시각·독자 반박(**컷별 인물 손·팔 개수 전수 카운트, 제3의 유령 손 금지, 화면 방향·시선 일치(뒷면 보고 놀라기 금지), 소품 연속성**, 억지 개그·정보 과밀·일상 고증·자모 깨짐·덧칠 티·읽기 순서 역전 적발)을 강하게 요구해 `P0/P1` 지적을 전량 수정한 뒤 재검증 `PASS`를 받고 배포합니다. (어느 검수 경로든 공개 HTML·JSON에는 내부 검수 메타를 절대 노출하지 않습니다.)
3. **Codex `REVISE` 자동 재수정 루프 (`KRX Codex REVISE Auto-Fixer` + `scripts/check_codex_revise.py`)**:
   - 평일 09:25·09:40·09:55 KST 자동 감시가 `.\.venv\Scripts\python.exe scripts\check_codex_revise.py`를 실행해 당일 `codex_review_YYYY-MM-DD.json`이 `REVISE`이고 아직 `ready_for_codex.json.revision <= reviewed_revision`인 경우(최대 `rev 3` 상한) 자동으로 `rev N+1` 수정을 수행합니다.
   - `cut_issues`는 원화 재사용 + `scripts/letter_comic.py` 벡터 재식자(19~24px 대형 말풍선 유지), `briefing_fixes`는 최신 장중 스냅샷·원문 대조로 전량 반영한 뒤 `ready_for_codex.json`의 `revision`과 SHA-256을 갱신하면 호스트 5분 자동 워커(`KRXReboundDesk_AutoSyncPublish`)가 새 불변 릴리스 승격 → Drive 동기화 → `todaykospi.bmlwork.kr` 라이브 재배포까지 자동 인계합니다. (`PASS`이거나 이미 수정 대기 중이면 즉시 종료)

---

## 4. 불변 릴리스 승격 & `todaykospi.bmlwork.kr` 공개 배포
1. **불변성 원칙**: 이미 발행된 `data/releases/run_*`는 절대 수정하지 않고 `run_daily._promote_release(...)`로 새 `run_id`를 원자적 승격합니다.
2. **정적 빌드·OG 카드 갱신·테스트·배포**:
   ```powershell
   .\scripts\publish_todaykospi.ps1
   ```
   - `scripts/build_og_card.py`로 카카오톡·SNS 공유용 `1200×630` 뉴스 대시보드형 OG 카드(`webapp/static/og-card.png`, 최신 지수·히트맵·당일 6컷 웹툰 반영)를 자동 갱신한 뒤, `webapp/freeze.py`(클린 CI 호환, 내부 메타 0건 검증, `?v=<sha[:10]>` 캐시 버스팅) + `pytest tests -q` 통과 후 `origin/todaykospi`로 push합니다. (`main` 브랜치 절대 머지 금지)
3. **배포 후 4자 검증 (~65초 뒤)**:
   - `https://todaykospi.bmlwork.kr/api/release.json`의 최신 `run_id`, `/`, `/comic/`, `/comic/YYYY-MM-DD/`의 `?v=<sha[:10]>`, 그리고 **로컬 · 로컬호스트(`127.0.0.1:5380`) · Google Drive · 라이브** 4곳의 만화 JPG SHA-256 100% 일치 및 내부 메타 노출 0건을 확인합니다.
