# Stage 8 사전등록 (v2 — Claude 내부 반박 리뷰 `P1-S8-0..4` · `P2-S8-1..13` · `P3-S8-1..3` 전항목 반영)

- **지위**: `W_ad` 후속 단독 트랙 사전등록 (**실행 전 잠금 · 개정 v2** · `DEVELOPMENT_DATA_ONLY` · `W_ad` 코어 `Stage 1–7` 과 완전 분리 · 외부 DFT 팀 발송 금지 · `W` 역보정 0건 · `45 °C` 가정 `[미확인]` · **실행 승인 상태: `A1–A3` / `B1` / `C1` 전부 보류(`HOLD`), Claude 재확인 및 1저자 승인 전 본런 금지**).
- **트랙 경계 (1저자 확정)**:
  - **Wad 코어 (`Stage 1–7`)**: `Stage 1–5` (`2b63c83b9` `PASS`, 단 `[P1-S8-0]` `contact_area_ratio_*` 는 `p1_s8_0_contact_area_errata.md` 로 정정) + `Stage 6` (중력 부직포 VGCF · `break yes` · `4×4 n=3`) + `Stage 7 v2` (`Arm A` 4구 유연·파단 CB 클러스터 + `Arm B` `B2` 제조 압착압 `1–150 MPa` 스윕).
  - **Wad 후속 (단독, `Stage 8`)**: 본 문서가 정의하는 논문 격상용 후속 확장 패키지 (`litdb` 765편 교차 검증 기반).

---

## 0. Claude 내부 반박 리뷰 (`P1-S8-0..4` · `P2-S8-1..13` · `P3-S8-1..3`) 반영 및 Known-Answer 시험 원장

모든 후처리·전단·CZM 코드는 실행 전 아래 **6종 알려진 해(Known-Answer) 시험**에서 **수정 전 5/5 FAIL → 수정 후 6/6 PASS** 를 확인했다 (`scratch/test_stage8_known_answers.py`).

| 시험 ID | 대응 지적 | 이론/정답 기준 | 수정 전 (`FAIL`) | 수정 후 (`PASS`) |
|---|---|---|---|---|
| **T0** | `P1-S8-0` | `jkr_contact_radius_lammps(R*, E*, γ, δ0·R*) = a0 = 22.724 nm` | `a(δ0) = 63.383 nm` (`7.8×` 넓이 과대) | **`22.724 nm` (오차 `0.00e+00`)**, `stage1/2/3/7/8` 전량 `delta * Reff` 수정 |
| **T1** | `P1-S8-1` | JKR 이탈일 계수 `c_fl = 0.4413` (힘 제어) / `c_fg = 0.6367` (고정 변위), 비 `0.6931` | `c_fg = 0.3431` (식 오류) | **`c_fl = 0.4413` · `c_fg = 0.6367` · 비 `0.6931`** (Step B2 실측 재현) |
| **T2** | `P1-S8-3` | 직선 원통 기공 채널 → 수송 굴곡도 `τ² = ε / (D_eff/D0) = 1.0000` | 키 이름 `geom_tortuosity_tau_z` 오명명 | **`tau2 = 1.00000`**, 키 `transport_tortuosity_tau2_z/xy` 통일 (`CLAUDE.md` τ 규약) |
| **T3** | `P2-S8-6` | 중간 차단 `z`-슬랩(`z=0`, `z=nz-1` 만 개방) → 면내 `D_eff_x = 0` (`z`-감김 금지) | `D_eff_x = 0.0475` (가짜 `z`-감김) | **`D_eff_x = 0.000000`** (`z`-방향 비주기 경계조건 강제) |
| **T4** | `P2-S8-6` | 반경 `0.25 µm` 단일 구 기공 (`D = 500 nm`) → 최대 내접구 직경 | `2·median(EDT) = 111.8 nm` (`0.22×`) | **`inscribed_max_diameter_nm = 463.7 nm`** (`dx=25 nm` 격자 오차 내; `dx=20 nm` 기본) |
| **T5** | `P1-S8-4` | 수직 접촉 구 기둥 → 직렬 `(입자 bulk + Holm 수축)` 망 `≤` 고체 복셀 상한 | 순수 Holm 망 `> 복셀` (`2.0–3.8×`) | **`σ_net = 0.02050 ≤ σ_voxel = 0.02453` (`비 = 0.8359 ≤ 1.0`)**, CNF `×2` 근거 없는 배수 삭제 |

---

## 1. Stage 8 세부 실행 모듈 및 개정(v2) 검증 기준

