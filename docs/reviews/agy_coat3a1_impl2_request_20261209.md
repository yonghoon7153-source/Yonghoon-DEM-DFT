# agy 반박 요청서 — COAT3A1-IMPL2-1209 (코팅 Stage 3A-1 `W_ad > 0` 실행기·영수증·판정기 좁은 재확인)

- **요청 ID**: `COAT3A1-IMPL2-1209`
- **유형**: **좁은 재확인** (앞 회차 `COAT3A1-IMPL-1209` 에서 점착 물리 커널 부분 A 는 P1 = 0 건전 확인 완료; 본 요청은 HOLD 사유 `P1-01..03` 과 권고 `P2-01..03` · `P3-01..02` 의 해소 및 비회귀만 집중 검증).
- **선행 근거**: `COAT3A1-IMPL-1209` (`docs/reviews/agy_review_coat3a1_impl_20261209.md`, HOLD · P1=3, P2=3, P3=2 · Antigravity 표지 · Codex verified 아님), Stage 3A-1 사전등록 v2 (`docs/reviews/coating_stage3a1_prereg_draft_20261209.md`).
- **결과 0 건 · 실행 0 건**: `hit2` 생산 런 **0 건** · 원격 접속 **0 건** · 공유 기록 3 종 무변경.

## 대상 파일 및 고정 해시
- `scripts/coating_mpm_stage3a.py` (`150,232 B`): sha256 e2783fb8578b0b7f8d096feb18d7e49aa915eb513ddb3bdbe4078e1241900a38
- `scripts/test_coating_stage3a1_adhesion.py` (`26,187 B`): sha256 cc57f25eacb5b0b36e5bf1510ebbfa65f23bf168fe4de9b6125c0d92a591399a (시험 먼저: 구현 전 13건 중 5 실패 + 1 오류 → 구현 후 `13/13 OK` · 기존 `test_coating_stage3a0_amendment_and_contact.py` `11/11 OK` + `test_coating_mpm_stage3a.py` `18/18 OK`, `-W default` 경고 0)
- `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (`21,095 B`): sha256 05a8f4679a208ae9e4f7aa46533daef9c4e4b609918778c42b5753285a3a5b54

## 좁은 재확인 항목 (R1–R6)
1. **R1 (`COAT3A1-IMPL-P1-01` 해소)**: `run_single_disk_steps` 의 `adhesion.T_coh_over_dt_eff` 가 `w_ad == 0.0` 에서 `None` 으로 직렬화되고, `_run_one_worker` 가 `allow_nan=False` 로 `w_ad = 0.0` (Stage 3A-1 `W0` 및 기존 Stage 3A-0 팔) 영수증을 크래시 없이 기록·재로드하는지 확인.
2. **R2 (`COAT3A1-IMPL-P1-02` 해소)**: `_run_one_worker` 가 `sigma_c`, `registration`, `study_scope` 를 `run_single_disk_steps` 에 정확히 전달하고, `SC10` 팔(`S3A1_C36_MU50_W1e3_SC10`)이 `sigma_c = 0.04 (1.0 σ_y)` 및 정확한 `n_sub` (`36c: 2`, `12c: 3`) 로 실행되며, 실행 뒤 `spec ↔ receipt` 불일치 시 fail-closed `RuntimeError` 로 차단하고, 캐시 스킵도 `w_ad/sigma_c/contact_mode/n_sub` 일치를 검사하는지 확인.
3. **R3 (`COAT3A1-IMPL-P1-03` · `P2-01` 해소)**:
   - `run_single_disk_steps` 영수증이 `HOLD_FREE` 끝(`theta_react_hold_free_end_deg`, `theta_gap_hold_free_end_deg`, `theta_react_hold_free_end_comp_only_deg`, `L_c_theta_hold_free_end`, `L_c_jn_hold_free_end`) 및 꼬리 창 `last ceil(5 T_1 / dt_HF)` 중앙값(`theta_react_hold_free_tail_median_deg`, `theta_gap_hold_free_tail_median_deg`, `L_c_theta_hold_free_tail_median`, `L_c_jn_hold_free_tail_median`)을 기록하며, 지지 집합 정의(`compressive_am_nodes_union_active_cohesive_particles`)가 사전등록 v2 §2-3 및 코드에 일치하는지 확인.
   - `post_dwell_history` 의 `active_coh_particles` · `e_coh` · `intact_bonded_particles` 및 `classify_separation_from_history` 가 순수 인장 부착(`am_jn_sum == 0`, `active_coh_particles > 0` 또는 `intact_bonded_particles > 0`)을 `ATTACHED` 로 유지하면서, `W_ad = 0` 및 Stage 3A-0 T6 와 100% 호환되는지 확인.
4. **R4 (`COAT3A1-IMPL-P2-02` · `P2-03` 해소)**:
   - `evaluate_gate_gl` 이 `d_coh_sign_ok == False`, `cum_D_coh < 0`, `max_identity_rel_residual > 1e-12` 를 FAIL 차단하는지, `W_ad > 0` 및 Stage 3A-1 스펙이 `STAGE3A1_REGISTRATION`/`STAGE3A1_STUDY_SCOPE` 를 기록하고 Stage 3A-0 기본 실행(`W_ad = 0`)은 `REGISTRATION`/`STUDY_SCOPE` 를 유지하는지 확인.
   - `evaluate_stage3a1_suite` 및 CLI `--evaluate-stage3a1` / `--run-stage3a1` 가 5관문(`G1-NEG`, `G1-LEDGER`, `G1-SIGMA` + `SC10` 위조 차단, `G1-H`, `G1-MONO`)과 이중 `Λ_jn`/`Λ_θ` 를 fail-closed 판정하는지 확인.
   - `test_T_AD1` 의 `afd05b631` 기준 해시 고정(d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57) 및 12c 전주기(`PINCH → DWELL → RELEASE → HOLD_FREE`) 실 실행 시험 확인.
5. **R5 (`COAT3A1-IMPL-P3-01` · `P3-02` 및 비회귀)**:
   - `eval_bilinear_cohesive_step` / `_bilinear_traction_only` 의 `w_ad < 0` · `sigma_c <= 0` 명시 `ValueError`, `CODE_FILES_TO_HASH` 3파일 추가, 사전등록 v2 L10/L18/§2-3 정합 확인.
   - `afd05b631` 대비 `W_ad = 0` 활성 접촉 12c 600걸음 비트 완전 일치 및 3개 시험 모음(`13 + 11 + 18 = 42/42 OK`, `-W default` 경고 0) 비회귀 확인.
6. **R6 (판정)**: Stage 3A-1 `W_ad > 0` 구현 승인 및 11팔 `hit2` 실행 블록 작성·발사 준비 진입 **GO / 조건부 GO / HOLD** 판정 (최종 `hit2` 발사 GO 및 DFT 사전 알림은 1저자 몫).
