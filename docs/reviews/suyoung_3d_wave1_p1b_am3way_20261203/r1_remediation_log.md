# Codex Round 1 (`XCTFREE-3DMPM-R1`) 적대적 감사 전수 보완 원장 (`R1-01` – `R1-10`)

- **작성일**: 2026-12-03 (`DEVELOPMENT_DATA_ONLY`)
- **대상 리뷰**: `XCTFREE-3DMPM-R1` (`HOLD` · 기준 커밋 `d14155c5f3e4c2fc58cbf6e1500e20ea5cae4ee5`)
- **보완 브랜치**: `agy/suyoung-1130` (원본 `d14155c5f` 무훼손, 추가 커밋으로 누적 기록 · `push` 미수행)
- **로컬 검증 현황**: `unittest 26/26 PASS` (`test_suyoung_3d_stage4_dev.py` `16/16` + `test_suyoung_3d_am_benchmark.py` `10/10`, 실행 시간 `8.3s`) · `HYGIENE_HITS = 0`

---

## 0. 총괄 처분 상태표 (`R1-01` – `R1-10`)

> **원칙**: 코드·단위검증·설계문서 수정으로 즉시 닫힌 항목과, **Wave 1B GPU 재실행 / Wave 2 희소 커널 구현 이후에만 닫히는 항목**을 엄격히 분리한다. 현재 진행 중인 Wave 1(`d14155c5f`) 결과는 개발 진단 자료로만 보존하며, 강체 AM 모델 최종 채택 및 Wave 2 후막 확대는 본 원장의 `OPEN_GPU` 게이트 통과 전까지 **`HOLD` 유지**한다.

