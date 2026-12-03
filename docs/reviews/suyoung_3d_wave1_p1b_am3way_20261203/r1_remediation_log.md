# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A / R1A-R2..R5`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-04 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · `3/10 CLOSED_PRE_GPU`: `R1-02/08/09`)
  - `XCTFREE-3DMPM-R1A-R3` (`PRE_GPU_HOLD` · 리뷰 커밋 `aec0428c9`, 기준 커밋 `1cb3f90bd63328478f4779d48349c4377a1b60a1` · `6/10 CLOSED_PRE_GPU`: `R1-02/04/05/08/09/10`)
  - `XCTFREE-3DMPM-R1A-R4` (`PRE_GPU_HOLD` · 리뷰 커밋 `873c61bac`, 기준 커밋 `e52397739725214a2b16f6823a4c404fbe896868` · `7/10 CLOSED_PRE_GPU`: `R1-03`·유지시간·청사진 종결)
  - `XCTFREE-3DMPM-R1A-R5` (`PRE_GPU_HOLD` · 리뷰 커밋 `5351a5510`, 기준 커밋 `4cea060fe661adde0cde48040476709b7af5496a` · `8/10 CLOSED_PRE_GPU`: `R1-06` 및 `R4-A04` 종결, 잔여 2건 `R1-01/07` + 비차단 P2 `R5-B01/02`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R6 최종 Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R6` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R6 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A-R5 처분 | Round 1A-R5 잔여 결함 요약 | Round 1A-R6 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **OPEN · P0** (`R5-A01`) | 추가 `[1/4,1/2,1/4]` 평활과 비대칭 램프 `[0.47, 0.90]`(중심 `0.685 > 0.50`)에 의한 패치 둘레 침식으로, `48`캡(`0.30`) vs `96`캡(`0.35`) 참 차이 `0.05`를 `8c`에서 `0.02699`(`GO`)로, `24`캡(`0.30`) vs `96`캡(`0.30`) 참 차이 `0.00`을 `0.03119`(`HOLD`)로 오판 | **무-추가블러 분산 정합 `N_2` + 대칭 `[0.35, 0.65]` 등방 Q1 유클리드 Co-Area 연산자**(`COMMON_CONTACT_OPERATOR_ID = "common_iso_sym_coarea_bspline2_subcell_dx2"`): 중복 `[1/4,1/2,1/4]` 접선 평활을 제거하고 `w_se = 0.50` 대칭 램프(`[0.35, 0.65]`, 1차 둘레 오차 `0`)를 적용. **분절 캡 대조(`fragment_gate` 8/8 일치)**: `48(0.30)` vs `96(0.35)` 차이 **`6c 0.04764 / 8c 0.05017`** (`HOLD`), `24(0.30)` vs `96(0.30)` 차이 **`6c 0.00437 / 8c 0.00078`** (`GO`), `6c 0.5 dx` 이동 동일(`0.04764 / 0.00437`). **검증 유효 패치 지름 범위 고정**: `d_cap >= 0.55 µm` (`6c >= 3.3 dx`, `8c >= 4.4 dx`, `6..144`캡 전수 오차 `<= 0.015`, 3셀 미만 미세 접촉은 선정 보류 경계로 명시). 기존 62개 기하 전수 **`62/62 < 0.03`**(최대 `0.02665`, `0.25 µm` `0.00000`, `0.65 dx` `<= 0.00702`), 4-쐐기 공동 회전 `4/4 GO` (`<= 0.00517`), 6-캡 회전 표류 `<= 0.00290` | **FIXED_FOR_R1A_R6** | `OPEN_WAVE1B_GPU`: Wave 1B 3-Way 실측 비교 |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **CLOSED_PRE_GPU** | — (Round 1A-R4 종결 · `R4-A04` 캐시 P2 R1A-R5 종결) | `ANALYZE_STATE`·`int64` 폭·선택 복셀 캐시 검증 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 후막 표·수치 검산기 입력 정밀도 및 빈 디렉터리 단독 일치 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 두 드라이버 `899/900` 제하 경계·재접촉 검출 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **CLOSED_PRE_GPU** | — (Round 1A-R5 종결 · 비차단 `R5-B01`: 실속도 `0.0001` 동률 이진 부동소수 비대칭) | `R1-06` 유지 + **`R5-B01`** 보완: `_dec_rel_max_le(..., "0.0001")` 정확 십진 교차곱 적용으로 `0.060/0.059994`와 `0.061/0.0609939` 모두 `GO`, `0.061/0.0609938` `HOLD` 일치 | **CLOSED_PRE_GPU** (+ `R5-B01` FIXED) | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (`R5-A02`) | 상판 높이 `12.0000 µm` (`96`칸)에서 앞 `48`칸만 잘라 절연층을 제외하거나 `vox_grid=48` vs `tau_grid=96`(`ds=1`) 불일치여도 정련 `GO`; 비차단 `R5-B02`: `box_um[0]=0.001` 시 `ZeroDivisionError` | `_check_arm_grid_internal_consistency`에 ① `_extract_load_target_height_um`으로 각 팔의 유일한 `trace[phase=="load_target"].z_lid_um` (±`5e-5 µm` 4자리 반올림 허용) 또는 `z_after_load_box/z_floor_box`·`z_lid_load_target_um`에서 허용 `vox_grid[2]` 범위를 필수 복원(결측·중복·불일치 즉시 `HOLD`); ② `voxel_load.tau_grid` 필수 및 `ds=1`에서 `tau_grid == vox_grid` 강제; ③ **`R5-B02`**: `nx_exp/ny_exp/nz_box_exp < 4` 사전 검사로 `ZeroDivisionError` 없이 일관 `HOLD` 반환; ④ `run_am_3way_benchmark` 영수증에 `z_after_load_box`·`z_lid_load_target_um` 병기 | **FIXED_FOR_R1A_R6** (+ `R5-B02` FIXED) | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결 · 유지시간 P2 R1A-R4 종결) | 저장 관측량 엄격 십진 `<`, 유지시간 닫힌 `<= 0.005`, 실속도 닫힌 `<= 0.0001` 십진 교차곱 통일 | **CLOSED_PRE_GPU** | 지속 준수 |
| **인계 위생/격리/신원** | **CLOSED_PRE_GPU** | — (외부 청사진 동기화 유지) | 외부 청사진 핀·연산자 ID(`common_iso_sym_coarea_bspline2_subcell_dx2`)·유효 패치 지름 범위·상판 높이 격자 계약 최신 커밋 동기화 (`HYGIENE_HITS=0`, `CRLF=0`) | **FIXED_FOR_R1A_R6** | — |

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
   - 종료 후 `SELECT_3WAY` CLI로 자동 판정 (`|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|Δ(A_real/A_AM)| < 0.03`, `|Δτ²|/τ² < 0.05`, 반속 `|ΔΦ|/Φ < 0.01`, `KE/W_ext < 0.01`, `ds=1`, 대칭 등방 Q1 Co-Area 공통 연산자 `d_cap >= 0.55 µm` 유효 범위, `se_grain_ids_valid=True`, 전 3팔 실속도 `v_wall` 십진 `<= 1e-4`·`ζ_load=0`, 상판 높이 일치 `vox_grid == tau_grid`).
2. **격자 정련 & `0.5 dx` 원점 이동 대조 (`R1-07`)**:
   - 동일 패킹(`seed=101`)에서 `6c (shift=0.0)` vs `8c (shift=0.0)` 및 `6c (shift=0.5)` 대조 실행, `evaluate_grid_and_shift_sensitivity` 허용폭(`6c→8c`: `ΔΦ<0.01, Δf_AM<0.05, ΔA<0.03, rel_τ²<0.10`; `0.5 dx 이동`: `ΔΦ<0.005, Δf_AM<0.03, ΔA<0.02, rel_τ²<0.05`; 상판 높이 기반 `vox_grid == tau_grid`·3축 정련·`v_wall`·비관통·미수렴 위반 시 즉시 `HOLD`) 적용.
3. **입계 저항 분리 사후 검증 (`R1-03` / `R1-10`)**:
   - 저장 `.npz`에 `ANALYZE_STATE --r-gb 0` 및 `--r-asr <Ω·m²> --sigma-bulk <S/m>` 실행으로 동일 형상·물리 면저항 기준 정련 비교 수행.
