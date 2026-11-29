# [AGY 독립 리뷰] MOOSE_HALFSTEP_20261127 — PASS (P1 0 · P2 0 · P3 2) · `MIDPOINT_ONLY` · 32걸음 미완료 · 49원판 보류

- **요청**: `PROMPT_AGY_MOOSE_HALFSTEP.txt` (Codex 실무 작성 · 1저자 전달)
- **검토 패키지**: `AGY_MOOSE_HALFSTEP_20261127.zip` (`3,840,575 B`, SHA-256 `0b215ca4e3a0e2a3f38800f59c7209b72911e35e04e44f834248f0b62cc229e4`)
- **검증 방식**: `scope/halfstep_registration.md`와 `blind_inputs.zip`만으로 독립 C# 검산기(`code/verify_moose_halfstep.cs`)를 작성·실행해 코드와 원표 3종의 선저장 SHA-256(`tables/blind_pre_compare_sha256.txt`)을 먼저 봉인한 뒤 `originals/` 및 `compare_after/`를 개봉해 전수 대조함. 신규 물리 계산 0건.

---

## 1. 종합 판정 요약

| 구분 | 판정 | 핵심 근거 |
|---|---|---|
| 독립 검산 일치성 | **PASS** (`P1 0 · P2 0 · P3 2`) | 선저장 독립 C# 원표 3종 vs `compare_after/comparison.json` · `report.md` 전 항목 일치, 원 TAR 2종 `1,433/1,433` 바이트 일치 |
| 사전 처분 판정 | **`MIDPOINT_ONLY`** | 0–3걸음 앞부분 이력 완전 일치(`diff = 0.0`), 첫 반걸음(`0.875 mm`, `3.5 Δt`) 수렴 및 12개 유한 반력 저장, 둘째 반걸음(`1.000 mm`, `4.0 Δt`) `DIVERGED_MAX_IT`(30회) 미수렴·반력 행 결측 |
| 마지막 수렴 위치 | **`0.875 mm`** (`0.0004382562667701648 s`) | `lid_y = -0.0008750000000000006 m`, 윗판 합 `11,268.606490512731 N/m`, 아랫판 합 `0 N/m`, 말단 수렴 잔차 `1.969930e-02` |
| 32걸음 · 49원판 지위 | **32걸음 미완료 · 49원판 보류** | 원래 4걸음 끝점(`1.000 mm`) 미해결, 자동 추가 축소·32걸음·49원판 미포함. 본 대조는 여기서 종료 |

---

## 2. 눈가림 선저장 SHA-256 봉인 (개봉 전)

`originals/` 및 `compare_after/` 개봉 전, `scope/`와 `blind_inputs.zip`만으로 산출해 봉인한 SHA-256(`tables/blind_pre_compare_sha256.txt`):

| 파일 | SHA-256 |
|---|---|
| `code/verify_moose_halfstep.cs` | `a4d12de3e0e6d0a57a2946f309fded87d3cb8959007153e2b0fc2d2c441a9d74` |
| `tables/blind_halfstep_identity_prefix.txt` | `8979ae6a510a65c1b2c44b5b9b9bee10931f29a5b1484c0c86a139a2bce2fc7f` |
| `tables/blind_halfstep_reactions_nodes.txt` | `793a6709c6b18cad08dc2253ab9c5b6e8c740bf0dd5ef898838e8942e67b6578` |
| `tables/blind_halfstep_disposition.txt` | `5dded4b26ef5fd38224c4599e7b9cb6b7f5748d7a266fd4338287b4227d72d0a` |

---

## 3. 요청 항목별 독립 검산 결과

### ① 메시·솔버 신원, 입력 덱 차이, 0–3걸음 앞부분 재현 및 로그 전수 점검 (`tables/blind_halfstep_identity_prefix.txt`)

