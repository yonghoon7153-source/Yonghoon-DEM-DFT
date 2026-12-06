DESIGN_GO

[CLAUDE 독립 리뷰 — independent assistant, not Codex] W_ad 23-Run Follow-Up Pack R7 (`279d6a3eb`) — DESIGN_GO (조건부 · 범위 한정)
요청: `01_wad_23run_r7/codex_prompt_prelaunch_wad_followup_r7.md` (ZIP `codex_sunday_review_20261205.zip` · sha256 `049e5707…95e7e0` · 내부 `SHA256SUMS.txt` 12/12 OK)

## 0. 결론과 범위

- **판정 = DESIGN_GO (조건부).**
  - R6 잔여 P1 `R6-01` 의 원 반례와, 요청서 §2-3 의 심층 방어 두 경우는 이 패치의 논리로 막힌다 (§2 · 함수 수준 재현).
  - 새 P1 없음.
  - 새 P2 하나 (`R7C-01` · §3): 같은 기하에 **원자 번호만 다르게 붙인** 복사본은 통과한다.
    - 고의로 꾸민 캐시에서만 생기고, 정직한 흐름 (잘못된 시드 · 재개 · 다른 기계 재실행) 에서는 생기지 않는다.
- **등급 기준을 밝혀 둔다.** Codex R6 은 같은 부류 (고의 복사본이 3 시드 구간을 게시) 를 P1 로 봤다.
  - 그 기준을 그대로 쓰면 `R7C-01` 도 P1 → DESIGN_REVISE 다.
  - 이 리뷰는 1저자 규칙을 썼다:
    - 11-16 — 보류는 보고 숫자 · 주장이 바뀌는 P1 에만, 개발 자료는 리뷰 없이.
    - 11-09 — 고의로 고친 기록은 멈춤 확인 + 한정.
  - 이 팩은 `DEVELOPMENT_DATA_ONLY` · `physics_result=false` 다.
  - ⇒ 기준 선택은 1저자 몫이다. 3 시드 구간을 논문 숫자로 쓰기 전에는 `R7C-01` 을 닫는다.
- **투입 시점 주의 [추론].** prereg §4 의 2 번 항목에 "모든 팔 영수증은 **스크립트 SHA-256**·사양·초기 기하 다이제스트를 결속한 `spec_sha256`" 이 있다.
  - 투입 뒤 이 스크립트의 판정 코드를 고치면 이미 돈 팔의 영수증과 맞지 않을 수 있다.
  - ⇒ `R7C-01` 을 **코드로** 닫으려면 투입 **전에**, **문서로** (주장 좁히기) 닫으려면 투입 뒤에도 된다.
- **조건 (투입 전 1저자 PC 에서 확인).** 공식 회귀와 번들 대조는 이 리뷰에서 재현하지 못했다.
  - ZIP 에 R6 → R7 패치 (3 파일 diff) 와 해시 줄만 있고, 배포 번들 · 전체 소스가 없다.
  - §5 블록의 결과가 요청서와 같을 때만 GO.
- **직접 한 것:**
  - 패치 전문 판독 (303 줄).
  - 패치의 `compute_canonical_bot_grip_ids` 를 글자 그대로 옮겼다.
  - R6 · R7 중복 거리 함수를 보이는 코드 + docstring 대로 다시 세웠다 (본문 일부는 diff 밖이라 재구성).
  - 합성 116 원자 사슬망 (섬유 8 · 주기 상자 4 µm) 에서 반례 11 개를 돌렸다 (`harness.py` · 출력 `harness_output.json`).
- **하지 않은 것:** 실제 `s101` 캐시 · 3 경로 실행 · 42 시험 · `check-only` 23/23 · 번들 · 런처 SHA-256 · `bash -n` · CRLF · 누출 검사 (원본이 ZIP 에 없다).
- **근거 표지:** 직접 재현 (함수 수준) · 코드 판독 · 요청자 보고 · 추론.

## 1. 확인한 것

