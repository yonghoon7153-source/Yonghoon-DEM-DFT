# [AGY 독립 리뷰] MOOSE_TWO_FRICTIONLESS_20261127 — PASS (P1 0 · P2 0 · P3 1) · `DIAGNOSTIC_ENDPOINT_CONVERGED` (진단 모형 1.500 mm 3회 수렴 · 원 μ=0.5 모형 1.500 mm 결측 · 5/32 완료 · 49원판 보류)

- **요청**: `PROMPT_AGY_MOOSE_TWO_FRICTIONLESS.txt` (Codex 실무 작성 · 1저자 전달)
- **검토 패키지**: `AGY_MOOSE_TWO_FRICTIONLESS_20261127.zip` (`3,555,224 B`, SHA-256 `055cac0baf5370021e46bc7c86479c063e4151d79a3338bbcc467fb5d8f7642d`)
- **검증 방식**: `scope/two_frictionless_registration.md`와 `blind_inputs.zip`만으로 독립 C# 검산기(`code/verify_moose_two_frictionless.cs`)를 작성·실행해 코드와 원표 3종의 선저장 SHA-256(`tables/blind_pre_compare_sha256.txt`)을 먼저 봉인한 뒤 `originals/` 및 `compare_after/`를 개봉해 전수 대조함. 신규 물리 계산 0회.

---

## 1. 종합 판정 요약

| 구분 | 판정 | 핵심 근거 |
|---|---|---|
| 독립 검산 일치성 | **PASS** (`P1 0 · P2 0 · P3 1`) | 선저장 독립 C# 원표 3종 vs `compare_after/comparison.json` · `report.md` 전 항목 비트·배정밀도 일치, 원 TAR 2종 `1,433/1,433` 바이트 일치 |
| 등록 처분 판정 | **`DIAGNOSTIC_ENDPOINT_CONVERGED`** (처분표 1행) | `inside_1`·`inside_3`만 무마찰로 변경. `0..1.375 mm` 8행(`96`개 반력)·`480/480` 앞부분 관측 파일·`28/28` 인쇄 잔차 바이트 완전 일치(`diff = 0.0`). `1.500 mm`에서 뉴턴 보정 **3회** 수렴(`|R| = 5.813287e-07`, `SOLVER_RC = 0`, 9노드 합산 최대 차 `2.8422 × 10⁻¹⁴ N/m`) |
| 모형별 귀속 구분 | **진단 모형 실측 `0` vs 원 `μ=0.5` 모형 결측** | `1.500 mm`의 아랫판 수렴 실측 `0 N/m`(윗판 `18,721.89 N/m`, 원판 사이 `858.40 N/m`)은 **무마찰 대조 모형**에만 귀속; **원래 `μ=0.5` 마찰 모형**의 `1.500 mm` 반력은 여전히 **결측(`DIVERGED_LINE_SEARCH` 22회)** |
| 32걸음 · 49원판 지위 | **원 `μ=0.5` 모형 `5/32` 완료 · 49원판 보류** | 두 쌍을 함께 변경해 어느 한 쌍의 단독 기여는 미식별; 다음 검토는 `μ=0.5` 유지 접선 구속 구현 |

---

## 2. 눈가림 선저장 SHA-256 봉인 (개봉 전)

`originals/` 및 `compare_after/` 개봉 전, `scope/`와 `blind_inputs.zip`만으로 산출해 봉인한 SHA-256(`tables/blind_pre_compare_sha256.txt`):

| 파일 | SHA-256 |
|---|---|
| `code/verify_moose_two_frictionless.cs` | `e58247c4e53fa674a338b92f3549839387375acd18653816dd65050a13d39db4` |
| `tables/blind_two_frictionless_deck_prefix.txt` | `8dd5ecca8febb8f7771b906668972a394874f8b655704166c360b016b84d0ecd` |
| `tables/blind_two_frictionless_endpoint.txt` | `c9be3741ef9db5bcde90594ea2345e7a46d4c42225d2f0de78221e96018d0ceb` |
| `tables/blind_two_frictionless_disposition.txt` | `2ef1868a9d99a3031ee85f434a6faed037a5e2f7639b6dd239a00978cbbe139f` |

---

## 3. 요청 항목별 독립 검산 결과

### ① 접촉쌍별 덱 대조, 신원 및 `0..1.375 mm` 96반력·480관측·28잔차 일치 (`tables/blind_two_frictionless_deck_prefix.txt`)

