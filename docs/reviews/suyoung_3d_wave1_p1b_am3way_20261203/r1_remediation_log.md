# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-03 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · 종결 `R1-02/08/09`, 잔여 7건)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R3 최종 Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R3` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R3 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A-R2 처분 | Round 1A-R2 잔여 결함 요약 | Round 1A-R3 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **OPEN · P0** (Wave 1B) | 비정렬(`0.20 dx` 이동·임의 회전·실제 `seed=101`) 무변형 구 접촉에서 강체 vs 점군 차이 `0.169–0.285` (`>0.03`) | **정합 3D 이차 B-spline(`N_2`) 서브셀 점유율 연산자**(`COMMON_CONTACT_OPERATOR_ID = "common_occ05_bspline2_subcell_dx2"`): 변형 MPM 점군은 `_deposit_bspline2_sub_occ`(`dx/2` 서브셀 `N_2` 분배), 강체 구는 `2×2×2` 체적구적+동일 3-tap `[1/8,3/4,1/8]` `N_2` 합성(`_deposit_rigid_spheres_sub_occ`), 양측 동일 `occ_tot >= 0.5` 분할. `6c/8c` 정렬·`0.20 dx` 이동·3D 회전·실제 `seed=101` 구 접촉에서 강체·점군 차이 **`<= 0.00213`** (`0.03` 대비 `14×` 여유), `0.25 µm` 간극 양측 **`0.00000`**, `0.65 dx` 간극 `< 0.007` (`test_r1_01_*` PASS) | **FIXED_FOR_R1A_R3** | `OPEN_WAVE1B_GPU`: Wave 1B 3-Way 실측 비교 |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **OPEN · P1** (Wave 1B 판독) | `--r-asr` 단독 지정 시 `rc=0`·`r_gb=0` 반환; 양수+`-1` 혼합 SE 점 ID 저장본 통과; `--downsample 0`이 `1`로 보정 | `compute_voxel_metrics_and_tau2` 및 `analyze_saved_state_npz`에서 ① `(r_asr is None) != (sigma_bulk is None)` 및 `r_gb+r_asr` 중복 지정 `ValueError` 거부; ② `downsample` 엄격 양의 정수(`>= 1`, 불리언/0/음수 거부); ③ 복셀 집계 전 `se_grain_ids_pts` 전수 음수(`<0`)·길이·정수형 검사 후 즉시 거부 (`test_r1_03_*` PASS) | **FIXED_FOR_R1A_R3** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **OPEN · P2** (후막 표) | 표 생성기의 `114.4444`/`0.67558` 입력이 수치 검산기(`114.4445`/`0.675585`)와 정밀도 불일치 | `r1_blueprint_v2_vram_table.py`와 `r1_blueprint_v2_numbers.py`의 시나리오 입력(`114.4445, 202.6753, 165.8253, 270.2337, 221.1003, 0.675585`)을 완전 동기화하고 각 목표 행(`3/6/8 mAh/cm²`)의 실제 목표에 대해 `target_feasible_both=True` 출력·빈 디렉터리 단독 실행과 `--repo` 실행 바이트 일치 검증 | **FIXED_FOR_R1A_R3** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **OPEN · P1** (Stage 4) | Stage 4가 `max_unload_steps=899` 예산에서 900스텝 실행 후 `detached=True, U4=True` 승인 | 공통 서브스텝 예산 클리핑 `compute_next_unload_substep_count` 도입 및 Stage 4 제하 루프를 스텝 단위(`step_inc=n_sub_u, req_units=detach_frames*sub_n, extra_units=detach_extra_steps`)로 통일. 두 드라이버 모두 `899 → detached=False, U4=False`, `900 → detached=True, U4=True` (`test_r1_05_stage4_exact_step_budget_899_rejected_900_accepted` PASS) | **FIXED_FOR_R1A_R3** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **OPEN · P1** (Wave 1B) | `SELECT_3WAY`가 후보=기준 `full_mpm`, 문자열 `"false"` U4, 다른 물리 격자, `cand_vhalf` 10배/누락 유지시간을 `GO` 처리 | `evaluate_3way_selection_verdict`에 ① 후보 열거값 `{"hard_rigid", "hertz_rigid"}` 및 후보≠기준 강제; ② `u4_real_load_verified is True`·`nonfinite_count == 0`(비불리언 int) 엄격 검사; ③ 전 3팔 `dx_um`·`vox_grid[:2]` 격자 정합 검사; ④ `cand_vhalf`의 `t_hold_phys` 필수 존재 및 `<= 0.5%` 정합 검사 추가 (`test_r1_06_*` PASS) | **FIXED_FOR_R1A_R3** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (Wave 1B) | 정련 팔 누락, `6→4c`, `1e-6 dx` 이동, 음수 `τ²`, 상이한 유지 물리시간을 `GO` 처리 | `evaluate_grid_and_shift_sensitivity`에 ① 정련(`6→8c`)·이동(`0→0.5 dx`) 두 비교 팔 모두 필수 결속; ② 정확한 등록 해상도(`6→8c`, 엄격 증가) 및 이동 벡터(`(0.5,0.5,0.5)`) 검사; ③ 전 3팔 마찰·목표압력·속도·`t_hold_phys`·QC 정합 검사; ④ 비양수 `τ² <= 0` 즉시 `HOLD` 추가 (`test_r1_07_*` PASS) | **FIXED_FOR_R1A_R3** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **OPEN · P2** (선정 경계) | 이진 부동소수 오차로 `0.69000/0.68000`은 `GO`, `0.71000/0.70000`은 `FAIL` 비대칭 처분 | `evaluate_3way_selection_verdict` 및 `evaluate_grid_and_shift_sensitivity`의 모든 절대/상대 허용폭 엄격 `<` 비교를 `decimal.Decimal(str(...))` 정확 십진 연산으로 교체 → 두 사례 모두 정확히 `ΔΦ = 0.01000` 동률 거부, `0.68999/0.68000`만 통과 (`test_r1_06_*` PASS) | **FIXED_FOR_R1A_R3** | 지속 준수 |
| **인계 위생/격리** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 전달 4파일·Git 변경 전체 `HYGIENE_HITS=0`, `CRLF=0`, 빈 디렉터리 단독 실행 일치 유지 | **CLOSED_PRE_GPU** | — |