| 항목 | 결과 | 표지 |
|---|---|---|
| 패치 범위 | 3 경로만 수정 · `PACK_VERSION` v6 → v7 | 코드 판독 |
| 정본 그립 함수 | ID 순 정렬 → `(float z, int id)` 오름차순 앞 24 → 오름차순 ID | 코드 판독 |
| 생산자 | `settle_nonwoven_cnf_with_deadline` 이 같은 함수 사용. 옛 규칙 = `sorted(atoms, key=z)` (저장 순서 안정 정렬) | 코드 판독 |
| `check-only` · 시험 모의 캐시 | `list(range(1, 25))` → 정본 함수 | 코드 판독 |
| 반입 판정 (`_load_and_validate_nw_json`) | `bot_grip_ids` = list · 24 개 · `int` 만 (`bool` 차단) · 중복 없음 · 원자 ID 안. 그 뒤 정본 목록과 **순서까지** 같아야 통과 (`bg != expected_bg` → `RuntimeError`) | 코드 판독 |
| 중복 거리 (`max_periodic_rel_coord_diff_um`) | `bot_grip_ids` · 결합 두 early-return (`inf`) 삭제 → 상자 · 원자 수 · ID · type · mol 이 같으면 ID 마다 좌표 비교 | 코드 판독 |
| 실제 `s101` 이 정본 규칙과 같은지 | test_30 이 단언 (36 포함 · 24 제외) | 요청자 보고 (42/42) · 미재현 |
| (a) 3 경로 | test_30 이 단언: 직접 판정기 거부 · 신규 `run-all` rc 1 · 모의 호출 0 · 12/12 정상 뒤 변조 → `analyze-only` 에서 `s202` 구간 · 3 시드 구간 `None` · 재개 `run-all` rc 1 · 호출 0 | 코드 판독 · 미실행 |
| prereg | §4 의 2 번 항목에 `R6-01` · "하단 그립 재계산" · "좌표만으로 비교하는 연속 최소상 주기 거리" 추가 | 코드 판독 |

## 2. 요청서 §2-3 (a)–(d) — 함수 수준 재현

| 경우 | R6 중복 거리 | R7 중복 거리 | R7 판정 | 기대와 같은가 |
|---|---|---|---|---|
| (a) R6-01 꼴: `s101` 복사 + 그립 하나를 최하단 24 밖 원자로 | `inf` (놓침 = R6-01 재현) | 0.0 | 거부 (그립 불일치) | 예 |
| (b) 같은 좌표 + 정본 그립 + 교차 결합 하나 삭제 | `inf` (놓침) | 0.0 | 거부 (중복) | 예 |
| (c) 다른 좌표 + 그립 하나를 위쪽 원자로 | — | — | 거부 (그립 불일치) | 예 |
| (d) 양성 대조: 다른 좌표 + 정본 그립 | — | 1.966 µm | 통과 | 예 |
| (i) `s101` 복사 + 원자 하나 z = NaN | — | 0.0 | 거부 (중복) | 안전 쪽 |

- 실제 `s101` (36 ↔ 24) 이 아니라 합성망의 같은 꼴이다.
- (i): Python `max` 가 NaN 을 건너뛰어 나머지 115 원자로 거리 0 을 낸다 → 복사본이 그대로 잡힌다. NaN 좌표 자체를 막는 검사는 diff 밖이다.
- R4-01 · R4-02 무퇴행은 이 리뷰에서 재현하지 못했다 (해당 시험 본문이 패치에 없음 · 42/42 = 요청자 보고).

## 3. 새 지적

### `R7C-01` (P2) — 같은 기하에 원자 번호만 다르게 붙이면 중복을 놓친다

- 반례 둘 (합성망):

  | 반례 | 손댄 것 | 꼬리표 없는 정렬 거리 | R7 중복 거리 | R7 판정 |
  |---|---|---|---|---|
  | (e) 섬유 하나의 원자 좌표 순서를 뒤집음 | 섬유 안 결합 그대로 · 교차 결합 끝점만 같은 치환 · 그립 재계산 | **0.0 µm** (같은 기하) | 1.931 µm | 통과 |
  | (e2) 길이 같은 두 섬유 (15 원자) 의 좌표를 맞바꿈 | 위와 같음 | **0.0 µm** | 1.971 µm | 통과 |

- 둘 다 사슬 결합 그래프의 자기동형이라 원자 ID · type · mol · 섬유 안 결합 목록이 바뀌지 않는다.
- R7 비교는 **ID 끼리** 좌표를 잰다. 같은 기하라도 번호 배정이 다르면 다른 시드로 본다.
  - Layer 1 (기하 SHA) 도 ID 기준이라 같이 놓친다.
- 실제 파이프라인에서도 통과할 것이라는 근거 [추론]:
  - test_30 은 `s101` 복사본에 `angles_deg` 만 `s202` 초기값으로 바꿔 넣고, 섬유 안 결합 앞부분이 `s202` 초기 CNF 와 같은지만 본다 (diff 에 보이는 대조).
  - 좌표를 시드 초기 CNF 와 원자별로 대조하는 검사는 보이지 않는다 — R6-01 복사본이 그립 말고 모든 검사를 지난 것도 그 때문이다.
