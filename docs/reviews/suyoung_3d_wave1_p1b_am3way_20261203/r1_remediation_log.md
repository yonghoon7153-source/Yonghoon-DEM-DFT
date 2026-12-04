# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A / R1A-R2..R7`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-04 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · `3/10 CLOSED_PRE_GPU`: `R1-02/08/09`)
  - `XCTFREE-3DMPM-R1A-R3` (`PRE_GPU_HOLD` · 리뷰 커밋 `aec0428c9`, 기준 커밋 `1cb3f90bd63328478f4779d48349c4377a1b60a1` · `6/10 CLOSED_PRE_GPU`: `R1-02/04/05/08/09/10`)
  - `XCTFREE-3DMPM-R1A-R4` (`PRE_GPU_HOLD` · 리뷰 커밋 `873c61bac`, 기준 커밋 `e52397739725214a2b16f6823a4c404fbe896868` · `7/10 CLOSED_PRE_GPU`: `R1-03`·유지시간·청사진 종결)
  - `XCTFREE-3DMPM-R1A-R5` (`PRE_GPU_HOLD` · 리뷰 커밋 `5351a5510`, 기준 커밋 `4cea060fe661adde0cde48040476709b7af5496a` · `8/10 CLOSED_PRE_GPU`: `R1-06` 및 `R4-A04` 종결)
  - `XCTFREE-3DMPM-R1A-R6` (`PRE_GPU_HOLD` · 리뷰 커밋 `f51871463`, 기준 커밋 `2fffb9294596d97eded0cf9c8ab5ce4ad692a338` · `8/10 CLOSED_PRE_GPU` 유지 + `R5-B01`/`R5-B02` 모두 종결)
  - `XCTFREE-3DMPM-R1A-R7` (`PRE_GPU_HOLD` · 리뷰 커밋 `918e3c3cb`, 기준 커밋 `f832b80c3f48f6e5c3fed33e2eb5a8b5c539c43c` · **`9/10 CLOSED_PRE_GPU` (`R1-01` P0 종결!)**, 마지막 1건 `R1-07` P1 `R7-A01` + 비차단 P2 `R7-B01`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R8 최종 `10/10` Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R8` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Codex Round 1A-R8 `PRE_GPU_GO` 판정 전까지 Wave 1B GPU 투입을 보류한다.

| ID | Round 1A-R7 처분 | Round 1A-R7 잔여 결함 요약 | Round 1A-R8 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **CLOSED_PRE_GPU** (비차단 `R7-B01` P2: 반속 팔 면적 구조 검사 누락) | 반속 팔(`cand_vhalf`)에서만 `voxel_load.a_real_over_a_am`이 결측·`1.001`·문자열 `"0.5"`여도 공개 `SELECT_3WAY`가 `GO`를 반환 | `R1-01` 진단 전용(`diagnostic_only`) 격리 유지 + **`R7-B01` 보완**: `_check_arm_common_qc`에서 전 3팔(`cand`, `oracle`, **`cand_vhalf`**, 및 `base/grid_refinement/origin_shift`)에 동일한 `a_real_over_a_am` 유한성·비불리언·비문자열·`[0, 1]` 구조 검사를 적용 (`diagnostic_audit.py` 전수 `0` 불일치 확인) | **CLOSED_PRE_GPU** (+ `R7-B01` FIXED) | `OPEN_WAVE1B_GPU`: Wave 1B `Φ/f_AM/τ²` 3-Way 실측 선정 + `A_real/A_AM` 진단 관측 기록 (`A_real` 정량·선정 승격은 별도 고해상도/접촉력 검증 전 **HOLD**) |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **CLOSED_PRE_GPU** | — (Round 1A-R4 종결 · `R4-A04` R1A-R5 종결) | `ANALYZE_STATE`·`int64` 폭·선택 복셀 캐시 검증 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 후막 표·수치 검산기 입력 정밀도 및 빈 디렉터리 단독 일치 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 두 드라이버 `899/900` 제하 경계·재접촉 검출 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **CLOSED_PRE_GPU** | — (Round 1A-R5 종결 · `R5-B01` R1A-R6 종결) | 실속도 `0.0001` 정확 십진 교차곱 및 `SELECT_3WAY` 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (`R7-A01`, 마지막 차단 1건) | ① 층 환산 직전의 추가 `±1e-12` 여유 때문에 짝수 반올림 끝점 `[95.5, 95.50032]`(정확 `96`층만 허용)에서 `95`층을 허용해 말단 절연층이 누락(`12.06248 µm`의 `97`층도 동일); ② `z_floor_box`(6자리)와 `z_floor_um`(5자리)의 공통 바닥 구간을 먼저 교차시키지 않아 `top=0.621876 / z_lid=11.937500` 모순 영수증이 통과 | ① `_check_arm_grid_internal_consistency`의 층 환산(`q_lo = h_lo_um * nx_exp / lx_dec`, `q_hi = h_hi_um * nx_exp / lx_dec`)에서 불필요한 `±1e-12` 여유를 제거해 정확 닫힌 `ROUND_HALF_EVEN` 경계만 허용(`11.93752 µm` 95층 절단 및 `12.06248 µm` 97층 즉시 `HOLD`); ② `_extract_load_target_height_interval_um`에서 `z_floor_box`(±`5e-7·lx`)와 `z_floor_um`(±`5e-6 µm`, 존재 시)의 **공통 물리 바닥 구간 `[floor_lo, floor_hi]`를 먼저 교차**시킨 뒤 상판 구간 `[top_lo, top_hi]`에서 차감(`top=0.621876` 모순 즉시 `HOLD`, `0.621875` `GO`; 현행 생산자 4,004/4,004 오거부 0건 + 기존 34/34 유지) | **FIXED_FOR_R1A_R8** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결 · 유지시간/실속도 P2 종결) | 게이트 관측량(`Φ, f_AM, τ², v_half`) 엄격 십진 `<`, 유지시간 닫힌 `<= 0.005`, 실속도 닫힌 `<= 0.0001` 십진 교차곱 통일 | **CLOSED_PRE_GPU** | 지속 준수 |
| **인계 위생/격리/신원** | **CLOSED_PRE_GPU** | — (외부 청사진 동기화 유지) | 외부 청사진 핀·공통 바닥 교차 및 정확 층 환산·3팔 진단 면적 구조 검사 최신 커밋 동기화 (`HYGIENE_HITS=0`, `CRLF=0`) | **FIXED_FOR_R1A_R8** | — |

---

## 1. 재현 명령 (로컬 CPU · GPU 불필요)

```bash
python3 -m unittest -v scripts/test_suyoung_3d_stage4_dev.py scripts/test_suyoung_3d_am_benchmark.py
python3 scripts/suyoung_3d_am_benchmark.py SELECT_3WAY --help
python3 scripts/suyoung_3d_am_benchmark.py ANALYZE_STATE --help
python3 scripts/suyoung_3d_am_benchmark.py RUN_3WAY --help
```

---

## 2. Wave 1B 투입 전 고정 매트릭스 (`PRE_GPU_GO` 확인 후 실행)

1. **기본 3-Way 선정 매트릭스 (`20×20×18 µm`, `6c`, `seed=101`, `--grid-origin-shift 0.0`, `--save-state .npz` 필수)**:
   - `μ_AM_SE = 0.0` 및 `μ_AM_SE = 0.25` 각각에서 Model ①(`hard_rigid`), Model ②(`hertz_rigid`), Model ③(`full_mpm`) + 각 후보의 반속 짝(`--platen-mach 0.005`)을 동일 패킹으로 실행.
   - 종료 후 `SELECT_3WAY` CLI로 자동 판정 (`|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|Δτ²|/τ² < 0.05`, 반속 `|ΔΦ|/Φ < 0.01`, `KE/W_ext < 0.01`, `ds=1`, `se_grain_ids_valid=True`, 전 3팔 실속도 `v_wall` 십진 `<= 1e-4`·`ζ_load=0`, 공통 물리 바닥 교차 포함 모든 상판 높이 출처 반올림 구간 교집합·정확 `ROUND_HALF_EVEN` 층 환산·`load_target_nz_expected`·`vox_grid == tau_grid`, 전 3팔 진단 면적 구조 QC). `a_real_over_a_am`은 `contact_area_role = "diagnostic_only"` (`contact_area_gated = False`, `d_areal_abs_diagnostic`)로 진단 기록만 수행한다.
2. **격자 정련 & `0.5 dx` 원점 이동 대조 (`R1-07`)**:
   - 동일 패킹(`seed=101`)에서 `6c (shift=0.0)` vs `8c (shift=0.0)` 및 `6c (shift=0.5)` 대조 실행, `evaluate_grid_and_shift_sensitivity` 허용폭(`6c→8c`: `ΔΦ<0.01, Δf_AM<0.05, rel_τ²<0.10`; `0.5 dx 이동`: `ΔΦ<0.005, Δf_AM<0.03, rel_τ²<0.05`; 공통 물리 바닥 교차 및 정확 층 환산 기반 `vox_grid == tau_grid`·3축 정련·`v_wall`·비관통·미수렴 위반 시 즉시 `HOLD`; `a_real_over_a_am`은 진단 전용 `d_areal_abs_diagnostic` 기록) 적용.
3. **입계 저항 분리 사후 검증 (`R1-03` / `R1-10`)**:
   - 저장 `.npz`에 `ANALYZE_STATE --r-gb 0` 및 `--r-asr <Ω·m²> --sigma-bulk <S/m>` 실행으로 동일 형상·물리 면저항 기준 정련 비교 수행.
