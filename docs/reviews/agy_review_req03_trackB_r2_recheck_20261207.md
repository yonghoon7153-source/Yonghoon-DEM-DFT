[AGY 독립 리뷰] REQ03B-R2-1207 — 조건부 GO
요청: docs/reviews/agy_req03_trackB_r2_recheck_request_20261207.md

## 0. 판정과 범위

- **판정**: **조건부 GO** (좁은 재확인 범위 · **새 P1 = 0 건 · 앞 회차 9 건 전부 닫힘 (9/9) · 추가 초안 재확인 라운드 불요**).
  - 리뷰 핀: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `8f9430376ed33fa14e9554af74912ea8b6db0db4` (`r1` = `37bf0dc11`, 초안 r2 sha256 `b82ea5ab20eb6f38e6ae1b1ef76076a2b5fff5cc0a543d99fa945cde1042a538`, 436 줄 · 99,655 B).
  - 1저자 12-07 확정 5 건 (Q1 옆면 `σ_xx = σ_yy = 0` · Q2 `E/d` 팔 `k_s` Mindlin 고정 · 54 런 · Q3 `ρ` 문턱 `0.1 / 1` · 압축 파단 100 걸음 · 옆면 허용 `1%` · Q4 `n_nonbonded_overlap` 두 갈래 · 재접촉 기준 `r_0` · Q5 `T1b-음성` · `T1c` 채택) 은 정해진 것으로 반영했다 [요청자 보고].
  - 범위: 초안 r2 변경분 · 확인 스크립트 · 상류 LAMMPS `098ffdefa525` 읽기 전용 소스 대조 · 순수 산술/해석 모형 검증까지 (LAMMPS/DEM/DFT 실행 0 · 서버 접속 0 · `verdict_results.json` 미열람). 구현 · 실행 · 결과 · 원고 숫자 승인이 아니며 봉인 · 실행 GO 는 1저자다.
- **HOLD 가 아닌 까닭**: 초안 r2 의 보고 숫자 · 주장 · diff 줄 목록 (105/105) · r2 확인 스크립트 (`[OK] 85 · [FAIL] 0`) 에 틀린 값이 없고, 횡응력 0 제어 명령은 초안 §3-1 · §7 #5 · §8 ⑪ 에서 명시적으로 `[미확인]` (구현 시험 전) 으로 남겨 두었다 [원자료 대조 · 직접 재현].
- **조건부 GO 의 두 조건 (구현 · 실행 전 필수 게이트 · 문서 재심사 불요)**:
  1. **(조건 1 · `REQ03B-R2-P2-01`)** 두 입자 시험 `T1` (§5-4/§5-5) 에 `compute pvir all pressure NULL virial` 의 `P_zz` 부호 확인 1 줄을 추가해 로컬 바이너리에서 `BondBPMRotational::compute()` (L918–919) 결합 비리얼 부호 반전 (`P_zz = +F_z r / V > 0`) 여부를 실측 확정한다.
  2. **(조건 2 · `REQ03B-R2-P2-01` · `P2-02`)** 무수정 `098ffdefa525` 의 횡응력 0 (`σ_xx = σ_yy = 0`) 구현에서 **내장 바로서탯 (`fix press/berendsen`, `fix npt`, `fix deform/pressure`) · 운동항 포함 기본 `compute pressure` · `fix move linear 0 0 vz` 를 금지**하고, 부호 검증된 순수 비리얼 (`compute pressure NULL virial`) 기반 `fix deform ... variable` (또는 스크립트 `change_box` 피드백 루프) + `fix move linear NULL NULL vz` (이중 적분 금지) 또는 `fix nve/bpm/sphere all` + `fix setforce NULL NULL 0` + `velocity set NULL NULL vz` 로 구현 · 검증한다.

---

## 1. 새 지적 (P1 · P2 · P3)

### 새 P1 (0 건)
- **없음.** 초안 r2 의 수치 · 규약 · 전칭 가운데 보고 숫자나 주장을 바꾸는 오류는 발견되지 않았다 [직접 재현 · 원자료 대조].

### 새 P2 (2 건 — 구현 전 게이트 / 알려진 함정)

