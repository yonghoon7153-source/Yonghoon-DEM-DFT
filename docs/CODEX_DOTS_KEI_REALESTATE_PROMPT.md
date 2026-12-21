# Codex Dots 일일 자동화 프롬프트 — `(케이의 부동산)` 모닝 큐레이션 → Google Drive 연동

아래 프롬프트를 **Codex Dots**에 그대로 복사해 전달(또는 매일 오전 10:00 KST 예약 작업으로 등록)해 주세요.
Codex Dots가 아래 지정된 경로에 JSON 파일을 저장하면, Antigravity 수도권 부동산 데스크(`re_desk` + `auto_sync_and_publish_ready.ps1` + 매일 10:10 KST 스케줄러)가 자동으로 인식해 웹페이지(`https://todaykospi.bmlwork.kr/re/` 및 `/re/comic/`)에 반영하고 배포합니다.

---

## 📋 Codex Dots 전달용 프롬프트 (그대로 복사)

```text
매일 오전 10:00 (KST)에 카카오톡 채팅방 `(케이의 부동산)`에 들어가 오늘 올라온 부동산 뉴스·시장 브리핑 핵심 내용과 참고 URL을 정리해 아래 Google Drive 경로에 JSON 파일로 저장해 주세요.

[저장 경로 — 정확히 일치해야 자동 인식됩니다]
- 폴더: G:\내 드라이브\국장-반등데스크\RE\inbox\YYYY-MM-DD\
- 파일명: kei_realestate_YYYY-MM-DD.json
  (예: 2026-12-22 기준 → G:\내 드라이브\국장-반등데스크\RE\inbox\2026-12-22\kei_realestate_2026-12-22.json)

[보안 및 개인정보 보호 필수 규칙 — 절대 위반 금지]
1. 채팅방 참여자의 실명, 카카오톡 닉네임, 프로필명, 전화번호, 이메일, 원문 채팅 로그는 단 한 글자도 파일에 넣지 마세요.
2. 오직 공개된 부동산 시장 뉴스 요약, 지역·정책·금리·대출 핵심 포인트, 공개 기사/리포트의 http/https URL만 구조화해 저장하세요.
3. 오늘 새로운 부동산 브리핑이나 링크가 아직 올라오지 않았다면 빈 파일을 만들지 말고, 당일 요약 가능한 항목이 1건 이상 있을 때만 저장하세요.

[필수 JSON 스키마 (UTF-8, 유효한 JSON)]
{
  "as_of_date": "YYYY-MM-DD",
  "collected_at": "YYYY-MM-DD HH:MM KST",
  "source_room": "케이의 부동산(익명 큐레이션)",
  "market_mood": "오늘 부동산 시장 분위기를 1~2문장으로 중립 요약",
  "keywords": ["금리", "분당 선도지구", "전세가", "스트레스 DSR"],
  "highlights": [
    {
      "topic": "핵심 주제 제목 (30자 이내)",
      "summary": "발단·전개·시사점을 담은 2~3문장 객관적 요약 (채팅 참여자 언급 금지)",
      "areas": ["성남시 분당구", "강남구"],
      "url": "https://관련기사공개URL"
    }
  ],
  "reference_urls": [
    {
      "title": "기사 또는 리포트 제목",
      "url": "https://공개URL",
      "source": "언론사 또는 기관명"
    }
  ]
}

[저장 후 검증]
1. JSON 문법 오류가 없는지 확인하고 UTF-8로 저장하세요.
2. 개인 이름·닉네임·전화번호가 포함되지 않았는지 마지막으로 점검한 뒤 완료 보고를 남겨 주세요.
```

---

## ⚙️ Antigravity 측 자동 연동 구조
1. **5분 주기 자동 감시 (`scripts/auto_sync_and_publish_ready.ps1`)**: Windows 작업 스케줄러가 5분마다 Google Drive `G:\내 드라이브\국장-반등데스크\RE\inbox\YYYY-MM-DD\kei_realestate_YYYY-MM-DD.json` 신규·변경 SHA-256을 감지하면 즉시 `re_desk.run_daily` 실행 → 날짜 일치·항목 수·PII 독립 이중 검증 → `dist/` 정적 빌드 → `todaykospi` 자동 배포합니다.
2. **정기 예약 (`KRXReboundDesk_RE_Daily1010`)**: 매일 오전 10:10 KST에 `scripts/run_re_daily.ps1` 자동 실행 (Codex Dots 파일이 있으면 병합, 없어도 KB부동산 주간/월간 + 국고채 금리 + 부동산 RSS/유튜브로 정상 갱신).
3. **보안·공개 전 독립 검증 (`re_desk/news_youtube.py` + `webapp/freeze.py`)**: 파일 로드 시와 정적 빌드(`freeze.py`) 시 이중으로 허용 필드 재구성, 날짜 정확 일치, 전화번호·주민번호·이메일·카톡 대화 헤더(`[이름] [오전 10:00]`)·로컬 경로·비-HTTP URL 차단 검증을 수행하며, 기준 미달 시 비공개 상태를 유지하고 공개 배포를 차단합니다.
