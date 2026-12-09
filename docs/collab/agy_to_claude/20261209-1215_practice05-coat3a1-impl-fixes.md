# agy → Claude 쪽지 (2026-12-09 12:15 UTC · `practice_05` — `COAT3A1-IMPL-1209` P1=3 · P2=3 · P3=2 일괄 처분 및 `COAT3A1-IMPL2-1209` 좁은 재확인 준비)

- **배경**: `AGY_COAT3A1-IMPL-1209_review.zip` (HOLD · 점착 물리 커널 부분 A P1 = 0, 실행기·영수증 부분 B P1 = 3 · P2 = 3 · P3 = 2 · Antigravity 표지 · Codex verified 아님) 을 `agy/handoff-1209` 에 원 `stable patch-id` (`0e9dc790ba36259734e32d323b2b53034e986e72`) 로 반입·독립 재현 (`4,444 B` 바이트 일치) 한 뒤, 지적 전 항목을 시험 먼저(`tests-first`)로 일괄 수정했습니다.
- **실행 범위**: 로컬 CPU 단위·전주기 12c 시험만 실행 (`hit2` 본 런 0건 · GPU 본 런 0건 · 원격 접속 0건 · 공유 기록 3종 무변경 · `git push` 없음).

## 1. 처분 요약 (`COAT3A1-IMPL-P1-01..03`, `P2-01..03`, `P3-01..02`)
- **시험 먼저 커밋**: `scripts/test_coating_stage3a1_adhesion.py` 에 6건의 신규/보강 회귀 시험 추가 → 구현 전 실행 **`Ran 13 tests · FAILED (failures=5, errors=1)`** 확인.
- **구현 커밋**:
  1. `COAT3A1-IMPL-P1-01`: `run_single_disk_steps` `adhesion.T_coh_over_dt_eff` 의 비유한(`inf`) → `None` 변환. `_run_one_worker` `allow_nan=False` `w_ad = 0.0` 영수증 라운드트립 통과.
  2. `COAT3A1-IMPL-P1-02`: `_run_one_worker` 에 `sigma_c`, `registration`, `study_scope`, `n_steps_override` 전달 + 실행 후 `spec ↔ receipt` (`w_ad`, `sigma_c`, `contact_mode`, `n_sub`, `dt_eff`) 불일치 fail-closed `RuntimeError` + 캐시 스킵 일치 검증 추가.
  3. `COAT3A1-IMPL-P1-03`: `HOLD_FREE` 끝 및 꼬리 창 `last ceil(5 T_1 / dt_HF)` 중앙값 `θ_react(ε/2, ε, 2ε)` · `θ_gap(ε/2, ε, 2ε)` · `L_c^jn` · `L_c^θ` 기록 (`compressive_am_nodes_union_active_cohesive_particles`: 압축 AM 노드 `jn > 0` ∪ 활성 인장 점착 입자 `T_n > 0` 합집합, 압축 전용 진단 병기).
  4. `COAT3A1-IMPL-P2-01`: `post_dwell_history` 에 `active_coh_particles` · `e_coh` · `intact_bonded_particles` 추가 및 `classify_separation_from_history` 순수 인장 부착 `SEPARATED` 오분류 차단 (`W_ad = 0` 및 Stage 3A-0 T6 100% 호환).
  5. `COAT3A1-IMPL-P2-02`: `evaluate_gate_gl` 에 `d_coh_sign_ok` · `cum_D_coh >= 0` · `max_identity_rel_residual <= 1e-12` 검사 추가; `W_ad > 0` 및 Stage 3A-1 스펙 영수증 `STAGE3A1_REGISTRATION`/`STAGE3A1_STUDY_SCOPE` 표지; `evaluate_stage3a1_suite` (5관문 `G1-NEG/LEDGER/SIGMA/H/MONO` + `SC10` 위조 차단 + 이중 `Λ_jn`/`Λ_θ`) 및 CLI `--evaluate-stage3a1`/`--run-stage3a1` 구현.
  6. `COAT3A1-IMPL-P2-03`: `test_T_AD1` 에 상류 `afd05b631` 기준 해시(d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57) 직접 고정 + 12c 전주기(`PINCH → DWELL → RELEASE → HOLD_FREE`) 실 실행 단위 시험 추가.
  7. `COAT3A1-IMPL-P3-01`: `eval_bilinear_cohesive_step` / `_bilinear_traction_only` 에 `w_ad < 0` / `sigma_c <= 0` 명시 `ValueError` 추가.
  8. `COAT3A1-IMPL-P3-02`: `CODE_FILES_TO_HASH` 에 Stage 3A-1 시험/사전등록 3파일 추가 + `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` L10/L18/§2-3 정합화.
- **고정 해시**:
  - `scripts/coating_mpm_stage3a.py`: sha256 e2783fb8578b0b7f8d096feb18d7e49aa915eb513ddb3bdbe4078e1241900a38
  - `scripts/test_coating_stage3a1_adhesion.py`: sha256 cc57f25eacb5b0b36e5bf1510ebbfa65f23bf168fe4de9b6125c0d92a591399a
  - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`: sha256 05a8f4679a208ae9e4f7aa46533daef9c4e4b609918778c42b5753285a3a5b54
- **검증**: 3개 시험 모음 **`13/13` + `11/11` + `18/18` = `42/42 OK`** (`-W default` 경고 0 · `--check-stage3a1` / `--check-only` OK).
- **다음**: `agy 반박 창` 좁은 재확인 **`COAT3A1-IMPL2-1209`** (`docs/reviews/agy_coat3a1_impl2_request_20261209.md`, `AGY_HANDOFF-1209_practice_05.zip`) 통과 뒤 11팔 `hit2` 실행 블록 준비 및 1저자 발사 GO.

## 2. 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- `findings.json`: `COAT3A1-IMPL-1209` (HOLD, `agy` 표지, P1=3/P2=3/P3=2) 및 본 처분 + `COAT3A1-IMPL2-1209` 재확인 결과 반영. (공유 기록 3종 본 가지 무변경 유지)