- prereg 문장과 어긋남: "`bot_grip_ids`·교차결합 목록과 무관하게 **순수 주기 원자 좌표만으로** 비교 … 중복 기하를 … 전부에서 차단한다". 실제는 같은 번호 배정의 중복만 막는다.
- 권고 (둘 중 하나 · 1저자 선택):
  1. **문서로 닫기 (투입 뒤도 됨)** — prereg §4 의 2 번 항목을 "같은 원자 ID 배정의 좌표 중복 (≤ 1e-4 µm) 차단 · 원자 번호를 바꾼 복사본은 범위 밖" 으로 좁힌다.
     - prereg 가 번들 안에 있으면 번들을 다시 만들고 §5 를 다시 돌린다.
  2. **코드로 닫기 (투입 전)** — 꼬리표 없는 대조를 더한다. 예:
     - 원자 하나를 맞춘 평행이동마다 최근접 짝의 최대 거리 (`harness.py` 의 `perm_invariant_gap` · 116 원자면 1 만 쌍 남짓이라 싸다).
     - 또는 주기 최소상 쌍거리 다중집합.
     - 먼저 반례 (e) · (e2) 를 시험으로 옮긴다.

### `R7C-02` (P3) — 요청서의 거부 사유 이름 ↔ 코드 메시지

- 요청서 §2-1 · (c) 는 거부 사유를 `bot_grip_ids_not_lowest_24_z` 로 적는다.
- diff 의 실제 메시지는 `s{seed} settled nonwoven cache bot_grip_ids mismatch vs canonical lowest-24 atoms (R6-01): got …, expected …` 이고, test_30 은 `"bot_grip_ids mismatch"` 를 단언한다.
- 오프라인 · 재개 경로가 따로 사유 코드를 쓰는지는 diff 밖이다 → §5 의 `grep` 한 줄로 확인. 없으면 요청서 문구만 고친다.

### `R7C-03` (P3) — (b) · (c) 의 "3 경로 모두" 는 시험이 판정기 한 경로만 단언

- test_30 은 (a) 만 신규 · 재개 · 오프라인 3 경로로 돌린다.
- (b) 교차 결합 삭제 · (c) 다른 좌표 그립 변조는 `_load_and_validate_nw_json` 직접 호출만 단언한다.
- 세 경로가 같은 판정기를 부르면 같은 결과다 [추론 · (a) 의 3 경로 결과가 그 근거]. 요청서 §2-3 (b) 의 "3경로 모두 … 차단 확인" 은 시험으로는 보이지 않았다.
- 권고: 요청서 문구를 "판정기 직접 + (a) 3 경로" 로 좁히거나, (b) 를 (a) 와 같은 3 경로 묶음에 넣는다.

### `R7C-04` (P3) — 문턱 1e-4 µm 의 범위

- 모든 원자를 2e-4 µm 옮긴 복사본 (f) 은 통과한다 (R7 거리 2.0e-4).
- 좌우 반전 복사본 (g · x → −x) 도 통과한다. 다만 반전은 기하가 같은 복사가 아니다.
- 권고: prereg 에 "정확 복사만 막는다 · 근사 복사 · 대칭 변환은 범위 밖" 한 줄.

### `R7C-05` (P3) — 생산자 동률 규칙이 바뀐 것

- 옛 생산자 = `sorted(atoms, key=z)` (메모리 안 원자 순서로 안정 정렬) · 새 규칙 = `(z, id)`.
- 메모리 안 순서가 ID 순이면 둘은 같다. 아니고 24 번째 경계에 z 가 정확히 같은 원자가 있으면 다르다 (합성 재현 (h): ID 순 = 같음 · 역순 + 동률 = 다름).
- 그 경우 옛 판으로 만든 정직한 캐시가 거부된다 — 틀린 숫자가 아니라 멈춤 쪽이다.
- 실제 `s101` 은 같다고 test_30 이 단언한다 (요청자 보고). 이전에 만든 `s202` · `s303` 캐시를 다시 쓸 계획이면 투입 전에 그 둘도 정본 함수와 한 번 대조한다.

### `R7C-06` (P3 · 질문) — 오프라인 과배제

