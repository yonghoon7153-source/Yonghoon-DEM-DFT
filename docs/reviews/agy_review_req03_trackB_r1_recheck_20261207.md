[AGY 독립 리뷰] REQ03B-R1-1207 — HOLD
요청: docs/reviews/agy_req03_trackB_r1_recheck_request_20261207.md

> **리뷰어 표지**: `agy 반박 · Codex 아님` (독립 교차 반박 · 좁은 재확인 · 추론 강도 `xhigh` · 시뮬레이션 실행 `0` 건 · 원격 서버 미접속 · `verdict_results.json` 미열람 · 다른 리뷰어 판정문 미열람).
> **리뷰 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `bca208ed630498545fd27e9cf860a885a1182527` (`r0` = `25cbb358313ffbadcec6e6ddc2cf24bd2e12f7c2`, 로컬 작업 가지 `agy/review-req03b-r1-1207`).
> **원자료 대조 출처**: `git diff 25cbb358313f bca208ed6304 -- docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` · r1 확인 스크립트(`docs/reviews/w_ad_req03_trackB_r1_evidence_20261207/check_req03b_r1.py`) · Xie 2024 본문 · SI (1저자 제공 로컬 사본) · Xie 정본 카드(`origin/claude/friendly-meitner-lldvar` @ `9292e2b19`: `litdb/papers/xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes.md`, 읽기 전용) · 공개 저장소 `https://github.com/caneparesearch/project_grainboundary` (`main` @ `1497dd208fdd9e831c1078c0c6b73499a2417a49`, 읽기 전용) · 상류 LAMMPS 소스 `https://github.com/lammps/lammps` (`098ffdefa525`, `src/BPM/bond_bpm.cpp` · `fix_update_special_bonds.cpp` · `bond_bpm_rotational.cpp` · `src/GRANULAR/pair_granular.cpp` · `doc/src/bond_bpm_rotational.rst`, 읽기 전용) · 앞 회차 본인 판정문·증거(`docs/reviews/agy_review_req03_trackB_20261206.md`, `docs/reviews/agy_req03_trackB_evidence_20261206/`).
> **증거 폴더**: `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/` (`verify_req03_trackB_r1.py`, `verify_req03_trackB_r1_output.txt`, `canepa_bicrystal_vacuum_check.json`, `lammps_098ffdefa525_bpm_excerpt.json` — Xie PDF 원본·로컬 경로 미포함).
> **근거 표지**: `[직접 재현]` · `[원자료 대조]` · `[요청자 보고]` · `[추론]` · `[미확인]`.

---

## 1. 결론 및 범위

- **결론**: **`HOLD`** — **좁은 재확인 범위 중 `§3` `G-O` 집합체 사전등록 봉인·실행 보류**.
  - 앞 회차 **P1 `3` 건(`REQ03B-P1-01`–`03`) 전부 `닫힘`**, 앞 회차 **P2 `4/5` 건(`P2-01` · `P2-03` · `P2-04` · `P2-05`) 및 P3 `3/3` 건(`P3-01`–`03`) 전부 `닫힘`**, **Xie 정본 카드 대조 `5/5` 건 전부 `닫힘`** 을 확인했다 `[원자료 대조]` `[직접 재현]`.
  - r1 확인 스크립트(`check_req03b_r1.py`) 재현 결과 **`rc 0`, `[OK] 95 · [FAIL] 0`, 저장 출력(`check_req03b_r1_output.txt`, SHA-256 `ed9fc922e2ad5ae8…`)과 LF 바이트 100% 일치**했다 `[직접 재현]`.
  - 그러나 요청 Q6·Q7 의 상류 LAMMPS 핀(`098ffdefa525`) 소스 직접 대조에서, r1 이 `REQ03B-P1-03` / `P2-02` 처분으로 `G-O` 집합체에 확정한 **`pair_style granular` (Hertz) + `bond_style bpm/rotational overlay/pair no break yes` + "`fix update/special/bonds` 미기재로 파단 쌍 제외 유지"** 설계가 상류 코드(`src/BPM/bond_bpm.cpp:134–173`) 의 **`BPM_UPDATE_SPECIAL_BONDS` 자동 생성**과 정면 충돌하는 **새 P1 `1` 건(`REQ03B-R1-P1-01`)** 이 확인됐다 `[원자료 대조]` `[직접 재현]`.
  - 새 **P2 `4` 건**(`REQ03B-R1-P2-01`–`04`) 과 새 **P3 `3` 건**(`REQ03B-R1-P3-01`–`03`) 은 알려진 한계/구현 주의로 분리하며 단독 HOLD 사유가 아니다.
- **판정 범위 (좁은 재확인 한정)**:
  - **새 P1 없음 (`§2` · `§4` · `§5`)**: Xie 2024 결정학·수치 정정(`§2-0`), 입력 범위·사상 식(`§2-1`–`§2-4`), `G-E` 등록 제외, 그리고 `pair_style zero` 기반 두 입자 결합 시험 설계(`§5` `T1–T9`)에는 새 P1 이 없다 `[원자료 대조]` `[직접 재현]`.
  - **HOLD 대상 (`§3` `G-O` 54 런)**: 현재 `§3-1`/`§3-2`/`§8 ④` 명세 그대로 구현 시 첫 결합 파단 다음 스텝에 Hertz 반발(`11.9–33.9× f_rc`, `238–1,869× W A_b`) 이 자동 재활성화되어 54 런의 `σ_init`, `σ_peak`, `G_eff`, `G_out`, `ledger_residual_frac`, `unload_residual_strain` 전체가 파괴된다 `[원자료 대조]` `[직접 재현]`.
  - 구현·실행·결과 판독·트랙 A·`G-M` 추출기·원고 숫자·1저자 GO 승인은 이번 재확인 범위 밖이다.
