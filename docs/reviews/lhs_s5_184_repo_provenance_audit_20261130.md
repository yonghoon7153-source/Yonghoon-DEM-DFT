# LHS §5 잔여 184건 리포 정본 출처·영수증 1차 대조 (값 비열람 · 계산 0)

- 작성: 2026-11-30 (agy 비 Rint 실무 · 트랙 ⑤ `agy/lhs-1130`) · 기준 커밋 `5666c096b`
- 범위: **개발 자료 · 리포 내 정적 메타/영수증 대조만**. 원로그·압력값 열람 0건, 원격 클러스터/WSL 현장 실행 0건, 새 계산 0건.
- 근거 절차: `docs/reviews/lhs_wsl30_source_freeze_20261124/section5_return/README.md` §5 남은 기록 계획 1번 (*"남은 184건의 출처부터 — 기존 메타 영수증·덱/하베스트 지문을 값 없이 대조"*), `docs/data/lhs_network214_35f032737_20261030/s5_judgment/README.md` §11-2 · §11-4 · §11-8.

## 1. 전체 214건 분할과 리포 내 정본 지문 대조 결과

214건은 `WSL30` (`lhs00_100–129`, 30건 · §5 완료 `30/30 OK`) 과 잔여 **`184`건 (`ibb184` · 미확인)** 으로 중복 없이 분할된다. 세 코호트 TSV와 `1e09f661d` 수확 폴더의 메타 지문을 값 열람 없이 교차 대조한 결과, **잔여 184건 전수 (`184/184`) 에서 64자리 `deck_sha256` · `atom_sha256` · `contact_sha256` · `mesh_sha256` 및 `step_atom == step_contact` (`step_gap = 0`) 이 정확히 일치**한다.

| 묶음 | 건수 | 코호트 TSV (SHA-256) | 수확 폴더 (`1e09f661d`) | 지문·스텝 일치 | 수확 스텝 범위 | §5 압력 자격 상태 |
|---|---:|---|---|---|---|---|
| `lhs00_100–129` (WSL30) | 30 | `docs/data/area_s2_cohort.tsv` (`32f00daa8394188d1e72531fd7fda1a8b47a9c279be76311ae7f2afa024b2809`) | `docs/data/lhs_descriptors_cov_1e09f661d` | 30/30 (`sha_verified=true`) | 2,000,000–3,800,000 | **완료 30/30 OK** (`roster.json` `407d03aa2a2cd1ea2ff6c5e95de336af77de61d00cf19d35302c5c6bf3e01e81`) |
| `lhs00_000–099` | 100 | `docs/data/area_s2_cohort.tsv` (`32f00daa8394188d1e72531fd7fda1a8b47a9c279be76311ae7f2afa024b2809`) | `docs/data/lhs_descriptors_cov_1e09f661d` | 100/100 (`sha_verified=true`) | 1,940,000–3,900,000 | **미확인** (현장 로그 메타 재고 0/100) |
| `lhsx_001–064` | 64 | `docs/data/lhsx_descriptors_20260925/_cohort.tsv` (`0b85e8589917c9a3936ce29e9f36326993985ddd113ef32353a4ff96d981cb45`) | `docs/data/lhsx_descriptors_cov_1e09f661d` | 64/64 (`sha_verified=true`) | 2,570,000–4,410,000 | **미확인** (현장 로그 메타 재고 0/64) |
| `lhss_001–020` | 20 | `docs/data/lhss_descriptors_cov_1e09f661d/_cohort.tsv` (`69d3f913072288b1d6b8ca8a14e43b0bc8f80e8836a8f79a9b26b2d8ed6dcaf7`) | `docs/data/lhss_descriptors_cov_1e09f661d` | 20/20 (`sha_verified=true`) | 2,110,000–4,470,000 | **미확인** (현장 로그 메타 재고 0/20 · 재개 계보 6건 존재) |
| 합계 | 214 | 중복 0 · 누락 0 | `dry_run=false` 3/3 | **214/214** | 1,940,000–4,470,000 | 완료 30 / 잔여 **184** |

