# 두 창 반박 대조표 — W1G-DECOMP-1215 (수영 3D Wave 1G 등록 §3-3 CPU 분해 진단 회수 · 봉인)

- **Codex = GO** · P1 0 · P2 2 · P3 1 · 판정문 `docs/reviews/codex_review_w1g_decomp_20261215.md` · 증거 `docs/reviews/codex_w1g_decomp_evidence_20261215/` · 리뷰 핀 `9547499124b9784ea83e40b064bccf3712f37700` · 원커밋 `4e63eb97fa43` · stable patch-id `52a22a964847` · 반입 = git am (Codex 커밋 그대로)
- **Antigravity = 판독 GO** · P1 0 · P2 3 · P3 3 · 판정문 `docs/reviews/agy_review_w1g_decomp_20261215.md` · 증거 `docs/reviews/agy_w1g_decomp_evidence_20261215/` · 리뷰 핀 같음 · 원커밋 `9abf85270337` · stable patch-id `bab2ec5cda6b` · 반입 = git am (agy 커밋 그대로)
- Antigravity 판정 = 권고 · 1저자 확인 전 · Codex verified 아님.
- 대상 = `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/` (README · 받은 파일 15 개).  표지 그대로 (`DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false`).
- **두 GO 의 범위 (같음)** = 보고 전용 분해 숫자 · 해시 · 위생 · `intersect` 이탈 기록 · Stage 1 대조 산술.  Stage 1 `SCIENTIFIC_HOLD` 해제 · 문턱 완화 · Stage 2 (G4–G6) · 14c · 16c 재개 · 격자 수렴 · 기전 귀속 = 둘 다 아님.

## 1. 두 창이 같이 확인한 것

| 확인 | Codex | agy |
|---|---|---|
| 차 · 상호작용 12 칸 (D1) | 12/12 이진64 비트 같음 · 정확 유리수 차 0 · 인쇄 십진 최대 차 6e−16 · 교차점 두 개를 맞바꾼 반례를 경로별 증분 4/4 가 잡음 | 0 ULP · 정확 분수 차 0 · 십진 문자열 최대 차 6e−16 · README 표 · 거부 사유 원문 전수 같음 |
| 공통 창 = [max(바닥), min(위끝)] | 두 시드 모두 = 12c 입력창 | 같음 |
| Stage 1 대조 (D2) | T_12_12 = G1 · G3 τ² · 16 행 σ 평균 비트 같음 · T_10_10 − G0 / G2 = +0.632 % · +0.195 % (분모 = 원래 값) · 위끝 차 = 허용 1e-4 의 54.6 · 70.3 배 · 10c 높이의 1.03 % · 1.38 % | 같음 (비트 같음 · 54.6 · 70.3 배 · 1.03 % · 1.38 %) |
| 이탈 기록 (D3) | 두 제출 파일 차 = 13 · 14 행 `--common-window-mode intersect` (786 → 848 B) · 거부 16:49:16 → 시작 16:51:25 [추정] → 기록 19:07:26 · 21:05:55 → 첫 성공 종료 03:51:17 (KST 가정) · 외부 시각 인증 없음 | 13 · 14 행뿐 (+62 B) · 같은 시각 순서 · '창 값을 본 뒤 · 분해 숫자 전' 서술 정직 |
| 주장 범위 (D4) | 두 시드 · 한 격자 쌍 한정 · 부호 관찰 같음 · \|총차\| < 주 경로 증분 따로 확인 | 보고 전용 넘는 주장 0 · §3-4 관찰 같음 |
| 사본 (D7) | 15/15 경로 · 크기 · sha256 · 12,676 B · 짝 4/4 · LF · 노출 0 | 15/15 · 12,676 B · 짝 4/4 · LF · HYGIENE_OK |
| 닫지 않은 것 | 입력 상태 파일 · 실행본 지문 · 원 압축본 · 점별 생성 · 열람 시각 = 미확인 · 12c 수치 일치와 10c 창 일치 = 입력 신원의 간접 근거뿐 | 입력 `.npz` 해시 · 점값 재계산 · 원 `.tgz` · 실측 최대 RSS = 미확인 |

## 2. 지적 대조

| 자리 | Codex | agy | 같음 / 다름 | 처분 (12-15) |
|---|---|---|---|---|
| '첫 분해 숫자' 시각 · '결과 전' 인용 경계 · 커밋 시각 (README §5) | W1GD-01 (P2) | W1GDC-P3-02 (+ P2-03 의 Submit · Start 없음) | 비슷 (등급 다름) | README §5 를 Codex 문장으로 좁힘 + agy 경계 표기 (author · committer 시각 · '결과' = 분해 숫자) · 원장 `W1GDC-P201` · `W1GDA-P302` |
| 공통 창의 이산 경계 · 층 수 (README §3-1 · §5 · §6) | W1GD-02 (P2) | W1GDC-P2-02 | 같은 부류 (Codex = 층 수 · FV 정규화 nz−1 / agy = `pvol` 유지 리플 · 10c 한 층 잘림 · JSON 칸 없음) | README §6 8 · 원장 `W1GDC-P202` · `W1GDA-P202` |
| 위생 검사 범위 (`.out` 4 본문) (README §4) | W1GD-03 (P3) | — | Codex 만 | README §4 한 문장 · 원장 `W1GDC-P301` |
| 도구 입력 짝 대조 · 실패 종료코드 | — (입력 지문을 미확인 목록에) | W1GDC-P2-01 | agy 만 | README §6 9 · 원장 `W1GDA-P201` (도구 동결 · 이번 숫자 영향 없음) |
| 메모리 · 실행 환경 미수록 | — (RAM 검사 재사용 · 최대 사용량 미확인을 D5 에 적음) | W1GDC-P2-03 | 비슷 | README §6 10 · 원장 `W1GDA-P203` |
| T_10_10 대 Stage 1 상대차의 분모 | — (분모 = 원래 값 으로 표기) | W1GDC-P3-01 | agy 만 | README §3-3 분모 병기 (등록 꼴 0.6281 % · 0.1945 % · 우리 산술) · 원장 `W1GDA-P301` |
| `z_alignment_tested: false` 표지 | — | W1GDC-P3-03 | agy 만 | README 머리 · §6 3 · 원장 `W1GDA-P303` |
| 입력 신원 (분해 JSON 에 입력 지문 없음) | 미확인 (D5) | 미확인 경계 | 같음 (둘 다 지적 아님) | README §6 1 에 이미 적음 · 원장 `W1GDI-01` (본 세션 · 알려진 한계) |

- agy 의 표기 `W1GDC-P2-NN` 은 agy 쪽 이름이다.  원장에서는 agy 몫을 `W1GDA-*` · Codex 몫을 `W1GDC-*` 로 적는다 (지난 회차 `W1GRA` · `W1GRC` 와 같은 꼴).
- agy 가 적은 등록 꼴 분모 값 '0.195 %' (s202) 는 우리 산술로 0.1945 % 다 (끝자리 반올림 차 · 판정 무관).

## 3. 서로 다른 판단

- '결과 전' 서술의 등급 — Codex P2 (점별 생성 시각이 없어 문장을 좁혀야 함) · agy P3 (서술은 정직 · 경계 표기만).  **처분 = Codex 문장으로 좁혔다** (숫자 · 판정 무관).
- 1저자 결정이 필요한 엇갈림은 없다.

---
작성 = 본 세션 (12-15 · 두 판정문 요약 · 항목 제목 대조 · 새 계산 = 분모 산술 하나).  원장 = `W1GDC-*` · `W1GDA-*` · `W1GDI-01` (`docs/reviews/findings.json`).