| ID | 등급 | Codex 지적 요지 | 코드·테스트 조치 상태 | 문서(Blueprint v2) 상태 | 잔여 GPU / 후속 게이트 |
|---|---|---|---|---|---|
| **R1-01** | **P0** | `full_mpm` 후처리에서 변형 AM을 초기 반경 구로 재작도해 SE 덮어쓰기 → 구 vs 편평 타원체 구분 불가 | **CLOSED (코드+테스트)** (`deformed_mpm_points` 직접 다수결 복셀화, 축별 반경 `extract_deformed_am_shape_stats`, 방향별 접촉면 `am_se_face_dir_um2`, 잔존 SE 목 `min_se_z_slice_frac`, `--save-state .npz` 체크포인트) | **CLOSED** | `OPEN_WAVE1B_GPU`: Wave 1B에서 `--save-state` 켜고 모델 ③ 재실행 후 실제 변형 형상·접촉면·잔존 목 비교 |
| **R1-02** | **P0** | 1% 간격 비중첩 6구가 `4c·5c·6c` 모두 원점 절점 문턱 초과 → 4슬롯 절사 시 절점 질량 1/3 소실 | **CLOSED_REF (CPU 참조+테스트)** (`suyoung_3d_r1_validators.py`: `p2g_exact_sorted_numpy` vs `p2g_4slot_with_spill_numpy` 손실 0.0, 최대 오차 `< 1e-14`) | **CLOSED** (`4-Slot + 무손실 보조 버퍼`로 전면 개정) | `OPEN_WAVE2_CUDA`: Wave 2 CUDA 구현 시 `(node, grain_id)` 전수 정렬 참조 대조 + CAS/오버플로율/워프 계측 |
| **R1-03** | **P0** | `SE=1` vs `step3_sigma` `SE=6` 미번역, `downsample=2` 체커보드 `0→1`, 비수렴 CG `1.5`, `FV/Holm` 혼재 | **CLOSED (코드+테스트)** (정본 `SID_VOID=0, AM_S=1, AM_P=2, SE=6`, `downsample=1` 기본값, 6-이웃 BFS `check_6conn_percolation_z`, CG 잔차+플럭스 fail-closed 게이트, 동일 형상 `r_gb=0 vs >0` 분리 해석) | **CLOSED** | `OPEN_WAVE1B_GPU`: Wave 1B 저장 `.npz` (`sid` + `se_gids`)에 `step3_sigma.py` 실연동 및 `r_gb=0 vs >0` 대조 |
| **R1-04** | **P0** | `180 µm · Φ₀=0.45 · 85 wt%`는 `26.6436 mg/cm²` (`5.33 mAh/cm² @ 200 mAh/g`, 1-Li 한계 `7.34 < 8`) | **CLOSED (검증기+테스트)** (`compute_areal_loading_budget`: `26.6436 mg/cm²`, `300.26 mAh/g > 275.51` 자동 차단, `H₀=270.23 µm` / `Φ₀=0.67558` 정밀 산출) | **CLOSED** (표적 용량·높이·`21.7/18.1 GB` VRAM·11–21.7일 전면 재계산) | `OPEN_WAVE3`: 실측 가역용량·면적질량·실제 GPU 할당 고수위 프로파일링 후 후막 격자 확정 |
| **R1-05** | **P1** | 아핀-제외 감쇠도 포물선 속도장 `v/V=(z/H)²`에서 순충격 `2.18 MPa`·정지 질점 KE 증가 가능; 상판 상한 속도 `+v_wall` 잔류 및 `det` 후 재접촉 미취소 | **CLOSED (코드+테스트)** (양 스크립트 기본값 `damp_load_dev=0.0` 유지, 상판 상한 `v_plate_eff=(z_next-z_lid)/dt=0`, `det` 후 `p_top > thr` 시 `detached=False` 취소 + `recontact_after_detach` 기록) | **CLOSED** (`ζ_load=0` 기준선 + `DEV02` 진단용 한정 명시) | `OPEN_WAVE1B_GPU`: Wave 1 `Z00` vs `DEV02` 동일 변위 반력·양단 충격·에너지 수지·안정창 확인 |
| **R1-06** | **P1** | 침투 마찰 접촉(`d=0.9, R=1, μ=0.25`) `ΔL_z=+0.049`; `ν_SE=0.36`에서 `c_AM/c_SE=1.333`으로 유지 물리시간 `75.03%` 불일치; `AM_3WAY_PASS`가 U4만 검사 | **CLOSED (코드+테스트)** (공유 작용점 `r_c=dvec` 적용 → `ΔL ≡ 0`, `--beta-pos` 구성 가능, `hold_steps_eff`·`max_unload_steps_eff` 물리시간 정합, 변형 3×3 관성텐서 `I_mat` 및 `KE_trans/rot/int` 분리, `ΣJ_p V_p0` 변형 체적률, `evaluate_3way_selection_verdict` 짝별 종합 판정기) | **CLOSED** (`c_AM/c_SE=1.333 @ ν=0.36` 및 사전등록 원기준/개정기준 구분) | `OPEN_WAVE1B_GPU`: Wave 1B에서 공유 작용점·동일 물리시간·`μ=0.25` 반속 짝 포함 재실행 및 `evaluate_3way_selection_verdict` 적용 |
| **R1-07** | **P1** | `4–5c`는 인증된 공통 최소 해상도 아님 (`D_SE=0.7 µm` 시 `2.8–3.5c`, `8→12c` 과거 단상 `+4.80%p` 이동) | **N/A (설계·실행 규약)** | **CLOSED** (`4–5c` 탐색 격자 한정, 소형 동일 시편 `6→8→12c` + 격자 원점 이동 수렴 게이트 신설) | `OPEN_WAVE1B_GPU`: Wave 1B에 `20×20×18 µm` `6c vs 8c` (+ 원점 이동) 정련 짝 포함 |
| **R1-08** | **P1** | `2W/R / 300 MPa`는 밀도 변화 상한이 아니고 `P=0`에서 미정의; `G_c`, `σ_coh`, `W_ad`와 `h∫σdε_inel=G_c` 미분리; 파쇄율 SC/PC 순환성 | **N/A (설계·물리 규약)** | **CLOSED** (`Π_adh` 응력 척도비로 격하, `P=0` 미정의 명시, Bažant 균열대 에너지 `G_c` vs `σ_coh` 분리, `ΔV=±5% → ΔR=-1.695/+1.640%`, SC 음성 대조 신설) | `OPEN_WAVE3`: 독립 계면 3단계(개방→재접촉→재개방) 및 단입자 압괴/SC 음성 대조 선행 |
| **R1-09** | **P1** | XCT 동급·95% 정합·코퍼스 2–4일 과대 추정 (`60–100` 정밀 후막 × `22–26h` / 5 GPU = `11–21.7일`) | **N/A (설계·일정 규약)** | **CLOSED** (외부 보류 시편 XCT 검증 전제조건, 그룹 분할 CV + 물리단위 잔차, 규모별 `18h / 2.2d / 11–21.7d+` 분리 표기) | `OPEN_WAVE2_4`: 외부 보류 시편 검증 및 실측 런타임으로 일정 재보정 |
| **R1-10** | **P2** | 단방향/왕복 파동 횡단(`12.7` vs `6.37` 왕복), `%/%p`, 초기/압밀 두께, `GB/GiB`, 입력 `ν·K·시각` 표 규약 혼용 | **N/A (표기 규약)** | **CLOSED** (Blueprint v2 전체 표에 규약 정의 블록 및 행별 입력 `ν, K, H₀, 시각` 명시) | 지속 준수 |