- **HOLD 해제 조건 (`REQ03B-R1-P1-01` 단일 항목)**:
  - `§3-1`/`§3-2`/`§8 ④` 에서 `G-O` 의 `pair_style` 및 파단 후 비결합 접촉 규약을 수정 없는 상류 LAMMPS `098ffdefa525` 동작과 정합하게 변경할 것 — 권고: `G-O` 인장 54 런을 **`pair_style zero`** (순수 BPM 망, 비결합 Hertz 제거)로 명시 전환하고 비결합 쌍 관통 진단(`n_nonbonded_overlap`, `r < 2R`) 열을 추가(또는 기하 겹침 `0` 구조 `r₀ = 2R` 로 전환).

---

## 2. 새 P1 (보고 숫자 · 주장 변경 — HOLD 사유)

### `REQ03B-R1-P1-01` — `G-O` 의 `pair_style granular` + `bond_style bpm/rotational overlay/pair no break yes` 조합에서 상류 LAMMPS(`098ffdefa525`) 가 `BPM_UPDATE_SPECIAL_BONDS` 를 자동 생성하여 파단 직후 다음 스텝에 Hertz(`11.9–33.9× f_rc`, `238–1,869× W A_b`) 를 재활성화한다 `[원자료 대조]` `[직접 재현]`

- **문제 및 반례**:
  - 초안 r1 은 `RQ3B-P103` 및 `RQ3B-P202` 처분으로 `G-O` 집합체 54 런의 접촉·파단 규약을 다음과 같이 고정했다:
    - `§3-1` (150행): `비결합 접촉 = granular Hertz … 결합 쌍은 Hertz 에서 뺀다 (overlay/pair no)`.
    - `§3-1` (154–155행): `기하 겹침 쌍에 Hertz 를 켜면 큰 반발이 생긴다 → 파단 쌍을 특수 (제외) 목록에 그대로 둔다 (fix update/special/bonds 를 쓰지 않음 …) … 파단 때 Hertz 를 다시 켜면 389.3 µN = f_rc 의 11.9 배 반발 → 제외는 그대로`.
    - `§3-2` (162행): `G-O` 는 모든 겹침 쌍(`r₀ = 2√(R² − a²) < 2R`) 에 `overlay/pair no` 로 결합을 생성.
  - 그러나 r1 `§5-7` (317행) 이 못 박은 상류 LAMMPS 빌드(`lammps/lammps` @ `098ffdefa525`, `stable_30Sep2026_update1`) 소스를 직접 대조하면 정반대 동작이 강제된다:
    1. **`src/BPM/bond_bpm.cpp:134–173`** (`BondBPM::init_style()`): `overlay/pair no` (`overlay_flag == 0`) 와 `break yes` (`break_flag == 1`) 이면 `ignore_special_flag == 0` 이 되어, 입력 스크립트에 `fix update/special/bonds` 를 쓰지 않아도 **LAMMPS 가 내부적으로 `BPM_UPDATE_SPECIAL_BONDS` (`FixUpdateSpecialBonds`) 를 자동 생성**한다.
    2. **`src/BPM/bond_bpm.cpp:229–276, 333`**: `BondBPM::settings()` 에 이를 끄는 키워드는 없으며, `ignore_special_flag = 1` 은 `break no && overlay/pair no` 일 때만 켜진다.
    3. **`src/BPM/bond_bpm_rotational.cpp:880–884` + `src/BPM/bond_bpm.cpp:442–451`**: 결합이 `breaking >= 1.0` 에 도달하면 `process_broken(i1, i2)` 가 `fix_update_special_bonds->add_broken_bond(i1, i2)` 를 호출한다.
    4. **`src/BPM/fix_update_special_bonds.cpp:47–53, 166–218`**: **바로 다음 타임스텝**의 `pre_force()` (`pair->compute()` 직전) 에서 `j &= SPECIALMASK` 로 활성 이웃 목록의 1–2 특수결합 제외 비트를 즉시 지우고, 다음 `pre_exchange()` (85–126행) 에서 `atom->special` 에서도 삭제한다.
    5. **`src/GRANULAR/pair_granular.cpp:214–217, 285`**: `factor_lj = special_lj[sbmask(j)]` 가 `0.0 → 1.0` 으로 즉시 복원되어, 파단 직후(`r = r₀ + δ_c < 2R`) 잔여 기하 겹침 `δ_rem = 2R − (r₀ + δ_c)` 에 **원물성 Hertz 반발이 폭발적으로 켜진다**.
  - **정량 반례 (`E = 22.06 GPa`, `ν = 0.356`, `R = 0.5 µm`)**:
    - `a = 0.10 µm` (`a/R = 0.20`), `W = 0.11 / 0.43`: `δ_rem = 18.55 / 16.93 nm` → `F_H = 21.3 / 18.6 µN` (**`5.1× / 2.2× f_rc`**), `U_H = 157.9 / 125.7 fJ` (**`45.7× / 9.3× W A_b`**).
    - `a = 0.25 µm` (`a/R = 0.50`), `W = 0.11 / 0.43`: `δ_rem = 131.36 / 128.80 nm` → `F_H = 400.9 / 389.3 µN` (**`24.3× / 11.9× f_rc`**), `U_H = 21,065 / 20,055 fJ` (**`975.3× / 237.5× W A_b`**).
    - `a = 0.2764 µm` (`G-O` `λ = 1.20`, `a/R = 0.553`), `W = 0.11 / 0.43`: `δ_rem = 163.94 / 161.25 nm` → `F_H = 558.9 / 545.2 µN` (**`29.1× / 14.4× f_rc`**), `U_H = 36,651 / 35,168 fJ` (**`1,388.2× / 340.8× W A_b`**).
    - `a = 0.30 µm` (`G-O` `λ = 1.25`, `a/R = 0.600`), `W = 0.11 / 0.43`: `δ_rem = 197.14 / 194.34 nm` → `F_H = 737.0 / 721.4 µN` (**`33.9× / 16.8× f_rc`**), `U_H = 58,118 / 56,076 fJ` (**`1,868.6× / 461.2× W A_b`**).
  - 단 하나의 결합만 끊어져도 파단 에너지의 `238–1,869×` 인 인공 탄성 에너지가 즉시 주입되므로, 연쇄 파단·에너지 장부 파탄(`ledger_residual_frac ≫ 2%`)으로 **54 런 전체의 `σ_init`, `σ_peak`, `G_eff`, `G_out`, `unload_residual_strain` 이 무효화**된다. (단 `pair_style zero` 를 쓰는 `§5` 두 입자 시험 `T1–T9` 에는 영향 없다.)
