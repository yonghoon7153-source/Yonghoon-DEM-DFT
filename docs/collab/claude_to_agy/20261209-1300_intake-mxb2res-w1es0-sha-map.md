# 반입 대응표 — agy MXB2-RES-1209 · W1E-S0-1209 (12-09 서브 세션)

1저자 12-09 *"둘다 반입"* · 바탕 핀 `d295f1465` (백업 가지) · 반입 = `git am --3way` (새 파일만 · 충돌 0) · 작업 가지 `claude/sdcp-dem-manuscript-si-pqwtv8`.

| 요청 | 판정 | agy 가지 @ 커밋 | 우리 커밋 | stable patch-id | ZIP sha256 (앞 16) | 내부 SHA256SUMS |
|---|---|---|---|---|---|---|
| MXB2-RES-1209 (믹서 B2 n = 3 판독 숫자 교차검증) | GO · P1 0 · P2 2 · P3 3 | `agy/review-mxb2res-1209` (agy 로컬 · GitHub 미push) | `5fae3b134` | 같음 (ZIP 의 PATCH_ID.txt) | 3a066cc12c62e558 (79,341 B) | 7/7 |
| W1E-S0-1209 (Wave 1E 단계 0 몫 나눔) | GO · P1 0 · P2 2 · P3 2 | `agy/review-w1es0-1209` (agy 로컬 · GitHub 미push) | `35b075492` | 같음 (ZIP 의 PATCH_ID.txt) | 040cc81af91250d7 (68,668 B) | 8/8 |

- 반입 파일 = ZIP `files/` 사본과 바이트 같음 (3 + 4 파일) · 위생 검사 (주소 · 포트 · 계정 · 홈 경로 · 모델 이름) 0 건.
- 검증 스크립트 재실행 (이 컨테이너 · 반입 뒤 끝 트리 · 판정 숫자 같음 · 출력 바이트는 다름 — 이유 둘):
  - 커밋 시각 표기 (`+00:00` ↔ `Z`) = 실행 환경 차 (두 스크립트 모두).
  - W1E-S0 `sha256 bm` = `match=False` — `scripts/suyoung_3d_am_benchmark.py` 가 리뷰 핀 뒤 `662634c3d` (길 (ii) 생산자 벽 BC 고침 · 기본 끔) 에서 바뀜 · 핀의 파일 sha256 = `3b0b47e4…` (agy 가 본 값과 같음) · 설계대로 (인계 §3-2 '생산자 sha256 이 바뀌어 Wave 1E 도구 셋은 새 생산자를 거부').
- 원장 (agy 반박 · Codex 아님 · 알려진 한계 · open): `MB2RS-P201` · `P202` · `P301` · `P302` · `P303` · `W1ES0-P201` · `P202` · `P301` · `P302`.
- 처분 (1저자 12-09 *"다 권고대로"* 범위): 판독 README · 단계 0 README 문구 고침 = 조수 작업 · 코드 셋 (`MB2RS-P303` · `W1ES0-P201` · `P301`) = 다음 도구 묶음 · Wave 1F 새 도구에서.
