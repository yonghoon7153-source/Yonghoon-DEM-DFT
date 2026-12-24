# REIL-COBYQA-OPTS-IMPL-v4 독립 정적 교차검증 근거 (AGY)

- **대상 커밋:** `0a3ba2d8dce744fdc748e269b55e08831062bb6f` (`claude/14-gate-code-review-9qkx05`, 루트 트리 `32931792c6f636015959a40ae94f16ecb713744c`)
- **검증 방식:** 저장소 `.py` 실행·import 0, 네트워크 0, 실자료 개봉 0. 표준 라이브러리 전용 독립 읽기 스크립트와 원문 정독만으로 검증.

## 1. 대상 식별 및 v3 → v4 diff 검증

- `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md`: `171,431 B` · `1,041` 줄 · SHA-256 `4815f21e17f08d69ecf95db267bc6f35599c05b4329e61088186d4f4061345b9` (요청서·`check_request.out.txt` 일치).
- `evidence/reil_opts2_impl_request_v4_20261224/`: 20 파일 전체 해시·트리 검증 완료(Merkle 확인 1–4: 트리 28 · 파일 186 · 오류 0).
- `REQUEST_v3_to_v4.diff`: 빠진 줄 `231`, 더한 줄 `486` (`check_request.out.txt` 일치).
- 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §220 표 17 줄 ↔ 요청서 v4 §11 (가) 표 17 줄 1:1 일치 확인.

## 2. 2026-12-08 실실행 기록 (`7,040` 행 · 15 파일) 독립 대조

- `evidence/reil_c4a_20261208/run/STORE_A.json`:
  - 실행 unit 55, 미실행 22 (`J_Vs` 22), 총 행 `7,040` (모두 정확히 41 키; 2b 7 키 추가 시 48 키 일치).
  - `converged`: `5,141` 행 — 전부 `status == 0`, `message == "The lower bound for the trust-region radius has been reached"`, `nfev != n_eval` 0 건, `fun != value` 0 건, `reeval_error` 0 건, `label_error` 0 건, `nonfinite` 0 건, `max_nfev = 1,952`, `max_nit = 1,282`.
  - `solver_error`: `1,899` 행 — 전부 `n_eval > 0`, `status == None`, `message == None`.
  - `budget` (`status 5` / `6`): **0 행** (`CM-N1` 근거).
- `evidence/reil_c4a_20261208/run/SUPERVISOR_A.jsonl`: 12 줄(부른 wave 12), 전부 28 키, `latency == t_after - t_before` 및 `gap_since_valid` / `t_stop` 어긋남 0 건.
- `END_RECORD.records_before_end.files` (10 파일) · `RUN_A.record.files["END_RECORD.json"]` · `store_publish.bytes` 전부 디스크 바이트와 일치.
- `C6_MANIFEST.json` sha256 출현: 2026-12-08 기록 18 자리 + 2b 신규 3 자리(`HEADER/STORE_A/END_RECORD.options.seal_manifest_sha256`) = `21` 자리. `ARRAYS_MANIFEST.json` sha256: `12` 자리. `COBYQA_OPTIONS.json` sha256: `1 + 2 = 3` 자리.

## 3. 시험 수치 · `test_f8` 상자 분기 · AE3 바이트 독립 계산

- `test_f8_the_judge_uses_each_regions_own_box` 독립 재계산:
  - `task_id = 256` (`J_V|A2|0`, `run_id = 0`): 넓은 상자(`A1_A2_wide_box`) 적용 시 `x_base = [0.7919395063072443, 1.44, 1.215309750288725, 0.8275258932262659]`, `start_projected = []`; 잘못된 A0 상자 적용 시 `[0.7919395063072443, 1.1, 0.5, 0.8275258932262659]`, `start_projected = [1, 2]`.
  - `task_id = 5632` (`rho|A0|0`, `run_id = 0`): A0 상자 적용 시 `x_base = [0.8049747942946852, 1.07, 0.4295391631964594, 0.663762946613133]`, `start_projected = []`.
  - 요청서 v4 §6-1 기재 수치와 비트 단위 완전 일치.
- AE3 (`tests/test_c4a_callcount.py` 10 줄 `:38, :44, :179, :197, :256, :275, :541, :599, :643, :729` 에 `-B` 추가):
  - 수정 후 크기 `55,095 B`, SHA-256 `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` — 요청서 §6-2 등록값과 완전 일치.
  - `selfcheck_script_d` (`SCRIPT_D` 36–41 줄): `198 B → 204 B`, SHA-256 `9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c` — 요청서 §6-3 등록값과 완전 일치.
- 시험 규모 집계: 새 함수 `51`, 새 이름 `210`, K1 `371` (T2 `368`), GREEN `625` (`352 + 210 + 43 + 20`), RED `449` (`239 + 210`) 확인.
- 기존 `tests/test_reil_c4a.py` 전수 스캔: `ROW_INTEGRITY_A.units[u]` 에 `"start"` 키 추가 시 깨지는 기존 단언 없음, `:1462` T17 0-평가 행 수정(§6-2) 누락 없음.

## 4. `CM-IF1`–`CM-IF4` 정적·산술 재현 상세

### 4-1. `CM-IF1` (`broken` unit 순서 불일치)
- `scripts/reil_c4_hb.py:1108` · `:1166` 은 `store["phase_a"]` 를 Wave 1 비-`rho` unit (`J_V|A0|0, J_V|A1|0, J_D|A0|0, J_V|A0|1, J_D|A0|1, J_V|A0|2, J_D|A0|2`) → `rho` wave (`rho|A0|0, rho|A0|1, rho|A0|2`) 순으로 적재한다.
- `scripts/reil_c4a_run.py:1388` (`row_integrity_a`) 과 `scripts/reil_c4a_run.py:1531` (`validity_a`) 및 `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:1370` (`books()`) 은 그 실행 순서 그대로 `bad = ['J_V|A0|1', 'rho|A0|0']` 를 만든다.
- 반면 `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:766` 은 표 순서 `units` 를 순회해 `broken = ['rho|A0|0', 'J_V|A0|1']` 를 기대하므로 `END_RECORD.validity.reasons` 문자열이 불일치해 거짓 거부한다.