#### `REQ03B-R2-P2-01` — 상류 `098ffdefa525` `BondBPMRotational::compute()` L918–919 결합 비리얼 부호 반전 (`-1` 배) → 내장 바로서탯 무조건 발산 · 비리얼 응력 부호 뒤집힘 [원자료 대조 · 직접 재현]
- **원인 (상류 `098ffdefa525` 소스 직증)**:
  - `src/BPM/bond_bpm_rotational.cpp:867`: `MathExtra::sub3(x[i2], x[i1], rf)` → `rf = x[i2] - x[i1]` (표준 `x[i1] - x[i2]` 와 반대).
  - `L308–312, L450–476` (`frame average`) 및 `L548–554, L690–710` (`frame particle`), `L895–909`: 인장 (`|rf| > r_0`) 에서 `f[i1] -= force1on2` (`= +F_tens`, `i1` 을 `i2` 쪽으로 당김), `f[i2] += force1on2` (`= -F_tens`, `i2` 를 `i1` 쪽으로 당김) — **힘은 물리적으로 정확**하다.
  - 그러나 `L917–919`: `ev_tally_xyz(i1, i2, nlocal, newton_bond, ebond, -force1on2[0], -force1on2[1], -force1on2[2], rf[0], rf[1], rf[2])` 를 호출하고 `src/bond.cpp:285–290` 이 `v[k] = del_k * f_k` 를 더한다. `f_on_i1 = -force1on2` 를 넘기면서 변위는 `x[i1] - x[i2]` 가 아니라 `+rf = x[i2] - x[i1]` 를 넘겨 **모든 비리얼 성분 `v[0..5]` (전역 `bond->virial` 및 원자별 `bond->vatom`, `compute stress/atom` `src/compute_stress_atom.cpp:188–192` 포함) 의 부호가 정확히 `-1` 배 반전**된다 (`frame average` · `frame particle` 모두 동일).
- **반례 (기호 대조 · `verify_req03b_r2.py` S3)**:
  - `i1 = (0,0,0)`, `i2 = (0,0,1.1)`, `r_0 = 1.0`, `K_r = 100` (인장 `F = 10`):
    - 물리 참값 `W_zz = x_1 f_1 + x_2 f_2 = -11.0` (`P_zz < 0`, `σ_zz = -P_zz > 0`).
    - `BondHarmonic` (`src/MOLECULE/bond_harmonic.cpp:68–100`) = **`-11.0`**, `BondBPMSpring` (`src/BPM/bond_bpm_spring.cpp:193–266`) = **`-11.0`**, `PairGranular` 압축 (`src/GRANULAR/pair_granular.cpp:286, 304–305`) = **`+9.0`** (압축 양수 · 인장 음수).
    - `BondBPMRotational` (`average` / `particle`) = **`+11.0`** (정확히 `-W_true` → `pair_style zero` 아래 `compute pressure NULL virial` 이 `P_αα` 대신 **`+σ_αα`** 를 출력!).
  - **내장 바로서탯 무조건 발산**:
    - `src/fix_press_berendsen.cpp:336` (`dilation = (1 - (dt/p_period)(p_target - p_current)/bulkmodulus)^{1/3}`) 는 `bulkmodulus <= 0` (L136), `p_period <= 0` (L195), `pressflag == 0` (L478) 을 모두 거부한다. 횡 인장 (`ε_x = +1e-4`, 참값 `P_xx < 0`, 보고값 `P_xx > 0`) 에서 `dt/p_period = 0.01`, `E_lat = B = 10 GPa` 로 1,000 걸음 적분하면 참 부호는 `ε_x = 3.547e-6` 으로 수렴하지만, 반전 비리얼은 **`ε_x = 2.795e-3` (`28.0` 배 지수 발산)** 한다.
    - 같은 이유로 `fix npt` (`src/fix_nh.cpp:2557`, `f_omega = (p_current - p_hydro) V / ...`) 와 `fix deform/pressure` (`pgain * (p_current - ptarget)`) 역시 양의 피드백 발산한다.
    - 또한 `fix press/berendsen` 기본값 `bulkmodulus = 10.0` (`src/fix_press_berendsen.cpp:53`) 은 `units micro` 에서 `10 kPa` (LPSCl `~10^7 kPa` 의 `10^-6` 배) 라 `ΔP = 10 MPa` 에서 `1 - 0.01*(1e4/10) = -9.0 < 0` 으로 첫 걸음에 붕괴한다.
    - 운동항 포함 기본 `compute pressure` 는 양의 `KE` (압축 양수) 와 부호 반전된 `bond->virial` (인장 양수) 을 같은 부호로 더해 물리적으로 무의미해진다.
