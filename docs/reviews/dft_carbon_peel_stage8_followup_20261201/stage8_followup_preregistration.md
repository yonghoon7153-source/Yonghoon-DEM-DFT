# Stage 8 사전등록 (v3 — Claude 재확인 `N-P1-1..2` · `N-P2-1..6` · `P1-S8-0/4` · `P3` 전항목 반영)

- **지위**: `W_ad` 후속 단독 트랙 사전등록 (`DEVELOPMENT_DATA_ONLY` · `W_ad` 코어 `Stage 1–7` 과 완전 분리 · 외부 DFT 팀 발송 금지 · `W` 역보정 0건 · `45 °C` 가정 `[미확인]`).
  - **잠금 시점 구분 (`[N-P2-3]`)**: `A1–A3` 본실행, `B1 v/2 = 0.05 m/s` 1런 감속 파일럿(§2.2), `C1` 로컬 시연은 **실행 전 잠금**이다. 반면 `B1` 초기 3런 파일럿(`v = 0.10 m/s`, §2.1) 이후 추가된 강화 기준(`tail_std ≤ 0.05 τ_max · n ≥ 10`, `u_cut`, `dup_steps = 0`, 띠 규칙, `꼬리 25%` 대체 규칙)은 **`[결과 뒤 추가 (post-result tightening, 판정 불변)]`** 표지를 명시한다.
- **트랙 경계 (1저자 확정)**:
  - **Wad 코어 (`Stage 1–7`)**: `Stage 1–5` (`2b63c83b9` `PASS`, 단 `[P1-S8-0 · N-P1-1]` `contact_area_ratio_*` 및 "실접촉 면적 지배 법칙" 철회는 `docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/p1_s8_0_contact_area_errata.md` 로 정정) + `Stage 6` (중력 부직포 VGCF · `break yes` · `4×4 n=3`) + `Stage 7 v2` (`Arm A` 4구 유연·파단 CB 클러스터 + `Arm B` `B2` 제조 압착압 `1–150 MPa` 스윕).
  - **Wad 후속 (단독, `Stage 8`)**: 본 문서가 정의하는 논문 격상용 후속 확장 패키지 (`litdb` 765편 교차 검증 기반).
- **실행 승인 상태 (Claude 재확인 2026-12-02 · 최종 결정 = 1저자)**:
  - `A1 · A2`: 개발 자료 실행 승인 (`N-P2-1` `U_fl` 기준 등록 완료).
  - `A3`: `N-P1-2` 수정 + `"복셀 = 상한"` 틀 삭제 완료 → 실제 침대 1건 시간·메모리 벤치마크 후 적용.
  - `B1 v/2 = 0.05 m/s` 파일럿: 조건부 승인 → 아래 §2.2 사전등록 잠금 후 agy PC 에서 `mode2_freez` 1런 별도 `out-dir` 실행 (`B1` 본런은 여전히 `HOLD`).
  - `C1`: 로컬 개발 자료 실행 및 바뀐 매개변수 smoke 재확인만 수행 (**원고·보고 보류 `HOLD`**).

---

## 0. 사전 `agy 반박` 설계 원장 (v1 §0 복원: `B2` 이관 및 `CUT` 폐기 3건 기록)

| 후보 축 | 판정 | 반영 조치 및 폐기/이관 사유 |
|---|---|---|
| **B2** ($P_{\text{lam}} \le 150\text{ MPa}$ 스윕) | **Stage 7B 이관** | `200–300 MPa` 는 Hertz $\delta/R \approx 30\text{–}38\%$ 비물리 관통 → `150 MPa` 상한 절단 후 Wad 코어 Stage 7 Arm B 로 이관 (`Liao 2025` 절대값 비교 금지). |
| **MDR** (LAMMPS `mdr` 탄소성 박리) | **CUT (폐기)** | `GranSubModNormalMDR` `touch()` $\delta \le 0$ 절단 아티팩트 + 나노 입자 개별 항복강도 $Y$ 미측정 피팅 위험. |
| **B3** (3-계면 `LPSCl|Ag-C` vs `Ag-C` vs `C|SUS`) | **CUT (폐기)** | 일관된 DFT $W_{\text{sep}}$ 부재(무피팅 규율 붕괴) + `LPSCl|Ag-C` 는 SEI/합금화 지배 계면이라 건식 JKR 부적합. |
| **B4** (기계적 호흡 피로 `5↔30 MPa`) | **CUT (폐기)** | 실제 ASSB 호흡($\Delta P = 1.6\text{–}2.4\text{ MPa}$, `Kang 2026`)은 Li 석출/탈리·Ag–Li 합금화·Coble 크리프 지배. 탄성 구 + 취성 BPM 에 S-N 법칙 없음 → 영구 제외. |

