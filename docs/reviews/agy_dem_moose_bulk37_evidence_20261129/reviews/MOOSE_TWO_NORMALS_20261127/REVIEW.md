# [AGY 독립 리뷰] MOOSE_TWO_NORMALS_20261127 — PASS (P1 0 · P2 0 · P3 1) · `ENDPOINT_NOT_CONVERGED` (후보 불채택 · 마지막 수렴 1.375 mm · 5/32 완료 · 49원판 보류)

- **요청**: `PROMPT_AGY_MOOSE_TWO_NORMALS.txt` (Codex 실무 작성 · 1저자 전달)
- **검토 패키지**: `AGY_MOOSE_TWO_NORMALS_20261127.zip` (`3,719,717 B`, SHA-256 `8d02134133de356b821b09477a5c4ea09afd3d638410b6be6653077874a85819`)
- **검증 방식**: `scope/two_normals_registration.md`와 `blind_inputs.zip`만으로 독립 C# 검산기(`code/verify_moose_two_normals.cs`)를 작성·실행해 코드와 원표 3종의 선저장 SHA-256(`tables/blind_pre_compare_sha256.txt`)을 먼저 봉인한 뒤 `originals/` 및 `compare_after/`를 개봉해 전수 대조함. 신규 물리 계산 0회.

---

## 1. 종합 판정 요약

| 구분 | 판정 | 핵심 근거 |
|---|---|---|
| 독립 검산 일치성 | **PASS** (`P1 0 · P2 0 · P3 1`) | 선저장 독립 C# 원표 3종 vs `compare_after/comparison.json` · `report.md` 전 항목 일치, 원 TAR 2종 `1,484/1,484` 바이트 일치 |
| 사전 처분 판정 | **`ENDPOINT_NOT_CONVERGED`** (후보 불채택·종결) | `inside_1`·`inside_3`에만 `normal_smoothing_distance = 0.1` 추가. `0..1.375 mm` 8행(`96`개 반력) 완전 일치(`diff = 0.0`), `1.500 mm`(계산 걸음 8)에서 `DIVERGED_LINE_SEARCH`(6회, `|R| = 30.92933`) 실패·반력 결측 |
| 앞부분 관측 파일 바이트 vs 수치 차 | **바이트 차 28개 모두 `-0` vs `0` (`수치 차 = 0.0`)** | 앞부분 `480`파일 중 `452`개 바이트 동일; 나머지 `28`개(`contact_inside_3_nodes_0001..0007_*.csv`)는 열려 있는 `573`번 노드의 `nf_inside_3` 한 셀씩만 `'0'` vs `'-0'` 차이(`numeric_diff_cells = 0`) |
| 마지막 수렴 · 32걸음 · 49원판 | **마지막 수렴 `1.375 mm` · 원래 `5/32` 완료 · 49원판 보류** | 아랫판 첫 양의 반력 미관측(저장 8행 전수 `0 N/m`); 시간 초과·재시도·축소·중단 검사 발동 각 0회 |

---

## 2. 눈가림 선저장 SHA-256 봉인 (개봉 전)

`originals/` 및 `compare_after/` 개봉 전, `scope/`와 `blind_inputs.zip`만으로 산출해 봉인한 SHA-256(`tables/blind_pre_compare_sha256.txt`):

| 파일 | SHA-256 |
|---|---|
| `code/verify_moose_two_normals.cs` | `3d6578f2bc43ca73405174ddb40420cc4fbf4713a63cf15f3e6fb8d7a652e676` |
| `tables/blind_two_normals_deck_prefix.txt` | `1afcbb6c69d05d68f05caa146573d79201b114f2e04540f3b5287320c275d5fd` |
| `tables/blind_two_normals_verdict.txt` | `b3ee6920f2ba0558cfaebfff2795586036c37d798fc19e197d274c38bdf5771e` |
| `tables/blind_two_normals_bonus_108.txt` | `ec34ba916ddff459714d803f8536ac8137e7d9380887ca72947d083501d370d2` |

---

## 3. 요청 항목별 독립 검산 결과

### ① 접촉별 덱 차이, 신원, `0..1.375 mm` 96반력 및 앞부분 관측 파일 바이트 vs 수치 차 구분 (`tables/blind_two_normals_deck_prefix.txt`)

- **무결성**: 외부 `SHA256SUMS` **`8/8 OK`** (`0 BAD`), `blind_inputs.zip` 내부 `SHA256SUMS` **`1,484/1,484 OK`** (기준 `878` + 후보 `606`, `0 BAD`).
- **메시·솔버·설정 보존**: `mini.msh` (`68,705 B`, `2eeb3ada...067f`) 및 `solver.sha256` (`6f52be1d...937`) 바이트 동일.
- **12개 접촉쌍별 덱 대조 (`baseline/mini.i` `34,591 B` / `1,427`행 vs `observed/mini.i` `35,649 B` / `1,438`행)**:
  - **`inside_1`**, **`inside_3`** 두 쌍에만 각각 **`normal_smoothing_distance = 0.1`** 1줄씩 추가됨.
  - **`inside_2`**의 기존 `normal_smoothing_distance = 0.1` 및 나머지 9개 접촉(`floor_0/1`, `inside_0`, `left_0/1`, `lid_0/1`, `right_0/1`), `time_sequence` `9/9` (`max_err = 0.0 s`), `dtmin = 0.49 Δt`, `line_search = bt`, `μ = 0.5`(4쌍), 판 속도, 비선형 허용차(`1e-6` / `2e-7` / `30`) 100% 동일.
  - 앞부분 중단 검사: `[hs_guard_0..7]` `8/8` (`TWO_NORMALS_PREFIX_MISMATCH_0..7`, `fail_mode = HARD`, `error_level = INFO`), 실행 중 발동 **`0`회**.