- **재현 명령**: `python3 -I -B docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/verify_req03b_r2.py` (S2 · S3).
- **기대 vs 실제**: 기대 = 인장 시 `W_zz = -11.0` (`P_zz < 0`) 및 Berendsen 수렴 (`ε_x → 0`) / 실제 = `W_zz = +11.0` (`P_zz > 0`) 및 Berendsen 1,000 걸음 `28.0×` 발산.
- **무수정 우회 (패치 불요)**: ① `T1` 에서 `compute pvir all pressure NULL virial` 의 `P_zz` 부호를 실측 확인 (`+F_z r / V` 이면 `σ_αα = +c_pvir[α]`), ② `pair_style zero` 아래 순수 비리얼 `c_pvir[1], c_pvir[2]` 를 읽어 부호를 바로잡은 `fix deform ... x variable ... y variable ...` (`src/fix_deform.cpp:210–221, 1050–1055`, 핵심 패키지) 또는 주기적 `change_box` 피드백 루프로 횡응력 `σ_xx = σ_yy = 0` 을 제어한다 (`W_lateral_Jm2` 부호도 같은 검증 부호로 계산).

#### `REQ03B-R2-P2-02` — `fix move` × 횡 상자 변형 충돌 (`0` vs `NULL`) · `quat` 미적분 · `pair_style zero` ghost cutoff [원자료 대조]
- **상류 `098ffdefa525` 소스 확인**:
  1. `src/fix_move.cpp:331–336, 605–621`: `fix move linear 0.0 0.0 vz` 처럼 `x, y` 에 숫자를 주면 매 걸음 `x[i][0] = xoriginal[i][0]`, `x[i][1] = xoriginal[i][1]` 로 덮어써 상자 횡 변형 (`remap()`) 을 되돌린다 → 위아래 1 µm 처방 입자층이 횡으로 고정되어 경계 전단 구속이 생긴다.
  2. `src/fix_move.cpp:608–616, 1188–1269`: `fix move linear NULL NULL vz` 는 `x, y` 를 정적으로 두는 것이 아니라 **자체 NVE 병진 적분**을 수행하며, 회전 (`omega`, `quat`) 은 `LINEAR` 모드에서 적분하지 않는다 (`ROTATE`/`TRANSROT` 전용). 따라서 처방 입자층에 `fix nve/bpm/sphere` 를 함께 걸면 `x, y` 가 이중 적분된다 (금지). 처방층 입자의 자유 회전까지 허용하려면 `fix nve/bpm/sphere all` + 처방층 `fix setforce NULL NULL 0.0` + `velocity set NULL NULL ±vz` 조합이 깔끔하다 (`fix_nve_bpm_sphere.cpp:122–140` 의 `richardson_sphere` 가 회전도 정상 적분).
  3. `src/compute_pressure.cpp:57`: `compute pressure` 는 `group all` 만 허용하므로 전역 `P_xx, P_yy` 에 처방층 내부 결합 비리얼이 함께 평균된다. 처방층이 횡으로 자유롭지 않으면 처방층 인장과 게이지부 압축이 상쇄되어 전역 `P_xx = 0` 이어도 게이지부 `σ_xx ≠ 0` 이 될 수 있다 → 처방층 횡 자유화 + 게이지부 원자별 비리얼 (`compute stress/atom` 부호 보정) 보조 점검이 안전하다.
  4. `src/pair_zero.cpp:92`: `pair_style zero <cutoff>` 의 `cutoff` 가 최대 결합 길이 (재축척 후 `2R = 1.0 µm` + 파단 변위 + skin) 보다 작으면 MPI (`lmp_mpi`) 에서 결합 상대방 ghost atom 이 누락될 수 있다 → `pair_style zero 1.5` (또는 `comm_modify cutoff`) 를 명시한다.
- **재현 명령**: `verify_req03b_r2.py` (S2 `S2.Q1_pair_zero_force_0_and_cutoff`, `S2.Q6_fix_move_and_fix_deform_verified`).

### 새 P3 (2 건 — 알려진 한계 / 표기 명확화)

#### `REQ03B-R2-P3-01` — `ρ_nb` 중앙값/단일 최대값 기준의 국소 약결합 · 다쌍 누적 한계 [직접 재현 · 추론]
- `ρ_nb = F_H(max_nb_pen_never) / f_rc,med` 는 전체 결합의 중앙값 `f_rc,med` 를 분모로 둔다. 동일 목 반지름 `a` 에서 가장 약한 `W = 0.11` 결합의 `f_rc` 는 A1 중앙값 (`W = 0.28`) 의 `0.627` 배 (`1.60×` 약함), A3 중앙값 (`W = 0.48`) 의 `0.479` 배 (`2.09×` 약함) 이다 (`verify_req03b_r2.py` S4 `S4.Q2_rho_nb_weak_bond_sensitivity`). 또한 개별 쌍이 모두 `ρ_nb = 0.08 < 0.1` 이더라도 동시에 많은 쌍이 관통하면 총 누락 반발 `Σ F_H` 가 커질 수 있다. 1저자가 `0.1 / 1` 문턱을 확정한 만큼 규약은 유지하되, 분석 코드에서 `sum_FH_never_over_Fzz` (또는 `f_rc,min` 기준 참고값) 를 보조 진단으로 남기고, 결합 생성 문턱과 `n_nb_overlap_never` 진단 문턱이 재축척 뒤 정확히 같은 `2R` (`1.0 µm`) 를 쓰도록 맞춘다.

