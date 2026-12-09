# COAT3A1-R2-1209 조건부 GO 반입 및 Stage 3A-1 시험 먼저 구현 진입 기록 (2026-12-09 UTC)

- **작성 시각 (UTC)**: `2026-12-09 11:10 UTC`
- **가지**: `agy/handoff-1209` (바탕 핀 `afd05b631` · 로컬 전용 · push 없음 · 공유 기록 3종 무변경)
- **반입한 독립 반박 ZIP**: `AGY_COAT3A1-R2-1209_review.zip` (`40,971 B`, sha256 1543f978ad3540da082a185662bb801100ef627415bd7eb3dd5eadfb9b9eb692, `SHA256SUMS.txt` 7/7 OK)
- **반입 커밋**: `<<sha:review(coat3a1_r2): independent narrow recheck COAT3A1-R2-1209>>` (`stable patch-id` `f80d9719cabdadc996930fcb3bca6511b509496c` 원 패치 100% 일치 · `files/` 3/3 바이트 일치)
- **독립 재현 확인**: `verify_coat3a1_r2.py` 실행 `rc = 0`, `verify_coat3a1_r2_output.txt` (`5,790 B`) 바이트 완전 일치.

## 1. 판정 요약 (Antigravity 표지 · Codex verified 아님 · 원장 표지 `agy`)
- **결론**: **조건부 GO** — 경로 (A) `GS-1(1b)` (`legacy_node · MU50 36c`, `particle_am` 격리) 기준 **Stage 3A-1 `W_ad > 0` `T_AD1..T_AD7` 시험 먼저 구현 단계 진입** (새 P1 = 0, 새 P2 = 1, 새 P3 = 2; `hit2` 본 런 발사는 구현·검증 및 1저자 GO 뒤).
- **전 회차(`COAT3A1-1209` HOLD) 처분 완료**: `COAT3A1-P1-01` · `P1-02` (구조) · `P2-01..04` · `P3-03` 전부 닫힘 (`P3-01..02` 는 `particle_am` 격리로 해당 없음).

## 2. 다음 Stage 3A-1 `T_AD1..T_AD7` 구현 커밋에서 함께 반영할 조건 · 메모
1. **`COAT3A1-R2-P2-01` (구현 커밋 조건)**:
   - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` v2 L70–71 의 1-DOF 풀오프 일 오차 4숫자(`+0.31% · +0.19% · +0.19% · +0.60%`, `dt/50` 좌끝점 오인용)를 실제 `dt_eff = dt_CFL / n_sub` 심플렉틱 오일러 정확 KE-일/사다리꼴 값(`+0.12% · +0.03% · +0.19% · +0.42%`)으로 정정.
   - `T_AD2` (L99) 에 심플렉틱 오일러 정확 KE-일/사다리꼴 적분식 명시.
2. **`COAT3A1-R2-P3-01` (구현 메모)**: `legacy_node` 의 `contacted_p` 활성화 조건을 `δ_p ≤ 0` 단일 조건으로 고정.
3. **`COAT3A1-R2-P3-02` (방어 메모)**: `--check-contact-cal` JSON 에 `particle_am_status = "QUARANTINED_COAT3A1_P1_01"` 추가 · `evaluate_contact_cal_6arms` 키 누락 시 `KeyError` 대신 `CONTACT_CAL_HOLD` 반환 · 전역 `dt_eff = dt_CFL(c) / n_sub` 단일 고정.

## 3. 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- `COAT3A1-R2-1209` (표지 `agy`, 조건부 GO, 새 P1=0 · P2=1 · P3=2) 기록.
- `COAT3A1-P1-01/02`, `P2-01..04`, `P3-03` → `verified` (표지 `agy` · Codex verified 아님).
- `COAT3A1-R2-P2-01`, `COAT3A1-R2-P3-01..02` → Stage 3A-1 구현 커밋에서 닫기 대상 등록.
