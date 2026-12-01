# Stage 8 사전등록 — `W_ad` 후속 단독 확장 트랙 (`A1–A3` 0런 후처리 · `B1` 전단/혼합모드 · `C1` MOOSE 2D CZM · `DEVELOPMENT_DATA_ONLY`)

- **지위**: `W_ad` 후속 단독 트랙 사전등록 (**실행 전 잠금** · `DEVELOPMENT_DATA_ONLY` · `W_ad` 코어 `Stage 1–7` 과 완전 분리 · 외부 DFT 팀 발송 금지 · `W` 역보정 0건 · `45 °C` 가정 `[미확인]`).
- **트랙 경계 (1저자 확정)**:
  - **Wad 코어 (`Stage 1–7`)**: `Stage 1–5` (`2b63c83b9` `PASS`) + `Stage 6` (중력 부직포 VGCF · `break yes` · `4×4 n=3`) + `Stage 7 v2` (`Arm A` 4구 유연·파단 CB 클러스터 + `Arm B` `B2` 제조 압착압 `1–150 MPa` 스윕).
  - **Wad 후속 (단독, `Stage 8`)**: 본 문서가 정의하는 논문 격상용 후속 확장 패키지 (`Claude` 인계 시 코어와 별도 패키지로 반입 및 내부 반박 검토 대상).

---

## 0. 사전 `agy 반박` 설계 자문 반입 원장 (실행 전 반영 완료)

본 Stage 8 설계는 실행 전 `agy 반박` 의 냉정한 사전 검증을 거쳐 아래 **MUST / HIGH / CUT** 분류 및 **4대 물리·인용 함정 잠금**을 100% 반영했다.