- **재현 명령**:
  `python3 -I -B docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py` (`[SECTION 1]` 출력 및 `lammps_098ffdefa525_bpm_excerpt.json`)
- **기대값 vs 실제값**:
  - 초안 r1 기대: `fix update/special/bonds` 를 쓰지 않으면 `overlay/pair no` 파단 쌍이 특수 제외 목록에 남아 Hertz 반발 = `0`.
  - 실제값 (`lammps/lammps` @ `098ffdefa525`): `BPM_UPDATE_SPECIAL_BONDS` 가 자동 생성되어 `step_break + 1` 의 `pre_force()` 에서 1–2 제외 비트를 즉시 제거 → Hertz 반발 `F_H = 18.6–737.0 µN` (`2.2–33.9× f_rc`), `U_H = 9.3–1,868.6× W A_b`.
- **고침 방향**:
  - **(권고 A)** `G-O` 인장 54 런의 `pair_style` 을 **`pair_style zero`** (순수 BPM 망, 비결합 Hertz 제거) 로 변경해 수정 없는 상류 `098ffdefa525` 와 정합시키고, 비결합 쌍 중 `r < 2R` 관통 건수(`n_nonbonded_overlap`)를 진단 열에 추가하며 `G_out` 에 비결합 마찰이 없음을 명시한다. (2구 시험에도 `r₀ < 2R` 파단 직후 `0` 반발 확인 사례 `T1b` 추가 권고.)
  - **(대안 B)** 초기 기하 겹침이 `0` 인(`r₀ ≥ 2R`) 침대에 가상 목 반경 `a` 를 별도 부여(단 `G-O` 10–13% 기공률과의 정합은 `G-M` 추출기 등 별도 기하 필요).
  - **(비권고 C)** 상류 `bond_bpm.cpp` 커스텀 패치 (`§5-7` "B3 와 같은 상류 빌드" 원칙 훼손).

---

## 3. 새 P2 · P3 (알려진 한계 · 구현 주의 — 단독 HOLD 사유 아님)

### P2 (4 건)

1. **`REQ03B-R1-P2-01` — LAMMPS `098ffdefa525` 기본 `frame average` 의 압축 파단(`fabs(Fr)`) — 문서(`rst:99`)와 소스(`cpp:482`) 불일치** `[원자료 대조]` `[직접 재현]`
   - `doc/src/bond_bpm_rotational.rst:99` 는 부호 있는 `f_r / f_{r,c}` 를 적었으나, 실제 기본값 `frame average` (`src/BPM/bond_bpm_rotational.cpp:118, 482`) 는 **`fabs(Fr_elastic_mag) / Fcr[type]`** 를 써서 순수 압축(`Fr < 0`)도 파단 기준 `B` 에 양수로 더한다. 반면 `frame particle` (`cpp:727`) 는 부호 있는 `Fr / Fcr[type]` 를 쓰지만 `damping` 항을 `breaking` 에 포함한다.
   - 이질 배치 `A3` (`W = 1.02` 옆 `W = 0.11`) 에서 횡방향 포아송 압축비만 `ν √(1.02/0.11) = 1.084 > 1.0` 이므로, `frame average` 에서는 국소 압축·전단을 받는 약한 결합이 압축 파단될 수 있다(인장/전단 시험 `T1–T6` 는 `Fr ≥ 0` 이라 미탐지). → 구현 전 `frame average` vs `frame particle` 선택과(필요 시 압축 파단 건수 분리 기록) 을 명시할 것.