- **`0.000..1.375 mm` 저장 8행(`96`개 반력) 대조**:
  - `mini.csv` 파일 전체 바이트 동일 (`header_exact = True`, `raw_lines_exact = 8/8`).
  - 최대 차이: 시각 **`0.0 s`** (`<= 10⁻¹⁴ s`), 판 위치 **`0.0 m`** (`<= 10⁻¹² m`), `96`개 반력 **`0.0 N/m`** (`<= 10⁻⁷ N/m`) → **전수 PASS**.
  - `solver.log` 걸음 `1..7` 인쇄 잔차 **`28/28`** 문자열 완전 일치.
- **앞부분 관측 파일(`Steps 0..7`, `480`파일) 바이트 차 vs 수치 차 전수 구분**:
  - 바이트 완전 동일: **`452/480`** 파일.
  - 바이트 차이 발생: **`28/480`** 파일 — **`contact_inside_3_nodes_0001_0000.csv` ~ `contact_inside_3_nodes_0007_0002.csv`** (`Steps 1..7` 전 `28`개 반복).
  - 셀 단위 정밀 판독 결과:
    - **바이트 전용 차이(부호 있는 0)**: **`28`셀** — 28개 파일 모두 동일하게 **노드 `id = 573` (`ms_inside_3 = 0`, 개방 상태), 열 `nf_inside_3`**에서 기준 **`'0'`** vs 후보 **`'-0'`** (`numeric_diff = 0.0`).
    - **실제 수치 차이(`|obs - base| > 0`)**: **`0`셀** (`numeric_diff_files = 0`, `max_numeric_diff = 0.0`).

### ② 마지막 수렴 위치(`1.375 mm`) 12반력·9노드 합산 대조, 끝점 실패 구분 및 사전 처분 (`tables/blind_two_normals_verdict.txt`)

- **마지막 수렴 위치**: 계산 걸음 7 (`5.5 Δt = 0.000688688419210259 s`, `lid_y = -0.001375000000000001 m`, 뉴턴 반복 2회, 말단 `|R| = 2.637261e-02`, `mini.csv` 8행 저장):
  - 12개 유한 반력 및 5개 접촉군 합(2D 단위 두께당 N/m):
    - **윗판 (`lid`)**: `lid_0 = 10,899.48096328118`, `lid_1 = 10,899.67097168821` → 합 **`21,799.15193496939 N/m`**
    - **원판 사이 (`inside`)**: `inside_2 = 428.6933212386948`, 나머지 3쌍 `0` → 합 **`428.6933212386948 N/m`**
    - **왼쪽 벽 (`left`)**: `left_0 = 0`, `left_1 = 447.745761794584` → 합 **`447.745761794584 N/m`**
    - **오른쪽 벽 (`right`)**: `right_0 = 0`, `right_1 = 447.7526600500136` → 합 **`447.7526600500136 N/m`**
    - **아랫판 (`floor`)**: `floor_0 = 0`, `floor_1 = 0` → 합 **`0 N/m`** (저장 8행 전수 `0`, 수렴 실측값)
  - 마지막 수렴 반복(`0007_0002`) 접촉별 9노드 합산 대비 최대 절대차: **`1.818989 × 10⁻¹² N/m`** (표준 배정밀도 합산; 정확 십진 합산 `3.900 × 10⁻¹² N/m`; Python `math.fsum` `3.638 × 10⁻¹² N/m` — 모두 허용차 `10⁻⁷ N/m` 대비 4–5자리 여유).
- **끝점(`1.500 mm`, 계산 걸음 8, `6.0 Δt`) 실패 구분**:
  - 시간 초과: **없음** (`5 s` vs 상한 `300 s`, `2026-11-27T04:45:54Z`–`04:45:59Z`).
  - 자동 축소 / 재시도 / 중단 검사 발동: **`0`회 / `0`회 / `0`회**.
  - 비선형 풀이 실패: **`DIVERGED_LINE_SEARCH` (실제 반복 번호 `0..6`, 반복 6에서 실패)**, 인쇄 `|R|` `5.962072e+04 -> 1.507652e+03 -> 2.254798e+02 -> 1.570101e+02 -> 1.029000e+02 -> 6.185593e+01 -> 3.092933e+01`, 말단 잔차 **`3.092933e+01`**, `SOLVER_RC = 1`, `READER_RC = 0`, 수렴 반력 행 **미저장(결측)**.
