# litdb 카드 DOI 대조 (12-01 · MCP ③-② · Crossref)

- 도구 = `docs/mcp/tools/ref_check.py` (표준 라이브러리만 · v0.1.2 · 시험 `--selftest` 38/38 · 고치기 전 꼴 0/38 · 변이 19/19 잡힘 = `docs/mcp/tools/ref_check_mutation.py`).
- 대상 = litdb 정본 (`claude/friendly-meitner-lldvar` 커밋 `71f1a9e4b`) 카드 765 장 · 읽기만 · 카드는 고치지 않았다.
- 보낸 것 = DOI (DOI 없는 카드는 짧은 공개 제목) 를 Crossref 에만 · 1 초 간격 · 873 요청 · 원고 문장 · 카드 본문은 보내지 않음.
- 결과 = MATCH 641 · PARTIAL 31 · MISMATCH 3 · NOT_FOUND 3 · NO_DOI 67 · SLUG_UNPARSED 20 · NET_ERROR 0 (`report.md`).
- 한정: NOT_FOUND 는 가짜 DOI 의 증거가 아니다 (DataCite DOI 는 Crossref 에 없다 · doi.org · OpenAlex 는 이 환경에서 막힘) · 제목 대조는 영어 제목이 분명한 355 장만 — 나머지 MATCH 는 첫 저자 · 연도만 맞은 것.
- 고칠 것 (원문 PDF 로 확인한 뒤에만 · 규율 ⑥): `report.md` 의 NOT_FOUND · MISMATCH · PARTIAL 줄 — 특히 so2021 (DOI 404 · 세미나 덱이 인용) · ziemke2026 (DOI 가 계산 클러스터 기록) · kim2023 (첫 저자 Kang) · 같은 DOI 두 카드 (cronk2026 · han2025 = 중복 카드 후보).