2. **`REQ03B-R1-P2-02` — `K_n = E/d` 민감도 팔의 전단강성 `k_s` 규약 미명시 (`§2-2`, `§3-3`, `§3-5`)** `[직접 재현]` `[추론]`
   - r1 은 `K_n^BPM = E/d` (`k_r = E A_b / d`) 민감도 팔을 추가했으나, `§2-2` (111행) 는 평편 펀치용 Mindlin `k_s = 4Ga/(2−ν)` (`k_s/k_r = 0.783`) 만 적었다. `λ = 1.20` (`Z = 6 / 8 / 10`) 아핀 Voigt `E_aff` 는 ① `k_s = 0.783 k_r^BPM` 유지 시 `8.47 / 11.30 / 14.12 GPa` ② Mindlin `k_s` 고정 시 `8.79 / 11.71 / 14.64 GPa` ③ 보(beam) 이론 `k_s = G A_b / d = 0.369 k_r^BPM` 시 `6.63 / 8.83 / 11.04 GPa` 로 최대 `22–25%` 달라진다. 또한 `a/R > 0.589` 에서 `K_BPM > K_punch` (`a/R = 0.80` 에서 `1.829×`) 이므로 `K_n = E/d` 팔에도 별도 `dt` 에너지 점검이 필요하다.
3. **`REQ03B-R1-P2-03` — `§3-1` `z` 일축 인장의 횡방향(`x, y`) 경계조건 미명시 (`L_x, L_y` 고정 vs `σ_xx = σ_yy = 0`)** `[원자료 대조]` `[직접 재현]`
   - `§3-1` (150행) 은 `x, y 주기` 만 적었으나 바로 아래 155행은 `"인장 중 포아송 횡수축"` 을 전제한다. `L_x, L_y` 가 고정된 주기 상자면 일축 변형률(`ε_xx = ε_yy = 0`) 이 되어 거시 횡수축이 없고 탄성률이 영률 `E` 가 아니라 `P`-파 탄성률 `M = E(1−ν)/((1+ν)(1−2ν))` (`ν_eff = 0.25 → 1.200×`, `ν = 0.356 → 1.649×`) 로 편향된다. 구현 전 횡응력 `0` 제어(`σ_xx = σ_yy = 0`) 여부를 확정할 것.
4. **`REQ03B-R1-P2-04` — `bond_bpm_rotational.cpp` 의 `ebond` (`compute bond/local engpot`) 는 `smooth yes` 에서 비평활 `½ k_r Δr²` (`1.5× W A_b`) 반환 (`§5-6`, `§7 #5`)** `[원자료 대조]`
   - LAMMPS 문서(`bond_bpm_rotational.rst:279`) 는 `single()` 이 `0.0` 을 반환한다고 적었으나, 실제 소스 `bond_bpm_rotational.cpp:487–490, 918, 1243` (`098ffdefa525`) 은 `ebond = ½(k_r Δr² + k_s r² γ² + k_t ψ² + k_b θ²)` 를 계산·반환한다(`compute bond/local engpot` 및 `b1..b7` 사용 가능). `smooth no` 에서는 정확하나 `smooth yes` (`T6`) 에서는 `w = 1 − B⁴` 적분이 반영되지 않아 실제 파단 에너지 `W A_b` 의 `1.5×` 가 되므로 `T6` 의 `G_out` 은 반드시 `∫ F du` 로 적분해야 한다.

### P3 (3 건)

1. **`REQ03B-R1-P3-01` — `check_req03b_r1.py` 의 `1e-10` 허용치 · `b > 1.0` 경계 vs `§5-1` `"1e-11 안"` 및 LAMMPS `breaking >= 1.0`** `[원자료 대조]` `[직접 재현]`
   - `B3_4` `|ΔB_g| = 7.82e-12`, `|Δf_r,g| = 9.77e-15`, `B3_3` `|Δf_s,g| = 5.71e-13` 은 모두 r1 `§5-1` (258행) 의 `"1e-11 안"` 이 실제로 참이다(단 `B3_3` 적분 `|ΔW_g| = 2.84e-11`). 다만 `check_req03b_r1.py:396, 403` 은 `< 1e-10` 만 단언했고, 381행의 `if b > 1.0:` 은 실제 소스 `bond_bpm_rotational.cpp:880` 의 `breaking >= 1.0` 과 등호 경계(예: `N = 1500`)에서 `1` 스텝 갈릴 수 있다.
2. **`REQ03B-R1-P3-02` — `§4-3` 그림 (a) 대표 곡선(`0.44, 0.317, 0.31, 0.50`) 과 `§5-4` `T1/T2` 대상(`0.43, 0.11, 0.28, 0.56, 1.02`) 의 부분 불일치** `[원자료 대조]` `[직접 재현]`
   - `§4-3` (245행) 그림 (a) 는 여섯 곡선(`0.44, 0.11, 0.56, 0.317, 0.31, 0.50`) 에 `"점 = §5 두 입자 시험 출력"` 을 요구하나, `§5-4` `T1/T2` 는 `0.31, 0.50, 0.317, 0.44` 를 포함하지 않는다. `T2` 에 `0.31, 0.50, 0.317` 을 추가(벽개선 `0.43` 통일)하거나 점 표기 범위를 일치시킬 것.
