# W1H-FIX2-RECHECK-1216 두 창 대조 · v0.4 고침 계획 (2026-12-16)

- 요청서: `docs/reviews/rebuttal_w1h_fix2_recheck_request_20261216.md` · 리뷰 핀 `5c14c273d` (도구 v0.3 sha256 800eca66…)
- Codex 판정문: `docs/reviews/codex_review_w1h_fix2_recheck_20261216.md` · 증거 `docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/` · 반입 `873e69f76` (원커밋 1f5104f90 · stable patch-id 234bf7832dcf · ZIP sha256 982e30b3… · 해시 29/29 · 파일 25/25 바이트 같음)
- agy 판정문: `docs/reviews/agy_review_w1h_fix2_recheck_20261216.md` · 증거 `docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/` · 반입 `a96ab04b3` (원커밋 30eecfdf7d57 · stable patch-id e44a0ef28f10 · ZIP sha256 02cfff9f… · 해시 7/7 · 파일 3/3 바이트 같음) · Antigravity 표지 = Codex verified 아님
- 앞 회차 대조표: `docs/reviews/rebuttal_compare_w1hfix_20261216.md`
- 표지: DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014 · physics_result false · stage3_go false · three_dimensional_go false

## 0. 이번에 닫는 것 / 닫지 않는 것

- 닫는 것: 두 판정 반입 · 원장 처분 (§3) · v0.4 고침 계획 (§4 · ✅ 1저자 12-16 *"권고대로해"*).
- 닫지 않는 것: v0.3 으로 낸 CPU 후처리 · 평가 결과의 채택 (Codex HOLD · 등록 §8-A) · GPU 두 팔 (판정 범위 밖) · 실제 14c 값 (아무도 열지 않았다).

## 1. 두 판정 한 줄

| 창 | 판정 | 새 P1 | 새 P2 · P3 | 앞 회차 처분 |
|---|---|---|---|---|
| Codex | HOLD (v0.3 결과 채택 보류) | 1 — H2F-P101: JSON 원문 `4.5899999999999998` 이 로더의 float 변환으로 4.59 가 되어 자릿수 검사 통과 → 두 시드 GO/GO (독립 정수 검산 = 문턱 미달) | P2 1 — H2F-P201: 출력 쓰기 실패 때 rc 1 · stderr traceback · 경로 표식 | HF-P102 닫힘 · H-P201 CLI 닫힘 (API 한정 수용) · HF-P201 · SELF-240 구조화 출력 닫힘 · HF-P101 부분 · Q3 · Q4 수용 |
| agy | GO | 0 | P2 1 — API adopted_tools 에 임의 도구 sha 통과 · P3 1 — 창 규칙 이름 미검사 | 자기 지적 5/5 + SELF-240 닫힘 · Q1–Q4 수용 |

우리 트리 재현 (12-16 · Python 3.11.18 · NumPy 2.4.6): Codex `boundary.py` 51 행 · `integer_check.py` 출력 = 판정 증거와 바이트 같음 · agy `verify_w1h_fix2_recheck.py` 출력 2,329 B = 바이트 같음.

## 2. 왜 갈렸나

- agy 는 F1 을 `round(raw, d)` 무작위 25,000 건 (이미 float 인 입력) 과 1-ULP 초과로 시험했다.  JSON 원문 글자 수가 float 로 바뀌며 사라지는 길 (`4.5899999999999998` → 4.59) 은 그 시험에 들어가지 않는다.
- Codex 는 로더 앞의 원문을 바꿨다.  v0.3 의 자릿수 검사는 `Fraction(str(float(v)))` 라 이미 사라진 자릿수를 볼 수 없다 (H 336–340 · 362–364 · 560–577).
- 두 창의 결론 차이 = 시험 범위 차이.  HOLD 기준 (1저자 11-16) = P1 만 → Codex P1 하나가 남아 v0.3 결과는 채택하지 않는다.

## 3. 원장 처분 (이 커밋)

| 원장 | 처분 |
|---|---|
| W1HFC-P102 · W1HPC-P103 | verified (Codex · 핀 5c14c273d) |
| W1HPC-P201 | verified (CLI 닫힘 · API 생략 = NOT_CHECKED 진단 전용 한정) |
| W1HFC-P201 · SELF-240 | verified (구조화 출력 · stderr 는 새 P2) |
| W1HFC-P101 · W1HPC-P101 | 재개방 (잔여 = W1HGC-P101) |
| W1HPC-P203 | claimed_fixed 유지 (구조화 출력 부분 닫힘 · stderr = W1HGC-P201 · Windows [미확인]) |
| W1HFA-P201–P204 · P301 | agy 닫힘 — claimed_fixed 유지 |
| 새 W1HGC-P101 (P1) · W1HGC-P201 (P2) · W1HGA-P201 (P2) · W1HGA-P301 (P3) | open |

## 4. v0.4 고침 계획 (✅ 1저자 12-16 *"권고대로해"*)

고치는 파일 = `scripts/suyoung_3d_wave1h.py` 와 그 시험뿐 · 잠긴 생산자 · 동결 1G · 문턱 · 정의 그대로 · 시험 먼저.

| # | 원장 | 고침 |
|---|---|---|
| G1 | W1HGC-P101 | 관통 · 수렴 행의 τ² · φ · σ 를 JSON 원문 십진값 (`parse_float=Decimal`) 으로 먼저 검사 — 말단 0 을 뺀 소수 자릿수가 4 · 5 · 6 을 넘으면 양쪽 TECH_ERROR · 지수 표기 · 말단 0 허용 · 직접 API 도 float 변환 전에 같은 검사 · 통과한 값만 기존 계산 경로로 |
| G2 | W1HGC-P201 | 최외곽에서 출력 쓰기 실패 = 고정 코드 · 비영 종료 · stderr 에 경로 · traceback 없음 (stderr 도 시험) |
| G3 | W1HGA-P201 | API 의 adopted_tools 도구 sha = 실행 중인 도구 파일 sha256 와 같아야 함 (CLI `verify_manifest_w1h` 와 같은 대조) |
| G4 | W1HGA-P301 | `w1h_window["rule"] == "own_window_each_arm"` 검사 |

순서 = v0.4 (시험 먼저) → 두 창 좁은 재확인 W1H-V04-RECHECK-1216 → GO 면 서버 블록 · CPU 재실행 (`post_v03` 규칙 그대로 · 새 판 표지) → 결과 → 두 창 결과 반박.  GPU 두 팔은 그대로 돈다 · 14c 파일은 그 전까지 아무도 열지 않는다.

## 5. 한계

- 두 창 모두 GPU · CUDA 14c · 서버 블록 = [미확인] (판정 범위 밖).
- Codex 반례 = 합성 14c 두 팔 · 실제 실험에서 같은 일이 났는지는 [미확인] (생산자는 4 자리로 쓴다).