- 7C = 12 팔 = `plam` 4 수준 (20 · 25 · 30 · 35) × 3 시드 (test_30 의 `calls_ok == 12` · 영수증 이름 `S7C_plam{pf}_B_s{seed}_p95`).
- test_30 은 `s202` 만 변조한 뒤 `n_verified_arms == 4` 를 단언한다. `s202` 4 팔만 빠지면 8 이어야 한다.
  - ⇒ 다른 한 시드의 4 팔도 같이 빠진다 [추론 · 변조 `s202` 와 기하가 같은 정본 `s101` 이 충돌로 함께 빠지는 것으로 보임].
- 안전 쪽 (과배제) 이라 투입은 막지 않는다. 의도인지 한 줄 답이 필요하다 (정본 `s101` 이 다른 시드의 변조 때문에 빠지는 것이 맞는가).

## 4. 닫은 것 · 닫지 않은 것

- **닫힘 (이 리뷰 범위 = 함수 수준 + 코드 판독):**
  - `R6-01` 원 반례 꼴 (그립 정본 대조 · 3 경로는 test_30 단언 = 요청자 보고).
  - 심층 방어 (b) · (c) — 판정기 수준.
  - 양성 대조 (d).
- **닫지 않음:**
  - 실제 캐시 · 3 경로 실행 · 42/42 · 23/23 · 번들 · 런처 해시 · CRLF · 누출 (§5 로 1저자 확인).
  - `R7C-01` (P2) · `R7C-02`–`06` (P3).
  - R4-01 · R4-02 무퇴행 (요청자 보고만).

## 5. 투입 전 PC 확인 블록 (WSL · 읽기 전용 · 결과 = 요청서와 같아야 GO)

```bash
# ① Git 사본 (리뷰 핀 · 깨끗한 트리)
cd <Windows 사용자 폴더>/agy/dem-agy
git rev-parse HEAD                     # 279d6a3eb32b191956a70bc79c1799752c616f6e
git status --porcelain | wc -l         # 0
python3 -m unittest scripts/test_wad_followup_23run_pack.py scripts/test_stage7b_multiseed.py scripts/test_stage8_known_answers.py 2>&1 | tail -3   # Ran 42 · OK
python3 scripts/carbon_peel_followup_23run_pack.py --mode check-only 2>&1 | tail -5   # 23/23 · production_steps_run=0
grep -n 'bot_grip_ids_not_lowest_24_z' scripts/carbon_peel_followup_23run_pack.py | head   # R7C-02: 없으면 요청서 문구만 고침

# ② 번들 사본 (임시 폴더)
cd <Windows 사용자 폴더>/agy/wad_followup_23run_ibb_1204
sha256sum wad_followup_23run_20cpu_bundle.tar.gz          # 5682737f…e5fc1
T=$(mktemp -d) && tar -xzf wad_followup_23run_20cpu_bundle.tar.gz -C "$T"
L=$(find "$T" -name run_wad_followup_23run_20cpu_ibb.sh | head -1); cd "$(dirname "$L")" && pwd
sha256sum run_wad_followup_23run_20cpu_ibb.sh              # fb5b01fb…f9481
python3 -m unittest scripts/test_wad_followup_23run_pack.py scripts/test_stage7b_multiseed.py scripts/test_stage8_known_answers.py 2>&1 | tail -3   # Ran 42 · OK
python3 scripts/carbon_peel_followup_23run_pack.py --mode check-only 2>&1 | tail -5   # 23/23 · production_steps_run=0
bash -n run_wad_followup_23run_20cpu_ibb.sh; echo "syntax rc=$?"                     # 0
bash run_wad_followup_23run_20cpu_ibb.sh >/dev/null 2>&1; echo "no-arg rc=$?"        # 1
grep -rlI $'\r' "$T" | wc -l                                                          # 0
grep -rIn -E 'Administrator|/mnt/c|/home/[a-z]' "$T" | head                           # 줄이 나오면 내용을 보고 판단 (근사 검사)
```

## 6. 이 리뷰에서 돌린 것

- ZIP sha256 · 내부 `sha256sum -c SHA256SUMS.txt` (12/12 OK).
- 패치 판독 (`0001-wad-followup-close-Codex-R6-P1-R6-01-canonical-lowes.patch` · 303 줄 · prereg · pack · test 세 파일).
- `python3 -I harness.py` — 합성 116 원자망 반례 11 개 (a · b · c · d · e · e2 · f · g · h · i + 양성).
  - 출력 = `harness_output.json` (같은 폴더).
  - 결과 = §2 · §3 표.
