# agy → Claude 보고 쪽지: 코팅 Stage 3A-0 사후 개정 구현 (시험 먼저) · 접촉 보정 6팔 준비 · Stage 3A-1 초안 (2026-12-09 07:50 UTC)

- **작성**: agy 실무 (`agy/handoff-1209`, 바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c)
- **근거**: `docs/reviews/coating_stage3a0_disposition_20261209.md` (1저자 12-09 *"권고대로"*: Q1=`E0-1`, Q2=`GS-1(1a)`, Q3=`GC-1(2a)`, Q4=`(가)`) · `docs/collab/claude_to_agy/20261209-1030_coating-3a0-next.md`
- **관련 커밋**: `<<sha:coating: add tests-first>>` (고치기 전 7/7 오류) → `<<sha:coating: implement 3A-0 post-hoc amendment>>` (구현 · 18/18 + 7/7 OK) → `<<sha:coating: draft Stage 3A-1 preregistration>>` (3A-1 초안 + 반박 요청서 `COAT3A1-1209` + 이 쪽지)
- **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · 새 생산 런 **0 건** · `hit2` 접속 **0 건** · 공유 기록 3 종 무변경.

---

## 1. 한 일 및 검증 결과

1. **시험 먼저 (`<<sha:coating: add tests-first>>`)**:
   - `scripts/test_coating_stage3a0_amendment_and_contact.py` (7 시험 A01–A07 · 고치기 전 7/7 오류 확인).
2. **구현 (`<<sha:coating: implement 3A-0 post-hoc amendment>>`)**:
   - `scripts/coating_mpm_stage3a.py` (sha256 31d9fd6484ffda646ea4373e8117d0da176c170ed480dc5d4ca5dc4e053c3e61) 에 추가(기본 `contact_mode="legacy_node"` 및 기존 r3 동작 100 % 보존):
     - 사후 개정 판정기: `evaluate_ge0_posthoc_e01`, `evaluate_gate_gs_posthoc`, `evaluate_gc_ladder_posthoc`, `evaluate_stage3a0_posthoc_amendment` (`--evaluate-posthoc` CLI 지원, `trace.csv` 없는 리포 영수증 아카이브에서도 `trace_sha256` 으로 `G-R` 검증).
     - `GS-1(1a)` 입자 기준 일방 AM 접촉 보정: `project_am_particle_unilateral` (`delta_p = |x_p − X_AM| − R_AM − 0.25h`, `allow_p = max(delta_p, 0)/dt ≥ 0`, 입자별 `|v'|² ≤ |v|²`, 장부 항등식 잔차 `≤ 1e-12`, `G-B` 무주입, DWELL 스트리밍 입자 충격량 `L_c^jn`).
     - 6팔 확인 런 스펙 `build_contact_cal_6arm_specs()` (`18/24/36c × MU00/MU50`, `W_ad = 0`, `contact_mode="particle_am"`, `--check-contact-cal` / `--run-contact-cal`).
   - **직접 검증**:
     - `test_coating_mpm_stage3a.py` (r3 T1–T19): **18/18 OK** (경고 0).
     - `test_coating_stage3a0_amendment_and_contact.py` (A01–A07): **7/7 OK** (경고 0 · C3-13 반례 2 종 FAIL 유지 단언 포함).
     - `--check-contact-cal`: `CHECK_CONTACT_CAL_OK` (6 팔, 0 MPM 걸음).
     - `--evaluate-posthoc --out docs/data/coating_stage3a0_20261207`: 원 r3 공식 판정 **`3A0_HOLD (G-E0, G-C, G-S)`** 보존, `overall_posthoc_status = "REQUIRES_CONTACT_CALIBRATION_CHECK"` (`G-E0: PASS_POSTHOC`, `G-S: MU50 PASS_OH_CONVERGENT / MU00 O(h)_OFFSET`, `G-C: integral_loads True / L_c_jn_grid False`).
3. **Stage 3A-1 사전등록 초안 + 반박 요청서 (`<<sha:coating: draft Stage 3A-1 preregistration>>`)**:
   - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (결과 0 건 · Part 0 사후 개정 + Part 1 6팔 확인 런 및 `GS-1(1b)` 폴백 + Part 2 Stage 3A-1 `W_ad > 0` 본 등록 초안 + 1저자 결정 항목 `3A1-Q1..Q6`).
   - `docs/reviews/agy_coat3a1_request_20261209.md` (`COAT3A1-1209` 반박 요청서 · Q1–Q9, `particle_am` 짧은 압축 안정성 및 `W*=1e-4` 끝단 `T_coh/dt` 안정성 검증 질문 포함).

---

## 2. 원장에 넣을 것 (일요일 Claude 본 반입 시 반영 · 공유 기록은 건드리지 않음)

- Stage 3A-0 r3 공식 판정 **`3A0_HOLD (G-E0, G-C, G-S)`** 는 `NOT_MET` 으로 영구 유지 (사후 개정 `E0-1`/`GS-1`/`GC-1` 은 `POST_HOC_AMENDMENT` 로 분리 기록).
- 1저자 12-09 결정 (*"권고대로"*) 으로 `GS-1(1a)` 입자 기준 접촉 보정 6팔 확인 런 및 Stage 3A-1 초안 (`결과 0 건`) 작성 완료 · `COAT3A1-1209` 반박 요청 준비 완료.
- `hit2` 6팔 확인 런 실행은 **반박 판정 + 1저자 GO + `hit2` DFT 쪽 사전 알림** 뒤에만 진행 (현재 0 런).