- **무결성**: 외부 `SHA256SUMS` **`8/8 OK`** (`0 BAD`), `blind_inputs.zip` 내부 `SHA256SUMS` **`1,433/1,433 OK`** (기준 `878` + 후보 `555`, `0 BAD`).
- **메시·솔버 신원**: `mini.msh` (`68,705 B`, `2eeb3ada...067f`) 및 `solver.sha256` (`6f52be1d...937`) 바이트 동일.
- **12개 접촉쌍별 덱 대조 (`baseline/mini.i` `34,591 B` / `1,427`행 vs `observed/mini.i` `35,565 B` / `1,434`행)**:
  - **`inside_1`**, **`inside_3`** 두 쌍만 `model = coulomb` + `friction_coefficient = 0.5` → **`model = frictionless`**로 변경됨.
  - 나머지 10개 접촉(`inside_0` `coulomb/0.5`, `inside_2` `coulomb/0.5` + `normal_smoothing_distance = 0.1`, `floor_0/1`, `left_0/1`, `lid_0/1`, `right_0/1`), `time_sequence` `9/9` (`max_err = 0.0 s`), `dtmin = 0.49 Δt`, `line_search = bt`, 판 속도, 비선형 허용차(`1e-6` / `2e-7` / `30`) **100% 동일**.
  - 앞부분 중단 검사: `[hs_guard_0..7]` `8/8` (`TWO_FRICTIONLESS_PREFIX_MISMATCH_0..7`, `HARD/INFO`), 발동 **`0`회**.
- **`0.000..1.375 mm` 앞부분 전수 재현**:
  - `mini.csv` 헤더 및 저장 8행(`96`개 반력): 원시 행 **`8/8` 바이트 완전 일치** (시각 차 `0.0 s <= 10⁻¹⁴`, 판 위치 차 `0.0 m <= 10⁻¹²`, 96반력 최대 차 **`0.0 N/m <= 10⁻⁷`** → 전수 PASS).
  - 앞부분 노드 관측 파일(`Steps 0..7`, `topology*` 포함): **`480/480` 바이트 완전 일치** (`byte_diff = 0`, `byte_only_cells = 0`, `num_diff_cells = 0`).
  - `solver.log` 걸음 `1..7` 인쇄 잔차: **`28/28`** 문자열 완전 일치.

### ② `1.500 mm` 끝점 기준·후보 판정, 진단 12반력·5군 합·9노드 합산 및 모형 귀속 (`tables/blind_two_frictionless_endpoint.txt`)

- **기준 vs 후보 끝점 비교 (`1.500 mm`, 계산 걸음 8, `6.0 Δt = 0.0007512964573202825 s`)**:
  - **기준 (`split1500`, 원 `μ=0.5` 마찰 모형)**: `DIVERGED_LINE_SEARCH` (22회, 마지막 `|R| = 3.074278e+01`, `SOLVER_RC = 1`), CSV 행 **미저장 (결측)**.
  - **후보 (`two_frictionless`, 두 쌍 무마찰 진단 모형)**: **`Solve Converged!`**, 뉴턴 보정 **3회** (`0..3`: `5.962072e+04 → 1.529511e+03 → 5.221729e-01 → 5.813287e-07`, 1,688-DOF 노름 재구성 최대 상대오차 `2.50e-07`), `SOLVER_RC = 0`, `READER_RC = 0`, 실행 `5 s / 300 s`, 재시도 `0`·자동 축소 `0`, CSV 9번째 행(`row 8`, `lid_y = -0.001500000000000001 m`)에 12/12 유한 진단 반력 저장.
- **무마찰 대조 모형 `1.500 mm` 12개 진단 반력·5개 접촉군 합·마지막 수렴 반복(`0008_0003`) 9노드 합산 대조 (N/m)**:

| 접촉군 | 개별 접촉 (`mini.csv`, N/m) | 군 합 (`mini.csv`, N/m) | 9노드 합 (`0008_0003`, N/m) | 최대 절대차 (N/m) | 활성 노드 (`ms>0`) |
|---|---|---:|---:|---:|---|
| 1) 윗판 (`lid`) | `lid_0 = 9,360.736223954686`, `lid_1 = 9,361.154120852774` | **`18,721.89034480746`** | `18,721.89034480746` | `0.0` | `lid_0`: 3 (`249,251,253`), `lid_1`: 3 (`539,541,543`) |
| 2) 원판 사이 (`inside`) | `0`, `inside_1 = 89.5171681922939`, `inside_2 = 668.7433326361484`, `inside_3 = 100.143611184511` | **`858.4041120129532`** | `858.4041120129532` | `2.842171e-14` (`inside_3`) | `106(ms=2,250/1)`, `557(ms=1,200/1)`, `573(ms=2,344/1)` |
| 3) 왼쪽 벽 (`left`) | `left_0 = 0`, `left_1 = 637.9565187813661` | **`637.9565187813661`** | `637.9565187813661` | `0.0` | `left_1`: 1 (`267`) |
| 4) 오른쪽 벽 (`right`) | `right_0 = 0`, `right_1 = 637.9778406743087` | **`637.9778406743087`** | `637.9778406743087` | `0.0` | `right_1`: 1 (`525`) |
| 5) 아랫판 (`floor`) | `floor_0 = 0`, `floor_1 = 0` | **`0`** | `0` | `0.0` | `0`, `0` |

