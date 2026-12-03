# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A / R1A-R2 / R1A-R3 / R1A-R4`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-04 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · `3/10 CLOSED_PRE_GPU`: `R1-02/08/09`)
  - `XCTFREE-3DMPM-R1A-R3` (`PRE_GPU_HOLD` · 리뷰 커밋 `aec0428c9`, 기준 커밋 `1cb3f90bd63328478f4779d48349c4377a1b60a1` · `6/10 CLOSED_PRE_GPU`: `R1-02/04/05/08/09/10`)
  - `XCTFREE-3DMPM-R1A-R4` (`PRE_GPU_HOLD` · 리뷰 커밋 `873c61bac`, 기준 커밋 `e52397739725214a2b16f6823a4c404fbe896868` · `7/10 CLOSED_PRE_GPU`: `R1-03` 및 인접 P2 2건 종결, 잔여 3건 `R1-01/06/07` + 선택 캐시 P2 `R4-A04`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R5 최종 Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R5` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R5 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A-R4 처분 | Round 1A-R4 잔여 결함 요약 | Round 1A-R5 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **OPEN · P0** (`R4-A01`) | 세 격자축 `|Δ_x|+|Δ_y|+|Δ_z|` (L1 노름) 합산으로 `|n_x|+|n_y|+|n_z|` 방향 편향 발생 → 참 면적률 `0.40000` 두 패치 공동 `22.5°` 회전 시 `8c` 차이가 `0.05121 → 0.00312`로 선정 `HOLD → GO` 반전 | **등방 3D Q1 쌍선형 유클리드 Co-Area 연산자**(`COMMON_CONTACT_OPERATOR_ID = "common_iso_coarea_bspline2_subcell_dx2"`): 매 `h_sub³` 쌍대 셀 `(i+1/2,j+1/2,k+1/2)`에서 2×2×2 Q1 1점 가우스 유클리드 구배 노름 `‖∇f_a‖₂ = √(g_x²+g_y²+g_z²)`와 동위치 8-꼭짓점 평균 AM/SE 점유율(`se_ramp=[0.47, 0.90]`)로 적분. 4-쐐기(`0.40000`) 공동 회전 `0°`/`22.5°`: **`6c 0.00209 / 0.00287`**, **`8c 0.00268 / 0.00379`** (전수 `GO`, 회전 표류 `<= 0.00089`); 6-캡(`0.30000`) 축대칭↔사선 회전 표류 **`6c <= 0.00251`**, **`8c <= 0.00180`**; 기존 62개 기하 전수 **`<= 0.01444 < 0.03`**, `0.25 µm` 간극 **`0.00000`**; 상이 면적(`0.40 vs 0.30`) 구분까지 CPU 회귀 편입 | **FIXED_FOR_R1A_R5** | `OPEN_WAVE1B_GPU`: Wave 1B 3-Way 실측 비교 |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **CLOSED_PRE_GPU** | — (Round 1A-R4 종결 · 인접 P2 `R4-A04`: 선택 복셀 캐시 `vox_se_gid_load/ul`에 `uint64(2⁶³)` 직접 입력 시 음수 저장) | `R1-03` 본체 유지 + 인접 P2 **`R4-A04`** 보완: `_validate_nonneg_int64_grain_ids(..., allow_void_sentinel=True)`를 `save_benchmark_state_npz`의 `vox_se_gid_load/ul` 및 `analyze_saved_state_npz` 캐시 검사에 적용해 `uint64 >= 2⁶³`·비정수·`<-1` 즉시 거부(`-1` 공극 표지 및 `int64` 고폭 ID 정상 보존) | **CLOSED_PRE_GPU** (+ `R4-A04` FIXED) | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 후막 표·수치 검산기 입력 정밀도 및 빈 디렉터리 단독 일치 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 두 드라이버 `899/900` 제하 경계·재접촉 검출 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **OPEN · P1** (`R4-A02`) | 정속 기준 팔의 실제 판 속도 `v_wall`이 후보의 절반이거나 후보·반속 모두 `v_wall`이 누락돼도 `SELECT_3WAY`가 `GO` 반환; 전 팔 `DEV02` 진단 감쇠(`0.02`) 통과 | `evaluate_3way_selection_verdict`에서 ① **세 팔(`cand`/`oracle`/`cand_vhalf`) 모두 양의 유한 실속도 `v_wall` 필수**로 읽고 `cand == oracle` (`<= 1e-4` 상대차) 및 `cand_vhalf/cand ∈ [0.49, 0.51]` 강제; ② 본선 가압 감쇠 `damp_load_dev_zeta == 0.0` 강제(`DEV02` 진단 격리); ③ 물성 필드(`e_se_gpa` 등) 존재 시 일치 검증 | **FIXED_FOR_R1A_R5** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (`R4-A03`) | `8c` solver 높이가 `4`칸 또는 `6c` `121`칸이거나 `vox_grid[2]=1000 > solver_z`여도 정련·선정 게이트 통과; 정련 팔 `v_wall` 반속 불일치 미차단 | `_check_arm_grid_internal_consistency`에서 ① `solver_grid[2]`가 물리 상자 높이 `round(lz*c/d_se)`(및 `z_floor_um`/`h_bed_init_um` 기록 시 초기 상판+여유) 이상·상한 이내임을 강제; ② `4 <= vox_grid[2] <= solver_grid[2]` 강제(팔별 실제 침대 crop 높이 차이는 정상 허용); ③ `evaluate_grid_and_shift_sensitivity`에 전 3팔 필수 `v_wall` 일치·`damp_load_dev_zeta==0`·엄격 3축 정련(`nx/ny/nz` 증가) 추가 | **FIXED_FOR_R1A_R5** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결 · 유지시간 P2 R1A-R4 종결) | 저장 관측량 엄격 십진 `<` 및 유지시간 닫힌 `<= 0.005` 십진 교차곱 유지 | **CLOSED_PRE_GPU** | 지속 준수 |
| **인계 위생/격리/신원** | **CLOSED_PRE_GPU** | — (외부 청사진 동기화 R1A-R4 종결) | 외부 청사진 핀·연산자 ID(`common_iso_coarea_bspline2_subcell_dx2`)·실측 범위 최신 커밋에 재동기화 (`HYGIENE_HITS=0`, `CRLF=0`) | **FIXED_FOR_R1A_R5** | — |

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
   - 종료 후 `SELECT_3WAY` CLI로 자동 판정 (`|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|Δ(A_real/A_AM)| < 0.03`, `|Δτ²|/τ² < 0.05`, 반속 `|ΔΦ|/Φ < 0.01`, `KE/W_ext < 0.01`, `ds=1`, 등방 Q1 Co-Area 공통 연산자, `se_grain_ids_valid=True`, 3팔 실속도 `v_wall` 정합 및 `ζ_load=0`).
2. **격자 정련 & `0.5 dx` 원점 이동 대조 (`R1-07`)**:
   - 동일 패킹(`seed=101`)에서 `6c (shift=0.0)` vs `8c (shift=0.0)` 및 `6c (shift=0.5)` 대조 실행, `evaluate_grid_and_shift_sensitivity` 허용폭(`6c→8c`: `ΔΦ<0.01, Δf_AM<0.05, ΔA<0.03, rel_τ²<0.10`; `0.5 dx 이동`: `ΔΦ<0.005, Δf_AM<0.03, ΔA<0.02, rel_τ²<0.05`; solver/voxel 3축 격자 범위·`v_wall`·비관통·미수렴 위반 시 즉시 `HOLD`) 적용.
3. **입계 저항 분리 사후 검증 (`R1-03` / `R1-10`)**:
   - 저장 `.npz`에 `ANALYZE_STATE --r-gb 0` 및 `--r-asr <Ω·m²> --sigma-bulk <S/m>` 실행으로 동일 형상·물리 면저항 기준 정련 비교 수행.