- **무결성**: 외부 `SHA256SUMS` **`8/8 OK`** (`0 BAD`), `blind_inputs.zip` 내부 `SHA256SUMS` **`1,433/1,433 OK`** (기준 `691` + 후보 `742`, `0 BAD`).
- **메시·솔버 신원**: `mini.msh` 바이트 동일 (`68,705 B`, SHA-256 `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`), `solver.sha256` 동일 (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`).
- **입력 덱 구조 대조 (`baseline/mini.i` `27,756 B` / 1,350행 vs `observed/mini.i` `31,681 B` / 1,400행)**:
  - `[Executioner]` 시간표 3행(`dt`, `dtmin`, `num_steps`) 교체 및 말미 앞부분 중단 검사 블록(`[Postprocessors]/[hs_clock]`, `[UserObjects]/[hs_guard_0..3]`) 추가를 제외한 **모든 행(메시·접촉 조건·원판 사이 마찰계수 `μ=0.5` 4쌍·판 속도 `expression = '-1.9965487463499918*t'`·비선형 풀이·출력 설정)이 100% 동일**.
  - 등록 시각표 구현 확인: `TimeSequenceStepper` `time_sequence` `6`개 시각이 `[0, 1, 2, 3, 3.5, 4] × Δt` (`Δt = 0.00012521607622004708 s`)와 최대 오차 **`0.0 s`**, `end_time = 0.00050086430488018832` (`4 Δt`), `num_steps = 5`, `dtmin = 6.1355877347823065e-05` (`0.5 Δt`의 `98%`로 반걸음은 허용하되 추가 자동 축소는 차단).
  - 앞부분 검사 구현 확인: `hs_guard_0..3` `Terminator` 4개(`fail_mode = HARD`, `error_level = ERROR`), 시각 `10⁻¹⁴ s` · `lid_y` `10⁻¹² m` · 12개 반력 `10⁻⁷ N/m` 허용차 적용.
- **0–3걸음 앞부분 이력 및 원시 관측 재현**:
  - `mini.csv` 초기행 + 1–3걸음(4행): 원시 문자열 **`4/4`행 완전 일치** (`max_time_diff = 0.0 s`, `max_lid_y_diff = 0.0 m`, `48`개 반력 최대 차이 `0.0 N/m`).
  - 초기 위상 및 1–3걸음 공통 원시 관측 CSV: **`157/157`** 바이트 동일 (`compare_after` 기준 156개 + `topology.csv` 1개, 차이 `0`).
  - `solver.log` 1–3걸음: 인쇄 `Nonlinear |R|` **`9/9`** 및 부호 있는 자유도 잔차 **`15,192/15,192`** 문자열 완전 일치 (`max_diff = 0.0`).
- **실행 로그 구분 (시도·수렴·실패·시간 초과·재시도)**:
  - `observed/run.txt`: `CPU=0`, `ORIGINAL_ENDPOINT=4`, `HALF_INTERVALS=2`, `STEP_LIMIT=5`, `WALL_SECONDS=300`, `RETRIES=0`, 실행 시간 `2026-11-27T01:19:23Z`–`01:19:32Z` (9초, 시간 초과 0), `SOLVER_RC=1`, `READER_RC=0`.
  - `observed/solver.log`: 시도 걸음 `5`개 (자동 시간 축소 `0`회, `Terminator` 발동 `0`회):
    - 걸음 1–3 (`dt = 0.000125216 s`): 각 `3`회 반복(`0..2`) 후 `Solve Converged!`.
    - 걸음 4 (`time = 0.000438256 s`, `dt = 6.2608e-05 s`): `3`회 반복(`0..2`) 후 `Solve Converged!`, 말단 인쇄 `|R| = 1.969930e-02`.
    - 걸음 5 (`time = 0.000500864 s`, `dt = 6.2608e-05 s`): `31`회 기록(`0..30`) 후 `DIVERGED_MAX_IT` (30회 한도, `Solve Did NOT Converge!`), 말단 인쇄 `|R| = 2.729777e+02`.

### ② 두 반걸음 목표별 결과, 0.875 mm 12개 반력·9노드 합산 대조 및 미수렴 분리 (`tables/blind_halfstep_reactions_nodes.txt`)

| 반걸음 목표 | 실제 시도 시각 | 마지막 저장 시각 (`mini.csv`) | 판 위치 (`lid_y`) | 수렴 여부 | 반력 행 유무 | 말단 인쇄 `\|R\|` |
|---|---|---|---|---|---|---|
| 첫 반걸음 (`3.5 Δt`, `-0.875 mm`) | `0.000438256 s` (`dt = 6.2608e-05`) | `0.0004382562667701648 s` | `-0.0008750000000000006 m` | **수렴** (3회 반복) | **있음** (행 4, 12/12 유한) | `1.969930e-02` |
| 둘째 반걸음 (`4.0 Δt`, `-1.000 mm`) | `0.000500864 s` (`dt = 6.2608e-05`) | 없음 (전체 마지막 저장은 `0.0004382562667701648 s`) | 결측 (저장 행 없음) | **미수렴** (`DIVERGED_MAX_IT` 30회) | **없음 (결측)** | `2.729777e+02` |

- **수렴한 첫 반걸음(`0.875 mm`, 걸음 4 마지막 수렴 반복 `0004_0002`) 12개 반력 및 접촉별 9노드 합산 대조**:
  - `lid_0`: `mini.csv = 5,634.3032452679117 N/m` vs 9노드 합 `5,634.3032452679117 N/m` (차이 `0.0 N/m`, 활성 노드 `1/9`)
  - `lid_1`: `mini.csv = 5,634.3032452448206 N/m` vs 9노드 합 `5,634.3032452448215 N/m` (차이 `9.094947e-13 N/m`, 활성 노드 `1/9`)
  - 나머지 10개 접촉(`floor_0`, `floor_1`, `inside_0`, `inside_1`, `inside_2`, `inside_3`, `left_0`, `left_1`, `right_0`, `right_1`): 각 `0.0 N/m` vs 9노드 합 `0.0 N/m` (차이 `0.0 N/m`, 활성 노드 `0/9`)
  - **윗판 법선력 합 (`lid_0 + lid_1`)**: **`11,268.606490512731 N/m`** (9노드 합과 차이 `1.819e-12 N/m`, 2D 단위 두께당 법선력)
  - **아랫판 법선력 합 (`floor_0 + floor_1`)**: **`0 N/m`** (차이 `0.0 N/m`)
  - 12개 접촉 전체 최대 `|mini.csv - 9노드 합|`: **`9.094947 × 10⁻¹³ N/m`** (등록 허용차 `10⁻⁷ N/m` 대비 5자리 이상 여유)
- **[별도 구분] 미수렴 둘째 반걸음(`1.000 mm`, 걸음 5) 비채택 진단값**:
  - `mini.csv`에 저장되지 않은 미수렴 반복(`0005_0000..0005_0030`)이며 물리 반력으로 채택 불가.
  - 반복 `25..30` 인쇄 `|R|`이 `2.725169e+02 ↔ 2.729777e+02` 사이를 왕복하며, 반복 `4..30`에서 `inside_2:557`이 짝수 14회 `200/1 (ms=3)` ↔ 홀수 13회 `202/1 (ms=3)`로 이전 4걸음과 동일한 2주기 교대를 보임. (미수렴 말단 `0005_0030` 원시 9노드 합: `inside_2 = 142.05`, `left_1 = 120.00`, `right_1 = 120.00`, `lid_sum = 9,514.06`, `floor_sum = 0 N/m` — 전부 비채택.)

### ③ 사전 처분표 적용, 32걸음·49원판 지위 및 설명 범위 (`tables/blind_halfstep_disposition.txt`)

- **등록 처분**: **`MIDPOINT_ONLY`** (앞부분 0–3 이력 일치, 시간 초과·재시도 0회, 로그-CSV 행수 일치 `4+1=5`, 첫 반걸음 `0.875 mm` 수렴·유한 12반력 저장, 둘째 반걸음 `1.000 mm` 비선형 풀이 실패 `DIVERGED_MAX_IT` 30회, 말단 인쇄 잔차 `2.729777e+02`).
- **32걸음 및 49원판 지위**: 원래 4걸음 끝점(`1.000 mm`)이 여전히 미해결이므로 2×2 **32걸음 본계산은 미완료**, **49원판 계산은 별도 승인 대기(보류)** 유지. 추가 자동 축소·32걸음·49원판 발사는 포함되지 않음.
- **접촉 원인 설명 범위**: 시간 간격을 절반으로 줄여 수렴 반력을 확보한 구간이 `0.750 mm -> 0.875 mm`로 `+0.125 mm` 연장되었으나, `0.875 mm` 시점에서는 원판 사이(`inside_0..3`)와 좌우·바닥 접촉이 아직 개방(`0 N/m`) 상태임. 원판 사이·옆벽 접촉이 개시되는 둘째 반걸음(`0.875 -> 1.000 mm`)에서는 동일한 `200/1 ↔ 202/1` 교대와 함께 다시 `DIVERGED_MAX_IT`로 실패하므로, 본 결과는 마찰의 인과나 시간 간격에 대한 반력 수렴을 확정하지 않음.

### ④ 선저장 후 원 TAR 2종 바이트 검증 및 실무 판독 대조 (`tables/post_save_comparison.txt`)

- `originals/anchor557_reference.tar.gz` (`1,480,596 B`, SHA-256 `79fbc8632dc211571827ec3c44624518f221dd92e692b84a013604dda7355f04`) vs `blind_inputs.zip/baseline/`: **`691/691` 바이트 동일** (`0`건 차이, `0`건 결측).
- `originals/halfstep_observed.tar.gz` (`831,090 B`, SHA-256 `101cfcdf1e39e5fa9471a93923a2b0ad4a8ec8da69b02a725676c4bc26c9b7c5`) vs `blind_inputs.zip/observed/`: **`742/742` 바이트 동일** (`0`건 차이, `0`건 결측).
- 합계 **`1,433/1,433`** 바이트 완전 일치. `compare_after/comparison.json` 및 `compare_after/report.md`의 전 수치·판정·경계 조건 기술이 독립 검산 결과와 완전 일치함.

---

## 4. P1 / P2 / P3 지적 사항

- **P1 (차단 결함): 0건**
- **P2 (방법론·해석 결함): 0건**
- **P3 (경미한 정밀도·맥락 메모): 2건**
  - **P3-1 (앞부분 원시 관측 파일 개수 기준 및 판 속도 문자열)**: `compare_after/verify_return.py`는 인덱스 파일 `topology.csv`를 제외한 `156`개(`topology_*.csv` 3개 + 1–3걸음 관측 153개)를 집계했고, 본 독립 검산은 `topology.csv`를 포함한 **`157/157`** 전수 바이트 일치를 확인함. 아울러 덱의 판 속도 식은 `'-1.9965487463499918*t'`(등록값 `1.99654874635 m/s`의 배정밀도 표현)로 기준 덱과 100% 동일하게 보존됨.
  - **P3-2 (중간점 수렴과 끝점 실패의 물리 접촉 상태 구분)**: 수렴한 `0.875 mm`에서는 윗판 2개 접촉(`lid_0`, `lid_1`)만 활성이고 원판 사이·옆벽·아랫판은 모두 `0 N/m`(활성 노드 0개)인 반면, 미수렴 `1.000 mm`에서는 `inside_2:557`이 다시 `200/1 ↔ 202/1` 2주기(`|R| = 272.5169 ↔ 272.9777`)에 갇힘. `report.md`가 중간점 반력 확보와 끝점 미해결을 엄격히 구분한 점은 타당함.

---

## 5. 증거 ZIP 구성

- `REVIEW.md` (본 독립 리뷰 보고서)
- `code/verify_moose_halfstep.cs` (독립 눈가림 C# 검산기)
- `tables/blind_pre_compare_sha256.txt` (개봉 전 선저장 SHA-256 봉인)
- `tables/blind_halfstep_identity_prefix.txt` (Part 1: 신원·덱 대조·0–3 앞부분 재현·로그 감사)
- `tables/blind_halfstep_reactions_nodes.txt` (Part 2: 두 반걸음·12개 반력·9노드 합산 대조·미수렴 분리)
- `tables/blind_halfstep_disposition.txt` (Part 3: 사전 처분표·32걸음/49원판 지위·설명 범위)
- `tables/post_save_comparison.txt` (선저장 후 원 TAR 2종·`compare_after/` 대조표)
- `SHA256SUMS` (증거 ZIP 내부 전체 해시 목록; 원 TAR 미포함, 위생 검사 0건)