- 12개 접촉 전체 `|mini.csv - 9노드 합|` 최대 절대차: **`2.842171 × 10⁻¹⁴ N/m`** (`inside_3`; 전체 12합 `20,856.22881627609 N/m`).
- **아랫판 실측 0 vs 끝점 결측의 모형 귀속**:
  - `1.500 mm`의 **수렴 실측 `0 N/m` (아랫판)**은 **두 접촉쌍 무마찰 대조 모형**에만 귀속됨(`0..1.375 mm` 8행의 아랫판 `0`은 두 모형 공통).
  - `1.500 mm`의 **끝점 반력 결측**은 **원래 `μ=0.5` 마찰 모형**(`split1500`)에 귀속됨.

### ③ 등록 처분, 모형별 주장 가능 범위, 32걸음·49원판 상태 및 원 TAR 대조 (`tables/blind_two_frictionless_disposition.txt`, `tables/post_save_comparison.txt`)

- **등록 처분**: **`DIAGNOSTIC_ENDPOINT_CONVERGED`** (처분표 1행 — 앞부분 일치 + `1.500 mm` 수렴).
- **모형별 말할 수 있는 범위**:
  - **무마찰 대조 모형**: `inside_1`·`inside_3`의 접선 구속을 제거하면 `0..1.375 mm` 이력을 보존한 채 `1.500 mm`에서 3회 보정으로 수렴해 진단 반력을 제공함. 단, 두 쌍을 동시에 변경했으므로 어느 한 쌍의 단독 역할이나 고착 제약의 유일한 원인은 특정 불가하며, 원 물리 모형(`μ=0.5`)을 대체하지 않음.
  - **원 `μ=0.5` 마찰 모형**: `1.500 mm` 반력은 여전히 **결측**이며, 마지막 수렴 위치는 보조 중간점 `1.375 mm`, **원래 32걸음 중 `5/32` (`1.250 mm`) 완료**, **49원판 보류** 유지. 다음 검토 대상은 `μ=0.5`를 보존하는 접선 구속 구현임.
- **선저장 후 원 TAR 2종 및 실무 판독 대조**:
  - `originals/split1500_reference.tar.gz` (`1,136,845 B`, SHA-256 `d89db6a9719961e6c326eba341bb9fd167828c8f3a475717bf1b9c6ffdc3b64d`) vs `blind_inputs.zip/baseline/`: **`878/878` 바이트 동일**.
  - `originals/two_frictionless_observed.tar.gz` (`650,189 B`, SHA-256 `b6a57e150275a20abca3c0c5ec3df8dc246414b4e20fc571288e49b77cfebbef`) vs `blind_inputs.zip/observed/`: **`555/555` 바이트 동일**.
  - 합계 **`1,433/1,433`** 바이트 일치. `compare_after/comparison.json` 및 `compare_after/report.md`의 모든 수치·판정이 독립 C# 검산 결과와 완전 일치함.

---

## 4. P1 / P2 / P3 지적 사항

- **P1 (차단 결함): 0건**
- **P2 (방법론·해석 결함): 0건**
- **P3 (경미한 진단 맥락 메모): 1건**
  - **P3-1 (1.500 mm 활성 노드 수렴 상태 및 차기 관문 메모)**: `0008_0003` 원자료에서 `inside_1:106 (ms=2, 250/1)`, `inside_3:573 (ms=2, 344/1)`, `inside_2:557 (ms=1, 200/1)` 포함 11개 활성 노드가 3회 보정으로 이차 수렴(`5.813e-07`)에 도달함. `report.md` §③의 모형 귀속·비식별성·다음 단계(`μ=0.5` 유지 접선 구속 구현) 정리는 정확하며, 차기 `μ=0.5` 후보 검토 시에도 동일한 `0..1.375 mm` 96반력 재현 관문을 유지하는 것이 바람직함.

---

## 5. 증거 ZIP 구성

- `REVIEW.md` (본 독립 리뷰 보고서)
- `code/verify_moose_two_frictionless.cs` (독립 눈가림 C# 검산기)
- `tables/blind_pre_compare_sha256.txt` (개봉 전 선저장 SHA-256 봉인)
- `tables/blind_two_frictionless_deck_prefix.txt` (Part 1: 접촉별 덱 대조·96반력·480관측·28잔차)
- `tables/blind_two_frictionless_endpoint.txt` (Part 2: 1.500 mm 기준/후보 판정·12반력·5군 합·9노드 합산·모형 귀속)
- `tables/blind_two_frictionless_disposition.txt` (Part 3: 등록 처분·모형별 범위·32걸음/49원판 지위)
- `tables/post_save_comparison.txt` (선저장 후 원 TAR 2종·`compare_after/` 대조표)
- `SHA256SUMS` (증거 ZIP 내부 전체 해시 목록; 원 TAR 미포함, 위생 검사 0건)