#### `REQ03B-R2-P3-02` — §3-3 `"상자 2 배 (20 µm)"` 표기 명확화 [원자료 대조]
- 초안 r2 §3-1 (L174) 이 첫 충전 상자를 `L_0 = 12 µm` (`10 λ_ref`, 최종 `9.60–10.43 µm`) 로 올렸으나, §3-3 민감도 행 (L197) 은 `"상자 2 배 (20 µm)"` 를 그대로 둔다. 최종 상자 어림 (`≈ 20 µm`, 즉 `L_0 = 24 µm → 최종 19.2–20.9 µm`, `N_p ≈ 16,897`) 으로 해석하면 일관되지만, 구현 시 `L_0 = 24 µm` 를 명시해 `20 µm` 를 첫 충전 크기로 오인하지 않게 한다.

---

## 2. 앞 회차 지적 9 건 처분표 (`REQ03B-R1-1207` + 재개방 `RQ3B-P202`)

| 원장 ID | agy 앞 회차 번호 | 등급 | r2 처분 확인 (초안 r2 줄 · 근거) | 상태 |
|---|---|---|---|---|
| `RQ3BR-P101` | `REQ03B-R1-P1-01` | P1 | A안 (`pair_style zero` · 순수 BPM 망) 채택 (§3-1 L170, L177–178 · §3-2 L185 · §3-4 L213, L216–217, L222–223 · §4-2 L280 · §5-4/§5-5 L325–326, L348–349 `T1b` · `T1b-음성`). r1 판정문 §1 의 HOLD 해제 조건 4/4 충족 [원자료 대조 · 직접 재현] | **닫힘** |
| `RQ3B-P202` (재개방) | `REQ03B-P2-02` | P2 | 남은 둘 (파단 쌍 Hertz 제외 기전 → `pair_style zero` + 진단 열/한정 규칙; `E/d` 팔 `k_s` → 주 팔 Mindlin 고정 §3-3 L197, L203) 모두 해소 [원자료 대조 · 직접 재현] | **닫힘** |
| `RQ3BR-P201` | `REQ03B-R1-P2-01` | P2 | `frame average` 명시 · 이유 (감쇠 미포함 L481–484) · 압축 파단 진단 열 (`n_broken_compression`, 100 걸음 기록 `r < r_0`) · `sigma_init_tension_only_MPa` 병기 · `T1c` (§3-1 L171–172 · §3-4 L210, L218, L224 · §5-4/§5-5 L327, L350) [원자료 대조 · 직접 재현] | **닫힘** |
| `RQ3BR-P202` | `REQ03B-R1-P2-02` | P2 | `E/d` 팔 `k_s` = 주 팔 Mindlin 고정 (`-5.7%` Voigt, 보 규약 `-28.9%` 분리) · 자기 최대 `k_r` 기준 `T_b,min` (`a/R = 0.60 → 14.74 ps`) 별도 에너지 점검 (§3-1 L175 · §3-3 L197, L203 · §3-5 L231 · §3-6 L237 · §4-1 L265) [직접 재현] | **닫힘** |
| `RQ3BR-P203` | `REQ03B-R1-P2-03` | P2 | 횡 경계 `σ_xx = σ_yy = 0` (1저자 확정) · Song §3.1 외팔보 굽힘 근거 · `M/E` (1.004 / 1.200 / 1.649) · 1% 확인 + `lateral_control_unmet` + `W_lateral_Jm2` (§3-1 L173 · §3-4 L209, L212, L219 · §4-2 L280 · §8 ⑪). *단 구현 명령 함정은 새 P2-01/P2-02 로 분리 관리* [원자료 대조 · 직접 재현] | **닫힘** |
| `RQ3BR-P204` | `REQ03B-R1-P2-04` | P2 | §3-1 L171 `smooth no` 명시 · `T6` `G_out = ∫F du` (`0.999998923 W A_b`, `engpot = 1.5 W A_b` 안 씀) · 집합체 `G_GB` 는 `smooth no` 에서만 `engpot` + 직전 기록 한정 (§3-4 L213 · §5-4/§5-5 L332, L352 · §5-6 L360 · §8 ⑫) [원자료 대조 · 직접 재현] | **닫힘** |
| `RQ3BR-P301` | `REQ03B-R1-P3-01` | P3 | r2 확인 스크립트 허용치 `1e-11` (힘 · B) + `B3_3` 적분 일 `2.843e-11` 분리 · `breaking >= 1.0` 반영 + 정수 칼날 단서 (`Δ = 2^-10` 반례) (§5-1 L297 · §5-5 L345 · §8 ⑬) [직접 재현] | **닫힘** |
| `RQ3BR-P302` | `REQ03B-R1-P3-02` | P3 | 그림 (a) 여섯 `W` (`0.43, 0.11, 0.56, 0.95/3, 0.31, 0.50`) ⊂ `T1 ∪ T2` (8 종) · 벽개선 `W_f = 0.43` 통일 (§4-3 L284 · §5-4 L328 · §8 ⑬) [직접 재현] | **닫힘** |
| `RQ3BR-P303` | `REQ03B-R1-P3-03` | P3 | `T8` 변위 전 `run 0` + 음성 표지 (`< 1e-6 u_c`) · G-O 재축척→첫 `run` 순서 · `dt` 예비 `T_b,min/400` (`3.09e-4`) · 첫 상자 `12 µm` (`λ_ref = 1.20`, `N_p = 2,112`, 최종 `9.60–10.43 µm`) (§3-1 L174 · §3-2 L185 · §3-6 L235–238 · §5-4/§5-5 L334, L353) [원자료 대조 · 직접 재현] | **닫힘** |