---

## 1. Known-Answer 검증 원장 (`scripts/test_stage8_known_answers.py` · 저장소 내장 7/7 PASS)

| 시험 ID | 대응 지적 | 이론/정답 기준 | 검증 결과 (`scripts/test_stage8_known_answers.py`) |
|---|---|---|---|
| **T0** | `P1-S8-0` | `jkr_contact_radius_lammps(R*, E*, γ, δ0·R*) = a0` (CB–CB `a0 = 16.2248 nm`) | **`16.2248 nm` (상대오차 `0.00e+00`)**, `stage1/2/3/7/8` 전량 `delta * Reff` |
| **T1** | `P1-S8-1` | JKR 이탈일 계수 `c_fl = 0.44126` (힘 제어) / `c_fg = 0.63669` (고정 변위), 비 `0.69306` | **`c_fl = 0.44126 · c_fg = 0.63669 · 비 = 0.69306`** (Step B2 실측 재현) |
| **T2** | `P1-S8-3` | 직선 사각 기공 채널 (`ε = 0.0625`) → `transport_tortuosity_tau2 = ε / (D_eff/D0) = 1.00000` | **`D_eff/D0 = 0.062500 · tau2 = 1.000000`** |
| **T3** | `P2-S8-6` | `z=0` (`x∈[0..5]`), `z=nz-1` (`x∈[5..9]`) 만 개방 → `z`-비주기 강제 시 `D_eff_x = 0.0` | **`D_eff_x = 0.0`** (`z`-감김 차단 확인) |
| **T4** | `P2-S8-6` | 반경 `0.25 µm` 단일 구 기공 (`D = 500 nm`, `dx = 20 nm`) → 최대 내접구 직경 | **`inscribed_max_diameter_nm = 466.48 nm`** (`±2dx` 격자 오차 내) |
| **T5** | `P1-S8-4` | 3구 수직 직렬 저항 사슬 (`R_bulk + R_Holm`) → 해석적 직렬 컨덕턴스 `G_series` | **`sig_num = 0.00491587` vs 해석해 (상대오차 `1.76e-16`)** *(구 단일배치 부등식 폐기)* |
| **T6** | **`N-P1-2`** | 직선 통로(`f = 0.0625`) + 떠 있는 `1×1×2` 고립 복셀 군집 & 망 떠 있는 2구 쌍 | **복셀 `f = 0.062500` (정확 · 구 버그 `0.9375` 차단)** · 주기 감김 통로 보존 · **망 상대오차 `0.00e+00`** |

---

## 2. Stage 8 세부 실행 모듈 및 개정(v3) 검증 기준