### 모듈 1 — `A1 · A2 · A3` 0런 후처리 엔진 (`scripts/carbon_peel_stage8_postproc_A1_A3.py`, v2)
- **엄격 입력 규율 (`P2-S8-4`)**: `cases`/`runs` 가 비어 있거나, `pairs_step0`/`atoms_step0` 가 누락된 경우 조용한 통과·Hertz 재구성을 금지하고 **즉시 예외 정지(`FileNotFoundError`/`RuntimeError`)**. 케이스별 `W_CC`, `W_AgC`, `E_CB`, `E_CNF` 를 직접 읽어 pair table 을 생성한다 (`w_lookup[(3,3)] = W_CC = 0.332` 일치).
- **`A1` 에너지 원인 분해 (정의 단일화 개정 표지 · `P1-S8-1`, `P2-S8-1..5`)**:
  - **열역학 기준선**: LAMMPS `pair_style granular jkr` 의 힘 제어 이탈일 `U_fl = 0.4413 · W · π a0²` 및 고정 변위 상한 `U_fg = 0.6367 · W · π a0²` (비 `0.6931`) 를 함께 보고한다.
  - **파단 위치 분기 (`P2-S8-2`)**: Stage 1–7 실제 라벨(`interface_delamination`, `intralayer_AgC`, `mixed`)에 맞춰 `intralayer` 포함 시 Ag–C 내부 파단 띠를 정확히 분기한다.
  - **BPM 파단일 (`P2-S8-3`)**: `bond_break_stats` 미제공 시 조용히 `0` 을 넣지 않고 `None` (`unavailable`) 로 기록하며, CNF 결합과 결합제(type 3) 결합의 상이한 파단 에너지를 분리 취급한다 ("상한" 표현 삭제).
  - **미분해 잔여 (`P2-S8-1`)**: `G_DEM − G_JKR_ref − G_BPM_break` 는 항등식 닫힘이므로 기전 단정 대신 **`unattributed_residual_Jm2` (미분해 잔여)** 로 명명한다.
- **`A2` 구조·응력 이방성 (`P2-S8-8`)**:
  - `pairs_peak_comp_*.dump` (`A2_peak_loaded`, 최대 압착 하중 상태) 와 `pairs_step0_*.dump` (`A2_unloaded`, 제하 평형 상태) 를 **모두** 계산·병기한다 (`Sankar 2026`, `Stershic 2015`, `Du 2025`, 1패널 압축).
- **`A3` 역학–전자–기공 3중 물성 (`P1-S8-3..4`, `P2-S8-6..7`)**:
  - **기공 기하**: 복셀 해상도 **`dx = 20 nm`** 기본, `z`-방향 **비주기 경계** 강제, **`inscribed_max_diameter_nm`** 및 `edt_2x_p90_nm`/`edt_2x_median_nm` 병기 (GeoDict PSD $D_{50}$ 와 다른 정의임을 명시), **`transport_tortuosity_tau2_z/xy = ε / (D_eff/D0)`** 사용 (`CLAUDE.md` τ 규약 준수).
  - **전자 접촉망**: 각 접촉을 **입자 벌크 저항 $R_{\text{bulk},ij} = 1/(\pi r_i) + 1/(\pi r_j)$ + Holm 수축 저항 $R_{\text{Holm},ij} = 1/(2 a_c)$** 직렬 결합(`dR = δ·R*`)으로 계산하고, 근거 없는 CNF–CNF `×2` 가중을 제거했다. 동일 고체 복셀 연속체 대비 무차원 상대 비만 출력한다 (절대 `S/cm` 출력 차단).
  - **인용 정정 (`P2-S8-7`)**: `Sangrós 2020` = Holm 수축 접촉 저항 (Kirchhoff 망 아님); `Hamasaki 2022` = 나란한 섬유 겹침 전도도 $G \propto L_{\text{overlap}}$ (Holm 아님, 절연 바인더 피막은 `[미확인]`).

### 모듈 2 — `B1` 전단 & 45° 혼합모드 박리 (`scripts/carbon_peel_stage8_mode2_run.py`, v2)
- **모드 물리 명칭 명확화 (`P2-S8-10`, `P3-S8-1`)**:
  - `mix45` (`disp_path_45deg_mixed`): 그립 이동 경로각 `45°` (전단 일 몫은 파우치 파일럿 기준 `18%`). 압축 팽창 응력을 제외한 인장 전용 `T_eff_tensile_only_max_MPa` 를 함께 기록한다.
  - `mode2_freez` (`zero_normal_load_freez_shear`): `fix f_top top_grip rigid/nve single force 1 off off on torque 1 off off off` (`P3-S8-1` 코드와 100% 일치). 수직 외력 0 하에서 자연 팽창(`+207 nm`)이 수반되는 혼합 열림-전단 프로토콜이다.
  - `mode2_constz` (`fixed_height_constz_diagnostic`): 고정 높이 진단 대조. (`Bucci 2017/2018` 카드에는 Mode II 매개변수가 없음을 명시).
- **꼬리 평탄화 및 프로토콜 값 명시 (`P2-S8-9`, `P3-S8-3`)**:
  - `u_cut_um` (종료 변위), `tail_window_um` (`[0.60, u_cut]`), `tail_n_samples`, `tail_std_MPa`, `tail_flat_ok` (`tail_std ≤ 0.05 τ_max` & `n ≥ 10`) 를 명시 기록하며, Mode II 에 대해 `truncated = False` 하드코딩을 제거했다 (`truncated = not tail_flat_ok`).
  - `G_II_excess_protocol_J_m2` 는 프로토콜 의존 값임을 명시하고, `A_app`, 상자 크기, 원자 수, `code_git_sha`, `lammps_bin_sha256_16`, `timestamp_utc`, `dup_steps` 를 모든 JSON 에 자동 기록한다 (`P2-S8-11`).