### 4-2. `CM-IF2` (`fr2` 후단 상태 재계산 및 `run_a_copy` 내부 모순)
- `scripts/reil_c4a_run.py:1915-1932` 는 `END_RECORD.json` 쓰기(`fr2`) 뒤 `final_state = _worst(states)`, `validity = validity_a(..., records=final_records, ...)`, `ho = handoff_a(valid=validity["valid"], ...)` 를 새로 계산해 `RUN_A` 에 반환한다.
- `scripts/reil_c4a_launch.py:463` · `:1135` 는 `RUN_A` 의 `ok`, `validity`, `record.state` 를 `META.child_result`, `META.child.rc`, `META.stage.terms.child_ok` 에 반영한다.
- `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:1404-1417` (`books()`) 도 `odd={"last_bytes": ...}` / `odd={"last_time": ...}` 에서 이를 정확히 생성한다.
- 그러나 `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:781-797` 은 `:782` (`a[k] == end[k]`), `:783` (`a["ok"] is val["valid"]`), `:784` (`rows["state"] == before["record_state"]`), `:795-797` (`meta` 를 `end["validity"]` 와 비교) 로 고정해 두어, 바로 아래 `:787-793` 이 계산하는 `late`/`over` 상태(`RECORD_INCOMPLETE` / `OUTPUT_LIMIT_EXCEEDED`)와 정면 충돌하며 `facts_v4.py:466,528` 이 두 사실을 `§4-10 (나)` 고정 사실로 오분류하게 만들었다.

### 4-3. `CM-IF3` (`stop_shown` `0.0` falsy 초깃값 및 IEEE 754 ULP 오차)
- `scripts/reil_c4_monitor.py:54,58` 는 `self.has_valid = False` 와 `gap = t_after - self.last_valid` 를 사용한다.
- `evidence/reil_opts2_impl_request_v4_20261224/judge_model_v4.py:551,555,560` 은 `valid = {"메모리": 0.0, "디스크": 0.0}` 의 진릿값으로 유효 표본 존재를 판정하고, 첫 유효 표본 이전에 `0 <= now - gap <= x["t_before"]` 를 오차 0 으로 검사한다.
- 독립 산술 확인(IEEE 754 float64, `t_init == t_before`):
  - `(0.1, 1.4000000000000001)` → `gap = 1.3`, `now - gap = 0.10000000000000009 > 0.1` (`+8.33e-17`)
  - `(0.3, 0.8999999999999999)` → `gap = 0.5999999999999999`, `now - gap = 0.30000000000000004 > 0.3` (`+5.55e-17`)
  - `(0.3, 1.0)` → `gap = 0.7`, `now - gap = 0.30000000000000004 > 0.3` (`+5.55e-17`)
  - `(0.3, 1.6)` → `gap = 1.3`, `now - gap = 0.30000000000000004 > 0.3` (`+5.55e-17`)
  - `(0.6, 1.9)` → `gap = 1.2999999999999998`, `now - gap = 0.6000000000000001 > 0.6` (`+1.11e-16`)
- 또한 `t_after == 0.0` 에서 유효 표본을 얻은 뒤 `gap > top` 표본이 오면 `not valid[name]` 이 `True` 가 되어 `"늦은 성공 표본"` / `"표본 없음"` 대신 `"첫 표본 지연"` 을 기대해 거짓 거부한다.

### 4-4. `CM-IF4` (AG3 승인 사본 빠진 자리 및 `FIELD_TABLE_v4` 까닭 대조)
- 2026-12-08 실기록 15 파일에서 승인 값의 실제 출현 자리 대조 결과:
  - `execution_request.sha256` (8 자리): `FACTS_v4.json` 은 5 자리만 수록, **`HEADER.execution_request.sha256`** (`scripts/reil_c4a_run.py:1789`) · `HEADER.argv[21]` · `META.argv[26]` 누락.
  - `sources_a.sha256` (8 자리): `FACTS_v4.json` 은 4 자리만 수록, **`HEADER.sources.sha256`** (`scripts/reil_c4a_run.py:1791`) · **`PRECHECK.sources.sha256_arg`** (`scripts/reil_c4a_launch.py:970`) · `HEADER.argv[17]` · `META.argv[22]` 누락.
  - `sources_a_frame.sha256` (5 자리): `FACTS_v4.json` 은 4 자리만 수록, **`PRECHECK.frame.sha256_arg`** (`scripts/reil_c4a_launch.py:971`) 누락.
  - `approval_section` (5 자리): `META.approval_section` 만 판정기 v3 `meta.identity` (`docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:431`) 가 검사하며, **`HEADER.approval_section`** · **`IDENTITY.approval_section`** · `HEADER.argv[23]` · `META.argv[28]` 은 판정기 v3 · v4 모두 미검사.
- `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 전문 727 줄 확인 결과, 판정기 v3 는 `HEADER.json` 에서 오직 `deep_values(HEADER, "section_sha256")` (`:581`) 만 읽고 `HEADER.execution_request` · `HEADER.sources` · `HEADER.approval_section` · `HEADER.argv` · `PRECHECK.sources.sha256_arg` · `PRECHECK.frame.sha256_arg` · `META.argv` 는 전혀 읽지 않는다.
