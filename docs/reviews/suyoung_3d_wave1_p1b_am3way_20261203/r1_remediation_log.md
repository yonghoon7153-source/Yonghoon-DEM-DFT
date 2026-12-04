# Codex Round 1 + Round 1A (`XCTFREE-3DMPM-R1 / R1A / R1A-R2..R6`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-04 (`DEVELOPMENT_DATA_ONLY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`)
- **대상 리뷰**:
  - `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
  - `XCTFREE-3DMPM-R1A` (`PRE_GPU_HOLD` · 기준 커밋 `dac0cdd663b044b0fa7eddb2353d32095e61c4ca`)
  - `XCTFREE-3DMPM-R1A-R2` (`PRE_GPU_HOLD` · 기준 커밋 `948f003093031bed11583f8e909740593811afcf` · `3/10 CLOSED_PRE_GPU`: `R1-02/08/09`)
  - `XCTFREE-3DMPM-R1A-R3` (`PRE_GPU_HOLD` · 리뷰 커밋 `aec0428c9`, 기준 커밋 `1cb3f90bd63328478f4779d48349c4377a1b60a1` · `6/10 CLOSED_PRE_GPU`: `R1-02/04/05/08/09/10`)
  - `XCTFREE-3DMPM-R1A-R4` (`PRE_GPU_HOLD` · 리뷰 커밋 `873c61bac`, 기준 커밋 `e52397739725214a2b16f6823a4c404fbe896868` · `7/10 CLOSED_PRE_GPU`: `R1-03`·유지시간·청사진 종결)
  - `XCTFREE-3DMPM-R1A-R5` (`PRE_GPU_HOLD` · 리뷰 커밋 `5351a5510`, 기준 커밋 `4cea060fe661adde0cde48040476709b7af5496a` · `8/10 CLOSED_PRE_GPU`: `R1-06` 및 `R4-A04` 종결)
  - `XCTFREE-3DMPM-R1A-R6` (`PRE_GPU_HOLD` · 리뷰 커밋 `f51871463`, 기준 커밋 `2fffb9294596d97eded0cf9c8ab5ce4ad692a338` · `8/10 CLOSED_PRE_GPU` 유지 + `R5-B01`/`R5-B02` 모두 종결, 잔여 2건 `R1-01`/`R1-07`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 커밋 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 34/34 PASS` (`test_suyoung_3d_stage4_dev.py` `18/18` + `test_suyoung_3d_am_benchmark.py` `16/16`) · `HYGIENE_HITS = 0` · `CRLF = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`, Round 1A-R7 최종 Pre-GPU 종결 반영)

> **원칙**: Pre-GPU 코드·단위검증·설계문서 수정으로 닫히는 항목(`FIXED_FOR_R1A_R7` / `CLOSED_PRE_GPU`)과 실제 GPU 실행(Wave 1B / Wave 2 / Wave 3) 이후에만 닫히는 항목을 엄격히 구분한다. 기존 Wave 1(`d14155c5f`, 격리 커밋 `181f9d4a3`)은 `DIAGNOSTIC_PRE_R1FIX_HOLD`로 유지하며, Rint ② GPU 점유 해제 및 Codex Round 1A-R7 `PRE_GPU_GO` 판정 전까지 GPU 투입을 보류한다.

