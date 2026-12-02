# Stage 6B (`F_cr` 스윕 · 단계/유형별 결합 로깅) & Stage 8 `B1` (`v/4 = 0.025 m/s`) 오버나잇 보강 사전등록서

2026-12-02 · `[Wad 선택 보강 — WAD17-01 · WAD18-01 및 B1 속도 수렴 최종 판정]` · **`DEVELOPMENT_DATA_ONLY`** · `W` 역보정 0건 · `45 °C` 가정 `[미확인]` · `W_sep ≠ G_DEM ≠ Γ` · **결과 0 건 · 본 계산 0 건 · 1저자 승인 (`2026-12-02`)**

- **선행 정본**:
  - `docs/reviews/dft_carbon_peel_stage6_bonus_20261201/stage6_results.md` (`Codex NONRINT-SEQ18 GO`, `2df491bfb`, `WAD17-01`: `S6_vgcfbreak_mold20` 43/148 감소의 단계 시점 및 결합 유형 분해 `[미확인]`)
  - `docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage8_followup_preregistration.md` (`B1` Mode II 자유-z 전단 `v=0.10 → 0.05 m/s` 에서 `max|σ_zz|/τ_max = 0.0718 → 0.0685`, `5%` 기준 미달로 `HOLD` 유지)

---

## 1. 파트 A — Stage 6B VGCF 결합 파괴 `F_cr` 스윕 + 단계/유형별 원덤프 로깅 (`6`런)

### 목적 (`WAD17-01` 완전 해소 & 강도 문턱 지도화)
1. **원인 규명 (`scale = 1×` 정밀 재현)**: 기존 `S6_vgcfbreak_mold20_B_s101` (`148 → 105 → 105`, `43`개 감소) 과 100% 동일한 초기 기하(`2×2 µm`, `3,063`구, `bond_type 1` 섬유내 `120`개 + `bond_type 2` 교차 `28`개) 및 동일한 탄성 강성(`5 MPa E_sec = 111.54 MPa` 불변)에서, 아래 **5개 시점의 개별 생존 결합 원덤프(`compute property/local btype batom1 batom2`)** 를 저장해 **어느 단계(`150 MPa` 압착 vs `20 MPa` 유지 vs `0 MPa` 제하 vs 박리)에서 어느 유형(`type 1` 섬유내 vs `type 2` 교차) 몇 개가 끊어졌는지** 1개 단위까지 확정한다:
   - `bonds_init.dump` (초기)
   - `bonds_after_form.dump` (`STATE_FORM`: Mold `150 MPa` / Pouch `1 MPa` 완료 직후)
   - `bonds_after_oper.dump` (`STATE_OPER`: Mold `20 MPa` 유지 완료 직후)
   - `bonds_after_unload.dump` (`STATE_ZERO`: `0 MPa` 자유표면 평형 완료 · 박리 시작 직전)
   - `bonds_end_peel.dump` (박리 종료 직후)
2. **파괴 강도 문턱 스윕 (강성 고정 · 파단 문턱만 배수 스케일)**: 탄성 강성(`Kr, Ks, Kt, Kb`)과 감쇠(`gr, gs, gt, gb`)는 단 1바이트도 바꾸지 않고 파단 임계값(`Fcr, Fcs, Tct, Tcb`)만 스케일하여, `intralayer_VGCF → intralayer_AgC` 및 몰드 강화(`σ_max > 2.0×`)가 복원되는 임계 배수를 확인한다.
3. **유형 분리 진단 (`t2only_4x`)**: `type 2`(교차결합) 임계값만 `4×`로 올리고 `type 1`(섬유내)은 `1×`로 유지해, `type 1`과 `type 2` 중 어느 쪽 파단이 `intralayer_VGCF` 붕괴를 주도하는지 분리한다.
4. **정확 `dR = δ·R*` 실접촉 면적 및 Hertz `δ/R` 원덤프 보존**: `pairs_peak_comp.dump`, `atoms_peak_comp.dump`, `pairs_step0.dump`, `atoms_step0.dump` 를 `contacts_raw/` 에 보존하고 `delta * Reff` 정확식만 사용한다(구 `δ`-단독 면적식 완전 배제).

### 실행 매트릭스 (`6`런, `2×2 µm`, `s101`, `binder = none`, `W_CC = 0.332 / W_AgC = 0.493 J/m²`)