---

## 3. 질문 Q1–Q9 답변

- **Q1 (`RQ3BR-P101` 해제 조건 · 다른 경로 비결합 힘 유무)**: **충족 · 다른 비결합 힘 경로 없음** [원자료 대조 · 직접 재현].
  - r1 판정문 §1 의 해제 조건 4 건 (무수정 `098ffdefa525` 정합 · `pair_style zero` 명시 · `n_nonbonded_overlap` 진단 열 · `G_out` 비결합 마찰 0 명시) 이 §3-1 · §3-2 · §3-4 · §5-4/§5-5 에 전부 반영됐다.
  - `src/pair_zero.cpp:54–58` 확인: `PairZero::compute()` 는 `ev_init` 만 호출해 비결합 힘 · 비리얼 모두 정확히 `0` 이다 (`verlet.cpp:306` `force_clear()` 직후 실행). 처방 입자층 (`fix move`), 재축척 (실행 전 기하 축척), 횡 상자 변형, 결합 감쇠 (파단 시 `bondlist[n][2] = 0` 으로 `bond_bpm_rotational.cpp:845` 에서 즉시 건너뜀) 어느 경로에서도 비결합 힘이 되살아나지 않는다. 다만 MPI 실행 시 `pair_style zero <cutoff>` (`pair_zero.cpp:92`) 의 `cutoff` 를 최대 결합 길이 이상 (`≥ 1.5 µm`) 으로 두어야 ghost atom 이 유지된다 (`REQ03B-R2-P2-02`).

- **Q2 (비결합 관통 정의 · `r_0` 재접촉 기준 · 한정 규칙)**: **정의 · `r_0` 기준 타당 (1저자 확정 반영)** [직접 재현 · 추론].
  - `n_nb_overlap_never` (`r < 2R`) 와 `n_nb_overlap_broken` (`r < 2R`, 열린 균열 수만 기록) 의 분리는 G-O 렌즈 기하 (`r_0 = 2√(R² - a²) < 2R`) 에서 정확하다.
  - 파단 쌍 재접촉 기준을 `2R` 이 아니라 `r_0` 로 둔 것은 물리적으로 맞다: G-O 생성 시 두 구의 평탄화된 목 면이 각 중심에서 `r_0/2` 위치에 놓이므로, 인장 파단 (`r = r_0 + δ_c < 2R`) 직후 균열면은 `δ_c` 만큼 열려 있고 두 파단면이 실제로 다시 닿는 순간은 정확히 `r < r_0` 이다. 또한 `ρ_cl = (r_0,i - r_i)/δ_c,i = k_r,i (r_0,i - r_i) / f_rc,i` 는 반지름 `a` 평탄 파단면 재접촉 강성 (`2E*a`) 기준의 1차 무차원 척도로 정확하다.
  - `ρ < 0.1 / 0.1–1 / ≥ 1` 등급과 이종 등급 팔 비교 N/A 규칙은 1저자 확정대로 타당하다. 미세 한계 (`f_rc,med` 대비 약결합 `W = 0.11` 의 `0.48–0.63×` 민감도 · 다쌍 동시 관통 합) 는 `REQ03B-R2-P3-01` 로 기록했다.