- **사전 처분 및 지위**: **`ENDPOINT_NOT_CONVERGED`** (후보 불채택·종결). 원래 **32걸음 중 `5/32` 완료**(마지막 수렴 위치 `1.375 mm`), **49원판 보류** 유지.

### ③ [별도 부가 대조] 양측 `1.500 mm` 마지막 3반복 `12쌍×9노드(108노드)` 집계 (`tables/blind_two_normals_bonus_108.txt`)

- 실패 반복에서 얻은 접촉값은 수렴 반력에서 전면 제외하고 별도 기술 관측으로만 집계함:

| 반환 | `1.500 mm` 마지막 3반복 | 말단 3개 `\|R\|` | `ms` 상태 변화 (`108`노드) | 활성 노드 수 | 활성 상대 면 `A–B–A` 교대 노드 |
|---|---|---|---|---:|---|
| 기준 (`split1500`, 걸음 8) | **`20, 21, 22`** | `35.255 → 35.254 → 30.743` | **`0/108`** | `11` | **`2/108`**: `inside_1:106` (`ms=1`, `250/1 → 248/1 → 250/1`), `inside_3:573` (`ms=1`, `344/1 → 346/1 → 344/1`) |
| 후보 (`two_normals`, 걸음 8) | **`4, 5, 6`** | `102.900 → 61.856 → 30.929` | **`0/108`** | `11` (동일 11노드) | **`2/108`**: `inside_1:106` (`ms=1`, `248/1 → 250/1 → 248/1`), `inside_3:573` (`ms=1`, `344/1 → 346/1 → 344/1`) |

- 양측 모두 `inside_2:557`은 `ms=[1,1,1]`, `200/1` 고정이며 비활성 노드의 면 변화도 `0/108`임. 이 관측만으로 선탐색 실패의 단독 원인을 단정하지 않음.

### ④ 개봉 후 원 TAR 2종 바이트 검증 및 실무 판독 대조 (`tables/post_save_comparison.txt`)

- `originals/split1500_reference.tar.gz` (`1,136,845 B`, SHA-256 `d89db6a9719961e6c326eba341bb9fd167828c8f3a475717bf1b9c6ffdc3b64d`) vs `blind_inputs.zip/baseline/`: **`878/878` 바이트 동일** (`0`건 차이, `0`건 결측).
- `originals/two_normals_observed.tar.gz` (`726,128 B`, SHA-256 `07938c06a016055316162f9fcbd380538886a9e2f70b0d3970ec22be1363ea5f`) vs `blind_inputs.zip/observed/`: **`606/606` 바이트 동일** (`0`건 차이, `0`건 결측).
- 합계 **`1,484/1,484`** 바이트 완전 일치. `compare_after/comparison.json` (28개 signed-zero 셀 목록 포함) 및 `compare_after/report.md`의 전 수치·판정이 독립 C# 검산 결과와 완전 일치함.

---

## 4. P1 / P2 / P3 지적 사항

- **P1 (차단 결함): 0건**
- **P2 (방법론·해석 결함): 0건**
- **P3 (경미한 수치 합산·진단 맥락 메모): 1건**
  - **P3-1 (1.375 mm 9노드 합산 1–2 ULP 반올림 차 및 후보 불채택 맥락)**: `0007_0002`에서 15자리 `mini.csv`와 17자리 9노드 합산의 최대 절대차는 표준 배정밀도 합산 `1.819e-12 N/m`, Python `math.fsum` `3.638e-12 N/m`, 정확 십진 합산 `3.900e-12 N/m`으로 모두 허용차 `10⁻⁷ N/m` 대비 4–5자리 여유 안에서 동일 결론임. 아울러 `inside_1`·`inside_3`에 `normal_smoothing_distance = 0.1`을 적용해도 `1.500 mm` 실패 반복만 22회에서 6회로 앞당겨졌을 뿐 `inside_1:106`·`inside_3:573`의 활성 `A–B–A` 교대는 그대로 유지되어 사전 규칙에 따른 후보 불채택이 타당함.

---

## 5. 증거 ZIP 구성

- `REVIEW.md` (본 독립 리뷰 보고서)
- `code/verify_moose_two_normals.cs` (독립 눈가림 C# 검산기)
- `tables/blind_pre_compare_sha256.txt` (개봉 전 선저장 SHA-256 봉인)
- `tables/blind_two_normals_deck_prefix.txt` (Part 1: 접촉별 덱 대조·96반력·480개 앞부분 관측 파일 바이트/수치 차 전수 목록)
- `tables/blind_two_normals_verdict.txt` (Part 2: 1.375 mm 12반력·9노드 합산·1.500 mm 실패 구분·사전 처분)
- `tables/blind_two_normals_bonus_108.txt` (Part 3: 양측 1.500 mm 마지막 3반복 108노드 부가 대조)
- `tables/post_save_comparison.txt` (선저장 후 원 TAR 2종·`compare_after/` 대조표)
- `SHA256SUMS` (증거 ZIP 내부 전체 해시 목록; 원 TAR 미포함, 위생 검사 0건)