- **파일럿 통과 문턱 (`P1-S8-2`)**:
  - `mode2_freez` 는 `max(|σ_comp|, |σ_tens|) / τ_max < 0.05` AND `tail_flat_ok = True` 를 통과해야 본런을 연다.

### 모듈 3 — `C1` 로컬 MOOSE 2D 평면변형률 CZM 개념 시연 (`scripts/carbon_peel_stage8_c1_moose_czm.py`, v2)
- **상대 비 정정 (`P2-S8-12`)**: DEM 국소 파괴에너지 `G_DEM` 의 몰드/파우치 비는 **`~2.4–2.8×`** 이며 (`6–7×` 는 벌크·점성 소산을 포함한 `G_grip` 비이므로 CZM 계면 인성 비에 사용하지 않는다).
- **4층 스케일 분리 (`P2-S8-13`)**:
  1. $W_{\text{sep}}$ (DFT 열역학 분리일)
  2. $G_{\text{DEM}}$ (`~0.0056–0.062 J/m²`, 건식 DEM 하한)
  3. $\Gamma_{\text{inter}}$ (실험 실용 계면 박리 인성, 예: `Liao 2025` 탄소/LPSCl 계면)
  4. $G_{c,\text{bulk}}$ (`~5.3–6.2 J/m²`, `Song 2025` 다공 LPSCl **벌크** 파괴인성 — 계면 $\Gamma$ 와 동일 층 혼합 금지!)
- 절대 파괴 하중 예측이 아닌 **파괴 위치 천이(계면 박리 vs `intralayer_AgC`) 개념 시연**으로만 한정한다.

---

## 2. `B1` 로컬 3런 파일럿 실측 검증 결과 및 판정 정정 (`P1-S8-2` · `P3-S8-2`)

동일 파우치 `1 MPa` 침대 (`3,059`구, `Mode B` `0 MPa` 제하 후 시험, `v = 0.10 m/s`, `seed 101`, `stage8_b1_pilot_summary.json`):

| 파일럿 케이스 (`Pouch 1 MPa`) | $\tau_{\max}$ (`MPa`) | $\sigma_{\text{comp,dil}}$ (`MPa`) | $\sigma_{\text{tens}}$ (`MPa`) | $\max|\sigma_{zz}|/\tau_{\max}$ | 최대 $u_z$ (`nm`) | 꼬리 $\tau_{\text{res}}$ / 끝 $T_{\text{eff}}$ (`MPa`) | 주 에너지 (`mJ/m²`) | 원적분 (`mJ/m²`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`mix45` (그립 경로각 `45°`)** | `0.0868` ($T_{\text{eff}}=0.1952$) | `0.0282` | `0.1790` | — | `+226.3` (그립 $u_z$) | 끝 $T_{\text{eff}} = 0.00026$ (`trunc=False`) | **`6.39`** (N `5.23` + S `1.15`, 전단 `18%`) | `6.39` |
| **`mode2_freez` (무하중 $z$ 자유 전단)** | **`0.2331`** | **`0.0167`** | `0.0143` | **`0.0718`** (`7.18%`, 인장 `6.14%`) | **`+207.3`** (자연 팽창) | $\tau_{\text{res}} = 0.0040$ (`tail_std = 0.00124`, `flat=True`) | **`25.87`** ($G_{II,\text{ex}}$ 프로토콜 값) | `28.05` |
| **`mode2_constz` (고정 높이 진단 대조)** | `0.5591` | `0.5990` (`36×`) | `0.0022` | `1.0715` (`107%`) | `0.0` (고정) | $\tau_{\text{res}} = 0.4225$ (`tail_std = 0.0128`, `flat=False`) | `6.25` ($G_{II,\text{ex}}$) | **`282.59`** (`free-z` 원적분 대비 **`10.08×`**) |

- **개정 판정 (`P1-S8-2`, 실행 전 차단 유지)**:
  - `mode2_freez` 는 `const-z` 대비 인공 압축을 `36×`, 잔류 마찰을 `107×` 줄이고 꼬리 평탄화(`tail_std = 0.00124 MPa`, `tail_flat_ok = True`)를 달성했으나, **최대 수직응력 비 `|σ_zz|/τ_max = 0.0718` (압축) · `0.0614` (인장) 으로 사전등록 문턱 `< 0.05` 에 미달(`GATE_FAIL_DILATANCY_OR_TAIL_THRESHOLD`)** 했다.
  - 따라서 **사전등록 규율에 따라 `B1` 본런은 아직 열리지 않으며 (`HOLD`)**, 로컬 PC 유휴 시 `v/2 = 0.05 m/s` 감속 파일럿(`--pilot --v-pull 0.05`)으로 관성 유발 $|\sigma_{zz}|/\tau_{\max} < 0.05$ 통과 여부를 먼저 검증한 뒤 Claude · 1저자 승인 하에 개시 여부를 결정한다.