- 비고 1 (`area_s2_cohort.tsv`): 총 131행 중 130행이 `RAW_OK` (`lhs00_000–129`) 이고, 나머지 1행(`perc`, `DECK_MISSING+RAW_MISSING_ATOM`)은 214건 밖 비케이스 디렉터리 항목이다.
- 비고 2 (덱/파일명 규약): 잔여 184건 모두 코호트상 초기 덱 파일명 패턴이 `input_<CASE>.liggghts`, 덤프 패턴이 `atom_<STEP>.liggghts` · `contact_<STEP>.liggghts` 로 동일하다.
- 비고 3 (B7 망 기록 선행 현황): `docs/data/lhs_network214_35f032737_20261030/s5_judgment/README.md` §0–§1 · §11-7 기준 `production194` (194건) 와 `supp20` (20건) 의 망 실행·감사·재판독(§5-1/2/3/§9-8, H0 모형 한계 0, Physics 모형 한계 14) 및 Q1/Q6/Q7 결정은 완료되어 있으며, 단계 A (`stage_handovers_v13`) 와 `v1.3` 배포를 막고 있는 단일 실무 관문이 바로 **잔여 184건의 §5 압력 자격 (`214/214 OK`)** 이다.

## 2. 잔여 184건 기존 메타 영수증·계보 공백 분석

### 2-1. `lhs00_000–099` (100건) 및 `lhsx_001–064` (64건)

- **리포에 있는 것**: 봉인 코호트 TSV와 `1e09f661d` 수확 JSON의 64자리 `deck` · `atom` · `contact` · `mesh` SHA-256 및 수확 스텝 (`164/164` 일치).
- **리포에 없는 것 `[미확인]`**:
  1. 원격 클러스터(`ibb`) 실행 폴더의 현재 로그 메타 재고 영수증 (`0/164`). 2026-11-04 B7 WSL 점검에서는 후보 로그 0건으로 `REFUSED` 되었고 (`docs/data/lhs_network214_35f032737_20261030/s5_judgment/README.md` §11-7(c)), 원 실행 폴더의 `log.liggghts` · `logs/*.out` 존재 여부, B7 판정 줄 수, 체크포인트 재개 여부 (`read_restart` / `Reading restart file`) 는 아직 한 번도 현장 관측되지 않았다.
  2. 현재 클러스터 덱·atom SHA-256과 코호트 지문의 현장 일치 여부 (`[미확인]`).

### 2-2. `lhss_001–020` (20건) — 리포에 이미 기록된 체크포인트 재개 계보 6건

`docs/data/lhs_supp_runs_20261006/README.md` 및 `docs/data/lhs_supp_runs_20261006/ibb_wsl_pack_harvest_20261011.txt` (41–69행) 에 따르면 보충 20건은 2026-10-11 `lhs_ext_submit_gate.py` GO (`28/28 COMPLETED`, 보충 20 + 후막 8) 기록이 존재하며, 그중 **6건이 체크포인트 재개(`Reading restart file`) 다중 구간 런**임이 이미 기록되어 있다.

| 케이스 | 기록된 `.out` 로그 수 | 기록된 구간 (첫 스텝 → 끝 스텝) | 함께 기록된 재개 덱 |
|---|---:|---|---|
| `lhss_002` | 2 | `0 → 190000`, `150000 → 2795001` (`Finished`) | `_r1` |
| `lhss_004` | 2 | `0 → 178000`, `150000 → 3120001` (`Finished`) | `_r1` |
| `lhss_008` | 2 | `0 → 648000`, `600000 → 4475000` (`Finished`) | `_r1` |
| `lhss_010` | 2 | `0 → 156000`, `150000 → 2885001` (`Finished`) | `_r1` |
| `lhss_014` | 3 | `0 → 268000`, `200001 → 2902000`, `2900000 → 3010000` (`Finished`) | `_r1`, `_r2` |
| `lhss_020` | 2 | `0 → 243000`, `200001 → 3495002` (`Finished`) | `_r1` |

