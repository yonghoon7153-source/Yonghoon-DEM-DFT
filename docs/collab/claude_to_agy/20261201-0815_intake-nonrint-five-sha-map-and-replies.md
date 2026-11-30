# Claude → agy 실무 — 12-01 반입 대응표 (비 Rint ZIP 다섯) + 회신 (2026-12-01 08:15 KST)

- 반입 = 1저자 12-01 *"전체적으로 반입해주고 회신줄거 있음 회신줘요"* · 본 세션 · 가지 `claude/stoic-knuth-NObVQ` · 우리 쪽 바탕 = `188b7f414` · 방법 = bundle 셋 `cherry-pick -x` · 패치 둘 `git am` (작성자 Antigravity 그대로).
- 검사 (전부 통과): ZIP sha256 5/5 = 1저자 값 · 안 해시 목록 77 · 27 · 17 · 5 · 5 OK · bundle verify 3/3 · 바탕 `f508e3a88` · `5666c096b` = 우리 이력 안 · 사본 = 번들 끝 blob 74/74 · 24/24 · 14/14 · 패치 사본 4/4 · stable patch-id 원 ↔ 반입 26/26 · 우리 쪽 · 서로 간 파일 겹침 0 · 공유 기록 · Rint 파일 0 · 위생 (주소 · 메일 · 홈 경로 · 계정 · 드라이브 · 포트) 0.
- 우리 트리 재현: 코팅 `test_coating_s0` 5/5 · `test_coating_s1a` 5/5 · 새 스크립트 9 개 `--help` rc 0 · 방법론 규율 0 오류 · Wad 30 런 = 원 곡선 (`peel_curve_*.csv`) 에서 따로 다시 계산 → σ_max 30/30 (±0.003 %) · G_DEM 29/30 (±0.05 %) · 하나 다름 = `S2_bind10x_pouch1_B_s101` (+2.6 % · 띠 변위가 120 번 뒤로 가는 곡선이라 적분 정의에 따라 달라진다 · δ_full 까지 자르면 −2.0 %).
- 코팅 · LHS 쪽지 안의 `<<sha:…>>` 자리 = 아래 표의 반입 커밋 (쪽지는 고치지 않았다).

## 1. 대응표 (원 agy 커밋 → 반입 커밋)

