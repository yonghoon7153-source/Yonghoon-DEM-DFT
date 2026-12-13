# 2026-12-13 04:10 UTC — AGY 실무 인계 메모 (`practice_29` · 42번째 메모)

- **대상 가지 / 커밋**: `agy/handoff-1209` (바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위 **142 커밋**, `git push` 0건, 공유 기록 3종 무변경)
- **누적 독립 리뷰 보존**: **32 / 32** (AGY 16 + **Codex 16** — 직전 `CODEX_W1G-TOOLS5-1213` **양면 GO** `#141` 050fd83ccab6c8e89cc7469ab4775b58503e7842, stable patch-id 3a3f56ce7bde85fa8e255933a1cf9f7c87cce623 보존)

## 1. 이번 묶음(`#141`–`#142`) 변경 요약

1. **`#141` (050fd83ccab6c8e89cc7469ab4775b58503e7842)**: Codex 독립 리뷰 `W1G-TOOLS5-1213` 반입 (**평가기 동결 GO / 비식별 실행 블록 동결 GO** · `8/8` + `T2-N01` + `T4-N01` 전수 CLOSED · 잔여 `P0/P1/P2/P3 = 0`). 1저자 명시 승인 후 Wave 1G Stage 1 3팔 2-GPU 실행 착수.
2. **`#142` (본 커밋)**:
   - `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md`: Stage 3B-0 r2 사전등록 개정 초안 `v3.0` (`R2-A` 1저자 비준 반영) — 봉인된 `docs/data/coating_stage3b0_20261213/` (`3B0_HOLD`) 및 v2.3.2 코드·문서 0바이트 영구 보존, `COAT3B-IMPL4-1211` 비차단 문서 정정 `I4-D01/D02` 병기, 로컬 `12c/18c` 20건 진단 근거, `y_b,end = 0.4400 / y_rel_end = 0.5200` (`φ_b = 0.000`, `T_tot = 15.772039774`, 단계별 걸음 수 `52,660 / 105,319 / 35,107 / 70,213 / 157,978`, 순차 시각 누적 오차 최대 `3.767653e-11` < `1e-9`), 사후 개정 `G3B0-R2-C1` (`P_bar_W` · `P_dwell` 주 관문 + `P_dwell/P_bar_W/L_c_jn > 0` 엄격 양수 강제 + `I_pinch` 3층 붕괴 진단 분리), 및 무변경 래퍼용 `S_pinched = {d : L_c_jn_per_disk[d] > 0.0}` · `U_el_pinched_release_start` · `Lambda_*_pinched_el` 수식 잠금.
   - `docs/reviews/codex_coat3b0_res_and_r2_request_20261213.md`: Codex 독립 분리 리뷰 요청서 `COAT3B0-RES-R2-1213` (부분 A: Stage 3B-0 `3B0_HOLD` 봉인 검증 / 부분 B: Stage 3B-0 r2 `v3.0` 초안 검증).
   - 본 42번째 UTC 메모 추가.

## 2. 병렬 트랙 현황

- **Wave 1G (`10c ↔ 12c`)**: `W1G-TOOLS5-1213` **양면 GO** 동결 확정 · 1저자 승인으로 Stage 1 (`3`팔, 2-GPU) 실행 중.
- **Wave 1F 봉인**: `W1F-RES2-1211` **GO** 영구 보존 · **DFT 10차** 발송 완료 · **`Li₆PS₅Cl` 단독 3D MPM** 후속 대기열 보존.
