# agy 반박 요청서 — COAT3A1-IMPL-1209 (코팅 Stage 3A-1 `W_ad > 0` `T_AD1..T_AD7` 구현 및 `COAT3A1-R2` 처분 검증)

- **요청 ID**: `COAT3A1-IMPL-1209`
- **선행 근거**: `COAT3A1-R2-1209` (`docs/reviews/agy_review_coat3a1_r2_20261209.md`, 조건부 GO · P1=0, P2=1, P3=2 · Antigravity 표지 · Codex verified 아님), Stage 3A-1 사전등록 v2 (`docs/reviews/coating_stage3a1_prereg_draft_20261209.md`).
- **결과 0 건 · 실행 0 건**: 본 요청은 Stage 3A-1 `W_ad > 0` 코드 구현(`C3-07`, `T_AD1..T_AD7`) 및 `COAT3A1-R2-P2-01` / `R2-P3-01..02` 반영에 대한 독립 반박 리뷰이며, `hit2` 생산 런 **0 건** · 원격 접속 **0 건**.

## 대상 파일 및 고정 해시
- `scripts/coating_mpm_stage3a.py`: sha256 499d701443a429587ae5838135eb608ea52eb5224e5785f5037ca449029a77c5
- `scripts/test_coating_stage3a1_adhesion.py`: sha256 2f7314b208b873f0bd646a2b33717e6f26ecba998a5b0b6ce55790afd37e80e2 (시험 먼저: 구현 전 1 실패 + 7 오류 → 구현 후 `8/8 OK` · 기존 `test_coating_stage3a0_amendment_and_contact.py` `11/11 OK` + `test_coating_mpm_stage3a.py` `18/18 OK`, `-W default` 경고 0)
- `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`: sha256 4f5a071bbb6633ae701549058ba15ea2aa1cbda36b064a600832f5e751ce4979

## 검증 질문 (Q1–Q6)
1. **Q1 (`COAT3A1-R2-P2-01` · `R2-P3-01..02` 닫힘)**:
   - 초안 v2 L70–71 의 4숫자가 실제 `dt_eff = dt_CFL / n_sub` 심플렉틱 오일러 정확 KE-일 값(`+0.12% · +0.03% · +0.19% · +0.42%`)으로 정정되고 `T_AD2` 에 정확 KE-일/사다리꼴 식이 명시되었는지 확인.
   - `legacy_node` 의 `contacted_p` 단일 조건(`δ_p ≤ 0`), 전역 `dt_eff = dt_CFL / n_sub` 고정, `--check-contact-cal` `particle_am_status = "QUARANTINED_COAT3A1_P1_01"`, `evaluate_contact_cal_6arms` 키 누락 시 `CONTACT_CAL_HOLD` 반환 확인.
2. **Q2 (`T_AD1` 비회귀 및 `T_AD5` 경계 집합)**: `W_ad = 0.0` 에서 12c `MU50` 활성 접촉 600걸음이 `afd05b631` 과 비트 완전 일치하는지, `compute_boundary_set_and_area` 가 `18/24/36c` 에서 `100/132/200` 및 `Σ A_p == 2π R_SE` (`< 1e-14`) 를 만족하는지 확인.
3. **Q3 (`T_AD2` · `T_AD3` · `T_AD7` 점착 법칙 건전성)**:
   - `run_1dof_cohesive_pulloff` 가 등록 36c 최악 팔들에서 `dt_eff` 시 `|rel_err_ke_work| ≤ 1%`, `n_sub = 1` 미분할 시 `> 1%` 실패 반례를 재현하는지 확인.
   - `eval_bilinear_cohesive_step` 의 부분 손상 제하–재부하에서 `ΔD_p ≥ 0` · `ΔD_coh ≥ 0` · 파단 뒤 재치유 0 · `D_coh == A_p W_ad` 정확 보존 확인.
   - 미접촉 경계 입자(`contacted_p == False`, `0 < δ_p < δ_c`) 에서 `T_n == 0` 엄격 단언 확인.
4. **Q4 (`T_AD4` · `T_AD6` 활성 접촉 MPM 확장 장부 및 날 점착 0)**:
   - 실제 활성 접촉 12c `W_ad > 0` 런에서 `active_coh_particles_max > 0`, `max_E_coh + cum_D_coh > 0`, 확장 장부 항등식 잔차 `≤ 1e-12`, `sum_pos_st1/blade/st2 == 0`, `d_coh_sign_ok == True`, `min_j_bn >= 0` (날–SE 점착 0) 확인.
5. **Q5 (`build_stage3a1_specs` · `--check-stage3a1` 및 잠재 결함 탐색)**: 11팔 전부가 `GS-1(1b)` (`legacy_node`, `mu = 0.5`, `T_coh / dt_eff >= 20`) 를 충족하는지, 그리고 `W_ad > 0` 풀오프/장부/시간적분(예: `DWELL`→`RELEASE`→`HOLD_FREE` 전이, `Π` 에너지 생성 상한)에 숨은 결함이 없는지 검토.
6. **Q6 (판정)**: Stage 3A-1 `W_ad > 0` 코드 구현 승인 및 11팔 `hit2` 실행 블록/발사 준비 진입 **GO / 조건부 GO / HOLD** 판정.