| 후보 축 | 비용 | `agy 반박` 판정 | 반영 조치 및 핵심 사유 |
|---|---|---|---|
| **A1** (`G_DEM` 원인 분해: 면적 vs 마찰/맞물림/파단/벌크소산) | 0런 | **MUST (ROI 1위)** | Stage 6·7 3D 덤프·접촉망에서 ① JKR 접촉일($\sum W A_i$), ② Mindlin 마찰·맞물림 소산, ③ BPM 결합 파단일, ④ 벌크/점성 잔여($G_{\text{grip}} - G_{\text{DEM}}$) 정량 분해. |
| **B1** (전단 Mode II + 45° 혼합모드 박리) | 2–4런 | **MUST** | `Bucci 2017/2018` CZM $(\tau_{\max}, G_{IIc})$ 확보 + 기하 맞물림 결정타. **사전 P1 잠금 2건 필수**: ① 팽창(dilatancy) 유발 $\sigma_{zz}(u_x)$ 억제(`free-z P_zz=0`) 및 동시 기록·분해, ② 잔류 미끄럼 마찰 $\tau_{\text{res}}$ 차감 초과 응집일 $G_{II,\text{ex}} = \int \max(0, \tau - \tau_{\text{res}})\,du_x$ + **45° 혼합모드 주지표** 채택. 로컬 1런 파일럿 통과 후 본런 투입. |
| **B2** ($P_{\text{lam}} \le 150\text{ MPa}$ 스윕) | 6런 | **MUST (Stage 7B 이관)** | `200–300 MPa` 는 Hertz $\delta/R \approx 30\text{–}38\%$ 비물리 관통 → **150 MPa 상한 절단** 후 Wad 코어 Stage 7 Arm B(`f319ae0dc`)로 선행 이관. `Liao 2025` 와 절대값 비교 금지, 무차원 스케일링 형태만 대조. |
| **A2** (배향 텐서 $A_{zz}, F'_{zz}$ & 힘 사슬) | 0런 | **HIGH (1패널 압축)** | `Sankar 2026` · `Stershic 2015` · `Du 2025` 규격으로 부직포 VGCF 수평 배향화 및 Ag–C 내부 응력 집중을 **핵심 그림 1패널**로 압축 보고 (장황한 통계 나열 금지). |
| **A3** (역학–전자–기공 3중 물성) | 0런 | **HIGH (3대 과장 금지 잠금)** | GeoDict형 복셀 상한 vs DEM 점접촉 constriction 대조. **3중 금지 규율 잠금**: ① 기공 $\neq$ Li 석출 경로 (`Sandoval 2025`, "기하 기공 채널" 한정), ② 절대 전기전도도 `S/cm` 금지 (`Hamasaki 2022`, 절연 바인더 피막 미해상 → 순수 탄소 접촉 상한 **몰드/파우치 상대 비** 한정), ③ Coble 크리프 속도 계산 금지 (`Park 2025` 상수 미기재 → 3D 기공 반경 분포 이동만). |
| **C1** (로컬 MOOSE 2D CZM 3단 멀티스케일 시연) | 로컬 FEM | **HIGH (논문 마감용)** | **2D 평면변형률 개념 시연** 명시. `Song 2025` 다공 LPSCl 벌크 $G_c \approx 5.3\text{–}6.2\text{ J/m}^2$ vs DEM $G_{\text{DEM}} \approx 0.01\text{–}0.09\text{ J/m}^2$ 사이의 **2–3자리 스케일 격차($G_{\text{DEM}} \neq \Gamma$)** 를 은폐하지 않고, 파우치 vs 몰드 상대 강도·인성 비(`2.8–3.0×` / `6–7×`)에 따른 계면 박리 vs `intralayer_AgC` 천이 민감도 지도로 제시. |
| **MDR** (LAMMPS `mdr` 탄소성 박리) | — | **CUT (폐기)** | `GranSubModNormalMDR` `touch()` $\delta \le 0$ 절단(파우치 가짜 0 점착 vs 몰드 3–5× 급등 아티팩트) + 나노 CB·Ag·CNF 개별 항복강도 $Y$ 미측정 피팅 위험. |
| **B3** (3-계면 `LPSCl|Ag-C` vs `Ag-C` vs `C|SUS`) | — | **CUT (폐기)** | `C|SUS` 등 일관된 DFT $W_{\text{sep}}$ 부재(문헌치 혼합 시 무피팅 규율 붕괴) + `LPSCl|Ag-C` 는 SEI/합금화 지배 계면이라 건식 JKR 부적합. *(선택적 분리 시 `Ag-C|VGCF` 내부 Ag 입경 `50 vs 200 nm` 2런 민감도만 별도 취급)* |
| **B4** (기계적 호흡 피로 `5↔30 MPa` 5–10사이클) | — | **CUT (폐기)** | 실제 ASSB 호흡($\Delta P = 1.6\text{–}2.4\text{ MPa}$, `Kang 2026`)은 Li 석출/탈리·Ag–Li 합금화·Coble 크리프 지배. 탄성 구 + 취성 BPM 에는 피로(S-N) 법칙이 없어 1사이클 후 shakedown → "전기화학 없는 가짜 피로" 방지 차원 영구 제외. |

---

## 1. Stage 8 세부 실행 모듈 및 검증 기준

### 모듈 1 — `A1 · A2 · A3` 0런 후처리 엔진 (`scripts/carbon_peel_stage8_postproc_A1_A3.py`)
- **입력**: Stage 6·7 이 이미 저장한 `peel_summary.csv`, `pull_trace_*.txt`, `contacts/pairs_peak_comp_*.dump`, `contacts/pairs_step0_*.dump`, `contacts/atoms_step0_*.dump`, `trajectories/peel_traj_*.lammpstrj`.
- **`A1` 에너지 원인 분해**:
  - `G_JKR_inter = (1 / A_app) * Σ_{(i,j)∈inter} W_{ij} · π a_{ij}²` (제하 평형 `step = 0` 실접촉 기반 열역학 점착 기준선)
  - `G_JKR_all_plane` (실제 파단면 $z_{\text{frac}}$ 근방 절단 접촉의 JKR 일)
  - `G_BPM_break` (파단된 BPM 결합 수 × 임계 탄성 파단 에너지 상한)
  - `G_interlock_fric = G_DEM − G_JKR_plane − G_BPM_break` (기하 맞물림 + Mindlin 마찰·국소 재배열 기여)
  - `G_bulk_visc = G_grip − G_DEM` (박리 대역 외 벌크 변형·감쇠 소산)
  - 출력: 각 항목의 `mJ/m²` 및 `%` 비중 표 (파우치 vs 몰드 + $P_{\text{lam}}$ 스윕).
- **`A2` 구조·응력 이방성 (1패널용 압축 지표)**:
  - **섬유 배향 텐서**: $A_{ij} = \langle u_i u_j \rangle$ (VGCF 결합 벡터 $\mathbf{u}$), 수직 성분 $A_{zz}$ (`1/3` = 등방, `0` = 완전 수평).
  - **접촉 직물 텐서(fabric tensor)**: $F_{ij} = \langle n_i n_j \rangle$ (접촉 법선 $\mathbf{n}$), 편차 $F'_{zz} = F_{zz} - 1/3$ (`Stershic 2015`, `Du 2025`).
  - **강한 힘 사슬(strong force chain)**: 평균 접촉력 초과($f_n > \langle f_n \rangle$) 접촉 분율 및 상위 10% 접촉의 총 하중 분담률 (`Du 2025`), Ag–C 내부 vs 계면 구간별 분포.
- **`A3` 역학–전자–기공 3중 물성 (3대 금지선 강제 코드 내장)**:
  - **기공 기하 (`Sankar 2026`, `Sakka 2022`)**: 3D 복셀화(`dx = 20 nm`) → 3D Euclidean Distance Transform(EDT) 최대 내접구 기공 반경 분포($D_{50}$ 기공목) 및 유한체적(FV) 정상 확산 기반 방향별 기하 굴곡도 $\tau_z, \tau_{xy}$ (**라벨: `geometric_pore_channel_only` — Li 경로 단정 금지**).
  - **전자 접촉망 (`Sangrós 2020`, `Hamasaki 2022`, `positioning_vs_geodict.md`)**:
    - DEM 점접촉망 Kirchhoff 솔버 (`Holm` 수축 컨덕턴스 $G_{ij} \propto a_{ij}$ + VGCF 겹침 접합 가중) → **무차원 상대 전도도 비 `sigma_e_rel(Mold / Pouch)` 만 출력 (절대 `S/cm` 출력 차단!)**.
    - 동일 3D 복셀 고체상 연속체 FV 상한 대비 **constriction overhead 비** (`G_contact_net / G_voxel_upper`) 산출.

### 모듈 2 — `B1` 전단(Mode II) & 45° 혼합모드 박리 (`scripts/carbon_peel_stage8_mode2_run.py`)
- **45° 혼합모드 (`theta = 45°`, 주지표)**:
  - `top_grip` 을 $(v_x, v_y, v_z) = (v\cos 45^\circ, 0, v\sin 45^\circ)$ (`v = 0.10 m/s`) 으로 인장 → 수직 분리가 자연스럽게 팽창을 해소하고 완전 이탈(`|F_tot| → 0`, `truncated = False`) 도달.
  - 출력: $\sigma_{45,\max}$, $\tau_{45,\max}$, $T_{\text{eff},\max} = \sqrt{\sigma^2 + \tau^2}$, $G_{45} = \int (\sigma\,du_z + \tau\,du_x)$.
- **Mode II 순수 전단 (`theta = 0°`, P1 방어 2종 잠금)**:
  - **주 프로토콜 (`free_z`, $P_{zz} = 0$)**: `top_grip` 은 `nve/bpm/sphere` 하에서 `velocity set v_x 0 0` + `fix setforce 0.0 0.0 NULL` (일정 수평 속도 유지 + 정확한 전단력 `F_x = -f_f_top_xy[1]` 계측) + `fix aveforce NULL NULL 0.0` (강체 수직 병진 자유 → 팽창 변위 $\Delta z(u_x)$ 허용, $P_{zz} \approx 0$ 유지!).
  - **진단 대조 (`const_z`, 옵션)**: 고정 높이 전단 시 유발 수직압 $\sigma_{zz}(u_x)$ 를 동시 기록하여 팽창 유발 마찰 인공물($\mu \sigma_{zz}$)을 정량 분리.
  - **초과 응집 전단일 정의**: $u_x \in [0.60, 0.80]\,\mu\text{m}$ 꼬리 중앙값을 잔류 정상 미끄럼 마찰 $\tau_{\text{res}}$ 로 정의하고, **초과 응집일 $G_{II,\text{ex}} = \int_0^{u_{\text{cut}}} \max(0, \tau(u_x) - \tau_{\text{res}})\,du_x$** 를 주지표로 보고 (단순 $\int \tau\,du_x$ 발산 원천 차단).
- **로컬 1런 파일럿 통과 기준 (본런 전 필수)**:
  - `45°` 파일럿: `truncated = False`, 완전 이탈 확인.
  - `Mode II free_z` 파일럿: $|\sigma_{zz}| < 0.05\,\tau_{\max}$ (팽창 인공압 억제 확인), $\Delta z(u_x) > 0$ 기록, $\tau_{\text{res}}$ 꼬리 평탄화 및 $G_{II,\text{ex}}$ 유한 수렴 확인.

### 모듈 3 — `C1` 로컬 MOOSE 2D 평면변형률 CZM 3단 멀티스케일 개념 시연 (그림 1장)
- Stage 6·7 + Stage 8 `B1` 완료 후 로컬 MOOSE(WSL)로 실행.
- 2D 단면(LPSCl / Ag–C / VGCF 계면)에서 파우치 vs 몰드 DEM 상대 강도·인성 비(`2.8–3.0×` / `6–7×`)와 `intralayer_AgC` 내부 응집 강도 비를 파라미터 지도로 스윕하여, 리튬 성장 팽창 하중 아래 **계면 박리(파우치) → Ag–C 내부 응집 분산(몰드)** 모드 천이를 시각화한다.
- **`Song 2025` ($G_c \approx 5.3\text{–}6.2\text{ J/m}^2$) vs DEM $G_{\text{DEM}}$ ($0.01\text{–}0.09\text{ J/m}^2$) 2–3자리 격차**는 본문과 그림 캡션에 명시하며 절대 파괴하중 예측이 아닌 **초기 균열 개시·파괴 모드 천이 개념 시연**으로 한정한다.

---

## 2. 공통 규율 (Stage 1–7 계승)

- $W_{\text{sep}}$ (DFT) $\neq G_{\text{DEM}}$ (DEM 하한) $\neq \Gamma$ (실험 실용 인성) — 동일 표·동일 줄 혼합 금지.
- `frame[4]`: 문헌 실험값(`Liao 2025`, `Kang 2026`, `Song 2025`, `Park 2025`, `Sandoval 2025`)은 독립 대조 표적이지 보정 표적이 아님.
- 공개 저장소 위생 `HYGIENE_HITS = 0`, `dup_steps = 0`, 전 런 3D 궤적·접촉 스냅샷 보존.

---

## 3. `B1` 로컬 3런 파일럿 실측 검증 결과 (파우치 `1 MPa`, `3,059`구, 중력 부직포 VGCF)

본런 착수 전 `agy 반박` 의 2대 P1 잠금(팽창 $\sigma_{zz}$ 제어 · 잔류 마찰 $\tau_{\text{res}}$ 차감)을 동일 파우치 `1 MPa` 침대에서 실증 완료했다 (`stage8_b1_pilot_summary.json`):

| 파일럿 케이스 (`Pouch 1 MPa`) | $\tau_{\max}$ (`MPa`) | $\sigma_{\text{comp,dil}}$ (`MPa`) | $\sigma_{\text{comp}}/\tau_{\max}$ | 최대 팽창 $\Delta z$ (`nm`) | 꼬리 $\tau_{\text{res}}$ (`MPa`) | 주 에너지 지표 (`mJ/m²`) | 단순 원적분 (`mJ/m²`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`45°` 혼합모드 (`mix45`, 주지표)** | `0.0868` ($\sigma=0.1790$, $T_{\text{eff}}=0.1952$) | `0.0282` | — | `+226.3` | `0.00026` (`trunc=False`) | **`6.39`** (`5.23` N + `1.15` S) | `6.39` |
| **`Mode II free-z` (`P_zz=0`, 주지표)** | **`0.2331`** | **`0.0167`** | **`0.0718`** (`7.2%`) | **`+207.3`** | **`0.0040`** (`1.7%` of peak) | **`25.87`** ($G_{II,\text{ex}}$) | `28.05` |
| **`Mode II const-z` (팽창 진단 대조)** | `0.5591` (`2.4×` 인공 증폭) | **`0.5990`** (`36×` 인공 압축) | **`1.0715`** (`107%`) | `0.0` (고정) | **`0.4225`** (`107×` 인공 마찰) | `6.25` ($G_{II,\text{ex}}$) | **`282.59`** (`10.9×` 발산) |

- **판정**: `const-z` 고정 높이 전단은 `agy 반박` 경고대로 팽창 인공 압축(`0.599 MPa`)과 잔류 미끄럼(`0.422 MPa`, 원적분 `10.9×` 발산)을 유발함이 정량 확인되었다. 반면 `free-z` (`rigid/nve single force 1 off off on`) 는 자연 팽창(`+207 nm`)을 허용해 인공 압축을 **36배**, 잔류 마찰을 **107배** 제거하며 유한한 $G_{II,\text{ex}} = 25.87\text{ mJ/m}^2$ 로 깨끗하게 수렴했고, `45°` 혼합모드는 `truncated = False` 완전 이탈을 달성했다.