### 모듈 1 — `A1 · A2 · A3` 0런 후처리 엔진 (`scripts/carbon_peel_stage8_postproc_A1_A3.py`, v3)
- **엄격 입력 규율 (`P2-S8-4`)**: `cases`/`runs` 누락 또는 `pairs_step0`/`atoms_step0` 누락 시 즉시 예외 정지. 케이스별 `W_CC`, `W_AgC`, `E_CB`, `E_CNF` 를 직접 읽어 pair table 생성.
- **`A1` 에너지 원인 분해 (`P1-S8-1`, `N-P2-1`, `P2-S8-1..5`)**:
  - **주 열역학 기준선 (`[N-P2-1]` 사전 등록 잠금)**: LAMMPS `pair_style granular jkr` 실측이 힘 제어(`Step B2 W_sep / W_fc = 1.0000`)이므로, **힘 제어 이탈일 `U_fl = 0.4413 · W · π a0²` 를 `A1` 잔여 계산의 주 기준선(`primary_jkr_baseline = force_controlled_U_fl_0p4413`)으로 잠근다**. 고정 변위 상한 `U_fg = 0.6367 · W · π a0²` (`U_fl / U_fg = 0.6931`) 는 보조 참고열로 병기한다.
  - **파단 위치 분기 및 $z_{\text{frac}}$ 띠 정의 (`P2-S8-2`, `P2-S8-5`, v1 복원)**:
    - 등록 `break_location` 라벨: `interface_delamination`, `interlayer`, `intralayer_AgC`, `mixed` (누락 시 조용히 `'interface'` 로 기본값 부여 금지 → `missing_break_location` + `break_location_missing = True` 기록).
    - `intralayer` 포함 시 `z_frac` 기준 `Ag–C` 내부 파단 띠 `[z_cnf_max - 0.15, z_cnf_max + 0.35] µm` (`|z_1 - z_2| > 0.01 µm`) 로 분기하며, 그 외에는 계면(`type 1 ↔ 2, 3`) 접촉을 사용한다.
  - **BPM 파단일 (`P2-S8-3`)**: `bond_break_stats` 미제공 시 `G_bpm_break_cb3_est_mJm2 = None`, `bond_break_status = "not_provided"` 를 명시 기록한다(현재 코드는 Stage 7 `bond_type 3` 탄성 추정치 단일식이며, 결합 종류별 분리 파단 통계가 없는 입력에서는 잔여에서 `0` 으로 처리됨을 상태 표지로 투명 공개한다).
  - **미분해 잔여 (`P2-S8-1`)**: `G_unattributed_residual_mJm2 = G_DEM − G_JKR_fl_ref − G_BPM` (기전 단정 금지 · 항등식 잔여).
- **`A2` 구조·응력 이방성 (`P2-S8-8`, `P3`)**:
  - `pairs_peak_comp_*.dump` (`A2_peak_loaded`) 와 `pairs_step0_*.dump` (`A2_unloaded`) 를 모두 계산·병기한다 (`peak` 덤프 누락 시 `A2_peak_status = "missing_peak_dump"` 명시).
- **`A3` 역학–전자–기공 3중 물성 (`N-P1-2`, `P1-S8-3..4`, `N-P2-2`, `N-P2-4`)**:
  - **연결 성분 전용 풀이 & 특이성 즉시 중단 (`[N-P1-2]`)**: 복셀 확산(`_solve_voxel_diffusion_axis`)과 접촉망(`_solve_bulk_plus_holm_network_dimensionless`) 모두 **양 반대 경계면에 동시 접속하는 연결 성분(percolating component)만 추출**한 뒤 행렬을 조립한다. `MatrixRankWarning` 또는 비유한(`NaN`/`Inf`) 해 발생 시 `nan_to_num` 은폐 없이 즉시 `RuntimeError` 로 정지한다.
  - **기공 기하**: `dx = 20 nm` 기본, `z`-비주기 강제, `inscribed_max_diameter_nm` 및 `edt_2x_p90_nm`/`edt_2x_median_nm` 병기, 수송 굴곡도 **`transport_tortuosity_tau2_z/xy = ε / (D_eff/D0)`** 사용 (`CLAUDE.md` τ 규약).
  - **전자 접촉망 (`P1-S8-4`, `"복셀 = 상한"` 틀 삭제)**: 직렬 `(입자 벌크 R_bulk + Holm 수축 R_Holm)` 접촉망(`dR = δ·R*`)과 복셀 연속체 모델은 **격자 해상도·정렬에 민감한 두 상보적 모델**이며, 복셀 모델을 접촉망의 보편적 "상한(upper bound)" 으로 부르지 않는다(`dx = 20–35 nm` 실제 겹침 기둥에서 `σ_net / σ_voxel > 1.0` 가능). 절대 `S/cm` 출력 차단, 무차원 상대 비만 출력.
  - **인용 정정 (`[N-P2-2]`)**:
    - **`Sangrós 2020`** (`litdb` 카드 `sangros2020_dem_electrical_conductive_paths_assb`): **Holm 수축 저항도 Kirchhoff 망도 아니다** — `A*` 최단 경로 탐색 + 원기둥 벌크 저항 $R = \rho l / A$ 기반이다.
    - **`Hamasaki 2022`**: 나란한 섬유 겹침 전도도 $G \propto L_{\text{overlap}}$ (Holm 아님, 절연 바인더 피막은 `[미확인]`).
  - **실행 가능성 선측정 완료 (`[N-P2-4]`)**: 직접 LU (`spsolve`) 는 `dx = 40 nm` (`30.5만` 칸)에서 `44.0 s · 1.75 GB` 로 `dx = 20 nm` OOM 위험이 확인되어, `n_int > 4,000` 에서 양정치(SPD) 보장 연결성분 행렬에 **Jacobi 전처리 공액기울기법(`scipy.sparse.linalg.cg`, `rtol = 1e-8`, 미수렴 시 `RuntimeError`)** 을 적용했다. 실제 Stage 5 침대(`3,063`구) `dx = 20 nm` 벤치마크 실측 결과:
    - `pouch_s101` (`[140, 100, 100]`, `140만` 칸): **`19.62 s` · 최대 RSS `462.1 MB`** (`por = 0.676`, `Dmax = 927.1 nm`, `τ²_z = 1.654`, `τ²_xy = 1.333`).
    - `mold_s101` (`[107, 100, 100]`, `107만` 칸): **`23.55 s` · 최대 RSS `318.0 MB`** (`por = 0.571`, `Dmax = 688.2 nm`, `τ²_z = 2.227`, `τ²_xy = 1.507`, `σ_vox = 0.02144`, `σ_net = 0.01390`, `net/vox = 0.6485`).
    - Stage 7 (`~145만` 칸) 및 Stage 6 (`~580만` 칸) 모두 수십 초–수 분 · `< 2 GB` 메모리 내에서 안정 실행 가능함을 실측 확인했다.