- **경계 주의**:
  - 위 6건은 초기 `deck_manifest.json` 밖의 `_r1`/`_r2` 재개 덱을 사용했으며, 마지막 재개 구간이 `log.liggghts` 를 덮어썼을 가능성이 높다 `[추정]` (현장 메타 확인 전까지 미확정).
  - 따라서 `WSL30` 에서 채택한 **"단일 런 · `log.liggghts` 단일 정본"** 규칙을 `lhss` 20건 (및 `lhs00`/`lhsx` 중 재개 런이 발견되는 케이스) 에 자동 복사할 수 없다.
  - 또한 `lhss_001–020` 의 현재 현장 로그 B7 줄 수·재개 구간 경계·겹침 규칙 (`150000`/`200001`/`600000`/`2900000` 체크포인트 겹침 구간) 도 아직 현장 재고로 확인되지 않았다 `[미확인]`.

## 3. 기존 검토된 읽기 전용 메타 재고 도구와 남은 절차

1. **기존 감사 도구 존재**: `docs/reviews/lhs_inventory_execution_preparation_20261106/pressure_inventory.sh` (SHA-256 `2305bd2194b29ac5439008906a17b1c673968a59fd52dcdde35b03ff4da20634`, `docs/reviews/lhs_pressure_inventory_20261104/pressure_inventory.sh` 와 바이트 동일) 에 이미 잔여 184건 정확 분할(`lhs00_000–099` 100 + `lhsx_001–064` 64 + `lhss_001–020` 20) 을 대상으로 하는 읽기 전용 `ibb` 모드가 구현되어 있다. 압력값·원문 출력은 0이며 `log.liggghts` 의 B7 일치 줄 수·형식 불일치·재개 표시 줄 수와 `logs/*.out` 정규 파일 개수만 계수한다.
2. **기존 도구의 미실행·범위 한계**:
   - `ibb` 모드는 `WSL30` GO 범위 밖이어서 한 번도 실행되지 않았다 (`docs/reviews/lhs_inventory_execution_preparation_20261106/README.md`, `docs/reviews/lhs_v13_pressure_readback_20261123/README.md` §3).
   - 또한 `pressure_inventory.sh` 는 로그 줄 수·`.out` 파일 개수만 계수하고, `check_wsl30.py` 가 수행한 **현재 덱/atom SHA-256 대조 · 배너/종료 표지 · 하베스트 스텝 포함 여부 · 다중 `.out` 구간 경계 대조**는 포함하지 않는다.
3. **1저자 결정 시 다음 단계 (현재 HOLD 유지)**:
   - **(옵션 1 · 우선순위 보류 권장)** `LHS v1.3` 인계표 배포가 시급하지 않다면 이 리포 정본 대조 기록에서 트랙 ⑤를 일단 대기 상태로 두고, 실행 중인 **③ 믹서 (`mxL020fresh`) · ④ 코팅 (`S1-A Rev 4`) · ② 7:3 탈압 (`UT`/`UVa`) · ① 수영 (MOOSE 2×2)** 에 집중한다.
   - **(옵션 2 · `v1.3` 진행 시)** 1저자가 **`ibb184` 읽기 전용 메타 조회 GO** (값 열람 0 · 계산 0) 를 별도로 승인하면, 먼저 `pressure_inventory.sh` `ibb` 모드(또는 동일 무값 계약의 덱/스텝/재개 메타 확인)로 184건의 단일 런 vs 재개 런 분포를 확정한 뒤, 명부 동결 → 별도 값 GO → §5 전체 214건 대조 → 단계 A (`stage_handovers_v13`) 순으로 진행한다.

- **승인 요청 없음**: 이 문서는 1저자의 2026-11-30 승인 범위(리포 내 기존 메타 영수증·정본 출처 1차 대조, 값 비열람 · 계산 0) 안에서 완결되었으며, 원격 현장 조회·값 열람·단계 A·`v1.3` 배포는 모두 별도 1저자 GO 대상이다.
