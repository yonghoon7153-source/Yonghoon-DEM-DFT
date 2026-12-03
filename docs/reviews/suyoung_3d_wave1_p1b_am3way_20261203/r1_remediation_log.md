# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-03 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 33/33 PASS` (`test_suyoung_3d_stage4_dev.py` `17/17` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R2 Pre-GPU 보완 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`PRE_GPU_READY`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R2 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A 등급 | Round 1A 잔여 결함 요약 | Round 1A-R2 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **P0** (Wave 1B 차단) | 동일 `0.25 µm (1.5 dx)` 간극 구에서 강체 `0.00000` vs `full_mpm` `0.04981` (`>0.03`), 편평체 띠 면적 과대 | **공통 점유율·서브셀 관측 연산자**(`COMMON_CONTACT_OPERATOR_ID = "common_occ05_voxel_and_subcell_dx2"`, `occ_threshold=0.5`, 강체·변형 모두 동일 `dx/2` 서브셀 표본) 구현 + 실접촉(`a_real_physical_over_a_am`, `dx/2` 간극 `<=0.5 dx`)과 조대 복셀 인접(`a_real_voxel_adj_over_a_am`) 분리. `0.25 µm` 간극(`6c/8c`, `0/0.5 dx` 이동) 및 `0.65 dx` 간극 모두 강체·full **양측 `0.00000`**, 접촉 양성 대조 차이 **`0.00000`** (`test_r1_01_gap_zero_false_contact_rigid_vs_full_and_subvoxel_separation` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE1B_GPU`: Wave 1B 3-Way 실측 비교 |
| **R1-02** | **P1** (Wave 2) | 검증기가 스칼라 질량만 합산해 반대 속도 운동량·질량구배 보존 미검사 | `p2g_exact_sorted_apic_numpy` 및 `p2g_4slot_with_spill_numpy`를 `(mass, APIC momentum[3], grad[3])` 전수 합산으로 확장. 반대 속도(`+v/-v`), 랜덤 `C_mats`, 중복 ID, 입력 순열에서 `< 1e-13` 일치 및 손실 모드 누락 확인 (`test_r1_02_apic_momentum_grad_opposite_vel_duplicates_and_permutations` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **P0** (Wave 1B 차단) | 생산 경로가 전 SE 점 `gid=-1` 저장·미전달해 직렬 `0.7`이 `1.0`으로 왜곡; 셀 ID가 입력 순서 의존 | 초기화부터 고유 SE 입자 ID(`se_gid_pts = 0..n_se-1`, 색 필드 `se_fids_local`과 엄격 분리) 생성·전달·저장(`save_benchmark_state_npz` 음수 ID 거부), **순열 불변 다수결 셀 ID**(`assign_voxel_se_grain_ids_invariant`), `r_gb>0` 시 결측/음수 ID·`ds!=1` fail-closed 거부, `analyze_saved_state_npz` + CLI `ANALYZE_STATE` 및 물리 `R_ASR` 환산(`compute_dimensionless_rgb`) 구현 (`test_r1_03_production_se_gids_npz_roundtrip_order_invariance_and_asr_scaling` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **P1** (후막) | `H₀=220 µm (6.5129 < 8.0)`도 1-Li 플래그 통과; `80 wt%` 높이 `225.71/112.85` 오차; VRAM `z_pad` 6 vs 12 | `compute_areal_loading_budget`에 `meets_target_at_assumed_csp` 및 `target_feasible_both` 추가(`220 µm → False`), `80 wt% 6/3 mAh/cm²` 정확 높이 `228.8890 / 114.4445 µm` 정정, VRAM 표·스크립트에 `z_pad=6`(`21.67/18.06 GB`)과 벤치 `z_pad=12`(`21.72/18.11 GB`) 병기 (`test_r1_04_220um_target_attainment_and_80wt_exact_heights` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **P1** (Wave 1B 차단) | 20스텝 평균이 단발 `1 MPa` 재접촉 은폐; 안정 창 미완료 예산 종료도 `detached=True` | `frame_ptop_max_sub` 매 스텝 최대 압력 추적 + 공통 상태기계 `advance_unload_detach_state` 양 스크립트 적용. 단발 `0.001 GPa` 재접촉 즉시 포착(`recontact_after_detach=True, U4=False`), 안정 창 잔여 예산 종료 시 `detach_stabilization_complete=False, detached=False, U4=False` fail-closed (`test_r1_05_substep_recontact_pulse_and_incomplete_stabilization_rejected` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **P1** (Wave 1B 차단) | AM–AM 마찰 각운동량 잔차; 유지·분리창 물리시간 불일치; 주기 이음매 비대칭 회전 `1.25%` 내부 KE; 선정기 반속·NaN·결측 통과 및 CLI 미연결 | ① `hard_rigid`·`hertz_rigid` AM–AM 마찰에 **공유 작용점**(`alpha=r_a/(r_a+r_b)`, `ra_c=alpha*dist*n_ab`, `rb_c=-(1-alpha)*dist*n_ab`) 적용 → `|ΔL|<1e-13`, CPU 참조 `hard/hertz_am_am_pair_contact_numpy` 추가 및 `d<=R` 경계 일치; ② 유지·분리확인·안정창 부분 프레임 처리로 물리시간 `<0.1%` 정합; ③ `decompose_periodic_rigid_ke_numpy` 주기 전개 → `ke_int < 1e-24`; ④ `evaluate_3way_selection_verdict` 전수 fail-closed 강화(필수 `cand_vhalf`, 유한성, 결측 금지, 신원 일치, 유지시간 정합, 엄격 `<`) + CLI **`SELECT_3WAY`** 연결 (`test_r1_06_*` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **P1** (Wave 1B 차단) | `--grid-origin-shift` 인터페이스·영수증 부재; `6c/8c` 바닥 여유 물리 불일치; 관측별 허용폭 미정 | `RUN_3WAY --grid-origin-shift` + `prepare_shifted_3way_initial_state` 구현(물리 바닥 기준 `0.50 µm` 정수 셀 정합, 동일 `pack_sha256`·질량·초기높이 보존, JSON+NPZ 기록) + `evaluate_grid_and_shift_sensitivity` 및 Blueprint v2 관측별 허용폭·Wave 1B 매트릭스 고정 (`test_r1_07_*` PASS) | **FIXED_FOR_R1A_R2** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A 수용) | 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** (P2 표제) | 도식 53행 `'실측 소요시간 기준'` 불일치 | Blueprint v2 53행을 본문과 동일하게 `'미측정 외삽'`으로 정정 | **FIXED_FOR_R1A_R2** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **P2** | 파동속도비 vs 시간간격비, 물리 `R_ASR` vs 무차원 `r_gb`, 등록 `<` vs 청사진 `≤` 불일치 | Blueprint v2 표에 `c_p/c_SE=1.33282`와 `dt/dt_SE=0.750288` 병기, `r_gb = R_ASR σ_bulk / Δx` 및 `7→14` 정련 예(`0.700` 보존 vs `0.823529` 표류) 명시, 등록 부등호 엄격 `<` 통일 | **FIXED_FOR_R1A_R2** | 지속 준수 |
| **인계 위생/격리** | **P2** | `wave1_diag_summary.json` 3개 불리언 누락; 전달 묶음 개인 경로 13건 및 미동봉 scratch 참조 | `wave1_diag_summary.json` 최상위에 `physics_result/stage3_go/three_dimensional_go: false` 추가; 전달 묶음 전체 개인 경로 `0건` 정화 및 빈 디렉터리 독립 실행 검증 | **FIXED_FOR_R1A_R2** | — |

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
