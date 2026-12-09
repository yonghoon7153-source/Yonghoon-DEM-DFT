# agy 반박 요청서 — COAT3A1-R2-1209 (코팅 3A-0/3A-1 v2 좁은 재확인)

- **요청 ID**: `COAT3A1-R2-1209`
- **전 회차 HOLD**: `COAT3A1-1209` (`docs/reviews/agy_review_coat3a1_20261209.md`, HOLD · P1=2, P2=4, P3=3)
- **처분 근거**: 1저자 2026-12-09 *"권고대로"* (경로 (A): `particle_am` 격리 + 폴백 `GS-1(1b)` `legacy_node` `MU50` 36c 한정 + `P2-01/02/04` 코드 보강 + Stage 3A-1 초안 v2 `P1-02`/`P2-03` 해소)
- **결과 0 건 · 실행 0 건**: 본 요청은 Stage 3A-1 `W_ad > 0` 코드 구현 진입 전 좁은 재확인이며 새 생산 런 0 건 · 원격 서버 접속 0 건.

## 대상 파일 및 고정 해시
- `scripts/coating_mpm_stage3a.py` (sha256 `22f63743cb78ed93f8ca25635385f3a78b1cab02f64610dafc5294bd1316eb88`)
- `scripts/test_coating_stage3a0_amendment_and_contact.py` (sha256 `e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c`)
- `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (v2)

## 좁은 재확인 질문 (R1–R5)
1. **R1 (`COAT3A1-P1-01` 격리 · `GS-1(1b)` 폴백 · 비회귀)**: `--run-contact-cal` 기본 `rc = 2` 격리 거부, `--evaluate-posthoc --adopt-gs1-1b-fallback` 의 `READY_STAGE3A1_MU50_36C_GS1_1B` 출력 + 원 r3 `3A0_HOLD` 영구 보존, `legacy_node` `test_coating_mpm_stage3a.py` 18/18 OK 및 활성 접촉 600걸음 비트 불변 확인.
2. **R2 (`COAT3A1-P2-01` · `P2-02` · `P2-04`)**: `GC-1` 95.5% 1단계 도약 거부 및 `sat_only_no_order_proof` 진단, `E0-1` `E0` 4팔 `max_Pi/E0 ≤ 3%` · 전 7팔 항등식 `≤ 1e-12` · `E0t` 감쇠비 `≥ 2.5` 검사, `MU00 FAIL → HOLD_POSTHOC` 라우팅, `evaluate_contact_cal_6arms` `all_complete` 요구 모두 `11/11 OK` (고치기 전 4건 실패/오류) 확인.
3. **R3 (`COAT3A1-P1-02` 해소)**: Stage 3A-1 초안 v2 §2-1 의 단일 `∂Ω_0` (정수 4-이웃 결손, `N_∂Ω0 = 100/132/200`, `s_p` 삭제) 및 `dt_eff = dt_CFL(c) / n_sub ≤ T_coh / 20` (`n_sub = max(1, ceil(20 * dt_CFL / T_coh))`) 규칙이 모든 등록 `(c, W*, σ_c)` 팔에서 `T_coh / dt_eff ≥ 20` 및 1-DOF 풀오프 일 오차 `≤ 1%` 를 만족하는지 확인.
4. **R4 (`COAT3A1-P2-03` · `P3-03`)**: `A_p` 33.33% 신장 한계(`+8.33%~+12.38%`) 명시, `T_AD1..T_AD7` (`T_AD2` 최악 끝단 `W*=1e-4`, `T_AD4` 활성 접촉 필수, `T_AD7` 미접촉 무인력) 보강, 및 `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` 내 미치환 `<<sha:...>>` 0 건 · 위생 위반 0 건 확인.
5. **R5 (최종 판정)**: Stage 3A-1 `W_ad > 0` (`GS-1(1b)` `legacy_node` · `MU50` 36c 기준) 의 `T_AD1..T_AD7` 시험 먼저 구현 단계 진입 **GO / HOLD** 판정.