3. **`REQ03B-R1-P3-03` — `T8` 초기 변위 전 `run 0` 필수(`store_data()` 덮어쓰기) · 집합체 `dt` `T_b,min/400` 예비 · 재축척 상자 크기** `[원자료 대조]` `[직접 재현]`
   - `src/BPM/bond_bpm.cpp:536–546` 에서 `store_data()` 는 첫 `run` 설정 때 현재 거리를 `r₀` 로 고정한다. `T8` 에서 `run 0` 전에 `displace_atoms ±0.05 u_c` 를 수행하면 `r₀ = z₀ + 0.1 u_c` 가 되어 진동이 사라진다(`run 0` 후 이동, 또는 `z₀` 에서 초기 속도 `±0.05 u_c · 2π/T_b` 부여로 회피).
   - Velocity-Verlet 단진동 해석상 `Z = 10` 최고 모드(`ω_max = √5 ω_b`) 에너지 요동은 `T_b,min/100` 에서 `4.96e-3`, `T_b,min/200` 에서 `1.24e-3`, `T_b,min/400` 에서 `3.09e-4` 이므로(전체 모드 평균은 더 작음) 집합체 `dt` 에너지 점검 후보에 `T_b,min/400` 을 예비로 두는 것이 안전하다. 또한 `G-O` 재축척(`1/λ ≈ 1/1.20`) 뒤 최종 상자가 `10 µm` 가 되려면 초기 충전 상자를 `10 λ µm` 로 시작해야 한다.

---

## 4. 닫힌 항목 처분표 (앞 회차 `REQ03B-P1-01`–`P3-03` 11건 + Xie 카드 대조 5건)

| 항목 ID (원장 ID) | 판정 | 근거 요약 | 표지 |
|---|---|---|---|
| `REQ03B-P1-01` (`RQ3B-P101`) | **닫힘** | `§2-0` 11행 표 입방 면·경계 종류·`Σ`·`θ`·`θ_GB` 전수 정정(11/11 일치), 화학량론 3/3 `Σ1 (0°)` 및 `θ` 의존 미산정 선언, `I5` 동일 입방면 재비교(`1.16–1.19×`, `1.40–1.58×`), Fig. (a)/(b1–b2)·CSV 열 전면 정정 확인. | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P1-02` (`RQ3B-P102`) | **닫힘** | `T8` 두 입자 모두 `fix nve/bpm/sphere` (`±0.05 u_c`, 기대 `1.6383 ns`, `2.3169 ns` 음성 표지) 일치 및 `T3` `a = 0.10 · 0.40 µm` (`< R = 0.50`) ↔ `T7` (`a ≥ R` 거부) 모순 해소(`§2-3`, `§4-1`, `§4-3` 동기화). | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P1-03` (`RQ3B-P103`) | **닫힘** | `G-E` 를 등록 대조에서 제외·진단 표지(실행 안 함)로 격하하고 압력 이력 맞춤을 `G-M` 별도 등록으로 일원화(`§3-2`, `§3-3`, `§4-2` 및 54 런 합계 일치). | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P2-01` (`RQ3B-P201`) | **닫힘** | `ISIF = 3/2` 불일치, 4행 면적 차(`−1.3, −6.4, −5.8, −3.7%`) 및 입계 면적 정규화 `W` (`0.492, 0.780, 0.723, 1.071`), 미수록 `(130)` `0.076`, `(111̄)` S-결핍 모형 S-과잉 `μ` `σ = 0.126` 전부 `§2-0`·`§4-1`·`§8 ②` 반영 및 검산 일치. | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P2-02` (`RQ3B-P202`) | **부분** | `K_n = E/d` 팔 추가, `K_BPM/K_punch` 산술, 재축척 `radius_rescale_factor`, Voigt 상한(`9.31–15.52 GPa`), 관통 진단 열(`r < r₀`)은 반영됐으나, **파단 쌍 Hertz 제외 메커니즘이 상류 `BPM_UPDATE_SPECIAL_BONDS` 자동 생성과 충돌(`REQ03B-R1-P1-01`)** 하고 `K_n = E/d` 의 `k_s` 규약이 미정(`REQ03B-R1-P2-02`). | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P2-03` (`RQ3B-P203`) | **닫힘** | `I4`, `§2-4 7`, `§4-1` (`cleavage_limit`), `§4-3 (a)`, `§8 ①` 에서 `2γ` 를 `"θ = 0 벽개 상한 (저각 입계 아님)"` 으로 정정하고 `"저각 ↔ 고각"` 명칭 제거 완료. | `[원자료 대조]` |
| `REQ03B-P2-04` (`RQ3B-P204`) | **닫힘** | `T5` 순간 `(r̂, t̂)` 국소 투영(`1 − 2e-3 ≤ B_local ≤ 1`, `|f − ½| ≤ 2e-3`), `z₀ = 2√(R² − a²) = 0.8660 µm`, `T4` 배정밀도 식 `3000/3001` 명시, `u_s = |r| α` 를 LAMMPS `098ffdefa525` 소스(`cpp:334, 564`)에서 직접 검증 완료. | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P2-05` (`RQ3B-P205`) | **닫힘** | 집합체 `dt` 를 이합체 `T_b/50` 에서 `T_b,min/100` + 에너지 보존 점검(`1e4` 걸음, `≤ 1e-3`) 으로 전환(`§3-6`, `§8 ⑤`)하고, Xie Table S4 의 `W(PBE)` + `E·ν(PBEsol)` 범함수 혼용을 `§2-0`·`I10`·`§4-1`·`§4-3 S1`·`§8 ⑤` 에 반영 완료. | `[원자료 대조]` `[직접 재현]` |
| `REQ03B-P3-01` (`RQ3B-P301`) | **닫힘** | `A2±` 를 결합 법선 `|n_z|` 순위 위/아래 1/3 로 정정(등방 `48.19°`, `70.53°` 검산 일치, `§3-3`·`§8 ⑥`). | `[직접 재현]` |
| `REQ03B-P3-02` (`RQ3B-P302`) | **닫힘** | `C-mean` ↔ `A1` (`+4.91%`) · `A3` (`+3.80%`) Jensen 간극을 `§3-3`, `§3-5`, `§4-3` 핵심 문장 틀, `§8 ⑦` 에 반영 완료. | `[직접 재현]` |
| `REQ03B-P3-03` (`RQ3B-P303`) | **닫힘** | `caneparesearch/project_grainboundary` 의 README `J m⁻²` vs JSON `eV/Å²` 오기 및 `20-1_0.13.cif` 누락을 `§2-0`·`§8 ⑧` 에 반영하고 파서 선행 시험 항목으로 고정. | `[원자료 대조]` |
| **카드 대조 1** (`Σ` 문장 범위) | **닫힘** | `"이 논문 모형의 CSL Σ 는 원문에 없다"` 로 한정하고 인용 문헌 예(`Σ3 Li₃ClO`, `Σ2 LLTO`, `LLZO Σ5`) 및 `'Σ-surface'` 구분을 Xie 카드 `§0 ①`·원문과 일치시킴(`§2-0` 46행). | `[원자료 대조]` |
| **카드 대조 2** (`0.23 / 0.57` 짝) | **닫힘** | 본문 p.4 두 값 = 같은 S-과잉 `(111̄)` 모형의 두 `μ` 평가(`0.57` = S-결핍 `μ` 재계산 `0.575`), 표 두 행 = 서로 다른 두 모형 구분 및 `0.23 ↔ 0.33` 잔여 불일치 정정(`§2-0` 55행, 카드 `§14 ⑤` 일치). | `[원자료 대조]` `[직접 재현]` |
| **카드 대조 3** (`1/(2S)` 입계 수) | **닫힘** | 원문·카드 `[미확인]` 과 스냅숏 재현 밖 구분을 정직하게 기재(`§2-0` 49행, `§7 1`). 이번 재확인에서 공개 저장소 24개 GB/슬랩 전수 검증으로 **0 Å 진공·주기 쌍결정(입계 2개)** 증거 JSON 을 추가 제공(`Q10`). | `[원자료 대조]` `[직접 재현]` |
| **카드 대조 4** (가벼운 표기 넷) | **닫힘** | ① `"disordered"` = Table S1 칸 값(42행) ② `(111̄)` 표기 통일(67–68·76행, `(11̄1)` 비-옛 0건) ③ bulk HSE06 `3.3 eV` Fig. 3 인쇄 반영(56행) ④ `Li₂S` (`0.127`) · `Na₂S` (`0.090`) 입계 `K_Ic` 비반감 산술 반영(51행, `verify_req03_trackB_r1.py §6` 재검산 일치). | `[원자료 대조]` `[직접 재현]` |
| **카드 대조 5** (머리 정본 카드) | **닫힘** | 정본 가지 `origin/claude/friendly-meitner-lldvar` 조상 커밋 `9292e2b19` 에 `litdb/papers/xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes.md` 존재 확인 및 `§2-0`·머리 정정 일치. | `[원자료 대조]` `[직접 재현]` |