### 모듈 2 — `B1` 전단 & 45° 혼합모드 박리 (`scripts/carbon_peel_stage8_mode2_run.py`, v3)
- **모드 물리 명칭 (`P2-S8-10`, `P3-S8-1`)**:
  - `mix45` (`disp_path_45deg_mixed`): 그립 이동 경로각 `45°`, 인장 전용 `T_eff_tensile_only_max_MPa` 병기. **v1 파일럿 기준 복원**: `truncated = False` (완전 이탈) 및 `dup_steps = 0`.
  - `mode2_freez` (`zero_normal_load_freez_shear`): `fix f_top top_grip rigid/nve single force 1 off off on torque 1 off off off`.
  - `mode2_constz` (`fixed_height_constz_diagnostic`): 고정 높이 진단 대조 (`Bucci 2017/2018` 카드에 Mode II 매개변수 없음 명시).
- **꼬리 평탄화 및 프로토콜 값 명시 (`P2-S8-9`, `P3-S8-3`)**:
  - **`[결과 뒤 추가 (post-result tightening, 초기 3런 판정 불변)]`**: `u_cut_um`, `tail_window_um` (`[0.60, u_cut]` · `u_cut < 0.70` 시 대체 규칙 `[0.75 u_cut, u_cut]` 즉 꼬리 25%), `tail_n_samples ≥ 10`, `tail_std ≤ 0.05 τ_max`, `dup_steps = 0`, `truncated = not tail_flat_ok`.
  - `G_II_excess_protocol_J_m2` 는 프로토콜 의존 값이며, `A_app`, 상자 크기, 원자 수, `code_git_sha`, `lammps_bin_sha256_16`, `timestamp_utc`, `dup_steps` 를 모든 JSON 에 자동 기록한다 (`P2-S8-11`; 참고: `s6 · s7` 은 agy PC 로컬 전용, seed `101` 기준).

