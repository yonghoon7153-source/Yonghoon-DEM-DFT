# 두 창 반박 대조표 — W1G-S1-RES-1214 (수영 3D Wave 1G Stage 1 회수 · 등록 평가)

- **Codex = 숫자 판독 GO · 회수 · 봉인 설명 HOLD** · P1 1 · P2 3 · P3 1 · 판정문 `docs/reviews/codex_review_w1gs1_20261214.md` · 리뷰 핀 `d3f201e9415c2c211f32c4174e44936ee04f62ac`
- **Antigravity = 판독 GO** · P1 0 · P2 5 · P3 3 · 판정문 `docs/reviews/agy_review_w1g_s1_res_20261214.md` · 리뷰 핀 같음
- Antigravity 판정 = 권고 · 1저자 확인 전 · Codex verified 아님
- 대상 = `docs/data/suyoung_3d_wave1g_stage1_20261214/` (README · `return_406783/` · 해시 목록 둘).  표지 그대로 (`DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`).

## 1. 두 창이 같이 확인한 것

| 확인 | Codex | agy |
|---|---|---|
| 등록 평가 다시 얻기 | s101 ΔΦ 0.00781 · 수송 8.734 % = GO/GO · s202 0.01080 · 12.339 % = HOLD/HOLD · 64 오프셋 다시 집계 · 평가 JSON 바이트 같음 | 평가기 결과 사전 100 % 같음 · 정확 분수 오차 0 |
| 회수 해시 | `SHA256SUMS.txt` 27/27 | 27/27 · 가리기 전 해시 (가리지 않은 21) 21/21 |
| 조립 단계 | 입력 3/3 | `assemble()` 3/3 바이트 같음 |
| 새 팔 `.done` | `json_sha256` = 가림 전 해시 · `npz_sha256` = 팔 JSON 값 | 3/3 같음 |
| 판정 범위 | SCIENTIFIC_HOLD 유지 · Stage 2 · 14c · 16c 중지 · 기존 상태로 CPU 분해 = 등록상 맞음 | 같음 (Stage 1 HOLD 판독 지지 · Stage 2 진입 · 문턱 완화 아님) |

## 2. 지적 대조

| 자리 | Codex | agy | 같음 / 다름 | 처분 (12-14 밤) |
|---|---|---|---|---|
| README §4 '입력 지문' 문장 (거짓) | P1-01 | W1GS1-P2-01 | 같음 (등급만 다름) | Codex 교체안으로 고침 · `SELF-235` |
| 가림 전후 6 파일 변경 범위 (원본 없이 입증 불가) | P1-01 | — | Codex 만 | 교체안에 '미확인' 으로 적음 |
| 위생 거부 원인 (실행기 기본값 = 절대 경로) | P2-01 | W1GS1-P2-02 | 같음 | README §1 · 원장 `W1GS1-01` 원인 정정 |
| 외부 상태 증거 범위 | P2-02 | P3-02 (표지) | 비슷 | 원장만 (알려진 한계) |
| CPU 분해의 창 규칙 (기본 require_match 거부) | P2-03 | W1GS1-P2-04 | 같음 | README §5 에 제출 기록 (intersect = 결과 전 이탈) |
| README §2 관찰 (시드 섞은 비교 · 과일반화) | P3-01 | W1GS1-P2-05 | 같음 (등급만 다름) | Codex 교체안으로 고침 |
| 호스트 별칭 | 판정 요약 (금지 별칭 잔존) | W1GS1-P3-01 | 같음 | 7 곳 → '계산 서버' |
| 조립 필요 사유 · r_gb 우회 반례 | — | W1GS1-P2-03 | agy 만 | 원장만 (도구는 동결) |
| 손 계산 보완 · sha256 백틱 | — | W1GS1-P3-03 · P3-01 | agy 만 | 원장만 |

## 3. 서로 다른 판단

- README §4 문장의 등급 — Codex P1 (설명 HOLD) · agy P2.  **처분 = 높은 쪽으로 보고 고쳤다** (숫자 · 판정 무영향).  닫힘 확인 = 다음 반박.
- 1저자 결정이 필요한 엇갈림은 없다.

---
작성 = 서브 세션 (12-14 밤 · 두 판정문 요약 · 항목 제목 대조 · 새 계산 없음).  원장 = `W1GRC-*` · `W1GRA-*` · `SELF-235` · `W1GS1-01` (`docs/reviews/findings.json`).