---

## 1. 핵심 코드 수정 및 단위검증 증거 (`26/26 PASS`)

### 1.1 수정·신규 파일 목록 (`agy/suyoung-1130`)
1. `scripts/suyoung_3d_am_benchmark.py`
   - **R1-01**: `compute_voxel_metrics_and_tau2(..., am_pts_box=..., am_gids=...)`에서 `full_mpm`은 초기 반경 구 재작도 없이 **실제 변형 AM·SE 물질점 다수결(`cnt_am > cnt_se`)**로 직접 복셀화(`am_vox_source="deformed_mpm_points"`).
   - **R1-01**: `extract_deformed_am_shape_stats`로 각 AM 입자의 변형 주반축 `(a_max, a_mid, a_min) = sqrt(5 * eigval(Cov))`과 종횡비 복원; `am_se_face_dir_um2` (`x/y/z` 법선별 접촉면) 및 `min_se_z_slice_frac` (z-단면 최소 SE 잔존 목 분율) 동시 산출; `--save-state <path.npz>`로 변형 좌표·`am_gids`·`se_gids`·`sid` 3D 복셀 체크포인트 저장.
   - **R1-03**: 정본 `step3_sigma.py` 상 코드(`SID_VOID=0, SID_AM_S=1, SID_AM_P=2, SID_SE=6`) 강제; `downsample=1` 기본값; 6-이웃 BFS `check_6conn_percolation_z`; `_solve_tau2_fv_numpy`에 진성 잔차(`rel_res`) + 양단 플럭스 보존(`flux_imbalance <= 0.02`) fail-closed 수렴 게이트 및 동일 형상 입계 저항(`r_gb >= 0`) 분리 기능 추가.
   - **R1-06**: CPU 원함수 `rigid_am_se_node_contact_numpy` 및 CUDA Step 5 커널 모두 **공유 작용점 `r_c = dvec = x_node - x_am`** (`dist2 * inv_Ia`) 적용으로 침투 마찰 접촉의 각운동량 보존(`ΔL ≡ 0`) 복원; `--beta-pos` 구성 가능; `dt_se_ref` 기준 **동일 물리 유지시간(`hold_steps_eff`)** 및 **동일 물리 제하 이동거리(`max_unload_steps_eff`)** 정합; 변형 AM 실제 3×3 관성텐서 `I_mat` 기반 `KE_am_trans / rot / int` 분리; `compute_deformed_solid_vol_box()` (`Σ det(F_p) V_p0`) 추가; `evaluate_3way_selection_verdict()` 짝별 종합 판정기 분리 구현.
2. `scripts/suyoung_3d_stage4_dev.py`
   - **R1-05**: `auto_detach` 및 고정 제하 루프에서 상판이 상한 도달 시 `v_plate_eff = (z_next - z_lid) / dt`로 속도 0 정합; `detached == True` 이후 `p_top > detach_threshold_gpa` 재접촉 발생 시 `detached = False` 취소 및 `recontact_after_detach = True` 기록; `trace`에 `t_phys`, `ke_step` 추가.
3. `scripts/suyoung_3d_r1_validators.py` *(신규)*
   - **R1-02**: `p2g_exact_sorted_numpy` (무제한 `(node, grain_id)` 전수 합산 참조) vs `p2g_4slot_with_spill_numpy` (4슬롯 고속 경로 + 손실/무손실 보조 버퍼 대조).
   - **R1-04**: `compute_areal_loading_budget` (`Q_A = H₀ Φ₀ ρ_solid w_AM C_sp`, NCM811 1-Li 이론상한 `275.51 mAh/g` 자동 검사 및 필요 `H₀`, `Φ₀` 역산).