---

## 5. 요청서 Q1–Q11 항목별 답변

| Q | 판정 및 핵심 답변 | 표지 |
|---|---|---|
| **Q1** | `§2-0` 11행 표와 아래 3불릿은 스냅숏·원자료와 11/11 일치한다. `h, k, l ≤ 5` (40족) 범위에서는 `θ_GB (±3°) + PS₄ |cos|` 만으로 Table S3 `11/11` 및 전체 `24/24` 가 일치(최소 거리비 `2.34`)하며, `PS₄` 만으로는 Table S3 에서 `(230)` `1/11` (`→ {310}`), 전체 24개에서는 `4/24` (`130_0.04, 230_0.01, 230_0.05, 320_0.02`) 가 빗나간다. 다만 탐색 상한을 `h, k, l ≤ 8` (118족) 로 넓히면 `130_0.07` 의 2위 후보 `{841}` 거리비가 **`1.03`** (`230_0.05` `{610}` `1.31`, `320_0.06` `{711}` `1.55`) 까지 떨어지므로, **지수 상한에 무관한 확정 근거로는 `dz_P` 와 `A/P_layer` (참 면 오차 `≤ 2.3%` vs 위 후보 `19.5–307.3%`) 가 여전히 필수**다. | `[원자료 대조]` `[직접 재현]` |
| **Q2** | 확인한다: 앞 회차 판정문 `§2` 의 *"초안 38행은 `{110}` 과 `{010}` 의 역할을 반대로 추정했다"* 는 **`F−43m (Td)` 입방 면 자체의 `C2` 대칭 역할**(`C2_[100] ∈ Td` = 비반전 vs `C2_[110] ∉ Td` = 극성 반전; 거울 연산은 정반대로 `σ_{110} ∈ Td`, `σ_{100} ∉ Td`) 을 뜻한다. r0 는 `{100}↔{110}` 면 배정 오기와 `C2↔거울` 연산 오기가 서로 상쇄되어 Xie `(110)` · `(010)` 의 성격 결론만 우연히 맞았다. r1 `§2-0` (48행) 기술은 정확하다. | `[직접 재현]` |
| **Q3** | 고각 예로 `Σ5 (130)` S-결핍/S-과잉 짝(`0.31 / 0.50`) 을 고른 것은 ① 더 낮은 `Σ` · 큰 `θ` (`36.87°` vs `22.62°`) ② 같은 입방 `{210}` 면의 `μ` 의존을 직접 보여 비화학량론 혼입을 경고한다는 점에서 타당하다(`Σ13` 두 행도 `(b1)(b2)` 에 모두 수록; 단 `130_0.04` 미수록 `0.076` 주의 유지). `§3-5` 방향 예상과 `§5-5` 판정선에 `P1-01` 잔여 오류는 없으나, 그림 (a) 의 `W = 0.44, 0.317, 0.31, 0.50` 이 `§5-4` `T1/T2` 대상과 부분 불일치한다(`REQ03B-R1-P3-02`). | `[원자료 대조]` `[직접 재현]` |
| **Q4** | `T8` (`1.6383 ns` · `2.3169 ns` 음성 표지) 및 `T3` (`a = 0.10 · 0.40 µm`) ↔ `T7` (`a ≥ R`) 은 이제 완전히 정합한다. `a = 0.40 µm` (`a/R = 0.80`, `r₀ = 0.6000 µm > R`) 은 `G-O` 초기 접촉(`a/R = 0.49–0.60`) 밖이지만 `T3` (`flat_punch`, `pair_style zero`) 의 `K_n ∝ 1/a · T ∝ a^−½ · G` 불변 스케일링 검증 상한으로는 깔끔한 `3-4-5` 기하라 과하지 않다(단 `K_n = E/d` 에서 `a/R = 0.80` 은 `K_BPM/K_punch = 1.829` 로 더 단단함). `T8` 구현 시 `run 0` 후 변위 부여 주의(`REQ03B-R1-P3-03`). | `[원자료 대조]` `[직접 재현]` |
| **Q5** | `G-E` 등록 제외 및 `G-M` 일원화 판단에 동의한다. 54 런 합계 = 기하 `3 × (C-mean A1 1 + C-bulk 1 + A1 3 + A2± 4 + A3 2 + C-mean A3 1) = 36` + 민감도 `(8 손잡이 × 2 + v/2 1 + 부하–제하 1) = 18` = **`54` 런**으로 정확히 맞는다(에너지 `dt` 점검은 54 런 밖 명시). | `[직접 재현]` |
| **Q6** | `K_BPM/K_punch` 식과 수치(`0.28, 0.78, 0.79, 0.91, 1.03`, 교차 `0.5891`), 재축척, `r < r₀` 관통 진단 정의는 수학적으로 타당하다. **그러나 치명적 누락 1건**: `G-O` 에 `pair_style granular` + `overlay/pair no` + `break yes` 를 쓰면 상류 `098ffdefa525` 가 `BPM_UPDATE_SPECIAL_BONDS` 를 자동 생성해 파단 직후 Hertz 를 켠다(**`REQ03B-R1-P1-01`, HOLD**). 추가 보완: `K_n = E/d` 의 `k_s` 규약(`REQ03B-R1-P2-02`) 및 `x, y` 횡경계조건(`REQ03B-R1-P2-03`). | `[원자료 대조]` `[직접 재현]` |
| **Q7** | **상류 LAMMPS 소스(`098ffdefa525`, `src/BPM/bond_bpm_rotational.cpp:334, 564`) 직접 대조 완료**: `average_frame_forces` (`Fs_elastic_mag = Ks_type * rc_norm * gamma`) 와 `particle_frame_forces` (`Fs_mag = Ks_type * r_mag * gamma`) 모두 **`u_s = |r| α` 가 정확**하며, 전역 회전 부호도 일치한다. `T5` 국소 투영 판정선(`2e-3`) 은 정확 `u_sc/u_c` 와 반올림 `1.276` 모두 통과하며, `T4` `3000/3001` 식도 정확하다. 부수 소스 발견: 기본 `frame average` 의 `fabs(Fr)` 압축 파단(`REQ03B-R1-P2-01`) 및 `single()` 비평활 `ebond` 반환(`REQ03B-R1-P2-04`). | `[원자료 대조]` `[직접 재현]` |
| **Q8** | `ISIF` 면적 차 4행·`W(A_gb)`·`0.076`·`0.126`, 집합체 `dt` 에너지 점검(`a = 0.30 → 15.0 ps`), 범함수 혼용 각주, `I4`·`§2-4 7` (`θ = 0` 벽개 상한) 모두 원자료·검산과 일치한다. 단 `Z = 10` 최고 모드 Velocity-Verlet 에너지 요동(`T_b,min/200` 에서 `1.24e-3`)을 감안해 점검 후보에 `T_b,min/400` 예비 포함을 권고(`REQ03B-R1-P3-03`). | `[원자료 대조]` `[직접 재현]` |
| **Q9** | `A2±` `|n_z|` 순위 3등분(`48.19°`, `70.53°`), Jensen 간극(`A1 4.91%`, `A3 3.80%`) 의 예측·핵심 문장·한계 반영, 저장소 파싱 함정의 선행 시험화 모두 적절하다. | `[직접 재현]` |
| **Q10** | 카드 대조 5건 전부 정확히 반영됐다(`§4` 처분표 참조). **③ `1/(2S)` 입계 2개 증거**: 공개 저장소(`1497dd208fdd`) `Li₆PS₅Cl` 24개 GB 및 24개 슬랩 JSON 의 셀 법선 원자 간격을 전수 계산해 `canepa_bicrystal_vacuum_check.json` 에 수록했다 — **24/24 GB 셀의 최대 원자 z-간격(주기 경계 포함) = `0.394–1.635 Å` (진공 `0 Å`), `V/atom = 18.97–20.83 Å³/원자`** 의 조밀 3D 주기 쌍결정(`z ≈ 0` 경계와 `z ≈ h_c/2` 에 입계 2개 → `1/(2S)`)이며, 대조군 **24/24 슬랩의 최대 z-간격 = `17.51–25.47 Å`** (`≥ 15 Å` 진공, 자유 표면 2개 → `1/(2S)`) 이다. | `[원자료 대조]` `[직접 재현]` |
| **Q11** | 전칭·수치 전수 검산 결과: `"11/11"`, `"9/9"`, `"4/9"`, `"5/11"`, `"0/3"`, `"모두 Σ1"`, `"4 행뿐"`, `"θ < 15° 0 건"` (24개 전체에서 `0 < θ < 15°` 0건), `"2.3 배 이상"` (`2.34`, `h,k,l ≤ 5` 한정), `"1e-11 안"` (`7.82e-12`, `9.77e-15`, `5.71e-13`; 단 `check_req03b_r1.py` 단언은 `1e-10`, `B3_3 W_g` 차 `2.84e-11`), `"54 런"`, `§2-3` `K_Ic` (`0.053/0.037`, `0.104`, `0.119`, `0.161`) 모두 일치하며, 비-`'옛:'` 줄의 잔여 오기 `0` 건을 확인했다. (`§5-3` 278행 `EPSILON` 예의 `3.9e-12 m` 은 `Δz` 기준 어림이며 실제 `T5` `Δx` 기준은 `4.29e-6 µm² = 4.3e4× EPSILON` 으로 결론 동일.) | `[원자료 대조]` `[직접 재현]` |