| `case_id` | 압착 분기 | `type 1` 파단 임계 배수 | `type 2` 파단 임계 배수 (`F_cr` nN) | 역할 |
|---|---|---:|---:|---|
| `S6B_fcr1x_pouch1_s101` | Pouch `1→0 MPa` | `1.0×` | `1.0×` (`1,200`) | 기준 파우치 대조 + 5시점 결합 덤프 |
| `S6B_fcr1x_mold20_s101` | Mold `150→20→0 MPa` | `1.0×` | `1.0×` (`1,200`) | `S6_vgcfbreak_mold20` 정밀 재현 · `WAD17-01` 시점/유형 규명 |
| `S6B_fcr2x_all_mold20_s101` | Mold `150→20→0 MPa` | `2.0×` | `2.0×` (`2,400`) | 전체 VGCF 파단 임계 `2×` |
| `S6B_fcr4x_all_mold20_s101` | Mold `150→20→0 MPa` | `4.0×` | `4.0×` (`4,800`) | 전체 VGCF 파단 임계 `4×` |
| `S6B_fcr8x_all_mold20_s101` | Mold `150→20→0 MPa` | `8.0×` | `8.0×` (`9,600`) | 전체 VGCF 파단 임계 `8×` |
| `S6B_t2only_4x_mold20_s101` | Mold `150→20→0 MPa` | `1.0×` | `4.0×` (`4,800`) | 교차결합(`type 2`)만 `4×` 강화 분리 대조 |

### 사전등록 예측 (`S6B-P1` · `S6B-P2`)
- **`S6B-P1` (재현 일치)**: `S6B_fcr1x_mold20_s101` 의 `nbonds_broken_comp`, `σ_max`, `G_DEM`, `break_location = intralayer_VGCF` 가 기존 `S6_vgcfbreak_mold20_B_s101` (`43`개 감소, `0.1292 MPa`, `0.620 mJ/m²`) 을 재현하고, 5시점 원덤프에서 `type 1 + type 2` 합이 매 시점 `$(bonds)` 와 정확히 일치(`오차 0`)한다.
- **`S6B-P2` (문턱 회복)**: 전체 파단 임계 배수(`1× → 2× → 4× → 8×`) 증가에 따라 박리 전 파단 결합 수가 단조 감소하고, `4×` 또는 `8×` 이하에서 `break_location` 이 `intralayer_VGCF → intralayer_AgC` 로 복귀하며 `σ_max` 가 파우치(`~0.27 MPa`) 대비 `> 2.0×` (`> 0.54 MPa`) 를 회복한다.

---

## 2. 파트 B — Stage 8 `B1` Mode II 자유-z 전단 `v/4 = 0.025 m/s` 최종 판정 (`1`런)

- **케이스 ID**: `S8_pilot_mode2_freez_pouch1_s101_v0p025` (`Pouch 1 MPa`, 부직포 VGCF 캐시 `_settled_nonwoven_cnf_s101.json` 동일 사용, `v_pull = 0.025 m/s`, `max_disp = 0.80 µm`, `6,400,000` 스텝, `print_every = 200` → `32,001` 행, `dup_steps = 0`).
- **코드 보완 (`WAD18-01` 해소)**: `scripts/carbon_peel_stage8_mode2_run.py` 의 `parse_shear_trace` 열 수 검사를 `len(p) != 9` 로 엄격화(단위 시험 `T9e` 추가, `10/10 PASS`).
- **최종 의사결정 게이트 (사전 잠금)**:
  1. **`PASS` (B1 해제 후보)**: `dup_steps == 0`, `has_nonfinite == False`, `has_malformed == False`, `tail_flat_ok == True`, 그리고 **`max|σ_zz| / τ_max < 0.05` (`5%`)** 충족 시에만 Mode II 자유-z 파일럿 통과.
  2. **`STRUCTURAL_HOLD_FINAL` (최종 종결)**: `v/4 = 0.025 m/s` 에서도 `max|σ_zz| / τ_max ≥ 0.05` 로 잔류하고 `τ_max` 변동이 `≤ 3%` 이내로 수렴하면, 이는 속도(관성) 부족이 아닌 **유한 강성 자유-z 상판의 구조적 입상 팽창(granular dilatancy) 잔류 한계**로 판정하고 `B1` 본실행을 **영구 `HOLD` (종결)** 처리한다(추가 `v/8` 재시도 금지).