---

## 1. 재현 명령 (로컬 CPU · GPU 불필요)

```bash
python3 -m unittest -v scripts/test_suyoung_3d_stage4_dev.py scripts/test_suyoung_3d_am_benchmark.py
python3 scripts/suyoung_3d_am_benchmark.py SELECT_3WAY --help
python3 scripts/suyoung_3d_am_benchmark.py ANALYZE_STATE --help
python3 scripts/suyoung_3d_am_benchmark.py RUN_3WAY --help
```

---

## 2. Wave 1B 투입 전 고정 매트릭스 (`PRE_GPU_GO` + GPU 해제 후 실행)

1. **기본 3-Way 선정 매트릭스 (`20×20×18 µm`, `6c`, `seed=101`, `--grid-origin-shift 0.0`, `--save-state .npz` 필수)**:
   - `μ_AM_SE = 0.0` 및 `μ_AM_SE = 0.25` 각각에서 Model ①(`hard_rigid`), Model ②(`hertz_rigid`), Model ③(`full_mpm`) + 각 후보의 반속 짝(`--platen-mach 0.005`)을 동일 패킹으로 실행.
   - 종료 후 `SELECT_3WAY` CLI로 자동 판정 (`|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|Δ(A_real/A_AM)| < 0.03`, `|Δτ²|/τ² < 0.05`, 반속 `|ΔΦ|/Φ < 0.01`, `KE/W_ext < 0.01`, `ds=1`, 공통 접촉 연산자, `se_grain_ids_valid=True`).
2. **격자 정련 & `0.5 dx` 원점 이동 대조 (`R1-07`)**:
   - 동일 패킹(`seed=101`)에서 `6c (shift=0.0)` vs `8c (shift=0.0)` 및 `6c (shift=0.5)` 대조 실행, `evaluate_grid_and_shift_sensitivity` 허용폭(`6c→8c`: `ΔΦ<0.01, Δf_AM<0.05, ΔA<0.03, rel_τ²<0.10`; `0.5 dx 이동`: `ΔΦ<0.005, Δf_AM<0.03, ΔA<0.02, rel_τ²<0.05`; 비관통·미수렴 시 즉시 `HOLD`) 적용.
3. **입계 저항 분리 사후 검증 (`R1-03` / `R1-10`)**:
   - 저장 `.npz`에 `ANALYZE_STATE --r-gb 0` 및 `--r-asr <Ω·m²> --sigma-bulk <S/m>` 실행으로 동일 형상·물리 면저항 기준 정련 비교 수행.