#### §2.1 `B1` 초기 3런 파일럿 실측 (`v = 0.10 m/s`, `seed 101`, `stage8_b1_pilot_summary.json` · 원곡선 3건 `b1_pilot_v010_raw/` 수록)
| 파일럿 케이스 (`Pouch 1 MPa`, `v = 0.10 m/s`) | $\tau_{\max}$ (`MPa`) | $\sigma_{\text{comp,dil}}$ (`MPa`) | $\sigma_{\text{tens}}$ (`MPa`) | $\max|\sigma_{zz}|/\tau_{\max}$ | 최대 $u_z$ (`nm`) | 꼬리 $\tau_{\text{res}}$ / 끝 $T_{\text{eff}}$ (`MPa`) | 주 에너지 (`mJ/m²`) | 원적분 (`mJ/m²`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`mix45`** | `0.0868` ($T_{\text{eff}}=0.1952$) | `0.0282` | `0.1790` | — | `+226.3` | 끝 $T_{\text{eff}} = 0.00026$ (`trunc=False`, 구 청크 `dup=32`) | **`6.39`** (전단 `18%`) | `6.39` |
| **`mode2_freez`** | **`0.2331`** | **`0.0167`** | `0.0143` | **`0.0718`** (`> 0.05` **FAIL**) | **`+207.3`** | $\tau_{\text{res}} = 0.0040$ (**`tail_std = 0.004962`**, `2.13% ≤ 5%`, **`flat=True`**, 구 청크 `dup=80`) | **`25.87`** ($G_{II,\text{ex}}$) | `28.05` |
| **`mode2_constz`** | `0.5591` | `0.5990` | `0.0022` | `1.0715` (진단 대조) | `0.0` | $\tau_{\text{res}} = 0.4225$ (**`tail_std = 0.051382`**, `9.19% > 5%`, **`flat=False`, `trunc=True`**, 구 청크 `dup=80`) | `6.25` ($G_{II,\text{ex}}$) | **`282.59`** |

- **원곡선 실검산 정정 (`P2-S8-11` · `P3` 완전 해소)**: 초기 `v2` 문서의 `tail_std = 0.00124 / 0.0128 MPa` 는 `A_app = 4.0` 으로 이중 나눗셈된 오기였다. `b1_pilot_v010_raw/shear_trace_*.txt` 3건 원자료에서 `parse_shear_trace` 로 실검산한 정확한 값은 `mode2_freez` **`0.004962 MPa` (`2.13%`, `flat=True`)**, `mode2_constz` **`0.051382 MPa` (`9.19%`, `flat=False`, `truncated=True`)** 이다. 또한 초기 청크 루프(`run 20000`)에서 발생하던 경계 중복행(`dup_steps = 32 / 80`)을 `mode2_freez/constz` 단일 연속 `run` 및 `mix45` `pre no` 로 수정하여 §2.2 감속 파일럿부터 **`dup_steps = 0`** 을 강제한다.

#### §2.2 `B1 v/2 = 0.05 m/s` 감속 파일럿 사전등록 (실행 전 잠금 · Claude 조건부 승인 반영)
- **실행 범위**: agy PC 로컬 단독 실행, **`mode2_freez` 1런** (`Pouch 1 MPa`, `seed 101`, `v_pull = 0.05 m/s`, `max_disp = 0.80 µm`).
- **출력 분리**: 기존 `b1_pilot` 과 분리된 전용 디렉터리 `stage8_b1_pilot_v005_20261202/` 에 저장하고, 원곡선(`shear_trace_*.txt`)과 전체 메타 JSON 을 커밋한다.
- **통과 문턱 (초기와 동일)**: `max(|σ_comp|, |σ_tens|) / τ_max < 0.05` AND `tail_flat_ok = True` (`tail_std ≤ 0.05 τ_max`, `n ≥ 10`) AND `dup_steps = 0`.
- **사전 고정 결정 규칙 (결과 보기 전 잠금)**:
  - **통과(`PASS`)** → `B1` 본런 속도를 **`v/2 = 0.05 m/s`** 로 채택 (1저자·Claude 최종 승인 후 개시).
  - **실패(`FAIL`)** → **`v/4 = 0.025 m/s` 1회 추가 검증 또는 `B1` 보류(`HOLD`)**.

#### §2.3 `B1 v/2 = 0.05 m/s` 감속 파일럿 실측 및 사전 고정 판정 (`b1_pilot_v005_raw/` 원곡선 동봉)
- **실행 기록**: `code_git_sha = cb85e325e135` (`dup_steps = 0` 단일 연속 `run` 수정판), `wall = 3,676.7 s (61.3 min)`, `n_rows = 16,001`, **`dup_steps = 0` (수정 검증 PASS)**.

| 지표 (`mode2_freez`, `Pouch 1 MPa`, `s101`) | `v = 0.10 m/s` (초기) | **`v/2 = 0.05 m/s` (신규)** | 변화 (`v/2` vs `v`) | 사전 문턱 |
|---|---:|---:|---:|---|
| `dup_steps` | `80` (구 청크 버그) | **`0`** | 수정 완료 | `== 0` (**PASS**) |
| `tau_max` (`MPa`) | `0.23310` | **`0.22978`** | **`-1.42%`** | 속도 수렴 참고 |
| `G_II_excess_protocol` (`mJ/m²`) | `25.865` | **`29.163`** | `+12.75%` | `tail_res` 감소 반영 |
| `G_II_raw_diagnostic` (`mJ/m²`) | `28.046` | **`29.616`** | `+5.60%` | 참고 |
| `tau_res_tail` (`MPa`, `[0.60, 0.80] µm`) | `0.00396` | **`0.00100`** | `-74.7%` | ~0 수렴 |
| `tail_std` (`MPa`, `% of τ_max`) | `0.004962` (`2.13%`) | **`0.003858` (`1.68%`)** | `-22.2%` | `≤ 5%` (**PASS**) |
| `sigma_comp_dilatancy_max` (`MPa`) | `0.01674` (`7.18%`, `u=0.29070 µm`) | **`0.01303` (`5.67%`, `u=0.04210 µm`)** | **`-22.18%`** | `< 5%` |
| `sigma_tensile_max` (`MPa`) | `0.01432` (`6.14%`, `u=0.04440 µm`) | **`0.01575` (`6.85%`, `u=0.04320 µm`)** | **`+10.01%` (증가)** | `< 5%` |
| **`max|σ_zz| / τ_max`** | **`0.0718` (`7.18%`, 압축 @ `0.29070 µm`)** | **`0.0685` (`6.85%`, 인장 @ `0.04320 µm`)** | **`-4.5%` (원정밀도 `-4.54%`, 부호·좌표 이동)** | **`< 5.0%` (`GATE_FAIL`)** |

- **사전 고정 규칙 판정 (골대 이동 없음)**: **`GATE_FAIL_DILATANCY_OR_TAIL_THRESHOLD`** (`max|σ_zz|/τ_max = 0.0685 > 0.05`) → §2.2 잠금 규칙 그대로 **`B1` 본런 `HOLD` 유지** (`v/4 = 0.025 m/s` 1회 시도 또는 `B1` 보류는 1저자·Claude 최종 결정).
- **원곡선 분위수 진단 (`v0p05_sigzz_diagnostic.json`, 골대 변경 아님 · 원인 파악 전용)**:
  - 전체 `16,001` 행 중 `|σ_zz|/τ_max` 는 **중앙값 `0.414%` · `p95 = 1.191%` · `p99 = 2.206%`** 로 전 구간의 `99.96%` 가 `5%` 훨씬 아래에 머문다.
  - `5%` 를 넘긴 행은 **`6 / 16,001` 행 (`0.0375%`)** 뿐이며, 모두 전단 최대 파단 직후 **`u_x = 0.04210–0.04425 µm` (`2.15 nm` 폭)** 구간에서 발생했다. 감속 후 최대 압축 팽창응력은 `0.01674 → 0.01303 MPa` (`-22.18%`)로 줄었으나 최대 인장 법선응력은 `0.01432 → 0.01575 MPa` (`+10.01%`)로 오히려 증가했고, `max|σ_zz|` 지배 사건 자체가 **`0.29070 µm` 압축 피크에서 `0.04320 µm` 인장 피크로 바뀌었으므로 동일 사건의 감쇠라는 해석은 보류한다**. 따라서 `v/4 = 0.025 m/s` 를 추가로 돌려도 `max` 단일 점 문턱(`5%`) 통과는 불확실하며, **`B1` 보류(`HOLD`) 또는 문턱/감쇠 재설계 여부는 1저자·Claude 판단에 맡긴다**.

### 모듈 3 — `C1` 로컬 MOOSE 2D 평면변형률 CZM 개념 시연 (`scripts/carbon_peel_stage8_c1_moose_czm.py`, v3)
- **지위**: **로컬 개발 자료 실행만 허용 · 원고·보고 보류(`HOLD`)**. 해제 조건 = `B1` 본런 정리 + 아래 매개변수 출처표 + 바뀐 매개변수 smoke 재확인 완료.
- **핵심 한계 명시 (`[N-P2-5]`)**: 현재 `C1` 의 파괴 모드 전환(계면 박리 ↔ `intralayer_AgC`)은 **매개변수 배치(`sig_inter < sig_intra` vs `sig_inter > sig_intra`)로 정해지는 개념 시연**이며, **몰드 계면 강도는 DEM 이 직접 재지 못했다(DEM 은 `Ag–C` 내부에서 먼저 파단했으므로 하한만 안다)**.
- **4층 스케일 분리 (`P2-S8-13`)**: (1) $W_{\text{sep}}$ (DFT) ≠ (2) $G_{\text{DEM}}$ (`~0.0056–0.062 J/m²`, 몰드/파우치 `~2.4–2.8×`) ≠ (3) $\Gamma_{\text{inter}}$ (실험 계면 인성, `Liao 2025`) ≠ (4) $G_{c,\text{bulk}}$ (`~5.3–6.2 J/m²`, `Song 2025` 다공 LPSCl **벌크** 인성).
- **`C1` 매개변수 출처표 (`[N-P2-5]`)**:

| 매개변수 | 파우치 | 몰드 | 출처 및 검증 수준 |
|---|---:|---:|---|
| `E_vgcf` (`MPa`) | `90.0` | `90.0` | 문헌 Fig. S12 거시 5 MPa 할선 계수 (DEM 산출값 아님) |
| `E_agc` (`MPa`) | `500.0` | `500.0` | **`가정 [미확인]`** (직접 DEM/실험 계측 없음) |
| `sig_inter` (`MPa`) | `0.30` | `0.87` | 파우치: Stage 1–3 DEM `σ_max` (`0.21–0.31 MPa`); **몰드: DEM 은 내부 파단(`0.58–0.83 MPa`)으로 하한만 제공 — `0.87 MPa` 는 모드 전환 시연용 배치값** |
| `sig_intra` (`MPa`) | `0.55` | `0.55` | 몰드: Stage 1–3 `intralayer_AgC` (`0.54–0.61 MPa`); **파우치에 동일값 적용은 `가정 [미확인]`** |
| `GI_inter` (`J/m²`) | `0.012` | `0.032` | 파우치: Stage 1–3 `G_DEM` (`~0.011 J/m²`); 몰드: `2.67×` 배치 (`G_DEM` 국소 비 `2.4–2.8×` 범위) |
| `GI_intra` (`J/m²`) | `0.024` | `0.024` | Stage 1–3 몰드 `G_DEM` 내부 파단 하한 (`~0.026 J/m²`) |
| `tau_inter / tau_intra / GII_*` | `0.25 / 0.45 / 0.025–0.050` | `0.72 / 0.45 / 0.068–0.050` | **`출처 없음 [미확인]`** (`B1` 본런 보류 중 · 시연용 임시값) |

---

## 3. 공통 규율 (v1 §2 복원 · Stage 1–7 계승)

1. $W_{\text{sep}}$ (DFT) $\neq G_{\text{DEM}}$ (DEM 하한) $\neq \Gamma$ (실험 실용 인성) — 동일 표·동일 줄 혼합 금지.
2. `frame[4]`: 문헌 실험값(`Liao 2025`, `Kang 2026`, `Song 2025`, `Park 2025`, `Sandoval 2025`)은 독립 대조 표적이지 보정 표적이 아님.
3. 공개 저장소 위생 `HYGIENE_HITS = 0`, `dup_steps = 0`, 전 런 3D 궤적·접촉 스냅샷 보존.