4. `scripts/test_suyoung_3d_am_benchmark.py`
   - Codex Round 1 반례 5건 직구현 회귀 테스트 추가 (`10/10 PASS`, 기존 `stage4_dev` `16/16` 합 **`26/26 PASS`**):
     - `test_r1_01_sphere_vs_oblate_spheroid_distinguished`: 동일 중심·동일 체적 구(`R=3.0 µm`) vs 편평 타원체(`a=b=3.60, c=2.083 µm`)에서 ① 주반축 복원, ② 총 접촉면 및 `z`-법선 접촉면 `+35%` 이상 급증, ③ 잔존 SE 목 축소(`min_se_z_slice_frac`) 및 Fricke 초과 굴곡도(`τ²-1 > 1.5×`) 상승, ④ **완전 동일 SE 환형 구름(`r_xy >= 3.50 µm`)**에서 구 접촉 `0.0` vs 타원체 접촉 `> 10 µm²` 입증.
     - `test_r1_02_6sphere_1pct_gap_lossy_vs_lossless_4slot_spill`: 1% 간격 6구(`±1.01√2 R`)가 `4c, 5c, 6c` 모두 원점 절점에서 `6/6` 문턱 초과함을 재현, 절사 시 질량 손실 확인, 무손실 보조 버퍼 적용 시 전수 정렬 참조와 최대 오차 `< 1e-14` 일치 확인.
     - `test_r1_03_sid_contract_checkerboard_nonconverged_and_rgb_separation`: `SE == 6` 계약, `2×2×8` 체커보드 비관통(`σ=0`), `maxiter=1` 비수렴 fail-closed(`converged=False, σ=0`), 2-입자 직렬 기둥 `r_gb=0 → 3` 정확 해석해 `1.0 → 7/10 = 0.70` 검증.
     - `test_r1_04_areal_loading_budget_catches_infeasible_8mah`: `180 µm, Φ₀=0.45, 85 wt%`의 `26.6436 mg/cm²` · `300.26 mAh/g` · `physically_feasible_1li == False` 포착 및 `H₀ = 270.23 µm` 정합 검증.
     - `test_r1_06_penetrated_sliding_exact_angular_momentum_and_selection_gate`: 침투 마찰 접촉(`d=0.9, R=1.0, μ=0.25, β=0`)에서 `|ΔL| < 1e-13` 및 `ΔKE < 0` 확인, 변형 AM 복셀 없는 오라클에 대한 `evaluate_3way_selection_verdict` 자동 거부 검증.

---

## 2. 재현 명령 (로컬 CPU · GPU 불필요)

```bash
python3 -m unittest -v scripts/test_suyoung_3d_stage4_dev.py scripts/test_suyoung_3d_am_benchmark.py
```

---

## 3. 다음 GPU 검증 게이트 (Wave 1B — 현재 Wave 1 종료 후 별도 투입)

현재 주행 중인 Wave 1(`d14155c5f`)은 중단 없이 개발 진단 자료로 회수·보관하고, 아래 **Wave 1B R1-보완 재실행**으로 `OPEN_WAVE1B_GPU` 항목을 정식 판정한다:
1. **3-Way R1-보완 짝 (`20×20×18 µm`, `--save-state .npz` 활성화)**:
   - Model ① (`hard_rigid`, `r_c=dvec`, `beta_pos=0.0` 대조 포함), Model ② (`hertz_rigid`), Model ③ (`full_mpm`, `deformed_mpm_points` 복셀화 + 동일 물리시간 `hold/unload`).
   - `μ = 0.25` 반속 짝(`v_wall/2`) 추가 + `evaluate_3way_selection_verdict` 자동 평가.
2. **소형 격자 정련 + 원점 이동 짝 (`R1-07`)**:
   - 동일 시드 `20×20×18 µm`에서 `6c (dx=0.167 µm)` vs `8c (dx=0.125 µm)` 및 `0.5 dx` 원점 이동 대조로 `Φ`, `f_AM`, `A_real`, `τ²_bulk` 메시 수렴 오차 실측.
3. **동일 형상 `r_gb` 수송 분리 (`R1-03`)**:
   - Wave 1B 저장 `.npz` (`sid` + `se_gids`)에 `step3_sigma.py` 및 `r_gb = 0 vs >0` FV 대조 직접 실행.