- **Q3 (`T1b` · `T1b-음성` 기대값 · 상류 Verlet 걸음 순서 · `hertz/material` 식)**: **기대값 · 걸음 순서 · Hertz 식 전부 상류 `098ffdefa525` 와 일치 (r2 §7 #9 미확인 해소)** [원자료 대조 · 직접 재현].
  - **Verlet 단일 걸음 순서 (`src/verlet.cpp:258–358`)**: `initial_integrate` (L258) → 이웃 재구축 여부 판단 (`nflag != 0` 이면 `pre_exchange` L273 → `neighbor->build` L293) → `force_clear` (L306) → **`pre_force` (L311, `FixUpdateSpecialBonds::pre_force()` 가 직전 걸음 파단 쌍의 1–2 제외 비트 제거)** → **`pair->compute` (L316)** → **`bond->compute` (L321)** → `final_integrate`/`end_of_step` (L348–349) → `output->write` (L356). 또한 `src/BPM/fix_update_special_bonds.cpp:73–78` 이 `special_bonds lj 0 1 1 coul 1 1 1` 을 강제해 `neighbor->special_flag[1] = 2` (1–2 쌍이 이웃 목록에 유지됨) 가 보장된다. 따라서 `A1334` 파단 걸음에는 `pair->compute` 가 제외 상태로 먼저 실행돼 `F_2 = 0` 이 정확하고, 다음 걸음 `A1335` 에는 이웃 재구축 (`nflag == 0`) 없이도 `pre_force` 직후 `pair->compute` 에서 Hertz 가 즉시 켜진다.
  - **`hertz/material` 공식 해소**: `src/GRANULAR/gran_sub_mod.cpp:87–92` (`mix_stiffnessE(E,E,ν,ν) = E/(2(1-ν²)) = E*`), `src/GRANULAR/gran_sub_mod_normal.cpp:111–114, 189–192, 209–223` (`k = (4/3) E*`, `contact_radius = √(dR)`, `F = k · contact_radius · δ`), `src/GRANULAR/granular_model.cpp:407, 424–425` (`Reff = R/2`, `dR = δ R/2`) → **`F_H(δ) = (4/3) E* √(R/2) δ^{3/2}` 로 `T1b-음성` 및 `ρ_nb` 식과 정확히 일치**한다.
  - **독립 재계산 (`verify_req03b_r2.py` S4)**: `A1334` 파단, `A1335` `δ = 128.797 nm` → `F_H = 389.223 µN = 11.919 f_rc` (L177 의 `389.25 µN` 은 연속 `u_c` 시점 `δ = 128.804 nm` 값, `U_H/(W A_b) = 237.53`), `B858` `n_nb_overlap_never` 0→1, `B1086` `ρ_nb ≥ 0.1`, `B1916` `ρ_nb ≥ 1`, `B1957` 균열 닫힘, `B2087` `ρ_cl ≥ 0.1`, `B3000` 끝 깊이 `50.000 nm`, `F_H = 94.144 µN`, `ρ_nb = 2.8829`, `ρ_cl = 0.8000`, 최소 칼날 여유 `1.7236e-7 µm` (B2087) — 전부 일치.

- **Q4 (`RQ3BR-P201` · `frame average` · 압축 파단 · `b1` · `store/local` 소스 확인)**: **타당 · `b1` 및 `store/local` 상류 소스로 확정 (r2 §5-7 · §7 #5 추정/미확인 해소)** [원자료 대조 · 직접 재현].
  - `frame average` 선택 근거 (L481–484 탄성 크기만 파단 판정 ↔ `particle` L726–727 감쇠 포함), 압축비 (`ν = 0.356` 에서 A3 `1.084` / A1 `0.803`; 아핀 `ν_eff = 0.0453` 에서 `0.138` / `0.102`), 100 걸음 기록 + `sigma_init_tension_only_MPa` 병기, `T1c` (`A1334` 압축 파단) 모두 정확하다.
  - **`b1` 소스 확정**: `src/compute_bond_local.cpp:115–121, 172–175, 360–361, 485–487` 에서 `b1` 은 `bstyle = BN, bindex = 0, singleflag = 1` 로 `bond->single()` 호출 뒤 `bond->svector[0]` 을 출력한다. `src/BPM/bond_bpm_rotational.cpp:125–126, 1226` 에서 `svector[0] = ri_norm` 이므로 **`compute bond/local` 의 `b1` = 결합 기준 길이 `r_0` 가 소스로 확정**된다.
  - **`store/local` 소스 확정**: `src/BPM/bond_bpm.cpp:236–260` 의 지원 칸은 `id1, id2, time, x, y, z, x/ref, y/ref, z/ref` 9 개뿐이며 `dist` · `r_0` · `engpot` 은 없다 → 주기적 `compute bond/local dist b1 engpot` 채택이 필연적이다.

- **Q5 (`RQ3BR-P202` · `E/d` 팔 `k_s` 고정 · 별도 `dt`)**: **타당 (1저자 확정 반영)** [직접 재현].
  - `k_s = 4Ga/(2-ν)` (Mindlin) 고정 · `k_r` 만 `E π a²/d` 로 바꾸는 설계는 '한 손잡이' 원칙에 맞으며, 보 규약 (법선 · 전단 동시 변경, `-28.9%`) 을 같은 팔에 섞지 않은 판단도 정확하다.
  - 아핀 Voigt (`λ = 1.20, a/R = 0.5528, N/V = 2.1122 µm^-3`): 주 팔 `9.314 / 12.418 / 15.523`, `E/d + Mindlin` `8.785 / 11.714 / 14.642 GPa` (`-5.67%`, `ν_V = 0.0286`), `0.783 k_r^BPM` `8.474 / 11.299 / 14.124` (`-9.01%`), 보 `6.625 / 8.834 / 11.042` (`-28.86%`). `a/R = 0.60` 에서 `k_r^BPM / k_r^punch = 1.0288`, `T_b = 1.4745 ns` (`/100 = 14.74 ps` ↔ 주 `14.96 ps`) — 전부 일치.

- **Q6 (`RQ3BR-P203` · 횡 `σ_xx = σ_yy = 0` 근거 및 `098ffdefa525` 함정)**: **근거 타당 · 단 상류 `098ffdefa525` 에 치명적 구현 함정 존재 (`REQ03B-R2-P2-01` · `P2-02`)** [원자료 대조 · 직접 재현].
  - Song 2025 정본 카드 §3.1 (`외팔보 굽힘, 선형 구간 FE 역맞춤, ν = 0.37 가정`) 직접 대조 완료; 일축 변형 `M/E` = `1.0043` (`ν_eff = 0.0453`) · `1.2000` (`0.25`) · `1.6490` (`0.356`) 일치; `1%` 확인 · `lateral_control_unmet` · `W_lateral_Jm2` 분리 기록 타당.
  - **상류 `098ffdefa525` 네 항목 점검 결과**:
    1. **비리얼 (가장 심각 · `P2-01`)**: `BondBPMRotational::compute()` L918–919 가 `ev_tally_xyz(..., -force1on2, +rf)` 를 호출해 결합 비리얼 부호가 `-1` 배 반전된다 → `fix press/berendsen` · `fix npt` · `fix deform/pressure` 무조건 양의 피드백 발산, `compute stress/atom` 부호 반전, 기본 `bulkmodulus = 10 kPa` 폭주.
    2. **운동 항 (`P2-01`)**: `fix press/berendsen` 기본 `compute pressure` 는 `KE` 를 포함해 양의 `KE` 와 반전 `bond->virial` 이 혼선된다 → 반드시 `compute pvir all pressure NULL virial` + `T1` 부호 실측 사용.
    3. **처방 입자층 (`P2-02`)**: `fix move linear 0 0 vz` 는 매 걸음 `x, y` 를 `xoriginal` 로 되돌려 횡 변형과 충돌; `fix move linear NULL NULL vz` 는 `x, y` 를 NVE 적분하되 `quat/omega` 는 동결 (이중 적분 금지); `compute pressure` 는 `group all` 이라 처방층 횡 구속 시 게이지부 횡응력 왜곡.
    4. **결합 기준 벡터 (안전 확인)**: `fix_bond_history` (`ri_norm, ri_hat`, `bond_bpm_rotational.cpp:177–180`) 와 `atom->quat` 은 상자 변형 (`remap()`) 에 의해 덮어쓰이지 않으므로 횡 변형이 결합 길이를 물리적으로 바르게 변형시킨다.

- **Q7 (`RQ3BR-P204` · `smooth no` · `T6` · `G_GB`)**: **정합** [원자료 대조 · 직접 재현].
  - §3-1 L171 에 `smooth no` 명시 완료. `T6` (`smooth yes`, `f_rc = √(3 k_r W A_b)`) 의 `F_peak/f_rc = (4/5)·5^{-1/4} = 0.534992244`, 1333 칸 사다리꼴 `∫F du / (W A_b) = 0.999998923`, 파단 순간 `engpot = 1.5 W A_b` 모두 정확. 집합체 `G_GB` 는 `smooth no` 에서만 `engpot` 을 쓰고 직전 100 걸음 기록 한정도 명시됐다.

- **Q8 (`RQ3BR-P301` · `P302` · `P303`)**: **전부 정합** [원자료 대조 · 직접 재현].
  - `P301`: `1e-11` (힘 · B) + `B3_3` 일 `2.843e-11` 분리, `>= 1.0` (`bond_bpm_rotational.cpp:880`), `Δ = 2^-10` 칼날 (`>= 1024` vs `> 1025`), 등록 사례 `N = 2000, 3001` 칼날 회피 확인.
  - `P302`: 그림 (a) 여섯 `W` ⊂ `T1 ∪ T2` (8 종), 벽개선 `W_f = 0.43` (Table S4 · 저장소 `0.431`) 통일 확인.
  - `P303`: `T8` `run 0` (`bond_bpm.cpp:536–547`) + 음성 표지 (`< 1e-6 u_c`), VV 주기 `1.63827 / 1.63821 ns`, 요동 `2.468e-4`; 다접촉 VV (`Z = 10`: `/100 4.959e-3`, `/200 1.235e-3`, `/400 3.085e-4`; `Z = 8`: `/100 3.963e-3`); 첫 상자 `L_0 = 12 µm` (`N_p = 2,112`, 결합 `6,336–10,561`, 최종 `9.60–10.43 µm`) 전부 일치 (`§3-3` `"20 µm"` 은 `P3-02` 참고).

- **Q9 (숫자 · 전칭 감사)**: **전부 일치** [직접 재현 · 원자료 대조].
  - `"인용 줄 38 개"` = `check_req03b_r2.py` §1 38 개 확인 일치.
  - `"105 줄 = git diff 와 같음"` 및 L6 `'r1 → r2 바뀐 줄'` 목록 = `git diff --numstat 37bf0dc11 8f9430376` (`+105 / -37`, r1 368 → r2 436 줄) 및 unified-0 변경 줄 번호 105/105 정확 일치 (누락 0 · 과다 0), 나머지 331 줄은 r1 과 글자 같음 (`SequenceMatcher` 331 줄 동일).
  - `"r1 판 FAIL 56 → r2 판 0"` = 직접 재현 일치 (`check_req03b_r2.py` r2 `rc 0, [OK] 85, [FAIL] 0` 바이트 일치; r1 복사본 `rc 1, [OK] 29, [FAIL] 56`).
  - `§5-7` `"사례 ≈ 18 개"` = §5-4 필수 LAMMPS 사례 17 개 + 선택 `T9` 1 개 = 18 개 일치. 활성 문장 내 구식 r1 잔재 없음.

---

## 4. 닫힘 / 미닫힘 목록

- **이번에 닫힌 것**:
  - 앞 회차 원장 9 건 전부 (`RQ3BR-P101`, 재개방 `RQ3B-P202`, `RQ3BR-P201..204`, `RQ3BR-P301..303`).
  - 초안 r2 의 4 개 `[미확인]` / `[추정]` 상류 소스 해소: ① Verlet 걸음 순서 (`verlet.cpp:258–358`), ② `hertz/material` 공식 (`(4/3)E*√(R/2)δ^{3/2}`), ③ `compute bond/local` `b1` = `ri_norm`, ④ `bond_bpm` `store/local` 9 개 지원 칸.
- **미닫힘 (이 좁은 재확인 범위 밖 / 구현 단계 몫)**:
  - **조건부 GO 구현 게이트 2 건 (`REQ03B-R2-P2-01` · `P2-02`)**: `T1` 비리얼 부호 실측 추가 + 부호 보정된 무패치 횡응력 0 제어 명령 (`fix deform ... variable` 또는 `change_box` 루프) 구현 · 검증.
  - 기존 범위 밖 항목: 두 입자 시험 18 건 및 54 런 구현 · 실행 · 결과 판독, 요청자 답 Q-a…Q-d, G-M 추출기, 트랙 A, 1저자 최종 봉인.

---

## 5. 실행한 명령

```bash
git diff --numstat 37bf0dc11 8f9430376ed33fa14e9554af74912ea8b6db0db4 -- docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md
git show origin/claude/friendly-meitner-lldvar:litdb/papers/song2025_porous_argyrodite_modulus_fracture_toughness.md
python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py
git show 37bf0dc11:docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md > <temp>/r1_draft.md
python3 -I -B docs/reviews/w_ad_req03_trackB_r2_evidence_20261207/check_req03b_r2.py --draft <temp>/r1_draft.md
python3 -I -B docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py
python3 -I -B docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/verify_req03b_r2.py
```

- 증거 파일:
  - `docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/lammps_098ffdefa525_r2_source_excerpt.json` (상류 `098ffdefa525` 읽기 전용 발췌 38 조각 · SHA-256 포함)
  - `docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/verify_req03b_r2.py` (표준 라이브러리 전용 · 읽기 전용 · 결정적)
  - `docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/verify_req03b_r2_output.txt` (`rc 0 · [OK] 33 · [FAIL] 0 · 2 회 재현 바이트 일치`)