| ID | Round 1A-R6 처분 | Round 1A-R6 잔여 결함 요약 | Round 1A-R7 코드·테스트·문서 조치 | Pre-GPU 상태 | 잔여 후속 GPU 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **OPEN · P0** (`R6-A01`) | `6c/8c` 점유율(`h_sub = 0.0625–0.0833 µm`)에서 연속 개방 외곽 간극(`g(s)=min(0.52 µm, m·s)`, `m=1` vs `m=2`) 및 곡면 `1 µm` SE 구(`+0.041..+0.048` 편향)가 접촉 신호에 합산되어 `0.30(m=1)` vs `0.35(m=2)`가 `GO`, 동일 면적이 `HOLD`가 됨; 또한 `0.32 µm`(`<3 dx`) 패치가 `SELECT_3WAY` `GO`였고 `6c K=140` 급경계 오차가 `0.01634`(`>0.015`)로 일반화 불가 | **접촉 면적(`a_real_over_a_am`)의 진단 전용(`diagnostic_only`) 격리 (코드·CLI·문서 일치)**: ① 공통 연산자(`COMMON_CONTACT_OPERATOR_ID = "common_iso_sym_coarea_bspline2_subcell_dx2"`, 기존 62개 기하·4-쐐기·6-캡·급경계 `fragment_gate` 8/8·Q1 `3.55e-15` 유지)의 출력을 `contact_area_role = "diagnostic_only"`로 명시 기록; ② `evaluate_3way_selection_verdict` (`SELECT_3WAY`) 및 `evaluate_grid_and_shift_sensitivity`에서 `a_real_over_a_am`의 `0.03/0.02` 선정·정련·이동 문턱(`tol_areal_grid/shift`)을 완전 제거하고 `contact_area_gated = False`, `contact_area_role = "diagnostic_only"`, `diagnostic_only_observables = ["a_real_over_a_am"]`, `d_areal_abs_diagnostic`으로 분리 보고(구조적 유한성·`[0,1]` 범위·공통 연산자·`contact_area_role == "diagnostic_only"` 검사는 fail-closed 유지); ③ Wave 1B 선정·정련·이동 게이트를 물리적으로 잘 정의된 `Φ`, `f_AM`, `τ²`(전해상도 `ds=1`·고유 입자 ID), 반속 `Φ`로 한정하고 `"6..144캡 전수 오차 <= 0.015"` 및 면적 선정 문턱 주장을 문서 전반에서 제거. 향후 `A_real/A_AM`의 정량 물리·선정 사용은 독립 기계 접촉력·고해상도 표면 재구성 교차검증 및 인증 불확실성 구간 확보 전까지 **HOLD**로 명시 | **FIXED_FOR_R1A_R7** | `OPEN_WAVE1B_GPU`: Wave 1B `Φ/f_AM/τ²` 3-Way 실측 선정 + `A_real/A_AM` 진단 관측 기록 (`A_real` 정량·선정 승격은 별도 고해상도/접촉력 검증 전 **HOLD**) |
| **R1-02** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 4-슬롯+넘침 CPU 참조 보존성 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현·CAS/할당기 실측 |
| **R1-03** | **CLOSED_PRE_GPU** | — (Round 1A-R4 종결 · `R4-A04` R1A-R5 종결) | `ANALYZE_STATE`·`int64` 폭·선택 복셀 캐시 검증 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` `r_gb=0 vs >0` 실측 |
| **R1-04** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 후막 표·수치 검산기 입력 정밀도 및 빈 디렉터리 단독 일치 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 실측 `C_sp·M_AM`·GPU 할당기 프로파일링 |
| **R1-05** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결) | 두 드라이버 `899/900` 제하 경계·재접촉 검출 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 제하 궤적 `p_top_max_sub_gpa` 확인 |
| **R1-06** | **CLOSED_PRE_GPU** | — (Round 1A-R5 종결 · `R5-B01` R1A-R6 84/84 종결) | 실속도 `0.0001` 정확 십진 교차곱 및 `SELECT_3WAY` 유지 (`a_real_over_a_am` 진단 전용 분리 반영) | **CLOSED_PRE_GPU** | `OPEN_WAVE1B_GPU`: Wave 1B 짝별 `SELECT_3WAY` 실행 |
| **R1-07** | **OPEN · P1** (`R6-A02`, `R5-B02` R1A-R6 종결) | `z_after_load_box/z_floor_box`가 있으면 `elif`가 6자리 `z_lid_load_target_um`을 건너뛰어 `12.062501 µm`(97층·마지막 층 절연)에서 `96`층을 허용하고 `box=6 µm / top=12 µm` 모순 영수증도 통과 | `_extract_load_target_height_interval_um`으로 제공된 **모든** 상판 높이 출처를 독립 검사(`elif` 제거): ① `trace[load_target].z_lid_um` (`±5e-5 µm`, 4자리), ② `(z_after_load_box - z_floor_box)·lx_um` (`±1e-6·lx_um`, 각 6자리; `z_floor_box` 결측·`z_floor_um` 불일치 거부), ③ `z_lid_load_target_um` (`±5e-7 µm`, 6자리)의 **정확 십진 구간 교집합**을 산출해 공집합 시 즉시 `HOLD`, 공통 구간에서 정확 십진 `ROUND_HALF_EVEN`으로 허용 `[nz_bed_lo, nz_bed_hi]`만 인정(`12.062501 µm → [97, 97]`만 허용해 96층 절단 차단, `trace` 단독 `12.0625 → [96, 97]`, 단일 출처 및 `11.875 µm/95` 정상 저침대 보존). 신규 `run_am_3way_benchmark` 영수증에 복셀화 당시 정수 층 수 `load_target_nz_expected`도 병기하고 높이 교집합·`vox_grid[2]`와 교차 대조 | **FIXED_FOR_R1A_R7** | `OPEN_WAVE1B_GPU`: Wave 1B `6c vs 8c` & `0 vs 0.5 dx` 실측 |
| **R1-08** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | 계면·Vegard·파쇄 설계 규약 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE3`: 재료쌍 3단계·SC 대조 실측 |
| **R1-09** | **CLOSED_PRE_GPU** | — (Round 1A-R2 종결) | XCT 검증 전제·미측정 외삽 표기 유지 | **CLOSED_PRE_GPU** | `OPEN_WAVE2_4`: 외부 보류 시편 검증 |
| **R1-10** | **CLOSED_PRE_GPU** | — (Round 1A-R3 종결 · 유지시간/실속도 P2 종결) | 게이트 관측량(`Φ, f_AM, τ², v_half`) 엄격 십진 `<`, 유지시간 닫힌 `<= 0.005`, 실속도 닫힌 `<= 0.0001` 십진 교차곱 통일 | **CLOSED_PRE_GPU** | 지속 준수 |
| **인계 위생/격리/신원** | **CLOSED_PRE_GPU** | — (외부 청사진 동기화 유지) | 외부 청사진 핀·접촉 면적 진단 전용 규약·상판 높이 구간 교집합·`load_target_nz_expected` 계약 최신 커밋 동기화 (`HYGIENE_HITS=0`, `CRLF=0`) | **FIXED_FOR_R1A_R7** | — |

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
   - 종료 후 `SELECT_3WAY` CLI로 자동 판정 (`|ΔΦ| < 0.01`, `|Δf_AM| < 0.05`, `|Δτ²|/τ² < 0.05`, 반속 `|ΔΦ|/Φ < 0.01`, `KE/W_ext < 0.01`, `ds=1`, `se_grain_ids_valid=True`, 전 3팔 실속도 `v_wall` 십진 `<= 1e-4`·`ζ_load=0`, 모든 상판 높이 출처 반올림 구간 교집합 일치·`load_target_nz_expected`·`vox_grid == tau_grid`). `a_real_over_a_am`은 `contact_area_role = "diagnostic_only"` (`contact_area_gated = False`, `d_areal_abs_diagnostic`)로 진단 기록만 수행한다.
2. **격자 정련 & `0.5 dx` 원점 이동 대조 (`R1-07`)**:
   - 동일 패킹(`seed=101`)에서 `6c (shift=0.0)` vs `8c (shift=0.0)` 및 `6c (shift=0.5)` 대조 실행, `evaluate_grid_and_shift_sensitivity` 허용폭(`6c→8c`: `ΔΦ<0.01, Δf_AM<0.05, rel_τ²<0.10`; `0.5 dx 이동`: `ΔΦ<0.005, Δf_AM<0.03, rel_τ²<0.05`; 상판 높이 구간 교집합 기반 `vox_grid == tau_grid`·3축 정련·`v_wall`·비관통·미수렴 위반 시 즉시 `HOLD`; `a_real_over_a_am`은 진단 전용 `d_areal_abs_diagnostic` 기록) 적용.
3. **입계 저항 분리 사후 검증 (`R1-03` / `R1-10`)**:
   - 저장 `.npz`에 `ANALYZE_STATE --r-gb 0` 및 `--r-asr <Ω·m²> --sigma-bulk <S/m>` 실행으로 동일 형상·물리 면저항 기준 정련 비교 수행.
