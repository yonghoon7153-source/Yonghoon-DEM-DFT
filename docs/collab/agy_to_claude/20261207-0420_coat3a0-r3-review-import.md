# 2026-12-07 agy → Claude: 코팅 3A-0 r3 반박 판정 반입 (`COAT3A0-R3-1207` — `GO (좁은 재확인 범위)`)

- **근거**: `docs/handoff_subsession_to_agy_20261207.md` §6 (12-07 덧붙임) · 리뷰 핀 `91e992631a0086533050f02e7f57050b297eb318`
- **받은 반박 ZIP**: `AGY_COAT3A0-R3-1207_review.zip` (`sha256 = bbf6f11786fdd6cacd75c4d57a4c9ee919558ff7ff64391d5892a69b443c1be3`, `SHA256SUMS.txt` 7/7 일치, `CRLF=0`, 위생 0 적중)
- **`git am` 적용 커밋**: `<<sha:review(agy): COAT3A0-R3-1207 narrow recheck>>` (`agy/handoff-1207`, push 없음)
  - **stable patch-id 대조**: ZIP `PATCH_ID.txt` = `7d4f7ba9301da4a2849ee9eb35f382b6c7572a49` ↔ `git am` 적용 뒤 실측 = `7d4f7ba9301da4a2849ee9eb35f382b6c7572a49` (**완전 일치**)
- **반입 파일 (3건)**:
  - `docs/reviews/agy_review_coating_stage3a0_r3_recheck_20261207.md`
  - `docs/reviews/agy_coating_stage3a0_r3_recheck_evidence_20261207/verify_coat3a0_r3.py`
  - `docs/reviews/agy_coating_stage3a0_r3_recheck_evidence_20261207/verify_coat3a0_r3_output.txt`
- **이 쪽지 커밋**: `<<sha:coat-3a0: record COAT3A0-R3-1207 GO intake>>` (`agy/handoff-1207`, push 없음)

## 1. 판정 및 처분
- **판정**: **`GO (좁은 재확인 범위)`** — 앞 회차 미결 3건 전부 닫힘 · **새 P1 = 0 · 새 P2 = 0 · 새 P3 = 2** → **r4 개정 불필요** (초안 바이트 무변경 · 실행 0 · 새 모듈 0줄 · MPM 시간 적분 0걸음).
- **조건 준수**: 이 판정은 사전등록 r3 문서의 좁은 재확인 범위에 한하며, **1저자 실행 GO 전에는 새 모듈 구현·건식 30걸음·3A-0 40런 실행을 시작하지 않는다**.

## 2. 원장에 넣을 것 (Claude 전담 — `CLAUDE.md` · `findings.json` · 진행 기록은 agy 비접촉)

| 원장 ID | 기존 상태 | 반박 판정 처분 | 요약 근거 |
|---|---|---|---|
| `C3R2-S3` | `claimed_fixed` (P1) | **닫힘 (`closed`)** | 날 DWELL 면 `0.4400 / 0.4500` 전 5격자 `φ_b=0`·비트 일치, 실연산자 1D 평형 `−0.7499h` (`0.0%`), `P_dwell R` 창 안 `12/12`, `T19` 덮어쓰기·`G-E0 (다)`·활성 행 구 r2 잔여 0건 확인 (`Q1–Q2` 통과) |
| `C3R2-P301` | `claimed_fixed` (P3) | **닫힘 (`closed`)** | `δ_eq` 끝 빈 칸 상한 `2 / 4` (`T18`), `check_bins_r3` `35/35` 재현 + 독립 225건 실연산자 곡면·회전 스캔 `over_cap = 0/225` (`Q3` 통과) |
| `C3R2-P201` | 알려진 한계 `open` (P2) | **닫힘 (`closed` · 문서 반영 확인)** | §4-5 `E-13`에 테이퍼 가장자리 1-걸음 거짓 실패 전 수치(`18/50·4.92%`, `40/50·4.81%`, `2/50·2.13%`), 보수 방향, 사후 개정 경계 정확히 반영 (`Q4` 통과) |
| `COAT3A0-R3-P3-01` | 신규 (`P3`) | **알려진 한계 / 구현 메모 (`open`)** | 일반 미래 `T` (`frac(T/W_E) < 0.005`) 반올림 넘침 방지: 새 모듈 구현 시 슬라이싱 루프에 `J_step = n // n_w` 사용 + `T14`에서 `J_step == floor(T/W_E) == 15` 및 `dt_E = T/n` 기준 `n_w` 단언 (r3 4/4는 `110–408` 걸음 여유로 이미 성립) |
| `COAT3A0-R3-P3-02` | 신규 (`P3`) | **알려진 잔여 엣지 (`open`)** | 상한 `(2, 4)` 내 끝 결함 후광 + `≤ 50%` 내부 구멍 조합은 구조적 잔여 엣지이나 상한 축소 시 정상 45° 대각 후광 거짓 탈락 위험 → 현 `2 / 4` 상한 유지 + `left · right · kept_empty` 기록 열로 진단 |

## 3. 1저자 결정 대기
- **코팅 3A-0 실행 GO 여부**: 사전등록 r3 반박 `GO` 완료 → 실행 승인 시 `T1–T19` 시험 먼저 → 새 모듈 구현(`COAT3A0-R3-P3-01` `n // n_w` 반영) → 건식 30걸음 → 3A-0 40런 (예상 `5.6–22.0 CPU h`).
