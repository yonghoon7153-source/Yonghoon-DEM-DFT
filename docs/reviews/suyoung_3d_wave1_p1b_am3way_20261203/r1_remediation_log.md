# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A / R1A-R2 / R1A-R3`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-04 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · `3/10 CLOSED_PRE_GPU`: `R1-02/08/09`)
  - `XCTFREE-3DMPM-R1A-R3` (`PRE_GPU_HOLD` · 리뷰 커밋 `aec0428c9`, 기준 커밋 `1cb3f90bd63328478f4779d48349c4377a1b60a1` · `6/10 CLOSED_PRE_GPU`: `R1-02/04/05/08/09/10`, 잔여 4건 `R1-01/03/06/07` + 인접 P2 3건)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R4 최종 Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R4` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R4 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A-R3 처분 | Round 1A-R3 잔여 결함 요약 | Round 1A-R4 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **OPEN · P0** (Wave 1B) | `8c`·`0.25 dx (=0.03125 µm)` 간극에서 이진 `occ_am+occ_se>=0.5` 문턱 불연속 및 강체 이중 블러로 강체 `0.75570` vs 점군 `0.54478` (`Δ=0.21092 > 0.03`) | **분산 정합 3D `N_2 + [1/4,1/2,1/4]` + 립시츠 연속 Co-Area(Cauchy-Crofton) 접촉 연산자**(`COMMON_CONTACT_OPERATOR_ID = "common_coarea_bspline2_subcell_dx2"`): 강체 구에 분산 정합 `[3/32,13/16,3/32]`(`h²/16 + 3h²/16 = h²/4 = N_2`) 적용 후 양상 공통 `[1/4,1/2,1/4]` 평활·중앙 대역 `[0.25,0.75]` Co-Area 적분 및 `[0.38,0.88]` 외측 SE 램프 적용. `8c` `seed=101` `0.25 dx` 간극 차이 **`0.00989`** (`0.21092 → 21×` 감소), `6c/8c` 정렬·`0.20 dx` 이동·`37°` 회전·부분 껍질·`seed=101` 전 62개 대조 최대 차이 **`0.01310 < 0.03`**, `0.25 µm` 간극 양측 **`0.00000`** (`N_2` 단위분할은 내부/주기 스텐실 한정 명시) | **FIXED_FOR_R1A_R4** | `OPEN_WAVE1B_GPU`: Wave 1B 3-Way 실측 비교 |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **OPEN · P1** (Wave 1B 판독) | CLI에서 명시 `--r-gb 0`과 `--r-asr --sigma-bulk` 동시 지정 시 `rc=0`·`0.700000` 채택; 인접 P2: `(0, 2³²)` ID가 `int32` 축소로 충돌 | `ANALYZE_STATE --r-gb`·`analyze_saved_state_npz`·`compute_voxel_metrics_and_tau2`의 기본값을 `r_gb=None`으로 분리해 **명시 `--r-gb 0`과 물리 쌍 동시 지정 시 양쪽 인자 순서 모두 `ValueError` 거부**(`--r-gb 0` 단독 `1.000000`, 물리 쌍 단독 `0.700000` 유지). 인접 P2: `_validate_nonneg_int64_grain_ids` + 전 경로 `int64` 보존(`uint64 > int64.max` 거부)으로 `(0, 2³²)` `int64`/`uint64` NPZ 왕복에서 `0.700000` 정확 보존 | **FIXED_FOR_R1A_R4** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 후막 표·수치 검산기 입력 정밀도 및 빈 디렉터리 단독 일치 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 두 드라이버 `899/900` 제하 경계·재접촉 검출 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **OPEN · P1** (Wave 1B) | 정속 Hertz `e=0.25` vs 반속 `e=0.50`, 반속 가압 감쇠 `ζ=0.02`, 최상위 `grid/dx`와 `voxel_load` 내부 모순을 `GO` 처리; 인접 P2: 유지시간 `+0.5%` 닫힌 경계 | `evaluate_3way_selection_verdict`에 ① 동종 모델 접촉 상수(`hertz_e_rest`, `beta_pos`)·전 3팔 감쇠(`damp_load_dev_zeta`, `damp_unload_zeta`)·입경(`d_am_um`, `d_se_um`)·실속도 `v_wall` 반속비 검증 추가; ② `_check_arm_grid_internal_consistency`로 팔 내부 `grid/dx_um` vs `voxel_load.vox_grid/dx_um` 모순 차단; ③ 인접 P2: `_dec_rel_le` 십진 교차곱 `<= 0.005`로 `0.100000` vs `0.100500` 정확 수용(`0.100510` 거부) | **FIXED_FOR_R1A_R4** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (Wave 1B) | 실제 `6c (120×120/0.166667)`에 표지만 `8`을 붙이거나 `voxel_load` 격자·`grid_origin_shift_dx`를 삭제해도 `GO` 처리 | `evaluate_grid_and_shift_sensitivity`에서 ① 전 3팔에 `_check_arm_grid_internal_consistency`를 적용해 실제 solver/voxel 격자·`dx_um`·`box_um`·`d_se_um`과 등록 해상도(`6c→8c` 엄격 정련) 대조; ② `_parse_explicit_receipt_shift_dx`로 영수증의 명시적 3성분 `grid_origin_shift_dx` 필수 요구(`None`/결측 거부); ③ 감쇠·접촉상수 정합 및 유지시간 십진 `<= 0.005` 적용 | **FIXED_FOR_R1A_R4** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 저장 관측량 엄격 십진 `<` 문턱 유지(+ 유지시간 닫힌 `<= 0.005` 십진 교차곱 보강) | **CLOSED_PRE_GPU** | 지속 준수 |
| **인계 위생/격리/신원** | **CLOSED_PRE_GPU** | 인접 P2: 청사진 구 핀 `948f00309`·`33/33` 잔존 | 청사진 투입 표·핀·시험 수·`R1-01` 실측 적용범위를 최신 `R1A-R4` 커밋에 전수 동기화 (`HYGIENE_HITS=0`, `CRLF=0`) | **FIXED_FOR_R1A_R4** | — |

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