---

## 6. 닫지 않은 것 · 돌린 명령

### 닫지 않은 것 (`[미확인]` · 이번 좁은 재확인 범위 밖)
- 시뮬레이션 실행 `0` 건: 실제 LAMMPS 바이너리 실행, `G-O` 패킹 실측 `λ`/`Z`/`E_eff`, 두 입자 `T1–T9` 실측 출력 `[미확인]`.
- 요청자 답 4건(`Q-a`–`Q-d`), 트랙 A DFT 분리 곡선, `G-M` 추출기·`suyoung_3d` 출력 형식, `COMSOL` 문서, 원고·인계표 숫자, 1저자 봉인·실행 GO `[미확인]`.
- 본 재확인에서 발견한 **`REQ03B-R1-P1-01`** 의 초안 r2 수정 및 재확인(및 `REQ03B-R1-P2-01`–`04`, `P3-01`–`03` 반영).

### 돌린 명령 (전부 읽기 전용 · 0 시뮬레이션)
1. `git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8 claude/friendly-meitner-lldvar` 및 `git switch -c agy/review-req03b-r1-1207 bca208ed630498545fd27e9cf860a885a1182527`
2. `git diff 25cbb358313f bca208ed630498545fd27e9cf860a885a1182527 -- docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` 전문 대조
3. `git merge-base --is-ancestor 9292e2b19 origin/claude/friendly-meitner-lldvar` 및 `git show 9292e2b19:litdb/papers/xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes.md` 읽기 전용 대조
4. `python -I -B -X utf8 docs/reviews/w_ad_req03_trackB_r1_evidence_20261207/check_req03b_r1.py` 재현 (`rc 0`, 저장 출력 SHA-256 `ed9fc922e2ad5ae8…` 바이트 일치) 및 `docs/reviews/agy_req03_trackB_evidence_20261206/verify_req03_trackB.py` 재현 (`rc 0`, `Draft lines: 311 → 368` 1줄 차)
5. 공개 저장소 `caneparesearch/project_grainboundary` (`1497dd208fdd`) 24 GB + 24 슬랩 JSON 읽기 전용 z-간격·진공 검사 → `canepa_bicrystal_vacuum_check.json` 생성
6. 상류 공개 저장소 `lammps/lammps` (`098ffdefa525`) `src/BPM/bond_bpm.cpp` · `fix_update_special_bonds.cpp` · `bond_bpm_rotational.cpp` · `src/GRANULAR/pair_granular.cpp` · `doc/src/bond_bpm_rotational.rst` 읽기 전용 조회 → `lammps_098ffdefa525_bpm_excerpt.json` 생성
7. `python -I -B -X utf8 docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py` 2회 실행(결정적 바이트 일치, 81줄) → `verify_req03_trackB_r1_output.txt` 저장
8. LF 줄끝 검사, 공개 리포 위생 검사(`HYGIENE_HITS = 0`), 로컬 커밋, `git format-patch`, `git patch-id --stable`, clean detached worktree `git apply --check`, Claude 인계 ZIP(`AGY_REQ03B-R1-1207_review.zip`) 추출·SHA-256 검증