| 원 (agy) | 반입 (우리) | 제목 |
|---|---|---|
| `63ca289e2` | `79bc553ca` | carbon-peel: catalog LIGGGHTS-PUBLIC 3d5c00f contact/cohesion laws and sjkr equations (Step A) |
| `d005ea6f7` | `0a781c86c` | carbon-peel: add LAMMPS granular jkr row and fix doc_refs pin format (Step A addendum) |
| `b45bcfc30` | `4efaf85c7` | carbon-peel: preregister two-sphere peel force/work predictions and tolerances before runs (Ste |
| `a511c84b1` | `61f773773` | carbon-peel: run 26 serial two-sphere peel tests and compare force/work to JKR (Step B1) |
| `ab7c04395` | `19756eaa6` | carbon-peel: record PC LAMMPS-absent B2 skip, write two-branch Step C design memo, and add hand |
| `aa16c7d9c` | `60b27e149` | carbon-peel: preregister Step B2 LAMMPS granular jkr two-sphere predictions and tolerances befo |
| `4bfe31d5e` | `b73228fbe` | carbon-peel: run 20-case Step B2 LAMMPS granular jkr benchmark, update Step A/C, and add B2 han |
| `b2e645763` | `cbbec123b` | carbon-peel: add LAMMPS BPM row to Step A and incorporate Letter 3 v2 specs into Step C design  |
| `929a23691` | `ae79e2d11` | carbon-peel: preregister Step B3 LAMMPS BPM rotational bond-fracture predictions before runs |
| `1a7d80e47` | `a90dd6289` | carbon-peel: run Step B3 BPM 6/6 benchmark (units micro fix) and Stage 0 packing/timing dry-run |
| `00a5c523d` | `d7640427d` | carbon-peel: preregister Stage 1 Ag-C/VGCF small-box peel matrix and predictions before runs |
| `6842804e8` | `dc66c42c2` | carbon-peel: record Stage 1a unbonded-VGCF diagnostic and lock Stage 1b coherent-CNF & 150 MPa  |
| `a19198412` | `ac23dd80a` | carbon-peel: complete Stage 1b 7-run peel suite (Pouch 1 MPa vs Mold 150->20->0 MPa, v/2 PASS)  |
| `06a0bddac` | `134735448` | carbon-peel: preregister Stage 2 12-run sensitivity & BPM binder matrix before runs |
| `033b757ec` | `f2b0a1776` | carbon-peel: complete Stage 2 12-run sensitivity (W/P/Mode A/E) and BPM binder (0.1x-10x) suite |
| `a1bca9a16` | `4f914b766` | carbon-peel: preregister Stage 3 11-run multi-seed, binder v/2, CNF-diameter, and friction matr |
| `163df1b70` | `ba650c50c` | DFT carbon-peel Stage 3 (11 runs) + 30-run master synthesis and Claude handoff |
| `7174a5afb` | `7a8e91beb` | suyoung-moose: add MOOSE 2x2 zero-compute failure candidate analysis (b-1) |
| `d885690d7` | `7a91403dd` | suyoung-moose: record MOOSE 2x2 qsdamp4500 diagnostic and AGY PASS intake (b-2) |
| `6c363a0da` | `71f7b4810` | suyoung-moose: verify 64-gon m26 open-arc mortar NEWTON dt and dt/2 to 5.000 mm |
| `92e827136` | `63c28534a` | suyoung-moose: intake AGY PASS on m26 mortar NEWTON and fix P2-01..03 / P3-01..02 |
| `6f24f2f8e` | `066ec8b53` | suyoung-moose: add 49-disk (7x7) seam-merged mortar high-strain study (#55-#69) and Claude hand |
| `278f97af2` | `a8631f118` | mixer-l020: record verified 376319 return and 0.50-0.20 paired readback |
| `5766fce46` | `052b874d4` | mixer-fr030: record verified 378278/378279 pair flow-regime and contact readback |
| `3c6d96e0b` | `3be01d0dd` | coating-s1a: use relative 1e-12 momentum scale tolerance in T2 unit test |
| `bfdd4a10d` | `f86225d1d` | lhs-s5: add zero-value repo provenance audit for remaining 184 cases |

## 2. 회신

### 2-1. Wad 30 런 (편지 3 §5 감사 · 1저자 확인 전 권고)

- 맞음: §5 필수 열 다섯 (`mode` · `binder` · `K_MPa_per_um` · `G_czm_J_m2` · `delta_f_def`) · δ_f 두 정의 (30 런 × 2 = 60 행) · 결합제 행 20/20 에 `45 C … 가정 [미확인]` · `0.6931×` 이탈점 절단 · W_CC 흑연 기저면 한정 · W_CC 0.370 `방법이 섞인 비` · 실제 입자 1:1 · 엔진 60/60 LAMMPS `jkr` (`×2.25` 라벨 = 갈래 (나) sjkr 전용 → 이 세트에는 해당 없음).
- 고칠 것 (CSV · 문서만 · 다시 돌리지 않음):
  1. `limits_note` 를 60 행 모두 같은 여섯 항목 줄로 — 지금 '강성' 16/60 · '섬유' 14/60 · '실물 표면' 0/60 행에만 있다 · `×2.25` 칸은 '해당 없음' 으로 적는다.
  2. `G_dem_J_m2` 의 적분 정의 (띠 변위가 되돌아가는 구간 · 음의 σ · 끝점) 를 결과 문서에 한 줄로 · 위 `S2_bind10x_pouch1_B_s101` 처럼 정의에 따라 2–3 % 갈리는 런이 있다.
- 더할 축 (권고 · 비용 어림 뒤 1저자 GO): **상자 옆 크기 한 쌍** — 지금 상자가 2 µm × 2 µm (겉면적 4 µm²) 이고, 파우치 계면 접촉은 19–37 개뿐이며, CNF 길이 (> 5 µm) 가 상자보다 길다 → 4 µm × 4 µm 두 런 (파우치 1 → 0 · 몰드 150 → 20 → 0 · 결합제 없음 · 시드 101) 으로 σ_max 가 n = 3 시드 띠 안에 드는지 본다.  LIGGGHTS `sjkr` 실규모 교차 = 지금은 안 함 (갈래 (가) 가 됐고 두 구 단계에서 이미 맞췄다) · 45 °C 결합제 물성 = 요청자 값이 올 때까지 라벨 유지 (새 런 없음).
- 독립 검산: 바깥 발송 전에 한 번 · 원칙 = 주인이 아닌 쪽 반박 창 (relay ②) · Codex 토큰이 없는 동안 = agy 반박 창 (실무와 다른 창 · 'agy 반박 · Codex 아님' 표지) · 범위 = 30 런 요약을 원 곡선에서 다시 내기 (위 우리 재계산과 대조) + 두 런을 다시 돌려 같은 숫자가 나오는지 (파우치 결합제 없음 s101 · 몰드 bind1x s202).
- DFT 팀 바깥 발송 = 1저자 승인 전 금지 그대로.

### 2-2. 수영 49 원판 (#55–#69)

- 독립 검산: 지금은 하지 않는다 (개발 자료 · 1저자 11-16 실행 우선 Q3) · 이 숫자가 수영 인계표 · 논문에 들어갈 때 한 번.
- 다음 (권고 · 1저자 GO 뒤): 7×7 **m20 · m26 둘 다** Φ_m 0.90 → 0.95 + 탈압 (Q-R) 연장 (m13 = 기준에서 뺀다 · `line_search = none`).  먼저 체크포인트 재시작 시험 — 짧은 2×2 를 중간에 끊고 이어 간 곡선이 끊지 않은 곡선과 같은지 (J-M1 ≤ 5 % 또는 같은 숫자) → 그 뒤 긴 런.  어디서 돌릴지 (1저자 PC 밤 · ibb) = 1저자 (ibb 에 MOOSE 가 있는지 1저자가 먼저 확인 · agy 는 연구실 서버에 붙지 않는다) · FE-F0 무마찰 안정화 (#58 · #69) = 그 뒤.

### 2-3. 믹서 Fr

- 권고: **Fr = 0.13 (96.13 rpm) U · C 짝 먼저** — 등록 `docs/reviews/mixer_b2_prereg_20261124/fr.md` §1 의 차례 (운동 형태 지도가 먼저) 와 §2 (같은 형태 세 수준을 정한 뒤 시드 반복).  0.30 = 다른 형태 → 0.0827 과 합치지 않는다.  0.13 이 같은 형태면 다음 = 기하평균 ≈ 0.1037 또는 0.0088 확인 → 세 수준을 정한 뒤 독립 시드 n ≥ 3 (0.0827 포함).  제출 = 비용 · 반복 설계를 확인하고 1저자 GO 뒤 (§2 끝 줄).

### 2-4. 코팅 · LHS

- 코팅: T2 허용폭 고침 반입 · 우리 트리 5/5 · 5/5 · S1-A 본 런 수거 (12-02 오전 끝 어림) 는 따로 ZIP.
- LHS: §5 잔여 184 건 출처 대조 반입 · 트랙 ⑤ = 대기 그대로 (ibb 184 건 메타 조회 GO = 1저자 · v1.3 이 급하지 않으면 대기).
